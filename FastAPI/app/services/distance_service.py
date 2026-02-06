# BEGIN get_distance_between_locations
def get_distance_between_locations(origin: str, destination: str) -> float:
    """
    Calculate the distance between two celestial locations.
    Uses the difference in their distances from the Sun (from planets DB).
    
    Args:
        origin: Starting location
        destination: Destination location
        
    Returns:
        Distance in millions of kilometers
        
    Raises:
        ValueError: If location is not found in database
    """
    # Import here to avoid circular imports
    from app.routers.planets import planet_database
    
    # Normalize input strings
    origin_lower = origin.strip().lower()
    destination_lower = destination.strip().lower()
    
    # Find matching locations in planet database (case-insensitive due to the above)
    origin_distance = None
    destination_distance = None
    
    # Search for origin and destination in planet database
    for planet in planet_database.values():
        if planet.name.lower() == origin_lower:
            origin_distance = planet.distance_from_sun          # get starting distance away from sun
        if planet.name.lower() == destination_lower:
            destination_distance = planet.distance_from_sun     # get destination distance away from sun
    
    # Validate that both locations were found
    if origin_distance is None:
        raise ValueError(f"Unknown origin location: {origin}")
    if destination_distance is None:
        raise ValueError(f"Unknown destination location: {destination}")
    
    # Calculate distance as absolute difference with abs()
    return abs(destination_distance - origin_distance)
# END get_distance_between_locations
