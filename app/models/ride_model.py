from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Ride(Base):
    __tablename__ = "rides"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)  # User who posted the ride
    from_location = Column(String)  # Starting location (e.g., "McLean, Virginia")
    to_location = Column(String)  # Destination (e.g., "Frisco, Texas")
    sub_destinations = Column(String, nullable=True)  # Intermediate stops (JSON format)
    departure_time = Column(DateTime)  # When the ride departs
    available_seats = Column(Integer, default=4)  # Number of available seats
    price_per_seat = Column(Float, nullable=True)  # Price per seat
    ride_type = Column(String, default="ONE_WAY")  # ONE_WAY, ROUND_TRIP, RECURRING
    status = Column(String, default="ACTIVE")  # ACTIVE, COMPLETED, CANCELLED
    description = Column(String, nullable=True)  # Additional details about the ride
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to User
    user = relationship("User", backref="rides")
