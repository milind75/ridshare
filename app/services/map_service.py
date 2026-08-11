import httpx
from fastapi import HTTPException
from app.config import settings
from typing import List, Dict
import polyline
from app.logger import app_logger

GOOGLE_MAPS_API_KEY = settings.google_maps_api_key

async def convert_address_to_coordinates(address: str) -> dict:
    """
    Convert a location address in English to latitude and longitude
    
    Args:
        address: Location address as plain English text (e.g., "Virginia Beach, VA")
    
    Returns:
        dict with keys: 'latitude', 'longitude', 'formatted_address'
    
    Raises:
        HTTPException: If address cannot be geocoded or API key is missing
    """
    
    if not GOOGLE_MAPS_API_KEY:
        app_logger.error("Google Maps API key is not configured")
        raise HTTPException(
            status_code=500,
            detail="Google Maps API key not configured. Set GOOGLE_MAPS_API_KEY environment variable."
        )
    
    app_logger.info(f"Converting address to coordinates: {address}")
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    
    params = {
        "address": address,
        "key": GOOGLE_MAPS_API_KEY
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            
        data = response.json()
        
        if data.get("status") == "ZERO_RESULTS":
            app_logger.warning(f"Location not found: {address}")
            raise HTTPException(
                status_code=404,
                detail=f"Location not found: {address}"
            )
        
        if data.get("status") != "OK":
            app_logger.error(f"Geocoding error for {address}: {data.get('error_message', 'Unknown error')}")
            raise HTTPException(
                status_code=400,
                detail=f"Geocoding error: {data.get('error_message', 'Unknown error')}"
            )
        
        # Extract coordinates from the first result
        location = data["results"][0]["geometry"]["location"]
        formatted_address = data["results"][0]["formatted_address"]
        
        app_logger.info(f"Successfully converted {address} to coordinates: ({location['lat']}, {location['lng']})")
        return {
            "latitude": location["lat"],
            "longitude": location["lng"],
            "formatted_address": formatted_address
        }
    
    except httpx.HTTPError as e:
        app_logger.error(f"Failed to connect to Google Maps API for address {address}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to connect to Google Maps API: {str(e)}"
        )


async def convert_coordinates_to_address(latitude: float, longitude: float) -> str:
    """
    Convert latitude and longitude to a readable address
    
    Args:
        latitude: Latitude coordinate
        longitude: Longitude coordinate
    
    Returns:
        str: Formatted address
    
    Raises:
        HTTPException: If coordinates cannot be geocoded or API key is missing
    """
    
    if not GOOGLE_MAPS_API_KEY:
        app_logger.error("Google Maps API key is not configured for reverse geocoding")
        raise HTTPException(
            status_code=500,
            detail="Google Maps API key not configured. Set GOOGLE_MAPS_API_KEY environment variable."
        )
    
    app_logger.debug(f"Reverse geocoding coordinates: ({latitude}, {longitude})")
    
    url = "https://maps.googleapis.com/maps/api/geocode/json"
    
    params = {
        "latlng": f"{latitude},{longitude}",
        "key": GOOGLE_MAPS_API_KEY
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            
        data = response.json()
        
        if data.get("status") != "OK":
            app_logger.error(f"Reverse geocoding error for ({latitude}, {longitude}): {data.get('error_message', 'Unknown error')}")
            raise HTTPException(
                status_code=400,
                detail=f"Reverse geocoding error: {data.get('error_message', 'Unknown error')}"
            )
        
        # Return the first result
        address = data["results"][0]["formatted_address"]
        app_logger.debug(f"Successfully reverse geocoded ({latitude}, {longitude}) to {address}")
        return address
    
    except httpx.HTTPError as e:
        app_logger.error(f"Failed to connect to Google Maps API for reverse geocoding ({latitude}, {longitude}): {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to connect to Google Maps API: {str(e)}"
        )


async def get_route_with_cities(src_address: str, dest_address: str) -> Dict:
    """
    Get the route between two addresses and extract cities in between
    
    Args:
        src_address: Source address in English (e.g., "Virginia Beach, VA")
        dest_address: Destination address in English (e.g., "Charleston, SC")
    
    Returns:
        dict with keys:
        - 'route': Complete formatted route
        - 'cities': List of cities/waypoints between source and destination
        - 'distance_meters': Total distance in meters
        - 'duration_seconds': Estimated duration in seconds
        - 'origin': Source coordinates
        - 'destination': Destination coordinates
    
    Raises:
        HTTPException: If any API call fails
    """
    
    if not GOOGLE_MAPS_API_KEY:
        app_logger.error("Google Maps API key is not configured for route computation")
        raise HTTPException(
            status_code=500,
            detail="Google Maps API key not configured. Set GOOGLE_MAPS_API_KEY environment variable."
        )
    
    app_logger.info(f"Computing route from {src_address} to {dest_address}")
    
    # Step 1: Convert addresses to coordinates
    origin_data = await convert_address_to_coordinates(src_address)
    destination_data = await convert_address_to_coordinates(dest_address)
    
    origin = {
        "latitude": origin_data["latitude"],
        "longitude": origin_data["longitude"]
    }
    
    destination = {
        "latitude": destination_data["latitude"],
        "longitude": destination_data["longitude"]
    }
    
    # Step 2: Call Google Routes API
    url = "https://routes.googleapis.com/directions/v2:computeRoutes"
    
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": GOOGLE_MAPS_API_KEY,
        "X-Goog-FieldMask": "routes.polyline,routes.duration,routes.distanceMeters,routes.legs"
    }
    
    payload = {
        "origin": {
            "location": {
                "latLng": {
                    "latitude": origin["latitude"],
                    "longitude": origin["longitude"]
                }
            }
        },
        "destination": {
            "location": {
                "latLng": {
                    "latitude": destination["latitude"],
                    "longitude": destination["longitude"]
                }
            }
        },
        "travelMode": "DRIVE",
        "languageCode": "en-US",
        "units": "IMPERIAL",
        "routeModifiers": {
            "avoidTolls": False,
            "avoidHighways": False,
            "avoidFerries": False
        }
    }
    
    try:
        async with httpx.AsyncClient() as client:
            app_logger.debug("Calling Google Routes API...")
            response = await client.post(url, json=payload, headers=headers, timeout=30.0)
            
            if response.status_code != 200:
                error_detail = response.text
                app_logger.error(f"Google Routes API error (Status {response.status_code}): {error_detail}")
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Google Routes API error: {error_detail}"
                )
        
        route_data = response.json()
        
        if "routes" not in route_data or len(route_data["routes"]) == 0:
            app_logger.warning(f"No routes found between {src_address} and {dest_address}")
            raise HTTPException(
                status_code=404,
                detail="No routes found between the given locations"
            )
        
        app_logger.info(f"Route found successfully from {src_address} to {dest_address}")
        route = route_data["routes"][0]
        
        # Step 3: Extract polyline and decode it to get intermediate coordinates
        polyline_data = route.get("polyline", {}).get("encodedPolyline", "")
        
        if not polyline_data:
            app_logger.error("No polyline data found in route response")
            raise HTTPException(
                status_code=400,
                detail="No polyline data in route response"
            )
        
        # Decode polyline to get all coordinates along the route
        coordinates = polyline.decode(polyline_data)
        app_logger.debug(f"Decoded {len(coordinates)} waypoints from polyline")
        
        # Step 4: Extract cities/waypoints from the route
        cities = await extract_cities_from_route(coordinates)
        
        # Calculate total distance and duration
        total_distance = sum(
            leg.get("distanceMeters", 0) 
            for leg in route.get("legs", [])
        )
        
        total_duration = route.get("duration", "0s")
        # Convert duration string (e.g., "3600s") to seconds
        duration_seconds = int(total_duration.rstrip('s')) if total_duration else 0
        
        result = {
            "route": f"From {origin_data['formatted_address']} to {destination_data['formatted_address']}",
            "cities": cities,
            "distance_meters": total_distance,
            "distance_km": round(total_distance / 1000, 2),
            "duration_seconds": duration_seconds,
            "duration_minutes": round(duration_seconds / 60, 2),
            "origin": {
                "address": origin_data["formatted_address"],
                "latitude": origin["latitude"],
                "longitude": origin["longitude"]
            },
            "destination": {
                "address": destination_data["formatted_address"],
                "latitude": destination["latitude"],
                "longitude": destination["longitude"]
            },
            "total_waypoints": len(coordinates),
            "intermediate_cities_count": len(cities)
        }
        
        app_logger.info(
            f"Route computed successfully: {result['distance_km']}km, "
            f"Duration: {result['duration_minutes']}min, "
            f"Cities: {len(cities)}"
        )
        
        return result
    
    except httpx.HTTPError as e:
        app_logger.error(f"Failed to get route from Google Routes API: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get route from Google Routes API: {str(e)}"
        )


async def extract_cities_from_route(coordinates: List[tuple], sample_interval: int = 20) -> List[Dict]:
    """
    Extract cities/waypoints from a list of coordinates along a route
    
    Args:
        coordinates: List of (latitude, longitude) tuples from polyline
        sample_interval: Sample every N coordinates to avoid too many API calls
    
    Returns:
        List of dicts with city names and their coordinates
    """
    
    if not coordinates:
        app_logger.debug("No coordinates provided for city extraction")
        return []
    
    app_logger.info(f"Extracting cities from {len(coordinates)} waypoints (sampling every {sample_interval})")
    cities = []
    seen_cities = set()
    
    # Sample coordinates to avoid too many reverse geocoding requests
    # Start from a point along the route (not the exact origin)
    start_index = len(coordinates) // 10  # Start after 10% of the route
    end_index = len(coordinates) - (len(coordinates) // 10)  # End before last 10%
    
    sampled_coords = coordinates[start_index:end_index:sample_interval]
    app_logger.debug(f"Sampled {len(sampled_coords)} coordinates for reverse geocoding")
    
    try:
        for lat, lon in sampled_coords:
            try:
                address = await convert_coordinates_to_address(lat, lon)
                
                # Extract city name from the address (usually the first part)
                city_parts = address.split(",")
                if len(city_parts) >= 2:
                    city_name = city_parts[-2].strip()  # Get state/region
                else:
                    city_name = city_parts[0].strip()
                
                # Avoid duplicates
                if city_name not in seen_cities:
                    seen_cities.add(city_name)
                    cities.append({
                        "city": city_name,
                        "address": address,
                        "latitude": lat,
                        "longitude": lon
                    })
                    app_logger.debug(f"Found city: {city_name}")
            
            except Exception as e:
                # Continue if one geocoding fails
                app_logger.debug(f"Failed to geocode coordinates ({lat}, {lon}): {str(e)}")
                continue
    
    except Exception as e:
        app_logger.error(f"Error extracting cities from route: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error extracting cities from route: {str(e)}"
        )
    
    app_logger.info(f"Successfully extracted {len(cities)} unique cities from route")
    return cities
