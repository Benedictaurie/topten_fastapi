from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TourPackageBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, example="Bali Adventure Tour")
    description: Optional[str] = Field(None, example="Explore beautiful Bali beaches and temples")
    price: int = Field(..., gt=0, example=1500000)
    duration_days: Optional[int] = Field(None, gt=0, example=5)
    is_available: bool = Field(default=True, example=True)


class TourPackageCreate(TourPackageBase):
    pass


class TourPackageUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255, example="Bali Adventure Tour Updated")
    description: Optional[str] = Field(None, example="Updated description")
    price: Optional[int] = Field(None, gt=0, example=1600000)
    duration_days: Optional[int] = Field(None, gt=0, example=6)
    is_available: Optional[bool] = Field(None, example=False)


class TourPackageRead(TourPackageBase):
    tour_packages_id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True