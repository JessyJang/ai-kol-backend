"""Quote model."""
from sqlalchemy import Column, Integer, Text, Date, JSON, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Quote(Base):
    """Quote model representing a price quote from a supplier."""
    
    __tablename__ = "quotes"
    
    id = Column(Integer, primary_key=True, index=True)
    project_kol_id = Column(Integer, ForeignKey("project_kol_list.id", ondelete="CASCADE"), nullable=False, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Pricing Information
    soft_placement_price = Column(Integer)  # Price for soft product placement (CNY)
    custom_content_price = Column(Integer)  # Price for custom content (CNY)
    other_prices = Column(JSON)  # Other pricing options: {"live_streaming": 50000}
    
    # Quote Details
    notes = Column(Text)  # Additional notes (e.g., "Includes 3 revisions")
    validity_period = Column(Date)  # Quote expiration date
    
    # Timestamps
    quoted_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    project_kol = relationship("ProjectKOLList", back_populates="quotes")
    supplier = relationship("Supplier", back_populates="quotes")
    
    def __repr__(self):
        return f"<Quote(id={self.id}, supplier_id={self.supplier_id}, soft_price={self.soft_placement_price})>"