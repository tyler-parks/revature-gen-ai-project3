# Imports
import hashlib
import json
#import spacy
from typing import Any
from langchain_chroma import Chroma
from langchain_ollama.embeddings import OllamaEmbeddings
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

# This service will help us init and interact with a ChromaDB vector database

PERSIST_DIRECTORY = "app/chroma_store"                  # Where the DM will be stored on disk
COLLECTION = "starship_data"                            # What kind of data we are storing
EMBEDDING = OllamaEmbeddings(model="nomic-embed-text")  # Embedding model to use

# The actual Chroma vector store object: Chroma Instance OR no value
vector_store: dict[str, Chroma] = {}                    # changed to a dict to hold multiple collections

"""
NOT NEEDED

# Init the ChromaDB vector store
def init_vector_store():
    global vector_store # defined above

    if vector_store is None:
        vector_store = Chroma(
            persist_directory=PERSIST_DIRECTORY,
            collection_name=COLLECTION,
            embedding_function=OllamaEmbeddings
            (
                model="nomic-embed-text"
            )
        )
"""

# Get an instance of the Chroma vector store (let's us interact with the DB instance)
def get_vector_store(collection:str = COLLECTION) -> Chroma:
    # Get or create the vector store instance
    if collection not in vector_store:
        vector_store[collection] = Chroma(
            persist_directory=PERSIST_DIRECTORY,
            collection_name=collection,
            embedding_function=EMBEDDING
        )
    return vector_store[collection]

# Ingest documents into the vector store (this is where the embeddings happen)
def ingest_items(items: list[dict[str, Any]], collection:str = COLLECTION) -> int:

    # access the vector store instance
    db_instance = get_vector_store(collection)

    # create Document objects from the input items
    docs = [
        Document(page_content=item["text"], metadata=item.get("metadata", {}))
        for item in items
    ]

    # get the ids for the items
    ids = [
        item["id"] 
        for item in items
    ]

    # add the documents
    db_instance.add_documents(docs, ids=ids)

    # return the number of items ingested
    return len(items), ids, collection

# A different ingestion function that ingests raw texts without metadata or ids
def ingest_text(text: str) -> int:

    # Clean the string
    text = text.strip()
    if not text:
        return 0

    # Chunk the raw text into smaller pieces (LangChain transformer)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=250,                         # size of each chunk
        chunk_overlap=25,                       # overlap between chunks
        separators=["\n\n", "\n", " ", ""]      # possible split points
    )

    # Get the chunks as list of strings so we can iterate over and reformat them
    chunks = splitter.split_text(text)

    # Call ingest items service after structuring the data
    items = []

    for i, chunk in enumerate(chunks):
        content_hash = hashlib.md5(chunk.encode("utf-8")).hexdigest()[:8]   # simple hash for unique id
        chunk_id = f"chunk_{content_hash}"                                  # unique chunk id

        items.append({
            "id": chunk_id,
            "text": chunk,
            "metadata": {
                "source": "raw_text_ingestion", 
                "chunk_index": i
            }
        })
    
    # Finally, send the new structured items to our original ingest_items function
    return ingest_items(items, collection="planetary_data")

# Search the vector store for similar items
def search(query: str, k: int = 10, collection:str = COLLECTION) -> list[dict[str, Any]]:

    # get instance of vector store
    db_instance = get_vector_store(collection)

    # save results of similarity search
    results = db_instance.similarity_search_with_relevance_scores(query, k=k)

    # return the results as a list of dicts
    return [
        {
            "name": result[0].id,
            "text": result[0].page_content,
            "metadata": result[0].metadata,
            "score": result[1]
        }
        for result in results
    ]

"""
# Function that uses NER to extract entities from text
def extract_entities(text: str) -> list[str]:
    ner_model = spacy.load("en_core_web_sm")    # Load a small English model
    doc = ner_model(text)                       # Process the text
    
    # Extract entity texts
    entities = [
        {"text": ent.text, "label": ent.label_}
        for ent in doc.ents
    ]

    return entities
"""