from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import date, datetime
from enum import Enum


class PackageType(str, Enum):
    TOUR = "tour"
    ACTIVITY = "activity"
    RENTAL = "rental"


class BookingStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class BookingBase(BaseModel):
    user_id: int = Field(..., gt=0, example=1)
    package_id: int = Field(..., gt=0, example=1)
    package_type: PackageType = Field(..., example="tour")
    start_date: date = Field(..., example="2024-01-15")
    end_date: date = Field(..., example="2024-01-20")
    num_persons: int = Field(default=1, gt=0, example=2)
    status: BookingStatus = Field(default=BookingStatus.PENDING, example="pending")
    total_price: int = Field(..., gt=0, example=3000000)

    @validator('end_date')
    def validate_dates(cls, end_date, values):
        if 'start_date' in values and end_date < values['start_date']:
            raise ValueError('end_date must be after start_date')
        return end_date


class BookingCreate(BookingBase):
    pass  # booking_code akan digenerate otomatis


class BookingUpdate(BaseModel):
    start_date: Optional[date] = Field(None, example="2024-01-16")
    end_date: Optional[date] = Field(None, example="2024-01-21")
    num_persons: Optional[int] = Field(None, gt=0, example=3)
    status: Optional[BookingStatus] = Field(None, example="confirmed")
    total_price: Optional[int] = Field(None, gt=0, example=3500000)


class BookingRead(BookingBase):
    booking_id: int
    booking_code: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True