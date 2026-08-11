from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class RideRequest(Base):
    __tablename__ = "ride_requests"

    id = Column(Integer, primary_key=True, index=True)
    request_code = Column(String, unique=True, index=True)  # Random 6-character reference code
    user_id = Column(Integer, ForeignKey("users.id"), index=True)  # User requesting the ride
    from_location = Column(String)  # Starting location
    to_location = Column(String)  # Destination
    departure_time = Column(DateTime)  # When they need the ride
    number_of_seats = Column(Integer, default=1)  # How many seats needed
    budget = Column(Integer, nullable=True)  # Budget per seat
    preferences = Column(String, nullable=True)  # Additional preferences
    status = Column(String, default="PENDING")  # PENDING, ACCEPTED, REJECTED, COMPLETED, CANCELLED
    ride_id = Column(Integer, ForeignKey("rides.id"), nullable=True, index=True)  # Matched ride (if any)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", backref="ride_requests")
    ride = relationship("Ride", backref="requests")
