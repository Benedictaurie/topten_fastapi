from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.models.activity_package import ActivityPackage
from app.schemas.activity_package import ActivityPackageCreate, ActivityPackageUpdate, ActivityPackageRead

router = APIRouter()


@router.get("/", response_model=List[ActivityPackageRead])
async def list_activity_packages(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_available: Optional[bool] = Query(None),
    min_price: Optional[int] = Query(None, ge=0),
    max_price: Optional[int] = Query(None, ge=0),
    search: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of activity packages with filters
    """
    query = select(ActivityPackage).where(ActivityPackage.deleted_at.is_(None))
    
    # Apply filters
    if is_available is not None:
        query = query.where(ActivityPackage.is_available == is_available)
    
    if min_price is not None:
        query = query.where(ActivityPackage.price_per_person >= min_price)
    
    if max_price is not None:
        query = query.where(ActivityPackage.price_per_person <= max_price)
    
    if search:
        query = query.where(ActivityPackage.name.ilike(f"%{search}%"))
    
    # Apply pagination
    query = query.order_by(ActivityPackage.created_at.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query)
    activities = result.scalars().all()
    
    return activities


@router.get("/{activity_id}", response_model=ActivityPackageRead)
async def get_activity_package(
    activity_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get activity package by ID
    """
    result = await db.execute(
        select(ActivityPackage).where(
            ActivityPackage.activity_package_id == activity_id,
            ActivityPackage.deleted_at.is_(None)
        )
    )
    activity = result.scalar_one_or_none()
    
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Activity package with ID {activity_id} not found"
        )
    
    return activity


@router.post("/", response_model=ActivityPackageRead, status_code=status.HTTP_201_CREATED)
async def create_activity_package(
    activity_data: ActivityPackageCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create new activity package
    """
    # Check if activity name already exists
    existing = await db.execute(
        select(ActivityPackage).where(ActivityPackage.name == activity_data.name)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Activity package name already exists"
        )
    
    # Create new activity package
    new_activity = ActivityPackage(
        name=activity_data.name,
        description=activity_data.description,
        price_per_person=activity_data.price_per_person,
        is_available=activity_data.is_available
    )
    
    db.add(new_activity)
    await db.commit()
    await db.refresh(new_activity)
    
    return new_activity


@router.put("/{activity_id}", response_model=ActivityPackageRead)
async def update_activity_package(
    activity_id: int,
    activity_data: ActivityPackageUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update activity package
    """
    result = await db.execute(
        select(ActivityPackage).where(
            ActivityPackage.activity_package_id == activity_id,
            ActivityPackage.deleted_at.is_(None)
        )
    )
    activity = result.scalar_one_or_none()
    
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Activity package with ID {activity_id} not found"
        )
    
    # Update fields
    if activity_data.name is not None:
        if activity_data.name != activity.name:
            existing = await db.execute(
                select(ActivityPackage).where(
                    ActivityPackage.name == activity_data.name,
                    ActivityPackage.activity_package_id != activity_id
                )
            )
            if existing.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Activity package name already exists"
                )
        activity.name = activity_data.name
    
    if activity_data.description is not None:
        activity.description = activity_data.description
    
    if activity_data.price_per_person is not None:
        activity.price_per_person = activity_data.price_per_person
    
    if activity_data.is_available is not None:
        activity.is_available = activity_data.is_available
    
    await db.commit()
    await db.refresh(activity)
    
    return activity


@router.delete("/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_activity_package(
    activity_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Soft delete activity package
    """
    result = await db.execute(
        select(ActivityPackage).where(
            ActivityPackage.activity_package_id == activity_id,
            ActivityPackage.deleted_at.is_(None)
        )
    )
    activity = result.scalar_one_or_none()
    
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Activity package with ID {activity_id} not found"
        )
    
    # Soft delete
    activity.deleted_at = datetime.utcnow()
    
    await db.commit()