# app/api/v1/router.py - Versi dengan __init__.py
from fastapi import APIRouter
from app.api.v1.routes import (
    auth,
    user,
    activities,
    bookings,
    rentals,
    tours
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(user.router, prefix="/users", tags=["Users"])
api_router.include_router(activities.router, prefix="/activities", tags=["Activities"])
api_router.include_router(bookings.router, prefix="/bookings", tags=["Bookings"])
api_router.include_router(rentals.router, prefix="/rentals", tags=["Rentals"])
api_router.include_router(tours.router, prefix="/tours", tags=["Tours"])