"""Platform Account model."""
from sqlalchemy import Column, Integer, String, Text, Boolean, DECIMAL, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class PlatformAccount(Base):
    """Platform account model representing a KOL's account on a specific platform."""
    
    __tablename__ = "platform_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    kol_id = Column(Integer, ForeignKey("kols.id", ondelete="CASCADE"), nullable=False, index=True)
    platform = Column(String(50), nullable=False, index=True)  # xiaohongshu, douyin, bilibili, zhihu
    account_id = Column(String(100), index=True)  # Platform's internal user ID
    homepage_url = Column(Text, nullable=False)  # Profile page URL
    
    # Basic Metrics
    followers = Column(Integer)  # Number of followers
    total_likes = Column(Integer)  # Total likes received
    total_works = Column(Integer)  # Total number of posts/videos
    avg_views = Column(Integer)  # Average views per post
    engagement_rate = Column(DECIMAL(5, 2))  # Engagement rate in percentage
    
    # Data Source Information
    data_source = Column(String(50), default="manual")  # manual, auto, supplier
    data_fetched_at = Column(TIMESTAMP)  # When the data was last fetched
    
    # Primary Account Flag
    is_primary = Column(Boolean, default=False)  # Is this the main account?
    
    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    kol = relationship("KOL", back_populates="platform_accounts")
    project_kol_entries = relationship("ProjectKOLList", back_populates="platform_account")
    
    def __repr__(self):
        return f"<PlatformAccount(id={self.id}, platform='{self.platform}', followers={self.followers})>"