# Imports
from typing import Annotated, Optional
from pydantic import BaseModel, Field

# Starship data model
class StarshipModel(BaseModel):
    # Unique identifier for the Starship
    id: Annotated[int, Field(gt=0)] = None

    # Starship name
    name: Annotated[str, Field(min_length=3, max_length=50)]
    
    # Starship description
    description: Annotated[str, Field(min_length=10, max_length=200)]

    # Number of crew members the starship can hold
    crew_capacity: Annotated[int, Field(ge=0)]

    # Effective range of the starship in millions of kilometers
    effective_range: Annotated[float, Field(ge=0)]
    
    # Maximum range of the starship in millions of kilometers
    maximum_range: Annotated[float, Field(ge=0)]

    # Captain of the starship
    captain: Annotated[str, Field(min_length=3, max_length=100)]

    # Physical integrity status of the starship
    # i.e. Does the starship need repair?
    damaged: bool = False

    # Current location of the starship
    location: Annotated[str, Field(min_length=3, max_length=100)] = "Earth"

    # Amount of research data stored on the starship
    stored_research: Annotated[int, Field(ge=0)] = 0

# Upgrade specification model for starship upgrades
class UpgradeModel(BaseModel):
    # New crew capacity after refit
    crew_capacity: Annotated[int, Field(ge=0)] = 10

    # New maximum range after refit
    maximum_range: Annotated[float, Field(ge=0)] = 100

    # Research cost for this refit
    research_cost: Annotated[int, Field(ge=0)] = 50