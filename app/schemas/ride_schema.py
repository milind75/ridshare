from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class RideCreate(BaseModel):
    from_location: str
    to_location: str
    sub_destinations: Optional[str] = None
    departure_time: datetime
    available_seats: int = 4
    price_per_seat: Optional[float] = None
    ride_type: str = "ONE_WAY"  # ONE_WAY, ROUND_TRIP, RECURRING
    description: Optional[str] = None

class RideResponse(BaseModel):
    id: int
    user_id: int
    from_location: str
    to_location: str
    sub_destinations: Optional[str] = None
    departure_time: datetime
    available_seats: int
    price_per_seat: Optional[float] = None
    ride_type: str
    status: str
    description: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
