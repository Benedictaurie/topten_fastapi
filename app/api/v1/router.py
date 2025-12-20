# app/api/v1/router.py - Versi dengan __init__.py
from fastapi import APIRouter
from app.api.v1.routes import (
    auth_router,
    user_router,
    activities_router,
    bookings_router,
    rentals_router,
    tours_router
)

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(user_router, prefix="/users", tags=["Users"])
api_router.include_router(activities_router, prefix="/activities", tags=["Activities"])
api_router.include_router(bookings_router, prefix="/bookings", tags=["Bookings"])
api_router.include_router(rentals_router, prefix="/rentals", tags=["Rentals"])
api_router.include_router(tours_router, prefix="/tours", tags=["Tours"])