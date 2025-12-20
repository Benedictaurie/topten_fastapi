from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.models.rental_package import RentalPackage
from app.schemas.rental_package import RentalPackageCreate, RentalPackageUpdate, RentalPackageRead

router = APIRouter()


@router.get("/", response_model=List[RentalPackageRead])
async def list_rental_packages(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_available: Optional[bool] = Query(None),
    min_price: Optional[int] = Query(None, ge=0),
    max_price: Optional[int] = Query(None, ge=0),
    type: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of rental packages with filters
    """
    query = select(RentalPackage).where(RentalPackage.deleted_at.is_(None))
    
    # Apply filters
    if is_available is not None:
        query = query.where(RentalPackage.is_available == is_available)
    
    if min_price is not None:
        query = query.where(RentalPackage.price_per_day >= min_price)
    
    if max_price is not None:
        query = query.where(RentalPackage.price_per_day <= max_price)
    
    if type:
        query = query.where(RentalPackage.type.ilike(f"%{type}%"))
    
    if search:
        query = query.where(
            (RentalPackage.brand.ilike(f"%{search}%")) |
            (RentalPackage.model.ilike(f"%{search}%")) |
            (RentalPackage.plate_number.ilike(f"%{search}%"))
        )
    
    # Apply pagination
    query = query.order_by(RentalPackage.created_at.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query)
    rentals = result.scalars().all()
    
    return rentals


@router.get("/{rental_id}", response_model=RentalPackageRead)
async def get_rental_package(
    rental_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get rental package by ID
    """
    result = await db.execute(
        select(RentalPackage).where(
            RentalPackage.rental_packages_id == rental_id,
            RentalPackage.deleted_at.is_(None)
        )
    )
    rental = result.scalar_one_or_none()
    
    if not rental:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rental package with ID {rental_id} not found"
        )
    
    return rental


@router.post("/", response_model=RentalPackageRead, status_code=status.HTTP_201_CREATED)
async def create_rental_package(
    rental_data: RentalPackageCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create new rental package
    """
    # Check if plate number already exists
    if rental_data.plate_number:
        existing = await db.execute(
            select(RentalPackage).where(
                RentalPackage.plate_number == rental_data.plate_number
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Plate number already registered"
            )
    
    # Create new rental package
    new_rental = RentalPackage(
        type=rental_data.type,
        brand=rental_data.brand,
        model=rental_data.model,
        plate_number=rental_data.plate_number,
        description=rental_data.description,
        price_per_day=rental_data.price_per_day,
        is_available=rental_data.is_available
    )
    
    db.add(new_rental)
    await db.commit()
    await db.refresh(new_rental)
    
    return new_rental


@router.put("/{rental_id}", response_model=RentalPackageRead)
async def update_rental_package(
    rental_id: int,
    rental_data: RentalPackageUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update rental package
    """
    result = await db.execute(
        select(RentalPackage).where(
            RentalPackage.rental_packages_id == rental_id,
            RentalPackage.deleted_at.is_(None)
        )
    )
    rental = result.scalar_one_or_none()
    
    if not rental:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rental package with ID {rental_id} not found"
        )
    
    # Update fields
    if rental_data.type is not None:
        rental.type = rental_data.type
    
    if rental_data.brand is not None:
        rental.brand = rental_data.brand
    
    if rental_data.model is not None:
        rental.model = rental_data.model
    
    if rental_data.plate_number is not None:
        if rental_data.plate_number != rental.plate_number:
            existing = await db.execute(
                select(RentalPackage).where(
                    RentalPackage.plate_number == rental_data.plate_number,
                    RentalPackage.rental_packages_id != rental_id
                )
            )
            if existing.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Plate number already registered"
                )
        rental.plate_number = rental_data.plate_number
    
    if rental_data.description is not None:
        rental.description = rental_data.description
    
    if rental_data.price_per_day is not None:
        rental.price_per_day = rental_data.price_per_day
    
    if rental_data.is_available is not None:
        rental.is_available = rental_data.is_available
    
    await db.commit()
    await db.refresh(rental)
    
    return rental


@router.delete("/{rental_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_rental_package(
    rental_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Soft delete rental package
    """
    result = await db.execute(
        select(RentalPackage).where(
            RentalPackage.rental_packages_id == rental_id,
            RentalPackage.deleted_at.is_(None)
        )
    )
    rental = result.scalar_one_or_none()
    
    if not rental:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rental package with ID {rental_id} not found"
        )
    
    # Soft delete
    rental.deleted_at = datetime.utcnow()
    
    await db.commit()