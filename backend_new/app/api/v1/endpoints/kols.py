"""KOL API endpoints."""
from typing import List
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.kol_service import KOLService
from app.schemas.kol import (
    KOLCreate,
    KOLUpdate,
    KOLResponse,
    KOLDetailResponse,
    KOLListParams,
    KOLListResponse,
    KOLStats,
    PlatformType,
    ContentStyle,
)
from app.core.exceptions import AppException
from fastapi.responses import JSONResponse

router = APIRouter()


@router.post(
    "/",
    response_model=KOLResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new KOL",
    description="Create a new KOL with the provided information. Platform account must be unique per platform.",
)
async def create_kol(
    kol_data: KOLCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new KOL."""
    try:
        kol = await KOLService.create_kol(db, kol_data)
        return kol
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details}
        )


@router.get(
    "/",
    response_model=KOLListResponse,
    summary="Get KOL list",
    description="Get a paginated and filtered list of KOLs with sorting options.",
)
async def get_kol_list(
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    platform: str = Query(default=None, description="Filter by platform"),
    status: str = Query(default=None, description="Filter by status"),
    category: str = Query(default=None, description="Filter by category"),
    search: str = Query(default=None, description="Search by name or account"),
    min_followers: int = Query(default=None, ge=0, description="Minimum followers"),
    max_followers: int = Query(default=None, ge=0, description="Maximum followers"),
    sort_by: str = Query(default="created_at", description="Sort field"),
    sort_order: str = Query(default="desc", description="Sort order: asc or desc"),
    db: AsyncSession = Depends(get_db)
):
    """Get paginated KOL list with filters."""
    try:
        params = KOLListParams(
            page=page,
            page_size=page_size,
            platform=platform,
            status=status,
            category=category,
            search=search,
            min_followers=min_followers,
            max_followers=max_followers,
            sort_by=sort_by,
            sort_order=sort_order,
        )
        kols, total = await KOLService.get_kol_list(db, params)
        total_pages = (total + page_size - 1) // page_size

        return KOLListResponse(
            items=kols,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details}
        )


@router.get(
    "/{kol_id}",
    response_model=KOLResponse,
    summary="Get KOL by ID",
    description="Get detailed information about a specific KOL.",
)
async def get_kol(
    kol_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get KOL by ID."""
    try:
        kol = await KOLService.get_kol(db, kol_id)
        return kol
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details}
        )


@router.get(
    "/{kol_id}/detail",
    response_model=KOLDetailResponse,
    summary="Get KOL with statistics",
    description="Get detailed information about a KOL including performance statistics.",
)
async def get_kol_detail(
    kol_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get KOL with statistics."""
    try:
        kol = await KOLService.get_kol(db, kol_id)
        stats = await KOLService.get_kol_stats(db, kol_id)
        return KOLDetailResponse(
            **kol.__dict__,
            stats=stats
        )
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details}
        )


@router.put(
    "/{kol_id}",
    response_model=KOLResponse,
    summary="Update KOL",
    description="Update KOL information. All fields are optional.",
)
async def update_kol(
    kol_id: int,
    kol_data: KOLUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update KOL."""
    try:
        kol = await KOLService.update_kol(db, kol_id, kol_data)
        return kol
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details}
        )


# TODO: KOL model doesn't have status field - status is per-project
# @router.patch(
#     "/{kol_id}/status",
#     response_model=KOLResponse,
#     summary="Update KOL status",
#     description="Update KOL status in a project.",
# )
# async def update_kol_status(
#     kol_id: int,
#     status: str,
#     db: AsyncSession = Depends(get_db)
# ):
#     """Update KOL status."""
#     pass


@router.delete(
    "/{kol_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete KOL",
    description="Delete a KOL. This will also delete all related tasks and content.",
)
async def delete_kol(
    kol_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete KOL."""
    try:
        await KOLService.delete_kol(db, kol_id)
        return None
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details}
        )


@router.get(
    "/{kol_id}/stats",
    response_model=KOLStats,
    summary="Get KOL statistics",
    description="Get performance statistics for a specific KOL.",
)
async def get_kol_stats(
    kol_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get KOL statistics."""
    try:
        stats = await KOLService.get_kol_stats(db, kol_id)
        return stats
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details}
        )


@router.post(
    "/{kol_id}/blacklist",
    response_model=KOLResponse,
    summary="Add KOL to blacklist",
    description="Add a KOL to the blacklist with a reason.",
)
async def add_to_blacklist(
    kol_id: int,
    reason: str = Query(..., description="Reason for blacklisting"),
    db: AsyncSession = Depends(get_db)
):
    """Add KOL to blacklist."""
    try:
        kol = await KOLService.add_to_blacklist(db, kol_id, reason)
        return kol
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details}
        )


@router.delete(
    "/{kol_id}/blacklist",
    response_model=KOLResponse,
    summary="Remove KOL from blacklist",
    description="Remove a KOL from the blacklist.",
)
async def remove_from_blacklist(
    kol_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Remove KOL from blacklist."""
    try:
        kol = await KOLService.remove_from_blacklist(db, kol_id)
        return kol
    except AppException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"detail": e.message, "details": e.details}
        )
