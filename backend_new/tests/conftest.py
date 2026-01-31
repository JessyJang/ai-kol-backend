"""Pytest configuration and fixtures."""
import asyncio
import pytest
from typing import AsyncGenerator
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool
from sqlalchemy import text

from app.core.database import get_db, Base
from app.core.config import settings
# Import all models explicitly to ensure they're registered with Base
from app.models.user import User  # noqa: F401
from app.models.project import Project  # noqa: F401
from app.models.kol import KOL  # noqa: F401
from app.models.platform_account import PlatformAccount  # noqa: F401
from app.models.supplier import Supplier  # noqa: F401
from app.models.project_kol_list import ProjectKOLList  # noqa: F401
from app.models.quote import Quote  # noqa: F401
from app.models.judgment import Judgment  # noqa: F401
from app.models.collaboration import Collaboration  # noqa: F401
from app.models.task import Task  # noqa: F401
from app.models.content import Content  # noqa: F401
# Import FastAPI app after models to avoid name conflict
from app.main import app

# Test database URL (using SQLite for tests)
# Use file-based database instead of in-memory to ensure single instance
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

# Create test engine
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    poolclass=NullPool,
    echo=False,
    connect_args={"check_same_thread": False},
)

# Create test session factory
TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session."""
    # Debug: Print registered tables
    print(f"\nRegistered tables in Base.metadata: {[t.name for t in Base.metadata.tables.values()]}")
    
    # Create tables with error handling
    try:
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            # Verify tables were created
            result = await conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
            actual_tables = [row[0] for row in result.fetchall()]
            print(f"Actually created tables in SQLite: {actual_tables}")
    except Exception as e:
        print(f"Error creating tables: {e}")
        raise

    # Create session
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()

    # Drop tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="function")
async def async_client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create an async HTTP client for testing."""
    # Override database dependency
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    # Create client
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client

    # Clear overrides
    app.dependency_overrides.clear()


@pytest.fixture
async def auth_headers(async_client: AsyncClient, db_session: AsyncSession):
    """Create authentication headers for testing."""
    from app.models.user import User
    from app.core.security import get_password_hash
    
    # Create test user
    test_user = User(
        email="test@project.com",
        username="testuser",
        hashed_password=get_password_hash("testpass123"),
        is_active=True,
    )
    db_session.add(test_user)
    await db_session.commit()
    await db_session.refresh(test_user)
    
    # Login to get token
    login_data = {
        "username": "test@project.com",
        "password": "testpass123",
    }
    response = await async_client.post(
        "/api/v1/auth/login",
        data=login_data,
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def test_user(db_session: AsyncSession):
    """Create a test user for testing."""
    from app.models.user import User, UserRole
    from app.core.security import get_password_hash
    
    user = User(
        email="testuser@example.com",
        username="testuser",
        hashed_password=get_password_hash("testpass123"),
        full_name="Test User",
        role=UserRole.PROJECT_MANAGER,
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def test_project(db_session: AsyncSession, test_user):
    """Create a test project for testing."""
    from app.models.project import Project, ProjectType, ProjectStatus
    from datetime import date, timedelta
    
    project = Project(
        name="Test Campaign 2026",
        type=ProjectType.BRAND_PROMOTION,
        platforms=["xiaohongshu", "douyin"],
        budget_min=50000,
        budget_max=100000,
        target_audience={"age": [18, 35], "gender": "F"},
        content_requirements="Test requirements",
        start_date=date.today(),
        deadline=date.today() + timedelta(days=30),
        success_criteria={"exposure": 5000000},
        status=ProjectStatus.DRAFT,
        created_by=test_user.id,
    )
    db_session.add(project)
    await db_session.commit()
    await db_session.refresh(project)
    return project


@pytest.fixture
async def test_kol(db_session: AsyncSession):
    """Create a test KOL for testing."""
    from app.models.kol import KOL
    
    kol = KOL(
        name="Test KOL",
        primary_platform="xiaohongshu",
        bio="Test KOL bio",
        tags=["beauty", "lifestyle"],
        content_style="review",
        commercial_degree=5,
        overall_rating=4.5,
        collaboration_count=10,
        is_blacklisted=False,
    )
    db_session.add(kol)
    await db_session.commit()
    await db_session.refresh(kol)
    return kol


@pytest.fixture
async def test_project_kol(db_session: AsyncSession, test_project, test_kol, test_user):
    """Create a test project-KOL association for testing."""
    from app.models.project_kol_list import ProjectKOLList, KOLStatus, KOLSource, AIRecommendation
    
    project_kol = ProjectKOLList(
        project_id=test_project.id,
        kol_id=test_kol.id,
        source=KOLSource.MANUAL,
        status=KOLStatus.APPROVED,
        ai_score=85,
        ai_recommendation=AIRecommendation.STRONGLY_RECOMMEND,
        ai_reasoning="Good match for the project requirements",
        decision_maker=test_user.id,
    )
    db_session.add(project_kol)
    await db_session.commit()
    await db_session.refresh(project_kol)
    return project_kol


@pytest.fixture
async def test_content(db_session: AsyncSession, test_project, test_project_kol, test_kol, test_user):
    """Create a test content in DRAFT status."""
    from app.models.content import Content, ContentType, ContentStatus
    from datetime import datetime, timezone, timedelta
    
    content = Content(
        project_id=test_project.id,
        project_kol_id=test_project_kol.id,
        kol_id=test_kol.id,
        title="Test Video Content",
        description="A test video about product review",
        content_type=ContentType.VIDEO,
        platform="xiaohongshu",
        status=ContentStatus.DRAFT,
        scheduled_publish_date=datetime.now(timezone.utc) + timedelta(days=7),
        tags=["review", "product", "beauty"],
        created_by=test_user.id,
    )
    db_session.add(content)
    await db_session.commit()
    await db_session.refresh(content)
    return content


@pytest.fixture
async def test_approved_content(db_session: AsyncSession, test_project, test_project_kol, test_kol, test_user):
    """Create a test content in APPROVED status."""
    from app.models.content import Content, ContentType, ContentStatus
    from datetime import datetime, timezone, timedelta
    
    content = Content(
        project_id=test_project.id,
        project_kol_id=test_project_kol.id,
        kol_id=test_kol.id,
        title="Approved Video Content",
        description="An approved video ready to publish",
        content_type=ContentType.VIDEO,
        platform="xiaohongshu",
        status=ContentStatus.APPROVED,
        scheduled_publish_date=datetime.now(timezone.utc) + timedelta(days=3),
        review_date=datetime.now(timezone.utc),
        tags=["review", "product"],
        created_by=test_user.id,
        reviewed_by=test_user.id,
    )
    db_session.add(content)
    await db_session.commit()
    await db_session.refresh(content)
    return content


@pytest.fixture
async def test_published_content(db_session: AsyncSession, test_project, test_project_kol, test_kol, test_user):
    """Create a test content in PUBLISHED status with metrics."""
    from app.models.content import Content, ContentType, ContentStatus
    from datetime import datetime, timezone, timedelta
    
    content = Content(
        project_id=test_project.id,
        project_kol_id=test_project_kol.id,
        kol_id=test_kol.id,
        title="Published Video Content",
        description="A published video with performance data",
        content_type=ContentType.VIDEO,
        platform="xiaohongshu",
        platform_content_id="xhs_123456",
        content_url="https://xiaohongshu.com/content/123456",
        status=ContentStatus.PUBLISHED,
        actual_publish_date=datetime.now(timezone.utc) - timedelta(days=5),
        review_date=datetime.now(timezone.utc) - timedelta(days=7),
        metrics={
            "views": 5000,
            "likes": 420,
            "comments": 85,
            "shares": 32,
        },
        last_metrics_update=datetime.now(timezone.utc),
        tags=["review", "product", "trending"],
        created_by=test_user.id,
        reviewed_by=test_user.id,
    )
    db_session.add(content)
    await db_session.commit()
    await db_session.refresh(content)
    return content


@pytest.fixture
async def sample_project(db_session: AsyncSession, auth_headers):
    """Create a sample project for testing (legacy alias)."""
    from app.models.project import Project, ProjectType, ProjectStatus
    from datetime import date, timedelta
    
    project = Project(
        name="Test Campaign 2026",
        type=ProjectType.BRAND_PROMOTION,
        platforms=["xiaohongshu", "douyin"],
        budget_min=50000,
        budget_max=100000,
        target_audience={"age": [18, 35], "gender": "F"},
        content_requirements="Test requirements",
        start_date=date.today(),
        deadline=date.today() + timedelta(days=30),
        success_criteria={"exposure": 5000000},
        status=ProjectStatus.DRAFT,
        created_by=1,  # Assuming user ID 1 exists
    )
    db_session.add(project)
    await db_session.commit()
    await db_session.refresh(project)
    return project


@pytest.fixture
async def test_content(db_session: AsyncSession, test_project, test_project_kol, test_kol, test_user):
    """Create a test content in DRAFT status."""
    from app.models.content import Content, ContentType, ContentStatus
    from datetime import datetime, timezone, timedelta
    
    content = Content(
        project_id=test_project.id,
        project_kol_id=test_project_kol.id,
        kol_id=test_kol.id,
        title="Test Video Content",
        description="A test video about product review",
        content_type=ContentType.VIDEO,
        platform="xiaohongshu",
        status=ContentStatus.DRAFT,
        scheduled_publish_date=datetime.now(timezone.utc) + timedelta(days=7),
        tags=["review", "product", "beauty"],
        created_by=test_user.id,
    )
    db_session.add(content)
    await db_session.commit()
    await db_session.refresh(content)
    return content


@pytest.fixture
async def test_approved_content(db_session: AsyncSession, test_project, test_project_kol, test_kol, test_user):
    """Create a test content in APPROVED status."""
    from app.models.content import Content, ContentType, ContentStatus
    from datetime import datetime, timezone, timedelta
    
    content = Content(
        project_id=test_project.id,
        project_kol_id=test_project_kol.id,
        kol_id=test_kol.id,
        title="Approved Video Content",
        description="An approved video ready to publish",
        content_type=ContentType.VIDEO,
        platform="xiaohongshu",
        status=ContentStatus.APPROVED,
        scheduled_publish_date=datetime.now(timezone.utc) + timedelta(days=3),
        review_date=datetime.now(timezone.utc),
        tags=["review", "product"],
        created_by=test_user.id,
        reviewed_by=test_user.id,
    )
    db_session.add(content)
    await db_session.commit()
    await db_session.refresh(content)
    return content


@pytest.fixture
async def test_published_content(db_session: AsyncSession, test_project, test_project_kol, test_kol, test_user):
    """Create a test content in PUBLISHED status with metrics."""
    from app.models.content import Content, ContentType, ContentStatus
    from datetime import datetime, timezone, timedelta
    
    content = Content(
        project_id=test_project.id,
        project_kol_id=test_project_kol.id,
        kol_id=test_kol.id,
        title="Published Video Content",
        description="A published video with performance data",
        content_type=ContentType.VIDEO,
        platform="xiaohongshu",
        platform_content_id="xhs_123456",
        content_url="https://xiaohongshu.com/content/123456",
        status=ContentStatus.PUBLISHED,
        actual_publish_date=datetime.now(timezone.utc) - timedelta(days=5),
        review_date=datetime.now(timezone.utc) - timedelta(days=7),
        metrics={
            "views": 5000,
            "likes": 420,
            "comments": 85,
            "shares": 32,
        },
        last_metrics_update=datetime.now(timezone.utc),
        tags=["review", "product", "trending"],
        created_by=test_user.id,
        reviewed_by=test_user.id,
    )
    db_session.add(content)
    await db_session.commit()
    await db_session.refresh(content)
    return content
