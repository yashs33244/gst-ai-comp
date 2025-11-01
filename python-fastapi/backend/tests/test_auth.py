"""Authentication tests."""
import os
import time
import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from main import app
from app.lib.database import Base, get_db
from app.models.user import Account, User
from app.modules.auth.providers.google import GoogleTokens
from app.modules.auth.service import AuthService

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost:5432/devkit_test"
)

engine = create_async_engine(TEST_DATABASE_URL, echo=True)
TestSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with TestSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def db_session():
    async with TestSessionLocal() as session:
        yield session


@pytest.fixture(scope="session", autouse=True)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_signup(client: AsyncClient):
    """Test user signup."""
    response = await client.post(
        "/auth/signup",
        json={"email": f"test-{pytest.timestamp}@example.com", "password": "TestPassword123!"}
    )
    assert response.status_code == 201
    data = response.json()
    assert "user_id" in data
    assert "email" in data


@pytest.mark.asyncio
async def test_signup_duplicate_email(client: AsyncClient):
    """Test signup with duplicate email."""
    email = f"duplicate-{pytest.timestamp}@example.com"
    
    # First signup
    await client.post("/auth/signup", json={"email": email, "password": "Password123!"})
    
    # Second signup with same email
    response = await client.post("/auth/signup", json={"email": email, "password": "Password123!"})
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_login_unverified(client: AsyncClient):
    """Test login without email verification."""
    email = f"unverified-{pytest.timestamp}@example.com"
    password = "Password123!"
    
    await client.post("/auth/signup", json={"email": email, "password": password})
    
    response = await client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    """Test health check endpoint."""
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_oauth_login_creates_user_and_account(db_session: AsyncSession):
    email = f"oauth-{uuid.uuid4()}@example.com"
    provider_account_id = str(uuid.uuid4())
    tokens = GoogleTokens(
        access_token="access-token",
        refresh_token="refresh-token",
        expires_at=int(time.time()) + 3600,
        id_token="id-token",
        scope="openid email profile",
        token_type="Bearer",
    )

    result = await AuthService.oauth_login(
        db_session,
        provider="google",
        provider_account_id=provider_account_id,
        email=email,
        email_verified=True,
        full_name="OAuth User",
        avatar_url="https://example.com/avatar.png",
        tokens=tokens,
    )

    assert result["user"]["email"] == email
    assert result["user"]["email_verified"] is True
    assert result["access_token"]
    assert result["refresh_token"]

    account_result = await db_session.execute(
        select(Account).where(Account.provider_account_id == provider_account_id)
    )
    account = account_result.scalar_one()
    assert account.user.email == email
    assert account.access_token == "access-token"
    assert account.refresh_token == "refresh-token"


@pytest.mark.asyncio
async def test_oauth_login_updates_existing_account(db_session: AsyncSession):
    email = f"existing-{uuid.uuid4()}@example.com"

    user = User(email=email, email_verified=False)
    db_session.add(user)
    await db_session.flush()

    account = Account(
        user_id=user.id,
        provider="google",
        provider_account_id="existing-google-id",
        access_token="old-token",
        refresh_token="old-refresh",
    )
    db_session.add(account)
    await db_session.commit()

    tokens = GoogleTokens(
        access_token="new-access-token",
        refresh_token="new-refresh-token",
        expires_at=int(time.time()) + 7200,
        id_token="new-id-token",
        scope="openid email profile",
        token_type="Bearer",
    )

    result = await AuthService.oauth_login(
        db_session,
        provider="google",
        provider_account_id="existing-google-id",
        email=email,
        email_verified=True,
        full_name="Existing User",
        avatar_url=None,
        tokens=tokens,
    )

    assert result["user"]["email"] == email
    assert result["user"]["email_verified"] is True

    account_result = await db_session.execute(
        select(Account).where(Account.provider_account_id == "existing-google-id")
    )
    updated_account = account_result.scalar_one()
    assert updated_account.access_token == "new-access-token"
    assert updated_account.refresh_token == "new-refresh-token"


def pytest_configure():
    """Configure pytest."""
    import time
    pytest.timestamp = int(time.time())

