# Imports
from fastapi import APIRouter

from langchain_community.document_loaders import TextLoader, CSVLoader

from pydantic import BaseModel

from app.services.chain_service import get_general_chain, get_memory_chain, get_sequential_chain, get_pluto_filter_chain
from app.models.planet_model import PlanetModel
from app.models.starship_model import StarshipModel

from langchain_core.output_parsers import PydanticOutputParser

# Typical Router setup
router = APIRouter(
    prefix="/chat",
    tags=["chat"]
)

# I am going to make a model here for simplicity, we do not need to import it around
# I will skip making a dedicated model.py file
class ChatInputModel(BaseModel):
    input:str

# Small model to help format responses into Pydantic Lists
class StarshipListModel(BaseModel):
    starships: list[StarshipModel]

# Import the chain-creation functions from the chain service here:
general_chain = get_general_chain()
memory_chain = get_memory_chain()
sequential_chain = get_sequential_chain()
transform_chain = get_pluto_filter_chain()

# Generic chatbot-like endpoint
#@router.[WHATEVER VERB]([PATH])
@router.post("/")
async def single_query_chat_with_first_mate(chat:ChatInputModel):
    return general_chain.invoke({"input":chat.input})

# Endpoint that summerizes a text file from /app/files_to_load
@router.get("/plan-summary")
async def summarize_travel_plan():
    # Load in the text file
    loader = TextLoader("app/files_to_load/travel_plans.txt")

    # return the list of langchain Document objects
    docs = loader.load()

    # Extract the text from the documents
    corpus = docs[0].page_content

    # Invoke the LLM and append another small prompt to summarize the plan
    return general_chain.invoke(
        {
            "input": f"Summarize the following travel plan in four sentences."
                     f"{corpus}"
        }
    )

# Document loading example
# Endpoint that lets a user ask questions about a csv file
@router.post("/data-analysis")
async def analyze_planetary_data(chat:ChatInputModel):

    # Load in .csv file
    loader = CSVLoader("app/files_to_load/planets.csv")
    docs = loader.load()

    # Convert documents to a single string (CSV format)
    planet_data_csv = "\n".join(doc.page_content for doc in docs)

    # Invoke the LLM and append another small prompt to analyze the data
    return general_chain.invoke(
        {
            "input": f"Answer the following query: "
                     f"{chat.input} "
                     f"Based ONLY on the provided planetary data: "
                     f"{planet_data_csv} "
        }
    ).content

# Output Parser Example
# Endpoint that sends item recs based on our Pydantic ItemModel
@router.get("/recommendations")
async def get_recommended_starships(amount: int = 1):

    # Define prompt here, instead of in invocation (optional, we do not have to do it this way)
    rec_prompt = f"""
        "You are the First Officer, the captain’s trusted right-hand and chief advisor, responsible for translating command intent into precise action. "
        Recommend {amount} starship(s) to use in our voyage across the Solar System!

        Format each starship into a JSON object called "starships", so I can parse into Pydantic.

        Here's the Pydantic Model to base the JSON objects on:
        {{  
            "starships": [
                {{
                    "id": int (greater than 0),
                    "name": str (3-50 characters),
                    "description": str (10-200 characters),
                    "crew_capacity": int (greater than 0),
                    "effective_range": float (greater than or equal to 0),
                    "maximum_range": float (greater than or equal to 0),
                    "captain": str (3-100 characters),
                    "damaged": bool,
                    "location": str (3-100 characters),
                    "stored_research": int (greater than 0)
                }},
                ...
            ]
        }}
        Return ONLY the JSON, no extra text.
    """

    # Pydantic has its own output parser in LangChain
    parser = PydanticOutputParser(pydantic_object=StarshipListModel)

    # We will save the response
    response = general_chain.invoke({"input": rec_prompt})

    # Finally, parse the response text into our Pydantic model and return it
    return parser.parse(response.content).starships

@router.post("/memory-chat")
async def first_mate_memory_chat(chat:ChatInputModel):
    return memory_chain.invoke({"input":chat.input})

@router.post("/thruster-engineer-chat")
async def first_mate_and_thruster_engineer_argument(chat:ChatInputModel):
    return sequential_chain.invoke({"input":chat.input})

# Using our transform chain example
@router.post("/pluto-filtered-chat")
async def pluto_filtered_chat(chat:ChatInputModel):
    return transform_chain.invoke({"input":chat.input})