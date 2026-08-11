from sqlalchemy import Column, Integer, String
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=True)  # Unique user identifier
    name = Column(String)
    email = Column(String, unique=True, index=True)
    phone = Column(String)
    password = Column(String)  # hashed password
    role = Column(String)  # DRIVER or RIDER
    status = Column(String, default="ACTIVE")  # ACTIVE, INACTIVE, BANNED
    city = Column(String, nullable=True)  # City where user is staying
    state = Column(String, nullable=True)  # State where user is staying
    country = Column(String, nullable=True)  # Country where user is staying