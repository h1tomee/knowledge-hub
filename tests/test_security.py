from app.core.security import hash_password, verify_password
from app.db.session import get_session
from app.main import app
from app.repositories import user as user_repository


def test_hash_is_not_plain_password():
    hashed = hash_password("secret123")

    assert hashed != "secret123"
    assert hashed.startswith("$argon2")
    assert verify_password("secret123", hashed)
    assert not verify_password("wrong", hashed)


async def test_password_is_stored_hashed(client):
    await client.post(
        "/users/register",
        json={"email": "user@example.com", "password": "secret123"},
    )

    get_test_session = app.dependency_overrides[get_session]
    async for session in get_test_session():
        user = await user_repository.get_by_email(session, "user@example.com")

    assert user is not None
    assert user.hashed_password != "secret123"
    assert user.hashed_password.startswith("$argon2")