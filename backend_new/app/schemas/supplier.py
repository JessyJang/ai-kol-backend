"""Supplier schemas for request/response validation."""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal


class SupplierBase(BaseModel):
    """Base supplier schema."""
    name: str = Field(..., min_length=1, max_length=100)
    contact_person: Optional[str] = Field(None, max_length=50)
    contact_phone: Optional[str] = Field(None, max_length=20)
    contact_email: Optional[EmailStr] = None


class SupplierCreate(SupplierBase):
    """Schema for creating a new supplier."""
    pass


class SupplierUpdate(BaseModel):
    """Schema for updating supplier information."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    contact_person: Optional[str] = Field(None, max_length=50)
    contact_phone: Optional[str] = Field(None, max_length=20)
    contact_email: Optional[EmailStr] = None
    is_blacklisted: Optional[bool] = None
    blacklist_reason: Optional[str] = None


class SupplierInDB(SupplierBase):
    """Schema for supplier in database."""
    id: int
    total_kols_provided: int
    total_deals: int
    total_amount: Decimal
    conversion_rate: Optional[Decimal] = None
    price_reasonability_score: Optional[Decimal] = None
    data_accuracy_score: Optional[Decimal] = None
    response_speed_score: Optional[Decimal] = None
    overall_rating: Optional[Decimal] = None
    is_blacklisted: bool
    blacklist_reason: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class Supplier(SupplierInDB):
    """Schema for supplier response."""
    pass


class SupplierList(BaseModel):
    """Schema for paginated supplier list."""
    total: int
    page: int
    page_size: int
    items: list[Supplier]