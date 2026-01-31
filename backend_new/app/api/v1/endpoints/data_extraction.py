"""Data extraction endpoints for fetching KOL information."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, HttpUrl
from typing import Dict, Any
from datetime import datetime

from app.core.database import get_db
from app.models.user import User
from app.models.platform_account import PlatformAccount
from app.services.data_extraction import DataExtractionService
from app.api.dependencies import get_current_user, require_team_member

router = APIRouter()


class ExtractFromURLRequest(BaseModel):
    """Request schema for extracting data from URL."""
    platform: str
    url: HttpUrl


class ExtractFromAccountRequest(BaseModel):
    """Request schema for extracting data from account ID."""
    platform: str
    account_id: str


class RefreshAccountRequest(BaseModel):
    """Request schema for refreshing account data."""
    platform_account_id: int


@router.post("/extract/url")
async def extract_from_url(
    request: ExtractFromURLRequest,
    current_user: User = Depends(require_team_member),
) -> Dict[str, Any]:
    """
    Extract KOL data from a profile URL.
    
    This endpoint fetches data from social media platforms.
    Currently returns mock data - implement actual extraction for production.
    """
    # Validate URL
    if not DataExtractionService.validate_url(request.platform, str(request.url)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"URL does not match platform '{request.platform}'",
        )

    # Extract data
    result = await DataExtractionService.extract_from_url(
        request.platform, str(request.url)
    )

    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to extract data from URL",
        )

    return result


@router.post("/extract/account")
async def extract_from_account(
    request: ExtractFromAccountRequest,
    current_user: User = Depends(require_team_member),
) -> Dict[str, Any]:
    """
    Extract KOL data from an account ID.
    
    Currently returns mock data - implement actual extraction for production.
    """
    result = await DataExtractionService.extract_from_account_id(
        request.platform, request.account_id
    )

    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to extract data from account ID",
        )

    return result


@router.post("/refresh/account")
async def refresh_account_data(
    request: RefreshAccountRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_team_member),
) -> Dict[str, Any]:
    """
    Refresh data for an existing platform account.
    
    Fetches latest data from the platform and updates the database.
    """
    # Get platform account
    result = await db.execute(
        select(PlatformAccount).where(
            PlatformAccount.id == request.platform_account_id
        )
    )
    platform_account = result.scalar_one_or_none()

    if not platform_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Platform account not found",
        )

    # Refresh data
    new_data = await DataExtractionService.refresh_platform_account_data(
        platform_account.platform, platform_account.account_id or ""
    )

    if not new_data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to refresh account data",
        )

    # Update database
    platform_account.followers = new_data.get("followers")
    platform_account.total_likes = new_data.get("total_likes")
    platform_account.total_works = new_data.get("total_works")
    platform_account.avg_views = new_data.get("avg_views")
    platform_account.engagement_rate = new_data.get("engagement_rate")
    platform_account.data_fetched_at = datetime.utcnow()

    await db.commit()
    await db.refresh(platform_account)

    return {
        "success": True,
        "message": "Account data refreshed successfully",
        "data": {
            "platform_account_id": platform_account.id,
            "followers": platform_account.followers,
            "engagement_rate": float(platform_account.engagement_rate or 0),
            "updated_at": platform_account.data_fetched_at.isoformat(),
        },
    }