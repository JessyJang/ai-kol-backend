"""Project model."""
from sqlalchemy import Column, Integer, String, Date, Text, JSON, Enum as SQLEnum, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from app.core.database import Base


class ProjectType(str, enum.Enum):
    """Project type enumeration."""
    NEW_PRODUCT = "new_product"
    BRAND_PROMOTION = "brand_promotion"
    SALES_CAMPAIGN = "sales_campaign"
    DAILY_SEEDING = "daily_seeding"


class ProjectStatus(str, enum.Enum):
    """Project status enumeration."""
    DRAFT = "draft"
    SCREENING = "screening"
    EXECUTING = "executing"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class Project(Base):
    """Project model representing a marketing campaign."""
    
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    type = Column(SQLEnum(ProjectType), nullable=False)
    platforms = Column(JSON, nullable=False)  # List of platforms: ['xiaohongshu', 'douyin']
    budget_min = Column(Integer)  # Minimum budget in CNY
    budget_max = Column(Integer)  # Maximum budget in CNY
    target_audience = Column(JSON)  # {age: [18,35], gender: 'F', interests: ['beauty']}
    content_requirements = Column(Text)
    start_date = Column(Date)
    deadline = Column(Date)
    success_criteria = Column(JSON)  # {exposure: 5000000, conversion: 1000}
    status = Column(SQLEnum(ProjectStatus), default=ProjectStatus.DRAFT, nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"))  # User who created this project
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    project_kols = relationship("ProjectKOLList", back_populates="project", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")
    contents = relationship("Content", back_populates="project", cascade="all, delete-orphan")
    collaborations = relationship("Collaboration", back_populates="project")
    judgments = relationship("Judgment", back_populates="project")
    creator = relationship("User", back_populates="projects")
    
    def __repr__(self):
        return f"<Project(id={self.id}, name='{self.name}', status='{self.status}')>"