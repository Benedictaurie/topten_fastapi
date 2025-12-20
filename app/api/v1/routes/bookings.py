from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
from datetime import datetime, date
import random
import string

from app.core.database import get_db
from app.core.auth import verify_access_token
from app.models.booking import Booking
from app.models.user import User
from app.models.tour_package import TourPackage
from app.models.activity_package import ActivityPackage
from app.models.rental_package import RentalPackage
from app.schemas.booking import BookingCreate, BookingUpdate, BookingRead

router = APIRouter()


# Dependency untuk mendapatkan current user
async def get_current_user(
    token: str = Depends(verify_access_token),
    db: AsyncSession = Depends(get_db)
):
    user_id = token.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    
    result = await db.execute(
        select(User).where(User.id_users == user_id, User.deleted_at.is_(None))
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


def generate_booking_code():
    """Generate unique booking code"""
    letters = string.ascii_uppercase
    numbers = string.digits
    code = ''.join(random.choice(letters) for _ in range(3))
    code += ''.join(random.choice(numbers) for _ in range(3))
    return f"BK-{code}"


@router.get("/", response_model=List[BookingRead])
async def list_bookings(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = Query(None),
    package_type: Optional[str] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get list of bookings (current user only)
    """
    query = select(Booking).where(
        Booking.user_id == current_user.id_users,
        Booking.deleted_at.is_(None)
    )
    
    # Apply filters
    if status:
        query = query.where(Booking.status == status)
    
    if package_type:
        query = query.where(Booking.package_type == package_type)
    
    if start_date:
        query = query.where(Booking.start_date >= start_date)
    
    if end_date:
        query = query.where(Booking.end_date <= end_date)
    
    # Apply pagination
    query = query.order_by(Booking.created_at.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query)
    bookings = result.scalars().all()
    
    return bookings


@router.get("/{booking_id}", response_model=BookingRead)
async def get_booking(
    booking_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get booking by ID (current user only)
    """
    result = await db.execute(
        select(Booking).where(
            Booking.booking_id == booking_id,
            Booking.deleted_at.is_(None),
            Booking.user_id == current_user.id_users  # Only own bookings
        )
    )
    booking = result.scalar_one_or_none()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Booking with ID {booking_id} not found"
        )
    
    return booking


@router.post("/", response_model=BookingRead, status_code=status.HTTP_201_CREATED)
async def create_booking(
    booking_data: BookingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create new booking
    """
    # Generate unique booking code
    booking_code = generate_booking_code()
    
    # Check if package exists and is available
    package = None
    if booking_data.package_type == "tour":
        result = await db.execute(
            select(TourPackage).where(
                TourPackage.tour_packages_id == booking_data.package_id,
                TourPackage.is_available == True,
                TourPackage.deleted_at.is_(None)
            )
        )
        package = result.scalar_one_or_none()
        
    elif booking_data.package_type == "activity":
        result = await db.execute(
            select(ActivityPackage).where(
                ActivityPackage.activity_package_id == booking_data.package_id,
                ActivityPackage.is_available == True,
                ActivityPackage.deleted_at.is_(None)
            )
        )
        package = result.scalar_one_or_none()
        
    elif booking_data.package_type == "rental":
        result = await db.execute(
            select(RentalPackage).where(
                RentalPackage.rental_packages_id == booking_data.package_id,
                RentalPackage.is_available == True,
                RentalPackage.deleted_at.is_(None)
            )
        )
        package = result.scalar_one_or_none()
    
    if not package:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Package with ID {booking_data.package_id} not found or not available"
        )
    
    # Create new booking
    new_booking = Booking(
        booking_code=booking_code,
        user_id=current_user.id_users,
        package_id=booking_data.package_id,
        package_type=booking_data.package_type,
        start_date=booking_data.start_date,
        end_date=booking_data.end_date,
        num_persons=booking_data.num_persons,
        status=booking_data.status,
        total_price=booking_data.total_price
    )
    
    db.add(new_booking)
    await db.commit()
    await db.refresh(new_booking)
    
    return new_booking


@router.put("/{booking_id}", response_model=BookingRead)
async def update_booking(
    booking_id: int,
    booking_data: BookingUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update booking
    """
    result = await db.execute(
        select(Booking).where(
            Booking.booking_id == booking_id,
            Booking.deleted_at.is_(None),
            Booking.user_id == current_user.id_users
        )
    )
    booking = result.scalar_one_or_none()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Booking with ID {booking_id} not found"
        )
    
    # Only allow updates for pending bookings
    if booking.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot update non-pending booking"
        )
    
    # Update fields
    if booking_data.start_date is not None:
        booking.start_date = booking_data.start_date
    
    if booking_data.end_date is not None:
        booking.end_date = booking_data.end_date
    
    if booking_data.num_persons is not None:
        booking.num_persons = booking_data.num_persons
    
    if booking_data.status is not None:
        # Allow user to cancel their own booking
        if booking_data.status == "cancelled":
            booking.status = "cancelled"
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot change status to non-cancelled"
            )
    
    if booking_data.total_price is not None:
        booking.total_price = booking_data.total_price
    
    await db.commit()
    await db.refresh(booking)
    
    return booking


@router.delete("/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_booking(
    booking_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Cancel booking (soft delete)
    """
    result = await db.execute(
        select(Booking).where(
            Booking.booking_id == booking_id,
            Booking.deleted_at.is_(None),
            Booking.user_id == current_user.id_users
        )
    )
    booking = result.scalar_one_or_none()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Booking with ID {booking_id} not found"
        )
    
    # Only allow cancellation for pending bookings
    if booking.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete non-pending booking"
        )
    
    # Soft delete
    booking.deleted_at = datetime.utcnow()
    booking.status = "cancelled"
    
    await db.commit()