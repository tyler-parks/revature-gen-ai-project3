# Vanilla Imports
import random
from fastapi import APIRouter, HTTPException

# Internal Imports
from app.models.starship_model import StarshipModel, UpgradeModel
from app.services.distance_service import get_distance_between_locations
from app.routers.planets import planet_database

# Set up this module as a FastAPI router for starships
router = APIRouter(
    prefix="/starships",    # HTTP requests ending in /starships will be directed to this router
    tags=["starships"]      # This groups this router's endpoints under "starships" in the /docs UI
)

# Initial python map of Starship models
starship_database = {
    1: StarshipModel(
        id=1,
        name="UNS Trailblazer",
        description="A fast and agile exploration starship equipped with advanced sensors and long-range communication systems.",
        crew_capacity=100,
        effective_range=1000.0,
        maximum_range=1000.0,
        captain="Tyler Parks",
        stored_research=0
    ),
    2: StarshipModel(
        id=2,
        name="HMS Horizon",
        description="A heavily armed warship designed for deep-space combat and defense missions.",
        crew_capacity=500,
        effective_range=250.0,
        maximum_range=250.0,
        captain="Ben Petruzziello",
        damaged=True,
        stored_research=0
    ),
        3: StarshipModel(
        id=3,
        name="Voyager 1 Probe",
        description="Renowned as the most distant human-made object.",
        crew_capacity=0,
        effective_range=100000.0,
        maximum_range=100000.0,
        captain="Remote Controlled",
        stored_research=0
    ),
}

# Get all starships (GET request)
@router.get("/")
async def get_all_starships():
    return starship_database

# Get a specific planet by ID (GET request)
@router.get("/{starship_id}")
async def get_starship(starship_id: int):
    if starship_id in starship_database:
        return starship_database[starship_id]
    raise HTTPException(status_code=404, detail=f"Starship with ID {starship_id} not found.")

# Create a new planet (POST request)
@router.post("/", status_code=201)
async def create_starship(starship: StarshipModel):
    # Check if a specific ID was provided
    if starship.id is not None:

        # Ensure the provided ID is not already assigned to another starship
        if starship.id in starship_database:
            raise HTTPException(
                status_code=400, 
                detail=f"Starship ID {starship.id} is already assigned to another starship. Please choose a different ID or omit the ID field for auto-assignment."
            )
    
    else:
        # Give the starship an auto-incremented ID
        starship.id = len(starship_database) + 1

    # Store the starship in the "DB"
    starship_database[starship.id] = starship

    return {
        "message": f"{starship.name} successfully added to the database!",
        "starship": starship
    }

# Delete a starship (DELETE request)
@router.delete("/{starship_id}")
async def delete_starship(starship_id: int):
    if starship_id in starship_database:
        deleted_starship = starship_database.pop(starship_id)
        return {
            "message": f"{deleted_starship.name} successfully deleted!",
            "starship": deleted_starship
        }
    raise HTTPException(status_code=404, detail=f"Starship with ID {starship_id} not found.")

# Repair starship by flipping damaged status (PATCH request)
@router.patch("/{starship_id}/repair")
async def repair(starship_id: int):
    if starship_id in starship_database:
        curr_starship = starship_database[starship_id]
        curr_starship.damaged = not curr_starship.damaged
        status = "repaired" if not curr_starship.damaged else "damaged"
        return {
            "message": f"{curr_starship.name} has been {status}!",
            "damaged": curr_starship.damaged,
            "starship": curr_starship
        }
    raise HTTPException(status_code=404, detail=f"Starship with ID {starship_id} not found.")

# Have the starship travel to a new celestial body
# This action will reduce effective range depending on the distance to that body (PATCH request)
@router.patch("/{starship_id}/travel/{destination}")
async def travel(starship_id: int, destination: str):
    if starship_id in starship_database:
        curr_starship = starship_database[starship_id]
        
        try:
            # Automatically calculate distance based on current location and destination
            distance = get_distance_between_locations(curr_starship.location, destination)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        
        # Check if starship has enough range to travel
        if curr_starship.effective_range < distance:
            raise HTTPException(
                status_code=409,
                detail=f"{curr_starship.name} doesn't have enough range. Required: {distance:.1f}k km, Available: {curr_starship.effective_range:.1f}k km."
            )
        
        # Check if starship has enough range to travel
        if curr_starship.damaged:
            raise HTTPException(
                status_code=409,
                detail=f"{curr_starship.name} is damaged and cannot travel."
            )
        
        # Reduce effective range by distance traveled
        curr_starship.effective_range -= distance
        curr_starship.location = destination

        # Builder string for a successful travel message
        message = f"{curr_starship.name} successfully traveled to {destination}!"

        # 25% chance the starship gets damaged during travel
        if random.random() < 0.25:
            curr_starship.damaged = True
            message += " However, during the journey, the starship sustained heavy damage and will need repairs."
        
        # Return travel summary
        return {
            "message": message,
            "location": curr_starship.location,
            "distance_traveled": distance,
            "remaining_range": curr_starship.effective_range,
            "starship": curr_starship
        }
    
    raise HTTPException(status_code=404, detail=f"Starship with ID {starship_id} not found.")

# Refuel starship by replenishing effective range back to maximum_range (PATCH request)
@router.patch("/{starship_id}/refuel")
async def refuel(starship_id: int):
    if starship_id in starship_database:
        curr_starship = starship_database[starship_id]
        curr_starship.effective_range = curr_starship.maximum_range
        return {
            "message": f"{curr_starship.name} has been refueled!",
            "effective_range": curr_starship.effective_range,
            "starship": curr_starship
        }
    raise HTTPException(status_code=404, detail=f"Starship with ID {starship_id} not found.")

# Collect research data from the planet the starship is currently located at (PATCH request)
@router.patch("/{starship_id}/research")
async def collect_research(starship_id: int):
    if starship_id in starship_database:
        curr_starship = starship_database[starship_id]
        
        # Find the planet at the starship's current location
        planet = None
        for p in planet_database.values():
            if p.name == curr_starship.location:
                planet = p
                break
        
        if planet is None:
            raise HTTPException(status_code=400, detail=f"No planet found at location '{curr_starship.location}'.")
        
        # Add research data to starship's stored research
        research_collected = planet.collectable_data
        curr_starship.stored_research += research_collected
        
        return {
            "message": f"{curr_starship.name} collected {research_collected} units of research data from {planet.name}!",
            "research_collected": research_collected,
            "total_stored_research": curr_starship.stored_research,
            "starship": curr_starship
        }
    
    raise HTTPException(status_code=404, detail=f"Starship with ID {starship_id} not found.")

# Upgrade starship with new specifications (PUT request)
@router.put("/{starship_id}/upgrade")
async def purchase_upgrades(starship_id: int, upgrade_spec: UpgradeModel):
    if starship_id in starship_database:
        curr_starship = starship_database[starship_id]

        # Check if starship has enough stored research for the upgrade
        if curr_starship.stored_research < upgrade_spec.research_cost:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient research data. Required: {upgrade_spec.research_cost}, Available: {curr_starship.stored_research}."
            )
        
        # Deduct research cost
        curr_starship.stored_research -= upgrade_spec.research_cost

        # Apply upgrade specifications
        curr_starship.crew_capacity += upgrade_spec.crew_capacity
        curr_starship.maximum_range += upgrade_spec.maximum_range
        curr_starship.effective_range = curr_starship.maximum_range  # Reset effective range to new maximum (i.e. Refuel)
        curr_starship.damaged = False  # Upgrading repairs any damage
        
        return {
            "message": f"{curr_starship.name} has been successfully upgraded and refueled!",
            "research_cost": upgrade_spec.research_cost,
            "remaining_research": curr_starship.stored_research,
            "starship": curr_starship
        }
    
    raise HTTPException(status_code=404, detail=f"Starship with ID {starship_id} not found.")

