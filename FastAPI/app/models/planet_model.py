# Imports
from typing import Annotated, Optional
from pydantic import BaseModel, Field

# Planet data model
class PlanetModel(BaseModel):
    # Unique identifier for the planet
    id: Annotated[int, Field(gt=0)] = None

    # Planet name
    name: Annotated[str, Field(min_length=3, max_length=50)]
    
    # Planet description
    description: Annotated[str, Field(min_length=10, max_length=200)]

    # Distance from sun in millions of kilometers
    distance_from_sun: Annotated[float, Field(gt=0)]

    # Diameter in millions of kilometers
    diameter: Annotated[float, Field(gt=0)]

    # Number of moons
    moons: Annotated[int, Field(ge=0)]

    # Collectable research data that can be acquired from this planet on each "research" action
    collectable_data: Annotated[int, Field(ge=0)] = 0
