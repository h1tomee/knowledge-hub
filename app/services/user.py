from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, verify_password
from app.models.user import User
from app.repositories import user as user_repository


class EmailAlreadyRegistered(Exception):
    pass

async def register_user(session: AsyncSession, email: str, password: str) -> User:
    email = email.lower()

    if await user_repository.get_by_email(session, email) is not None:
        raise EmailAlreadyRegistered

    return await user_repository.create(session, email, hash_password(password))


async def authenricate(session: AsyncSession, email: str, password: str) -> User | None:
    user = await user_repository.get_by_email(session, email.lower())

    if user is None or not verify_password(password, user.hashed_password):
        return None

    return user