"""Supplier model."""
from sqlalchemy import Column, Integer, String, Boolean, Text, DECIMAL, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Supplier(Base):
    """Supplier model representing a KOL service provider."""
    
    __tablename__ = "suppliers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    contact_person = Column(String(50))
    contact_phone = Column(String(20))
    contact_email = Column(String(100))
    
    # Statistics (Auto-calculated)
    total_kols_provided = Column(Integer, default=0)  # Total KOLs submitted
    total_deals = Column(Integer, default=0)  # Total successful collaborations
    total_amount = Column(DECIMAL(12, 2), default=0.0)  # Total transaction amount
    conversion_rate = Column(DECIMAL(5, 2))  # Deals / Provided KOLs
    
    # Supplier Rating (Auto-calculated)
    price_reasonability_score = Column(DECIMAL(3, 2))  # 0-5, how reasonable the pricing is
    data_accuracy_score = Column(DECIMAL(3, 2))  # 0-5, accuracy of provided data
    response_speed_score = Column(DECIMAL(3, 2))  # 0-5, response time
    overall_rating = Column(DECIMAL(3, 2))  # 0-5, overall rating
    
    # Blacklist
    is_blacklisted = Column(Boolean, default=False, index=True)
    blacklist_reason = Column(Text)
    
    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    project_kol_submissions = relationship("ProjectKOLList", back_populates="supplier")
    quotes = relationship("Quote", back_populates="supplier")
    collaborations = relationship("Collaboration", back_populates="supplier")
    
    def __repr__(self):
        return f"<Supplier(id={self.id}, name='{self.name}', rating={self.overall_rating})>"