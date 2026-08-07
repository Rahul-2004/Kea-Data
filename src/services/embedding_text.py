from typing import Any

def build_embedding_text(db: str, schema: str, table: str, desc: dict[str, Any], metadata: dict[str, Any], rels: dict[str, Any] = None) -> str:
    """
    Builds a consistent, clean markdown document optimized for embedding and vector search.
    Includes a complete deterministic schema section followed by LLM semantic metadata.
    """
    if rels is None:
        rels = {}
        
    lines = [
        f"Database: {db}",
        f"Schema: {schema}",
        f"Table: {table}"
    ]
    
    if metadata.get("table_comments"):
        lines.append(f"Table Comment: {metadata['table_comments']}")
        
    lines.append("")
    lines.append("Columns:")
    
    for col in metadata.get("columns", []):
        col_name = col.get("column_name")
        data_type = col.get("data_type")
        col_comment = col.get("comment")
        line = f"- {col_name}: {data_type}"
        if col_comment:
            line += f" ({col_comment})"
        lines.append(line)
        
    pks = metadata.get("primary_keys", [])
    if pks:
        lines.append("")
        lines.append(f"Primary Key: {', '.join(pks)}")
        
    uks = metadata.get("unique_constraints", [])
    if uks:
        lines.append("")
        lines.append("Unique Constraints:")
        for uk in uks:
            lines.append(f"- {uk['name']}: {', '.join(uk['columns'])}")
            
    fks = metadata.get("foreign_keys", [])
    if fks:
        lines.append("")
        lines.append("Foreign Keys:")
        for fk in fks:
            lines.append(f"- {', '.join(fk['columns'])} -> {fk['target_schema']}.{fk['target_table']} ({', '.join(fk['target_columns'])})")
            
    incoming = rels.get("incoming", [])
    if incoming:
        lines.append("")
        lines.append("Incoming Relationships:")
        for inc in incoming:
            lines.append(f"- {inc['source_schema']}.{inc['source_table']} ({', '.join(inc['source_columns'])}) -> ({', '.join(inc['target_columns'])})")
            
    lines.extend([
        "",
        "LLM Semantic Purpose:",
        desc.get("purpose", ""),
        "",
        "LLM Semantic Relationships:"
    ])
    
    for fk in desc.get("declared_foreign_keys", []):
        lines.append(f"- {fk}")
        
    for ref in desc.get("tables_referencing_this", []):
        lines.append(f"- {ref} references this table")
        
    lines.extend([
        "",
        "LLM Example Questions:"
    ])
    
    for q in desc.get("example_natural_language_questions", []):
        lines.append(f"- {q}")
        
    return "\n".join(lines)
