import argparse
import logging
import urllib.parse
from pathlib import Path
import sys

from schema_indexer.metadata import extract_metadata
from schema_indexer.relationships import build_relationship_schema, get_table_relationships
from schema_indexer.hashing import generate_schema_hash
from schema_indexer.storage import save_table_data, load_table_data, save_relationships
from schema_indexer.llm import MistralProvider
from app.config import get_settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def process_database(db_config: dict, output_dir: Path, llm: MistralProvider, prompt_template: str):
    db_name = db_config["name"]
    db_url = db_config["url"]
    schemas = db_config["schemas"]
    
    logger.info(f"Extracting metadata for database: {db_name} (Schemas: {schemas})")
    try:
        tables_meta = extract_metadata(db_url, db_name, schemas)
    except Exception as e:
        logger.error(f"Failed to extract metadata for database {db_name}: {e}")
        return
        
    logger.info(f"Extracted {len(tables_meta)} tables. Building relationship graph...")
    relationships = build_relationship_schema(tables_meta)
    
    # Save the global relationship schema
    save_relationships(output_dir, relationships)
    
    for table_meta in tables_meta:
        schema_name = table_meta["schema_name"]
        table_name = table_meta["table_name"]
        full_name = f"{db_name}.{schema_name}.{table_name}"
        
        logger.info(f"Processing table: {full_name}")
        
        try:
            # 1. Isolate table relationships
            table_rels = get_table_relationships(db_name, schema_name, table_name, relationships)
            
            # 2. Generate Hash
            current_hash = generate_schema_hash(table_meta, table_rels)
            
            # 3. Check Cache
            cached_data = load_table_data(output_dir, db_name, schema_name, table_name)
            
            if cached_data and cached_data.get("schema_hash") == current_hash:
                logger.info(f"  -> Cache hit (hash matches). Skipping LLM generation.")
                continue
                
            # 4. Prepare for LLM
            # Remove raw foreign keys from metadata since relationships covers it comprehensively
            meta_for_llm = table_meta.copy()
            meta_for_llm.pop("foreign_keys", None)
            
            llm_input = {
                "metadata": meta_for_llm,
                "relationships": table_rels
            }
            
            # 5. Call LLM
            logger.info(f"  -> Cache miss or hash changed. Generating description via LLM...")
            description = llm.generate_table_description(prompt_template, llm_input)
            
            # 6. Save Data
            final_data = {
                "database": db_name,
                "schema": schema_name,
                "table": table_name,
                "schema_hash": current_hash,
                "metadata": table_meta,
                "relationships": table_rels,
                "description": description
            }
            
            save_table_data(output_dir, db_name, schema_name, table_name, final_data)
            logger.info(f"  -> Saved {full_name} successfully.")
            
        except Exception as e:
            logger.error(f"  -> Failed to process table {full_name}: {e}")
            # Continue to next table instead of halting
            continue

def main():
    parser = argparse.ArgumentParser(description="Database Schema Indexer")
    parser.add_argument("--output", type=Path, default=Path("output"), help="Path to output directory")
    args = parser.parse_args()
    
    # Load from app.config
    settings = get_settings()
    
    prompt_file = Path(__file__).parent / "prompt.md"
    if not prompt_file.exists():
        logger.error(f"Prompt file not found: {prompt_file}")
        sys.exit(1)
        
    prompt_template = prompt_file.read_text(encoding="utf-8")
    
    if not settings.mistral_api_key:
        logger.error("mistral_api_key is required in your .env file or Settings")
        sys.exit(1)
        
    llm = MistralProvider(
        api_key=settings.mistral_api_key.get_secret_value(),
        model=settings.mistral_model
    )
    
    # Extract the database name from the database_url (e.g., kea_data)
    parsed_url = urllib.parse.urlparse(settings.database_url)
    db_name = parsed_url.path.lstrip('/') or "default_db"
    
    db_config = {
        "name": db_name,
        "url": settings.database_url,
        "schemas": list(settings.allowed_schemas)
    }
    
    process_database(db_config, args.output, llm, prompt_template)
        
    logger.info("Indexing complete.")

if __name__ == "__main__":
    main()
