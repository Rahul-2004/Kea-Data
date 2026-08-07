import json
from pathlib import Path
from typing import Any
from mistralai import Mistral

from core.config import Settings
from database.database import Database

CACHE_FILE = Path("schema_cache.json")
PROMPT_FILE = Path("prompt.md")

def load_cache() -> dict[str, Any]:
    if CACHE_FILE.exists():
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_cache(cache: dict[str, Any]) -> None:
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2)

def generate_description(mistral_client: Mistral, prompt_template: str, schema_name: str, table_name: str, metadata: dict) -> str:
    print(f"Generating description for {schema_name}.{table_name} via LLM...")
    prompt = prompt_template.format(
        database_name="kea_data",
        table_name=f"{schema_name}.{table_name}",
        table_metadata_json=json.dumps(metadata, indent=2)
    )
    
    response = mistral_client.chat.complete(
        model="mistral-large-latest", # Or codestral-2508 depending on preference
        messages=[
            {"role": "system", "content": "You are a database documentation expert."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content

def main():
    settings = Settings()
    db = Database(settings)
    
    # Initialize Mistral client
    if not settings.mistral_api_key:
        print("Error: mistral_api_key not found in Settings.")
        return
        
    mistral = Mistral(api_key=settings.mistral_api_key.get_secret_value())
    
    # Load Prompt and Cache
    prompt_template = PROMPT_FILE.read_text(encoding="utf-8")
    cache = load_cache()
    
    # Process tables
    tables = db.list_tables()
    
    for table_info in tables:
        schema = table_info['table_schema']
        table = table_info['table_name']
        
        # Only process allowed schemas if configured
        if schema not in settings.allowed_schemas:
            continue
            
        full_table_name = f"{schema}.{table}"
        print(f"Processing: {full_table_name}")
        
        # 1. Deterministic Metadata Extraction
        columns = db.list_columns(schema, table)
        constraints = db.get_constraints(schema, table)
        comments = db.get_comments(schema, table)
        
        primary_keys = [c["column_name"] for c in constraints if c["constraint_type"] == 'p']
        
        # Format Foreign Keys deterministically
        foreign_keys = []
        for c in constraints:
            if c["constraint_type"] == 'f':
                foreign_keys.append({
                    "column": c["column_name"],
                    "target_table": c["target_table"],
                    "target_column": c["target_column"],
                    "type": "declared"
                })
                
        # Structure the metadata
        deterministic_metadata = {
            "schema": schema,
            "table": table,
            "columns": columns,
            "primary_keys": primary_keys,
            "foreign_keys": foreign_keys,
            "comments": comments
        }
        
        # 2. Check Cache
        if full_table_name not in cache:
            cache[full_table_name] = {}
            
        # Update the deterministic part of the cache regardless (it might have changed)
        cache[full_table_name]["metadata"] = deterministic_metadata
        
        # 3. Conditionally Generate LLM Description
        if "description" not in cache[full_table_name] or not cache[full_table_name]["description"]:
            description = generate_description(mistral, prompt_template, schema, table, deterministic_metadata)
            cache[full_table_name]["description"] = description
            # Save incrementally so we don't lose data if it crashes
            save_cache(cache)
        else:
            print(f"  -> Description already exists in cache, skipping LLM generation.")

    # Final save
    save_cache(cache)
    print("Done! All schemas processed and cached.")

if __name__ == "__main__":
    main()
