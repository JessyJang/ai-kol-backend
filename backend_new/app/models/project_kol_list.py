"""Project-KOL association model."""
from sqlalchemy import Column, Integer, String, Text, Enum as SQLEnum, TIMESTAMP, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.core.database import Base


class KOLSource(str, enum.Enum):
    """Source of KOL submission."""
    SUPPLIER = "supplier"
    RECOMMENDATION = "recommendation"
    MANUAL = "manual"


class AIRecommendation(str, enum.Enum):
    """AI recommendation level."""
    STRONGLY_RECOMMEND = "strongly_recommend"
    CONSIDER = "consider"
    NOT_RECOMMEND = "not_recommend"


class KOLStatus(str, enum.Enum):
    """Status of KOL in project."""
    PENDING = "pending"          # Waiting for review
    APPROVED = "approved"        # Approved for collaboration
    REJECTED = "rejected"        # Rejected
    ON_HOLD = "on_hold"          # Need further discussion
    COLLABORATING = "collaborating"  # Currently collaborating
    COMPLETED = "completed"      # Collaboration completed


class ProjectKOLList(Base):
    """Association between projects and KOLs with evaluation information."""
    
    __tablename__ = "project_kol_list"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    kol_id = Column(Integer, ForeignKey("kols.id", ondelete="CASCADE"), nullable=False, index=True)
    platform_account_id = Column(Integer, ForeignKey("platform_accounts.id", ondelete="SET NULL"), index=True)
    
    # Source Information
    source = Column(SQLEnum(KOLSource), nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id", ondelete="SET NULL"), index=True)
    
    # AI Evaluation
    ai_score = Column(Integer)  # 0-100, AI matching score
    ai_recommendation = Column(SQLEnum(AIRecommendation))
    ai_reasoning = Column(Text)  # AI's reasoning for the score
    
    # Human Decision
    status = Column(SQLEnum(KOLStatus), default=KOLStatus.PENDING, nullable=False, index=True)
    decision_maker = Column(Integer, ForeignKey("users.id"))  # Who made the decision
    rejected_reason = Column(Text)  # Reason for rejection
    internal_notes = Column(Text)  # Internal notes for team
    
    # Timestamps
    submitted_at = Column(TIMESTAMP, server_default=func.now())
    reviewed_at = Column(TIMESTAMP)  # When the review was done
    
    # Relationships
    project = relationship("Project", back_populates="project_kols")
    kol = relationship("KOL", back_populates="project_associations")
    platform_account = relationship("PlatformAccount", back_populates="project_kol_entries")
    supplier = relationship("Supplier", back_populates="project_kol_submissions")
    decision_maker_user = relationship("User", foreign_keys=[decision_maker])
    contents = relationship("Content", back_populates="project_kol", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="project_kol")
    quotes = relationship("Quote", back_populates="project_kol", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="project_kol")
    
    # Unique constraint: one KOL can only appear once per project
    __table_args__ = (
        UniqueConstraint('project_id', 'kol_id', name='uq_project_kol'),
    )
    
    def __repr__(self):
        return f"<ProjectKOLList(id={self.id}, project_id={self.project_id}, kol_id={self.kol_id}, status='{self.status}')>"