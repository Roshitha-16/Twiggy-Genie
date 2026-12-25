
import jwt

from mcp.server.auth.provider import AccessToken
from backend.auth import SECRET_KEY, ALGORITHM
from backend.database import SessionLocal
from backend.models import User


class TwiggyTokenVerifier:

    async def verify_token(
        self, token: str
    ) -> AccessToken | None:

        try:
            payload = jwt.decode(
                token,
                SECRET_KEY,
                algorithms=[ALGORITHM],
                options={"require": ["sub", "exp"]}
            )

            user_id = int(payload["sub"])

            with SessionLocal() as db:

                user = db.query(User).filter(
                    User.id == user_id
                ).first()

                if user is None:
                    return None

            return AccessToken(
                token=token,
                client_id=str(user_id),
                subject=str(user_id),
                scopes=["food:order"],
                expires_at=int(payload["exp"])
            )

        except (
            jwt.InvalidTokenError,
            ValueError,
            TypeError,
            KeyError
        ):
            return None
