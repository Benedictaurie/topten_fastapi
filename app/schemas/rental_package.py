from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class RentalPackageBase(BaseModel):
    type: Optional[str] = Field(None, max_length=100, example="mobil")
    brand: Optional[str] = Field(None, max_length=100, example="Toyota")
    model: Optional[str] = Field(None, max_length=100, example="Avanza")
    plate_number: Optional[str] = Field(None, max_length=20, example="B 1234 ABC")
    description: Optional[str] = Field(None, example="Family car with AC")
    price_per_day: int = Field(..., gt=0, example=250000)
    is_available: bool = Field(default=True, example=True)


class RentalPackageCreate(RentalPackageBase):
    pass


class RentalPackageUpdate(BaseModel):
    type: Optional[str] = Field(None, max_length=100, example="motor")
    brand: Optional[str] = Field(None, max_length=100, example="Honda")
    model: Optional[str] = Field(None, max_length=100, example="Vario")
    plate_number: Optional[str] = Field(None, max_length=20, example="B 5678 XYZ")
    description: Optional[str] = Field(None, example="Updated description")
    price_per_day: Optional[int] = Field(None, gt=0, example=300000)
    is_available: Optional[bool] = Field(None, example=False)


class RentalPackageRead(RentalPackageBase):
    rental_packages_id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True