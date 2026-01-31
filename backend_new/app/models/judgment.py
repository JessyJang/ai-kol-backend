"""Judgment model."""
from sqlalchemy import Column, Integer, String, Text, Enum as SQLEnum, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.core.database import Base


class JudgmentDecision(str, enum.Enum):
    """Decision made on KOL."""
    APPROVED = "approved"
    REJECTED = "rejected"
    ON_HOLD = "on_hold"


class Judgment(Base):
    """Judgment model representing a decision record about a KOL."""
    
    __tablename__ = "judgments"
    
    id = Column(Integer, primary_key=True, index=True)
    kol_id = Column(Integer, ForeignKey("kols.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), index=True)
    
    # Judgment Content
    decision = Column(SQLEnum(JudgmentDecision), nullable=False)
    reason = Column(Text)  # Reason for the decision
    confidence = Column(Integer)  # Confidence level: 1-5
    
    # Evaluation Dimensions (Optional)
    content_fit = Column(Integer)  # Content fit score: 1-5
    price_fit = Column(Integer)  # Price reasonability: 1-5
    audience_fit = Column(Integer)  # Audience matching: 1-5
    
    # Judge Information
    judged_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    judged_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    kol = relationship("KOL", back_populates="judgments")
    project = relationship("Project", back_populates="judgments")
    judge = relationship("User", back_populates="judgments")
    
    def __repr__(self):
        return f"<Judgment(id={self.id}, kol_id={self.kol_id}, decision='{self.decision}')>"