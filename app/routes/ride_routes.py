from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.schemas.ride_schema import RideCreate, RideResponse
from app.services.ride_services import (
    create_ride,
    get_rides,
    get_ride_by_id,
    get_rides_by_route,
    update_ride_status,
    delete_ride
)
from app.database import get_db

router = APIRouter()

@router.post("/rides", response_model=RideResponse)
def post_ride(ride: RideCreate, user_id: int, db: Session = Depends(get_db)):
    """Post a new ride"""
    return create_ride(db, ride, user_id)

@router.get("/rides", response_model=list[RideResponse])
def list_rides(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    """Get all available rides"""
    return get_rides(db, skip, limit)

@router.get("/rides/search", response_model=list[RideResponse])
def search_rides(
    from_location: str = Query(..., description="Starting location"),
    to_location: str = Query(..., description="Destination"),
    db: Session = Depends(get_db)
):
    """Search rides by origin and destination"""
    return get_rides_by_route(db, from_location, to_location)

@router.get("/rides/{ride_id}", response_model=RideResponse)
def get_ride(ride_id: int, db: Session = Depends(get_db)):
    """Get a specific ride"""
    return get_ride_by_id(db, ride_id)

@router.put("/rides/{ride_id}/status")
def update_status(ride_id: int, status: str, db: Session = Depends(get_db)):
    """Update ride status"""
    return update_ride_status(db, ride_id, status)

@router.delete("/rides/{ride_id}")
def remove_ride(ride_id: int, db: Session = Depends(get_db)):
    """Delete a ride"""
    return delete_ride(db, ride_id)
