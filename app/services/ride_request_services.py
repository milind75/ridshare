from sqlalchemy.orm import Session
from app.models.ride_request_model import RideRequest
from app.schemas.ride_request_schema import RideRequestCreate
from fastapi import HTTPException
import random
import string

def generate_request_code(length: int = 6) -> str:
    """Generate a random 6-character code for the ride request"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length)).upper()

def create_ride_request(db: Session, ride_request: RideRequestCreate, user_id: int):
    """Create a new ride request with a unique reference code"""
    request_code = generate_request_code()
    new_request = RideRequest(
        user_id=user_id,
        from_location=ride_request.from_location,
        to_location=ride_request.to_location,
        departure_time=ride_request.departure_time,
        number_of_seats=ride_request.number_of_seats,
        budget=ride_request.budget,
        preferences=ride_request.preferences,
        status="PENDING",
        request_code=request_code
    )
    db.add(new_request)
    db.commit()
    db.refresh(new_request)
    return new_request

def get_ride_requests(db: Session, skip: int = 0, limit: int = 10):
    """Get all pending ride requests"""
    return db.query(RideRequest).filter(RideRequest.status == "PENDING").offset(skip).limit(limit).all()

def get_ride_request_by_id(db: Session, request_id: int):
    """Get a specific ride request"""
    request = db.query(RideRequest).filter(RideRequest.id == request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Ride request not found")
    return request

def get_user_ride_requests(db: Session, user_id: int):
    """Get all ride requests by a specific user"""
    return db.query(RideRequest).filter(RideRequest.user_id == user_id).all()

def search_ride_requests(db: Session, from_location: str, to_location: str):
    """Search for ride requests by origin and destination"""
    return db.query(RideRequest).filter(
        RideRequest.from_location.ilike(f"%{from_location}%"),
        RideRequest.to_location.ilike(f"%{to_location}%"),
        RideRequest.status == "PENDING"
    ).all()

def update_request_status(db: Session, request_id: int, status: str, ride_id: int = None):
    """Update ride request status"""
    request = get_ride_request_by_id(db, request_id)
    request.status = status
    if ride_id:
        request.ride_id = ride_id
    db.commit()
    db.refresh(request)
    return request

def cancel_ride_request(db: Session, request_id: int):
    """Cancel a ride request"""
    request = get_ride_request_by_id(db, request_id)
    request.status = "CANCELLED"
    db.commit()
    db.refresh(request)
    return request

def delete_ride_request(db: Session, request_id: int):
    """Delete a ride request"""
    request = get_ride_request_by_id(db, request_id)
    db.delete(request)
    db.commit()
    return {"message": "Ride request deleted successfully"}
