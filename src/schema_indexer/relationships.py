from typing import Any

def build_relationship_schema(all_tables_metadata: list[dict[str, Any]]) -> list[dict[str, Any]]:
    relationships = []
    
    for table_meta in all_tables_metadata:
        db = table_meta["database_name"]
        schema = table_meta["schema_name"]
        table = table_meta["table_name"]
        
        for fk in table_meta.get("foreign_keys", []):
            relationships.append({
                "source_database": db,
                "source_schema": schema,
                "source_table": table,
                "source_columns": fk["columns"],
                "target_database": db, # Assuming same DB for now
                "target_schema": fk["target_schema"],
                "target_table": fk["target_table"],
                "target_columns": fk["target_columns"],
                "relationship_type": "declared_foreign_key"
            })
            
    return relationships

def get_table_relationships(database: str, schema: str, table: str, all_relationships: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    outgoing = []
    incoming = []
    
    for rel in all_relationships:
        if rel["source_database"] == database and rel["source_schema"] == schema and rel["source_table"] == table:
            outgoing.append(rel)
        if rel["target_database"] == database and rel["target_schema"] == schema and rel["target_table"] == table:
            incoming.append(rel)
            
    return {
        "outgoing": outgoing,
        "incoming": incoming
    }
