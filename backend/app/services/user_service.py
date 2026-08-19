import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.services.audit_service import record_audit_event


async def list_users(db: AsyncSession, offset: int, limit: int) -> tuple[list[User], int]:
    return await UserRepository(db).list_all(offset, limit)


async def create_user(db: AsyncSession, payload: UserCreate, actor: User) -> User:
    repo = UserRepository(db)
    existing = await repo.get_by_email(payload.email.lower())
    if existing is not None:
        raise ConflictError("A user with this email already exists")

    user = User(
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
        role=payload.role,
    )
    await repo.create(user)
    await record_audit_event(
        db,
        actor_user_id=actor.id,
        action="user.created",
        target_type="user",
        target_id=str(user.id),
        context={"email": user.email, "role": user.role.value},
    )
    await db.commit()
    await db.refresh(user)
    return user


async def update_user(
    db: AsyncSession, user_id: uuid.UUID, payload: UserUpdate, actor: User
) -> User:
    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)
    if user is None:
        raise NotFoundError("User not found")

    changes: dict = {}
    if payload.full_name is not None and payload.full_name != user.full_name:
        changes["full_name"] = {"from": user.full_name, "to": payload.full_name}
        user.full_name = payload.full_name
    if payload.role is not None and payload.role != user.role:
        changes["role"] = {"from": user.role.value, "to": payload.role.value}
        user.role = payload.role
    if payload.is_active is not None and payload.is_active != user.is_active:
        changes["is_active"] = {"from": user.is_active, "to": payload.is_active}
        user.is_active = payload.is_active

    if changes:
        await record_audit_event(
            db,
            actor_user_id=actor.id,
            action="user.updated",
            target_type="user",
            target_id=str(user.id),
            context=changes,
        )
    await db.commit()
    await db.refresh(user)
    return user
