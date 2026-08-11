from pydantic import BaseModel, EmailStr
from typing import Optional

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    password: str
    role: str
    user_id: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    user_id: Optional[str] = None
    name: str
    email: EmailStr
    phone: str
    role: str
    status: Optional[str] = "ACTIVE"
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None

    class Config:
        from_attributes = True
    frequent_route: Optional[str] = None

    class Config:
        from_attributes = True
