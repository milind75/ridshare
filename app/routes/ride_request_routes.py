from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.schemas.ride_request_schema import RideRequestCreate, RideRequestResponse
from app.services.ride_request_services import (
    create_ride_request,
    get_ride_requests,
    get_ride_request_by_id,
    get_user_ride_requests,
    search_ride_requests,
    update_request_status,
    cancel_ride_request,
    delete_ride_request
)
from app.database import get_db

router = APIRouter()

@router.post("/ride-requests", response_model=RideRequestResponse)
def post_ride_request(ride_request: RideRequestCreate, user_id: int, db: Session = Depends(get_db)):
    """Post a new ride request"""
    return create_ride_request(db, ride_request, user_id)

@router.get("/ride-requests", response_model=list[RideRequestResponse])
def list_ride_requests(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    """Get all pending ride requests"""
    return get_ride_requests(db, skip, limit)

@router.get("/ride-requests/user/{user_id}", response_model=list[RideRequestResponse])
def get_user_requests(user_id: int, db: Session = Depends(get_db)):
    """Get all ride requests by a specific user"""
    return get_user_ride_requests(db, user_id)

@router.get("/ride-requests/search", response_model=list[RideRequestResponse])
def search_requests(
    from_location: str = Query(..., description="Starting location"),
    to_location: str = Query(..., description="Destination"),
    db: Session = Depends(get_db)
):
    """Search for ride requests by route"""
    return search_ride_requests(db, from_location, to_location)

@router.get("/ride-requests/{request_id}", response_model=RideRequestResponse)
def get_request(request_id: int, db: Session = Depends(get_db)):
    """Get a specific ride request"""
    return get_ride_request_by_id(db, request_id)

@router.put("/ride-requests/{request_id}/status")
def update_status(request_id: int, status: str, ride_id: int = None, db: Session = Depends(get_db)):
    """Update ride request status"""
    return update_request_status(db, request_id, status, ride_id)

@router.put("/ride-requests/{request_id}/cancel")
def cancel_request(request_id: int, db: Session = Depends(get_db)):
    """Cancel a ride request"""
    return cancel_ride_request(db, request_id)

@router.delete("/ride-requests/{request_id}")
def remove_request(request_id: int, db: Session = Depends(get_db)):
    """Delete a ride request"""
    return delete_ride_request(db, request_id)
