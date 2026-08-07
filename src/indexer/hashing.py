import hashlib
import json
from typing import Any

def generate_schema_hash(metadata: dict[str, Any], relationships: dict[str, Any]) -> str:
    """
    Generates a deterministic hash for a table based on its metadata and relationships.
    If any column, comment, or foreign key changes, the hash changes.
    """
    stable_dict = {
        "metadata": metadata,
        "relationships": relationships
    }
    stable_json = json.dumps(stable_dict, sort_keys=True)
    return hashlib.sha256(stable_json.encode("utf-8")).hexdigest()

def generate_embedding_hash(text: str, model_name: str) -> str:
    """
    Generates a hash of the raw text and the model used, ensuring that if the 
    description is edited or the model changes, the embedding is regenerated.
    """
    content = f"{text}_{model_name}"
    return hashlib.sha256(content.encode("utf-8")).hexdigest()
