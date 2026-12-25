
import logging
from uuid import uuid4

import httpx
from google.genai import errors
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

from backend.auth import get_current_user, security
from backend.models import User
from backend.assistant import chat_with_genie

logger = logging.getLogger(__name__)


def exception_tree(exc):
    """Collect exception classes, including nested MCP task-group failures."""
    seen = set()
    stack = [exc]
    while stack:
        item = stack.pop()
        if item is None or id(item) in seen:
            continue
        seen.add(id(item))
        yield item
        if isinstance(item, BaseExceptionGroup):
            stack.extend(item.exceptions)
        stack.extend([item.__cause__, item.__context__])

router = APIRouter(
    prefix="/api/chat",
    tags=["AI Assistant"]
)


class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000
    )


@router.post("")
async def chat(
    data: ChatRequest,
    user: User = Depends(get_current_user),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    try:
        result = await chat_with_genie(
            token=credentials.credentials,
            user_id=user.id,
            message=data.message
        )

        return result

    except HTTPException:
        raise

    except Exception as exc:
        request_id = uuid4().hex[:12]
        causes = list(exception_tree(exc))
        provider_error = next(
            (item for item in causes if isinstance(item, errors.APIError)),
            None
        )
        code = getattr(provider_error, "code", None)

        # Log diagnostics without raw provider messages, API keys, or JWTs.
        logger.warning(
            "Chat failure id=%s provider_code=%s exception_types=%s",
            request_id, code, ",".join(type(item).__name__ for item in causes)
        )

        if code == 429:
            raise HTTPException(
                status_code=429,
                detail=f"Gemini rate limit or quota reached. Retry later. Reference: {request_id}",
                headers={"Retry-After": "60"}
            ) from None
        if provider_error is not None:
            raise HTTPException(
                status_code=503 if code in {408, 500, 502, 503, 504} else 502,
                detail=f"Gemini is temporarily unavailable or misconfigured. Reference: {request_id}"
            ) from None
        if any(
            isinstance(item, (TimeoutError, ConnectionError, httpx.RequestError))
            or type(item).__name__ in {"ConnectError", "ConnectTimeout", "ReadTimeout", "PoolTimeout", "ReadError", "NetworkError"}
            for item in causes
        ):
            raise HTTPException(
                status_code=503,
                detail=f"MCP or network connection unavailable. Reference: {request_id}"
            ) from None

        raise HTTPException(
            status_code=500,
            detail=f"AI assistant could not process the request. Reference: {request_id}"
        ) from None
