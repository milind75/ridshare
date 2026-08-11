from fastapi import APIRouter
from pydantic import BaseModel
from app.services.map_service import get_route_with_cities

router = APIRouter()


class RouteInput(BaseModel):
    """Schema for route request"""
    src_address: str
    dest_address: str


@router.post("/route", tags=["Maps"])
async def get_route(input_data: RouteInput):
    """
    Get the route between two addresses with intermediate cities/waypoints.
    
    **Parameters:**
    - **src_address**: Source address in English (e.g., "Virginia Beach, VA")
    - **dest_address**: Destination address in English (e.g., "Charleston, SC")
    
    **Returns:**
    - **route**: Complete formatted route description
    - **cities**: List of cities/waypoints along the route with coordinates
    - **distance_meters**: Total distance in meters
    - **distance_km**: Total distance in kilometers
    - **duration_seconds**: Estimated duration in seconds
    - **duration_minutes**: Estimated duration in minutes
    - **origin**: Origin location details (address, latitude, longitude)
    - **destination**: Destination location details (address, latitude, longitude)
    - **total_waypoints**: Total number of waypoints in the route
    - **intermediate_cities_count**: Number of intermediate cities extracted
    
    **Example:**
    ```json
    {
        "src_address": "Virginia Beach, VA",
        "dest_address": "Charleston, SC"
    }
    ```
    """
    return await get_route_with_cities(input_data.src_address, input_data.dest_address)
