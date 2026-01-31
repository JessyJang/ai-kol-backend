"""API v1 router."""
from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    projects,
    project_kols,
    kols,
    suppliers,
    tasks,
    contents,
    collaborations,
    analytics,
    ai_analysis,
    data_extraction,
)

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(projects.router, prefix="/projects", tags=["Projects"])
api_router.include_router(project_kols.router, tags=["Project KOLs"])
api_router.include_router(kols.router, prefix="/kols", tags=["KOLs"])
api_router.include_router(tasks.router, tags=["Tasks"])
api_router.include_router(contents.router, prefix="/contents", tags=["Contents"])
api_router.include_router(collaborations.router, tags=["Collaborations"])
api_router.include_router(analytics.router, tags=["Analytics"])
api_router.include_router(suppliers.router, prefix="/suppliers", tags=["Suppliers"])
api_router.include_router(ai_analysis.router, prefix="/ai", tags=["AI Analysis"])
api_router.include_router(
    data_extraction.router, prefix="/data", tags=["Data Extraction"]
)