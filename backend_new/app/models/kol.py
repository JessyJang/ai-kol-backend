"""KOL (Key Opinion Leader) model."""
from sqlalchemy import Column, Integer, String, Text, JSON, Boolean, DECIMAL, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class KOL(Base):
    """KOL model representing an influencer/content creator."""
    
    __tablename__ = "kols"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    primary_platform = Column(String(50), nullable=False)  # xiaohongshu, douyin, bilibili, zhihu
    bio = Column(Text)  # Personal introduction
    tags = Column(JSON, default=list)  # ['beauty', 'review', 'daily']
    
    # AI Analysis Fields
    content_style = Column(String(50))  # review, story, daily, tutorial
    commercial_degree = Column(Integer)  # 0-10, level of commercialization
    risk_flags = Column(JSON, default=list)  # ['suspected_fake_followers', 'over_commercialized']
    
    # Overall Rating
    overall_rating = Column(DECIMAL(2, 1), default=0.0)  # 0.0-5.0
    collaboration_count = Column(Integer, default=0)  # Number of collaborations
    avg_roi = Column(DECIMAL(5, 2))  # Average ROI
    
    # Blacklist
    is_blacklisted = Column(Boolean, default=False, index=True)
    blacklist_reason = Column(Text)
    
    # Timestamps
    first_seen_at = Column(TIMESTAMP, server_default=func.now())
    last_updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    platform_accounts = relationship("PlatformAccount", back_populates="kol", cascade="all, delete-orphan")
    project_associations = relationship("ProjectKOLList", back_populates="kol")
    contents = relationship("Content", back_populates="kol")
    collaborations = relationship("Collaboration", back_populates="kol")
    judgments = relationship("Judgment", back_populates="kol")
    
    def __repr__(self):
        return f"<KOL(id={self.id}, name='{self.name}', platform='{self.primary_platform}')>"