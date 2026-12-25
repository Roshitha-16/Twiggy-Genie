
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

from backend.auth import get_current_user, security
from backend.models import User
from backend.assistant import chat_with_genie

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
        print("Chat error type:", type(exc).__name__)

        raise HTTPException(
            status_code=500,
            detail="AI assistant could not process the request"
        )
