import uuid
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError
from app.core.security import (
    TokenType,
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.audit_service import record_audit_event

INVALID_CREDENTIALS = "Invalid email or password"


async def authenticate(db: AsyncSession, email: str, password: str) -> tuple[User, str, str]:
    repo = UserRepository(db)
    user = await repo.get_by_email(email.lower())
    if user is None or not user.is_active or not verify_password(password, user.password_hash):
        await record_audit_event(
            db,
            actor_user_id=None,
            action="auth.login_failed",
            target_type="user",
            target_id=email,
        )
        await db.commit()
        raise AuthenticationError(INVALID_CREDENTIALS)

    user.last_login_at = datetime.now(UTC)
    access_token = create_access_token(str(user.id), user.role.value)
    refresh_token = create_refresh_token(str(user.id), user.role.value)

    await record_audit_event(
        db, actor_user_id=user.id, action="auth.login_succeeded", target_type="user", target_id=str(user.id)
    )
    await db.commit()
    return user, access_token, refresh_token


async def refresh_access_token(db: AsyncSession, refresh_token: str) -> tuple[str, str]:
    decoded = decode_token(refresh_token)
    if decoded is None or decoded.token_type != TokenType.REFRESH.value:
        raise AuthenticationError("Invalid or expired refresh token")

    repo = UserRepository(db)
    user = await repo.get_by_id(uuid.UUID(decoded.user_id))
    if user is None or not user.is_active:
        raise AuthenticationError("Invalid or expired refresh token")

    new_access = create_access_token(str(user.id), user.role.value)
    new_refresh = create_refresh_token(str(user.id), user.role.value)
    return new_access, new_refresh


async def logout(db: AsyncSession, user: User) -> None:
    await record_audit_event(
        db, actor_user_id=user.id, action="auth.logout", target_type="user", target_id=str(user.id)
    )
    await db.commit()
