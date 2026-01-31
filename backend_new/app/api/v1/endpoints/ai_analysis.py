"""AI analysis endpoints for KOL matching and evaluation."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import List, Dict, Any

from app.core.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.kol import KOL
from app.models.platform_account import PlatformAccount
from app.services.ai_analysis import AIAnalysisService
from app.api.dependencies import get_current_user

router = APIRouter()


class AnalysisRequest(BaseModel):
    """Request schema for KOL analysis."""
    project_id: int
    kol_id: int
    platform_account_id: int


class AnalysisResult(BaseModel):
    """Result schema for KOL analysis."""
    score: int
    recommendation: str
    reasoning: str


class BatchAnalysisRequest(BaseModel):
    """Request schema for batch KOL analysis."""
    project_id: int
    kol_ids: List[int]


@router.post("/analyze", response_model=AnalysisResult)
async def analyze_kol_match(
    request: AnalysisRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Analyze match between a project and a KOL.
    Returns AI-generated match score and recommendation.
    """
    # Get project
    project_result = await db.execute(
        select(Project).where(Project.id == request.project_id)
    )
    project = project_result.scalar_one_or_none()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
        )

    # Get KOL
    kol_result = await db.execute(
        select(KOL).where(KOL.id == request.kol_id)
    )
    kol = kol_result.scalar_one_or_none()
    if not kol:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="KOL not found"
        )

    # Get platform account
    account_result = await db.execute(
        select(PlatformAccount).where(
            PlatformAccount.id == request.platform_account_id,
            PlatformAccount.kol_id == request.kol_id,
        )
    )
    platform_account = account_result.scalar_one_or_none()
    if not platform_account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Platform account not found",
        )

    # Perform AI analysis
    analysis = AIAnalysisService.calculate_match_score(
        project, kol, platform_account
    )

    return {
        "score": analysis["score"],
        "recommendation": analysis["recommendation"].value,
        "reasoning": analysis["reasoning"],
    }


@router.post("/batch-analyze")
async def batch_analyze_kols(
    request: BatchAnalysisRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[Dict[str, Any]]:
    """
    Batch analyze multiple KOLs for a project.
    Returns sorted list of analysis results.
    """
    # Get project
    project_result = await db.execute(
        select(Project).where(Project.id == request.project_id)
    )
    project = project_result.scalar_one_or_none()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
        )

    # Get KOLs and their primary platform accounts
    kols_result = await db.execute(
        select(KOL).where(KOL.id.in_(request.kol_ids))
    )
    kols = kols_result.scalars().all()

    if not kols:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="No KOLs found"
        )

    # Get primary platform accounts for each KOL
    kols_with_accounts = []
    for kol in kols:
        account_result = await db.execute(
            select(PlatformAccount).where(
                PlatformAccount.kol_id == kol.id,
                PlatformAccount.is_primary == True,
            )
        )
        account = account_result.scalar_one_or_none()

        if not account:
            # Use first available account if no primary
            account_result = await db.execute(
                select(PlatformAccount)
                .where(PlatformAccount.kol_id == kol.id)
                .limit(1)
            )
            account = account_result.scalar_one_or_none()

        if account:
            kols_with_accounts.append((kol, account))

    # Perform batch analysis
    results = AIAnalysisService.batch_analyze_kols(
        project, kols_with_accounts
    )

    return results