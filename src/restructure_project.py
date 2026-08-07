import os
import shutil
import re
from pathlib import Path

def main():
    src_dir = Path(r"C:\Users\Rahul\Desktop\Kea Data\src")

    # Define the new directories
    new_dirs = [
        "core",
        "database",
        "services",
        "indexer",
        "retrieval",
        "sql",
        "cli",
        "scripts"
    ]
    
    for d in new_dirs:
        (src_dir / d).mkdir(exist_ok=True)
        # Create __init__.py to make them modules
        (src_dir / d / "__init__.py").touch()

    # Move files
    moves = [
        ("app/config.py", "core/config.py"),
        ("model/database.py", "database/database.py"),
        ("model/embedding.py", "database/embedding.py"),
        ("schema_indexer/vector_store.py", "database/vector_store.py"),
        ("schema_indexer/llm.py", "services/llm.py"),
        ("schema_indexer/embedder.py", "services/embedder.py"),
        ("schema_indexer/embedding_text.py", "services/embedding_text.py"),
        ("schema_indexer/metadata.py", "indexer/metadata.py"),
        ("schema_indexer/relationships.py", "indexer/relationships.py"),
        ("schema_indexer/hashing.py", "indexer/hashing.py"),
        ("schema_indexer/storage.py", "indexer/storage.py"),
        ("schema_indexer/sync.py", "indexer/sync.py"),
        ("schema_indexer/prompt.md", "indexer/prompt.md"),
        ("schema_indexer/retrieval.py", "retrieval/retrieval.py"),
        ("schema_indexer/evaluate_retrieval.py", "retrieval/evaluate_retrieval.py"),
        ("schema_indexer/query.py", "retrieval/query.py"),
        ("schema_indexer/ask.py", "cli/ask.py"),
        ("schema_indexer/cli.py", "cli/index.py"),
        ("main.py", "cli/main.py"),
        ("build_schema_cache.py", "scripts/build_schema_cache.py"),
        ("refactor.py", "scripts/refactor.py"),
        ("test.py", "scripts/test.py"),
    ]

    for src, dst in moves:
        src_path = src_dir / src
        dst_path = src_dir / dst
        if src_path.exists():
            shutil.move(str(src_path), str(dst_path))

    # Move sql directory contents
    sql_src = src_dir / "schema_indexer" / "sql"
    sql_dst = src_dir / "sql"
    if sql_src.exists():
        for item in sql_src.iterdir():
            shutil.move(str(item), str(sql_dst / item.name))

    # Clean up old empty directories
    for old_dir in ["app", "model", "schema_indexer/sql", "schema_indexer"]:
        d = src_dir / old_dir
        if d.exists() and not any(d.iterdir()):
            d.rmdir()
        elif d.exists():
            try:
                # schema_indexer might have __pycache__ left
                shutil.rmtree(str(d))
            except Exception as e:
                print(f"Failed to remove {old_dir}: {e}")

    # Regex replacements
    replacements = {
        r'\bapp\.config\b': 'core.config',
        r'\bmodel\.database\b': 'database.database',
        r'\bmodel\.embedding\b': 'database.embedding',
        r'\bschema_indexer\.vector_store\b': 'database.vector_store',
        r'\bschema_indexer\.llm\b': 'services.llm',
        r'\bschema_indexer\.embedder\b': 'services.embedder',
        r'\bschema_indexer\.embedding_text\b': 'services.embedding_text',
        r'\bschema_indexer\.metadata\b': 'indexer.metadata',
        r'\bschema_indexer\.relationships\b': 'indexer.relationships',
        r'\bschema_indexer\.hashing\b': 'indexer.hashing',
        r'\bschema_indexer\.storage\b': 'indexer.storage',
        r'\bschema_indexer\.sync\b': 'indexer.sync',
        r'\bschema_indexer\.retrieval\b': 'retrieval.retrieval',
        r'\bschema_indexer\.evaluate_retrieval\b': 'retrieval.evaluate_retrieval',
        r'\bschema_indexer\.query\b': 'retrieval.query',
        r'\bschema_indexer\.ask\b': 'cli.ask',
        r'\bschema_indexer\.cli\b': 'cli.index',
        r'\bschema_indexer\.sql\b': 'sql',
    }

    # Apply regex replacements to all .py files in src directory recursively
    for root, dirs, files in os.walk(str(src_dir)):
        for file in files:
            if file.endswith(".py"):
                file_path = Path(root) / file
                
                # skip this script itself
                if file_path.name == "restructure_project.py":
                    continue
                    
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                new_content = content
                for pattern, repl in replacements.items():
                    new_content = re.sub(pattern, repl, new_content)
                
                if new_content != content:
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(new_content)
                    print(f"Updated imports in {file_path.relative_to(src_dir)}")

if __name__ == "__main__":
    main()
