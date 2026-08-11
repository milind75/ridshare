from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class RideRequestCreate(BaseModel):
    from_location: str
    to_location: str
    departure_time: datetime
    number_of_seats: int = 1
    budget: Optional[int] = None
    preferences: Optional[str] = None

class RideRequestResponse(BaseModel):
    id: int
    request_code: str  # Random 6-character reference code
    user_id: int
    from_location: str
    to_location: str
    departure_time: datetime
    number_of_seats: int
    budget: Optional[int] = None
    preferences: Optional[str] = None
    status: str
    ride_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
