from fastapi import APIRouter, Depends, HTTPException
from app.models.planet_db_model import CreatePlanetModel, PlanetDBModel
from app.services.db_connection import get_db
from sqlalchemy.orm import Session
from app.services.chain_service import get_general_chain

router = APIRouter(
    prefix="/sql",
    tags=["sql"]
)

@router.post("/")
async def create_planet(incoming_planet: CreatePlanetModel, db: Session = Depends(get_db)):
    planet = PlanetDBModel(**incoming_planet.model_dump())
    db.add(planet)
    db.commit()
    db.refresh(planet)

    return planet

@router.get("/")
async def get_all_planets(db: Session = Depends(get_db)):
    return db.query(PlanetDBModel).all()

@router.delete("/")
async def delete_planet(planet_name: str, db: Session = Depends(get_db)):
    planet = db.query(PlanetDBModel).filter(PlanetDBModel.name == planet_name).first()

    if not planet:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(planet)
    db.commit()

    return {
        "message": "Planet successfully deleted",
        "deleted_planet": planet_name
    }

# RAG - get all users, ask LLM a question about them
# (I'll just hardcode a "tell me about the usernames" prompt)
@router.get("/rag/planet-names")
async def planet_names_chat(db: Session = Depends(get_db)):

    planets = db.query(PlanetDBModel).all() # rewrote get all users... lol

    # get all the username as a list of strings
    planet_names = [planet.name for planet in planets]

    # use the general chain from back in week 2
    chain = get_general_chain()

    # invoke the chain with a prompt - this is RAG (Retrieval Augmented Generation).
    response = chain.invoke({
        "input": f"""Here's a list of planet names {planet_names}
    Comment on each planet's name using ONLY the provided names. 
    Don't specify anything other than the names and your comments"""
    })

    return {"response": response, "usernames":planet_names}