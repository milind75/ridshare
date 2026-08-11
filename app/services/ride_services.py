from sqlalchemy.orm import Session
from app.models.ride_model import Ride
from app.schemas.ride_schema import RideCreate
from fastapi import HTTPException

def create_ride(db: Session, ride: RideCreate, user_id: int):
    """Create a new ride posting"""
    new_ride = Ride(
        user_id=user_id,
        from_location=ride.from_location,
        to_location=ride.to_location,
        sub_destinations=ride.sub_destinations,
        departure_time=ride.departure_time,
        available_seats=ride.available_seats,
        price_per_seat=ride.price_per_seat,
        ride_type=ride.ride_type,
        description=ride.description,
        status="ACTIVE"
    )
    db.add(new_ride)
    db.commit()
    db.refresh(new_ride)
    return new_ride

def get_rides(db: Session, skip: int = 0, limit: int = 10):
    """Get all available rides"""
    return db.query(Ride).filter(Ride.status == "ACTIVE").offset(skip).limit(limit).all()

def get_ride_by_id(db: Session, ride_id: int):
    """Get a specific ride by ID"""
    ride = db.query(Ride).filter(Ride.id == ride_id).first()
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    return ride

def get_rides_by_route(db: Session, from_location: str, to_location: str):
    """Search rides by origin and destination"""
    return db.query(Ride).filter(
        Ride.from_location.ilike(f"%{from_location}%"),
        Ride.to_location.ilike(f"%{to_location}%"),
        Ride.status == "ACTIVE"
    ).all()

def update_ride_status(db: Session, ride_id: int, status: str):
    """Update ride status (ACTIVE, COMPLETED, CANCELLED)"""
    ride = get_ride_by_id(db, ride_id)
    ride.status = status
    db.commit()
    db.refresh(ride)
    return ride

def delete_ride(db: Session, ride_id: int):
    """Delete a ride posting"""
    ride = get_ride_by_id(db, ride_id)
    db.delete(ride)
    db.commit()
    return {"message": "Ride deleted successfully"}
