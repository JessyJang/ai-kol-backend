"""KOL service layer for business logic."""
from typing import Optional, List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from sqlalchemy.orm import selectinload

from app.models.kol import KOL
# TODO: Uncomment when Task and Content models are implemented
# from app.models.task import Task
# from app.models.content import Content
from app.schemas.kol import (
    KOLCreate,
    KOLUpdate,
    KOLListParams,
    KOLStats,
    PlatformType,
    ContentStyle
)
from app.core.exceptions import NotFoundException, ValidationException


class KOLService:
    """Service class for KOL operations."""

    @staticmethod
    async def create_kol(db: AsyncSession, kol_data: KOLCreate) -> KOL:
        """Create a new KOL."""
        # Note: Duplicate KOLs are allowed (same name, different accounts)
        # Uniqueness is enforced at PlatformAccount level
        
        kol = KOL(**kol_data.model_dump())
        db.add(kol)
        await db.commit()
        await db.refresh(kol)
        return kol

    @staticmethod
    async def get_kol(db: AsyncSession, kol_id: int) -> KOL:
        """Get KOL by ID."""
        result = await db.execute(
            select(KOL).where(KOL.id == kol_id)
        )
        kol = result.scalar_one_or_none()
        if not kol:
            raise NotFoundException(f"KOL with id {kol_id} not found")
        return kol

    # TODO: Implement this method using PlatformAccount relationship
    # @staticmethod
    # async def get_by_platform_account(
    #     db: AsyncSession, platform: PlatformType, platform_account: str
    # ) -> Optional[KOL]:
    #     """Get KOL by platform and account."""
    #     # This needs to query through PlatformAccount table
    #     pass

    @staticmethod
    async def update_kol(db: AsyncSession, kol_id: int, kol_data: KOLUpdate) -> KOL:
        """Update KOL information."""
        kol = await KOLService.get_kol(db, kol_id)

        # TODO: Add platform account duplicate check when implementing PlatformAccount logic

        # Update fields
        update_data = kol_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(kol, field, value)

        await db.commit()
        await db.refresh(kol)
        return kol

    @staticmethod
    async def delete_kol(db: AsyncSession, kol_id: int) -> None:
        """Delete KOL."""
        kol = await KOLService.get_kol(db, kol_id)
        await db.delete(kol)
        await db.commit()

    @staticmethod
    async def get_kol_list(
        db: AsyncSession, params: KOLListParams
    ) -> Tuple[List[KOL], int]:
        """Get paginated and filtered KOL list."""
        # Base query
        query = select(KOL)

        # Apply filters
        filters = []
        if params.platform:
            filters.append(KOL.primary_platform == params.platform)
        if params.is_blacklisted is not None:
            filters.append(KOL.is_blacklisted == params.is_blacklisted)
        if params.search:
            search_term = f"%{params.search}%"
            # Search by name and bio only (platform_account is in related table)
            filters.append(
                or_(
                    KOL.name.ilike(search_term),
                    KOL.bio.ilike(search_term)
                )
            )
        # TODO: Add followers count filtering through PlatformAccount relationship
        # if params.min_followers is not None:
        #     filters.append(KOL.followers_count >= params.min_followers)
        # if params.max_followers is not None:
        #     filters.append(KOL.followers_count <= params.max_followers)

        if filters:
            query = query.where(and_(*filters))

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar()

        # Apply sorting
        sort_column = getattr(KOL, params.sort_by, KOL.first_seen_at)
        if params.sort_order == "asc":
            query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(sort_column.desc())

        # Apply pagination
        offset = (params.page - 1) * params.page_size
        query = query.offset(offset).limit(params.page_size)

        # Execute query
        result = await db.execute(query)
        kols = result.scalars().all()

        return list(kols), total

    @staticmethod
    async def get_kol_stats(db: AsyncSession, kol_id: int) -> KOLStats:
        """Get KOL statistics.
        
        TODO: Implement full statistics when Task and Content models are created.
        Currently returns zero values as placeholder.
        """
        # Verify KOL exists
        await KOLService.get_kol(db, kol_id)

        # Return placeholder statistics until Task and Content models exist
        return KOLStats(
            total_tasks=0,
            completed_tasks=0,
            pending_tasks=0,
            total_content=0,
            avg_performance_score=0.0
        )

    # TODO: KOL model doesn't have status field
    # Status is managed at ProjectKOLList level (per project)
    # @staticmethod
    # async def update_kol_status(
    #     db: AsyncSession, kol_id: int, status: str
    # ) -> KOL:
    #     """Update KOL status."""
    #     pass

    @staticmethod
    async def get_kol_by_tags(db: AsyncSession, tags: List[str]) -> List[KOL]:
        """Get KOLs by tags.
        
        Note: Since tags is JSON type (for SQLite compatibility), 
        we fetch all KOLs and filter in Python.
        For production PostgreSQL with ARRAY type, use: KOL.tags.overlap(tags)
        """
        result = await db.execute(select(KOL))
        all_kols = list(result.scalars().all())
        
        # Filter KOLs that have any matching tags
        matching_kols = [
            kol for kol in all_kols
            if kol.tags and any(tag in kol.tags for tag in tags)
        ]
        return matching_kols

    @staticmethod
    async def add_to_blacklist(
        db: AsyncSession, kol_id: int, reason: str
    ) -> KOL:
        """Add KOL to blacklist."""
        kol = await KOLService.get_kol(db, kol_id)
        kol.is_blacklisted = True
        kol.blacklist_reason = reason
        await db.commit()
        await db.refresh(kol)
        return kol

    @staticmethod
    async def remove_from_blacklist(
        db: AsyncSession, kol_id: int
    ) -> KOL:
        """Remove KOL from blacklist."""
        kol = await KOLService.get_kol(db, kol_id)
        kol.is_blacklisted = False
        kol.blacklist_reason = None
        await db.commit()
        await db.refresh(kol)
        return kol
