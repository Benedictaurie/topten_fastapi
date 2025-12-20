from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.models.tour_package import TourPackage
from app.schemas.tour_package import TourPackageCreate, TourPackageUpdate, TourPackageRead

router = APIRouter()


@router.get("/", response_model=List[TourPackageRead])
async def list_tour_packages(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_available: Optional[bool] = Query(None),
    min_price: Optional[int] = Query(None, ge=0),
    max_price: Optional[int] = Query(None, ge=0),
    search: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of tour packages with filters
    """
    query = select(TourPackage).where(TourPackage.deleted_at.is_(None))
    
    # Apply filters
    if is_available is not None:
        query = query.where(TourPackage.is_available == is_available)
    
    if min_price is not None:
        query = query.where(TourPackage.price >= min_price)
    
    if max_price is not None:
        query = query.where(TourPackage.price <= max_price)
    
    if search:
        query = query.where(TourPackage.name.ilike(f"%{search}%"))
    
    # Apply pagination
    query = query.order_by(TourPackage.created_at.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query)
    tours = result.scalars().all()
    
    return tours


@router.get("/{tour_id}", response_model=TourPackageRead)
async def get_tour_package(
    tour_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get tour package by ID
    """
    result = await db.execute(
        select(TourPackage).where(
            TourPackage.tour_packages_id == tour_id,
            TourPackage.deleted_at.is_(None)
        )
    )
    tour = result.scalar_one_or_none()
    
    if not tour:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tour package with ID {tour_id} not found"
        )
    
    return tour


@router.post("/", response_model=TourPackageRead, status_code=status.HTTP_201_CREATED)
async def create_tour_package(
    tour_data: TourPackageCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create new tour package
    """
    # Check if tour name already exists
    existing = await db.execute(
        select(TourPackage).where(TourPackage.name == tour_data.name)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tour package name already exists"
        )
    
    # Create new tour package
    new_tour = TourPackage(
        name=tour_data.name,
        description=tour_data.description,
        price=tour_data.price,
        duration_days=tour_data.duration_days,
        is_available=tour_data.is_available
    )
    
    db.add(new_tour)
    await db.commit()
    await db.refresh(new_tour)
    
    return new_tour


@router.put("/{tour_id}", response_model=TourPackageRead)
async def update_tour_package(
    tour_id: int,
    tour_data: TourPackageUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update tour package
    """
    result = await db.execute(
        select(TourPackage).where(
            TourPackage.tour_packages_id == tour_id,
            TourPackage.deleted_at.is_(None)
        )
    )
    tour = result.scalar_one_or_none()
    
    if not tour:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tour package with ID {tour_id} not found"
        )
    
    # Update fields
    if tour_data.name is not None:
        # Check if new name already exists (for other tours)
        if tour_data.name != tour.name:
            existing = await db.execute(
                select(TourPackage).where(
                    TourPackage.name == tour_data.name,
                    TourPackage.tour_packages_id != tour_id
                )
            )
            if existing.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Tour package name already exists"
                )
        tour.name = tour_data.name
    
    if tour_data.description is not None:
        tour.description = tour_data.description
    
    if tour_data.price is not None:
        tour.price = tour_data.price
    
    if tour_data.duration_days is not None:
        tour.duration_days = tour_data.duration_days
    
    if tour_data.is_available is not None:
        tour.is_available = tour_data.is_available
    
    await db.commit()
    await db.refresh(tour)
    
    return tour


@router.delete("/{tour_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tour_package(
    tour_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Soft delete tour package
    """
    result = await db.execute(
        select(TourPackage).where(
            TourPackage.tour_packages_id == tour_id,
            TourPackage.deleted_at.is_(None)
        )
    )
    tour = result.scalar_one_or_none()
    
    if not tour:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tour package with ID {tour_id} not found"
        )
    
    # Soft delete
    tour.deleted_at = datetime.utcnow()
    
    await db.commit()