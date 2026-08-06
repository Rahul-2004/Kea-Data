from typing import Any

def build_embedding_text(db: str, schema: str, table: str, desc: dict[str, Any]) -> str:
    """
    Builds a consistent, clean markdown document optimized for embedding and vector search.
    Strips away low-level database noise (indexes, defaults) and focuses strictly on semantics.
    """
    lines = [
        f"Database: {db}",
        f"Schema: {schema}",
        f"Table: {table}",
        "",
        "Purpose:",
        desc.get("purpose", ""),
        "",
        "Important columns:"
    ]
    
    for col in desc.get("important_columns", []):
        lines.append(f"- {col}")
        
    lines.extend([
        "",
        "Relationships:"
    ])
    
    for fk in desc.get("declared_foreign_keys", []):
        lines.append(f"- {fk}")
        
    for ref in desc.get("tables_referencing_this", []):
        lines.append(f"- {ref} references this table")
        
    lines.extend([
        "",
        "Example questions:"
    ])
    
    for q in desc.get("example_natural_language_questions", []):
        lines.append(f"- {q}")
        
    return "\n".join(lines)
