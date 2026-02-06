from app.services.db_connection import Base
from sqlalchemy import Column, Integer, String
from pydantic import BaseModel

class PlanetDBModel(Base):
    __tablename__ = "planets"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=False)
    distance_from_sun_in_gigameters = Column(Integer, nullable=False)
    diameter_in_gigameters = Column(Integer, nullable=False)
    mass_relative_to_earth = Column(Integer, nullable=False)
    moons = Column(Integer, nullable=False)
    collectable_data = Column(Integer, nullable=False)

class CreatePlanetModel(BaseModel):
    name: str
    description: str
    distance_from_sun_in_gigameters: int
    diameter_in_gigameters: int
    mass_relative_to_earth: int 
    moons: int 
    collectable_data: int

class ReadPlanetModel(BaseModel):
    id: int
    name: str
    description: str
    distance_from_sun_in_gigameters: int
    diameter_in_gigameters: int
    mass_relative_to_earth: int 
    moons: int 
    collectable_data: int