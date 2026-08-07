from core.config import Settings
from database.database import Database

db = Database(Settings())
    
    # 2. Loop over all tables
for table_info in db.list_tables():
    schema = table_info['table_schema']
    table = table_info['table_name']
        
    print(f"\nTable: {schema}.{table}")
        
        # 3. Print the columns for each table
    columns = db.list_columns(schema, table)
    for col in columns:
        print(f"  - {col['column_name']} ({col['data_type']})")