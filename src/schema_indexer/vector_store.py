import chromadb
from schema_indexer.embedder import MistralEmbeddingFunction
from pathlib import Path
import os

def get_collection(db_path: Path, api_key: str, collection_name: str = "schema_index", embedding_function=None):
    """
    Initializes a persistent ChromaDB client using the built-in MistralEmbeddingFunction,
    and explicitly sets the distance metric to cosine.
    """
    client = chromadb.PersistentClient(path=str(db_path))
    
    # Use our custom embedding function since Chroma's built-in one is broken for mistralai>=1.0
    embed_fn = embedding_function or MistralEmbeddingFunction(api_key=api_key)
    
    # Ensure cosine distance is explicitly used if creating a new collection
    try:
        collection = client.get_collection(name=collection_name, embedding_function=embed_fn)
    except Exception:
        collection = client.create_collection(
            name=collection_name, 
            embedding_function=embed_fn,
            metadata={"hnsw:space": "cosine"}
        )
        
    return collection
