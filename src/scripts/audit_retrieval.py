from core.config import Settings
from app.database import Database
from retrieval.retrieval import SchemaRetriever, SchemaCatalog
from sql.context import SchemaContextBuilder, StaticSampleValueProvider
from sql.planner import LogicalPlanner
import chromadb
from pathlib import Path
import os
import json

os.environ["OPENAI_API_KEY"] = "sk-mock"

def run():
    root = Path(r"C:\Users\Rahul\Desktop\Kea Data\src")
    output_dir = root / "output"
    
    chroma_client = chromadb.PersistentClient(path=str(output_dir / "chroma_db"))
    collection = chroma_client.get_collection("table_schemas")
    catalog = SchemaCatalog.load(output_dir)
    retriever = SchemaRetriever(collection, catalog)
    
    question = "How many non-cancelled orders were placed through each sales channel, what was the average basket value, and exclude orders that did not eventually have a successful payment?"
    
    print("1. RETRIEVAL")
    retrieval = retriever.retrieve(question)
    print("Dataset:", retrieval.dataset)
    for table in retrieval.tables:
        print("Table:", table.table_id)
        
    print("\n2. CONTEXT")
    builder = SchemaContextBuilder(output_dir)
    context = builder.build(question, retrieval)
    print("Tables in context:", [t.table_id for t in context.tables])
    
    # We won't actually call the LLM because we don't have a real API key in the script,
    # but I can see retrieval and context which is enough for the first half of the audit.
    
if __name__ == '__main__':
    run()
