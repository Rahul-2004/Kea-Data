import json
from pathlib import Path
from typing import Any

def save_table_data(output_dir: Path, database: str, schema: str, table: str, data: dict[str, Any]) -> None:
    table_dir = output_dir / "tables" / database / schema
    table_dir.mkdir(parents=True, exist_ok=True)
    file_path = table_dir / f"{table}.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def load_table_data(output_dir: Path, database: str, schema: str, table: str) -> dict[str, Any] | None:
    file_path = output_dir / "tables" / database / schema / f"{table}.json"
    if file_path.exists():
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

def save_relationships(output_dir: Path, relationships: list[dict[str, Any]]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    file_path = output_dir / "relationships.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(relationships, f, indent=2)
