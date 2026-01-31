"""Collaboration model."""
from sqlalchemy import Column, Integer, String, Text, Date, DECIMAL, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Collaboration(Base):
    """Collaboration model representing an actual partnership with a KOL."""
    
    __tablename__ = "collaborations"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    kol_id = Column(Integer, ForeignKey("kols.id", ondelete="CASCADE"), nullable=False, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id", ondelete="SET NULL"), index=True)
    
    # Basic Collaboration Information
    cooperation_type = Column(String(50))  # soft_placement, hard_ad, custom_content
    final_price = Column(Integer)  # Final negotiated price (CNY)
    platform = Column(String(50))  # Platform where content was published
    content_url = Column(Text)  # URL to the published content
    published_at = Column(Date)  # Publication date
    
    # Performance Metrics
    views = Column(Integer)  # Views/reads
    likes = Column(Integer)  # Likes
    comments = Column(Integer)  # Comments
    shares = Column(Integer)  # Shares/reposts
    engagement_rate = Column(DECIMAL(5, 2))  # Engagement rate (%)
    
    # Conversion Data (Optional)
    clicks = Column(Integer)  # Link clicks
    conversions = Column(Integer)  # Number of conversions
    revenue = Column(DECIMAL(10, 2))  # Revenue generated (CNY)
    roi = Column(DECIMAL(5, 2))  # Return on Investment
    
    # Subjective Evaluation
    content_quality_rating = Column(Integer)  # 1-5
    execution_rating = Column(Integer)  # 1-5, cooperation smoothness
    audience_feedback_rating = Column(Integer)  # 1-5, audience reaction
    overall_satisfaction = Column(Integer)  # 1-5, overall satisfaction
    review_text = Column(Text)  # Written review
    
    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    project = relationship("Project", back_populates="collaborations")
    kol = relationship("KOL", back_populates="collaborations")
    supplier = relationship("Supplier", back_populates="collaborations")
    
    def __repr__(self):
        return f"<Collaboration(id={self.id}, project_id={self.project_id}, kol_id={self.kol_id}, roi={self.roi})>"