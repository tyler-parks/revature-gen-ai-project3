# Imports
from fastapi import APIRouter
from pydantic import BaseModel
from app.services.vectordb_service import ingest_items, ingest_text, search#, extract_entities
from typing import Any
from app.services.chain_service import get_general_chain

# Vector operations router
router = APIRouter(
    prefix="/vector-ops",
    tags=["vector-ops"]
)

# Pydantic model for document ingestion
class IngestObject(BaseModel):
    id: str
    text: str
    metadata: dict[str, Any] | None = None

# Pydantic model for raw text ingestion
class IngestTextRequest(BaseModel):
    text: str  

# Pydantic model for similarity search requests results
class SearchRequest(BaseModel):
    query: str = ""
    k: int = 3

chain = get_general_chain()

# Endpoint for json data ingestion
@router.post("/ingest-json")
async def ingest_json(items: list[IngestObject]):
    count, ids, collection = ingest_items([item.model_dump() for item in items])
    return {"ingested chunks: ": count, "chunk ids:": ids, "collection": collection}

# Endpoint for raw text ingestion
@router.post("/ingest-text")
async def ingest_raw_text(request: IngestTextRequest):
    count, ids, collection = ingest_text(request.text)
    return {"ingested chunks: ": count, "chunk ids:": ids, "collection": collection}

# Endpoint for similarity search
@router.post("/search-starships")
async def starship_similarity_search(request: SearchRequest):
    return search(request.query, request.k)

# Endpoint for LLM-powered responses that uses the "planetary_data" collection
@router.post("/search-voyages")
async def search_voyages(request: SearchRequest):
    result = search(request.query, request.k, collection="planetary_data")

    prompt = (
        f"Based on the following extracted travel plans, provide a concise "
        f"and relevant response to help the user with their query to the best of your ability. "
        f"If there is no relevant information, respond with 'No relevant information found. "
        f"Extracted Information: {result}"
        f"User Query: {request.query}"
    )

    # Invoke the general chain from chain_service with the constructed prompt
    return chain.invoke({"input": prompt})

"""
# Endpoint that uses NER to extract entities from text
@router.post("/ner-search-plans")
async def ner_search_plans(request: SearchRequest):

    result = search(request.query, request.k, collection="planetary_data")
    combined_text = " ".join([item["text"] for item in result])
    entities = extract_entities(combined_text)
    #return entities

    prompt = (
        f"Based on the following extracted entities from the evil plans,"
        f"{entities}\n"
        f"Answer the User's NER-related query with ONLY the data you see here"
        f"User Query: {request.query}"
    )

    return chain.invoke({"input":prompt})
"""