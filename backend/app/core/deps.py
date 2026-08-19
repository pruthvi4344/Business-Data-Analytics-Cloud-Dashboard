import uuid
from collections.abc import Sequence

from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError, AuthorizationError
from app.core.security import TokenType, decode_token
from app.db.session import get_db
from app.models.enums import UserRole
from app.models.user import User

AUTH_ERROR = "Could not validate credentials"


async def get_current_user(
    authorization: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise AuthenticationError(AUTH_ERROR)

    token = authorization.split(" ", 1)[1]
    decoded = decode_token(token)
    if decoded is None or decoded.token_type != TokenType.ACCESS.value:
        raise AuthenticationError(AUTH_ERROR)

    try:
        user_id = uuid.UUID(decoded.user_id)
    except ValueError as exc:
        raise AuthenticationError(AUTH_ERROR) from exc

    user = await db.get(User, user_id)
    if user is None or not user.is_active:
        raise AuthenticationError(AUTH_ERROR)
    return user


def require_role(*roles: UserRole):
    allowed: Sequence[UserRole] = roles

    async def dependency(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed:
            raise AuthorizationError("You do not have permission to perform this action")
        return user

    return dependency


async def get_current_active_user(user: User = Depends(get_current_user)) -> User:
    return user
