import argparse
import json
import logging
from pathlib import Path
import sys

from core.config import get_settings
from database.vector_store import get_collection
from services.embedding_text import build_embedding_text
from indexer.hashing import generate_embedding_hash

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def get_flattened_relationships(relationships: dict) -> tuple[list[str], list[str]]:
    """Extracts simple lists of target table IDs for ChromaDB scalar metadata filtering."""
    outgoing = []
    for rel in relationships.get("outgoing", []):
        outgoing.append(f"{rel['target_database']}.{rel['target_schema']}.{rel['target_table']}")
        
    incoming = []
    for rel in relationships.get("incoming", []):
        incoming.append(f"{rel['source_database']}.{rel['source_schema']}.{rel['source_table']}")
        
    return list(set(outgoing)), list(set(incoming))

def main():
    parser = argparse.ArgumentParser(description="ChromaDB Schema Sync")
    parser.add_argument("--input", type=Path, default=Path("output"), help="Path to output directory")
    args = parser.parse_args()
    
    settings = get_settings()
    if not settings.mistral_api_key:
        logger.error("mistral_api_key is required in your .env file or Settings")
        sys.exit(1)
        
    api_key = settings.mistral_api_key.get_secret_value()
    
    chroma_path = args.input / "chroma_db"
    collection = get_collection(chroma_path, api_key)
    
    tables_dir = args.input / "tables"
    if not tables_dir.exists():
        logger.error(f"Tables directory not found: {tables_dir}")
        sys.exit(1)
        
    # 1. Fetch current state from Chroma to check hashes and track deletions
    logger.info("Fetching existing ChromaDB state...")
    existing_data = collection.get(include=["metadatas"])
    existing_hashes = {
        id_: meta.get("embedding_hash") 
        for id_, meta in zip(existing_data["ids"], existing_data["metadatas"] or [])
    }
    
    documents_to_upsert = []
    metadatas_to_upsert = []
    ids_to_upsert = []
    processed_ids = set()
    
    logger.info("Scanning for table definitions...")
    for table_file in tables_dir.rglob("*.json"):
        try:
            with open(table_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                
            db = data["database"]
            schema = data["schema"]
            table = data["table"]
            desc = data.get("description")
            rels = data.get("relationships", {})
            schema_hash = data.get("schema_hash", "")
            
            if not desc:
                continue
                
            record_id = f"{db}.{schema}.{table}"
            processed_ids.add(record_id)
            
            # 2. Build text and embedding hash
            text_content = build_embedding_text(db, schema, table, desc, data.get("metadata", {}), rels)
            embed_hash = generate_embedding_hash(text_content, "mistral-embed")
            
            # 3. Check if we can skip
            if existing_hashes.get(record_id) == embed_hash:
                logger.debug(f"Skipping {record_id}, unchanged.")
                continue
                
            # 4. Prepare Metadata (scalar and list of strings only)
            outgoing, incoming = get_flattened_relationships(rels)
            metadata = {
                "database": db,
                "schema": schema,
                "table": table,
                "table_id": record_id,
                "schema_hash": schema_hash,
                "embedding_hash": embed_hash,
                "source_file": str(table_file.as_posix()),
            }
            # ChromaDB supports filtering by list items in recent versions
            if outgoing:
                metadata["outgoing_tables"] = ",".join(outgoing)
            if incoming:
                metadata["incoming_tables"] = ",".join(incoming)
            
            documents_to_upsert.append(text_content)
            metadatas_to_upsert.append(metadata)
            ids_to_upsert.append(record_id)
            
        except Exception as e:
            logger.error(f"Failed to process {table_file}: {e}")
            
    # 5. Execute Upserts
    if documents_to_upsert:
        logger.info(f"Found {len(documents_to_upsert)} new or modified tables. Upserting to ChromaDB...")
        collection.upsert(
            documents=documents_to_upsert,
            metadatas=metadatas_to_upsert,
            ids=ids_to_upsert
        )
        logger.info("Upsert complete.")
    else:
        logger.info("No tables needed updating in ChromaDB.")

    # 6. Execute Deletions for stale tables
    stale_ids = set(existing_data["ids"]) - processed_ids
    if stale_ids:
        logger.info(f"Removing {len(stale_ids)} deleted tables from ChromaDB...")
        collection.delete(ids=list(stale_ids))
        logger.info("Deletion complete.")
        
    logger.info("Sync finished successfully!")

if __name__ == "__main__":
    main()
