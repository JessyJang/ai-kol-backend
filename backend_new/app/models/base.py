"""Import all models for Alembic auto-detection."""
# This file imports all models so Alembic can detect them for migrations
from app.core.database import Base  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.project import Project  # noqa: F401
from app.models.kol import KOL  # noqa: F401
from app.models.platform_account import PlatformAccount  # noqa: F401
from app.models.supplier import Supplier  # noqa: F401
from app.models.project_kol_list import ProjectKOLList  # noqa: F401
from app.models.quote import Quote  # noqa: F401
from app.models.judgment import Judgment  # noqa: F401
from app.models.collaboration import Collaboration  # noqa: F401