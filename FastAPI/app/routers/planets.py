# Imports
import random
from fastapi import APIRouter, HTTPException
from app.models.planet_model import PlanetModel

# Set up this module as a FastAPI router for planets
router = APIRouter(
    prefix="/planets",
    tags=["planets"]
)

# Initial python map of planets in our solar system
# Distances are in Gigameters (million km)
planet_database = {
    1: PlanetModel(
        id=1,
        name="Mercury",
        description="The smallest planet and closest to the sun with extreme temperature variations",
        distance_from_sun=57.9,
        diameter=0.0048,
        moons=0,
        collectable_data=5
    ),
    2: PlanetModel(
        id=2,
        name="Venus",
        description="The hottest planet with a thick toxic atmosphere and retrograde rotation",
        distance_from_sun=108.2,
        diameter=0.0121,
        moons=0,
        collectable_data=15
    ),
    3: PlanetModel(
        id=3,
        name="Earth",
        description="Our home planet, the only known planet with life and liquid water on surface",
        distance_from_sun=149.6,
        diameter=0.0127,
        moons=1,
        collectable_data=1
    ),
    4: PlanetModel(
        id=4,
        name="Mars",
        description="The red planet known for its massive volcanoes and canyons",
        distance_from_sun=227.9,
        diameter=0.0068,
        moons=2,
        collectable_data=25
    ),
    5: PlanetModel(
        id=5,
        name="Jupiter",
        description="The largest planet with a Great Red Spot storm and strong magnetic field",
        distance_from_sun=778.5,
        diameter=0.1398,
        moons=95,
        collectable_data=50
    ),
    6: PlanetModel(
        id=6,
        name="Saturn",
        description="Famous for its spectacular ring system and beautiful appearance",
        distance_from_sun=1434.0,
        diameter=0.1165,
        moons=146,
        collectable_data=45
    ),
    7: PlanetModel(
        id=7,
        name="Uranus",
        description="An ice giant that rotates on its side with a faint ring system",
        distance_from_sun=2873.0,
        diameter=0.0507,
        moons=27,
        collectable_data=40
    ),
    8: PlanetModel(
        id=8,
        name="Neptune",
        description="The windiest planet with supersonic wind speeds and a deep blue color",
        distance_from_sun=4495.0,
        diameter=0.0492,
        moons=14,
        collectable_data=40
    )
}

# Get all planets (GET request)
@router.get("/")
async def get_all_planets():
    return planet_database

# Get a random planet (GET request)
@router.get("/random")
async def get_random_planet():
    return random.choice(list(planet_database.values()))

# Get a specific planet by ID (GET request)
@router.get("/{planet_id}")
async def get_planet(planet_id: int):
    if planet_id in planet_database:
        return planet_database[planet_id]
    raise HTTPException(status_code=404, detail=f"Planet with ID {planet_id} not found.")

# Create a new planet (POST request)
@router.post("/", status_code=201)
async def create_planet(planet: PlanetModel):
    # Check if a specific ID was provided
    if planet.id is not None:

        # Ensure the provided ID is not already assigned to another planet
        if planet.id in planet_database:
            raise HTTPException(
                status_code=400, 
                detail=f"Planet ID {planet.id} is already assigned to another planet. Please choose a different ID or omit the ID field for auto-assignment."
            )
        
    else:
        # Give the planet an auto-incremented ID
        planet.id = len(planet_database) + 1
    
    # Store the planet in the "DB"
    planet_database[planet.id] = planet
    
    return {
        "message": f"{planet.name} successfully added to the database!",
        "planet": planet
    }

# Update planet moons count (PATCH request)
@router.patch("/{planet_id}/update_moons/{new_count}")
async def update_moons(planet_id: int, new_count: int):
    if planet_id in planet_database:
        curr_planet = planet_database[planet_id]
        curr_planet.moons = new_count
        return {
            "message": f"{curr_planet.name} moon count successfully updated!",
            "moons": curr_planet.moons
        }
    raise HTTPException(status_code=404, detail=f"Planet with ID {planet_id} not found.")

# Delete a planet (DELETE request)
@router.delete("/{planet_id}")
async def delete_planet(planet_id: int):
    if planet_id in planet_database:
        deleted_planet = planet_database.pop(planet_id)
        return {
            "message": f"{deleted_planet.name} successfully deleted!",
            "planet": deleted_planet
        }
    raise HTTPException(status_code=404, detail=f"Planet with ID {planet_id} not found.")

# Add Pluto to the database (POST request)
@router.post("/reclassify-pluto", status_code=201)
async def reclassify_pluto():
    # Check if Pluto already exists
    for planet in planet_database.values():
        if planet.name.lower() == "pluto":
            raise HTTPException(
                status_code=400,
                detail="Pluto is already in the database!"
            )
    
    # Create Pluto with predefined data
    pluto = PlanetModel(
        id=len(planet_database) + 1,
        name="Pluto",
        description="A distant dwarf planet in the Kuiper belt, known for its heart-shaped surface feature and extreme distance from the sun.",
        distance_from_sun=5906.0,
        diameter=0.00237,
        moons=5,
        collectable_data=100
    )
    
    # Add Pluto to the database
    planet_database[pluto.id] = pluto
    
    return {
        "message": "Pluto has been successfully added to the database!",
        "planet": pluto
    }

