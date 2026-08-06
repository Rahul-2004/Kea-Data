import psycopg
from psycopg.rows import dict_row
from typing import Any

def extract_metadata(database_url: str, database_name: str, allowed_schemas: list[str]) -> list[dict[str, Any]]:
    tables_meta = []
    
    with psycopg.connect(database_url, row_factory=dict_row) as conn:
        # 1. Get Tables
        schemas_placeholder = ", ".join(["%s"] * len(allowed_schemas))
        tables_query = f"""
            SELECT table_schema, table_name 
            FROM information_schema.tables 
            WHERE table_type = 'BASE TABLE' 
              AND table_schema IN ({schemas_placeholder})
        """
        tables = conn.execute(tables_query, allowed_schemas).fetchall()
        
        # 2. Get Table Comments
        table_comments_query = """
            SELECT nspname AS schema, relname AS table, obj_description(c.oid, 'pg_class') AS comment
            FROM pg_class c
            JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE relkind = 'r'
        """
        raw_table_comments = conn.execute(table_comments_query).fetchall()
        t_comments = {f"{r['schema']}.{r['table']}": r['comment'] for r in raw_table_comments if r['comment']}
        
        # 3. Get Columns
        columns_query = f"""
            SELECT table_schema, table_name, column_name, data_type, is_nullable, column_default
            FROM information_schema.columns
            WHERE table_schema IN ({schemas_placeholder})
            ORDER BY ordinal_position
        """
        raw_columns = conn.execute(columns_query, allowed_schemas).fetchall()
        cols_by_table = {}
        for c in raw_columns:
            key = f"{c['table_schema']}.{c['table_name']}"
            cols_by_table.setdefault(key, []).append({
                "column_name": c["column_name"],
                "data_type": c["data_type"],
                "is_nullable": c["is_nullable"] == "YES",
                "default": c["column_default"]
            })
            
        # 4. Get Column Comments
        col_comments_query = """
            SELECT n.nspname AS schema, c.relname AS table, a.attname AS column, col_description(a.attrelid, a.attnum) AS comment
            FROM pg_attribute a
            JOIN pg_class c ON a.attrelid = c.oid
            JOIN pg_namespace n ON c.relnamespace = n.oid
            WHERE a.attnum > 0 AND NOT a.attisdropped
        """
        raw_col_comments = conn.execute(col_comments_query).fetchall()
        c_comments = {}
        for r in raw_col_comments:
            if r['comment']:
                c_comments[f"{r['schema']}.{r['table']}.{r['column']}"] = r['comment']
                
        # 5. Get Keys (Primary, Unique, Foreign)
        keys_query = """
            SELECT
                c.conname AS constraint_name,
                c.contype AS type,
                ns.nspname AS schema,
                cl.relname AS table_name,
                ARRAY(
                    SELECT a.attname 
                    FROM unnest(c.conkey) WITH ORDINALITY AS u(attnum, ord)
                    JOIN pg_attribute a ON a.attrelid = cl.oid AND a.attnum = u.attnum
                    ORDER BY u.ord
                ) AS columns,
                fns.nspname AS target_schema,
                fcl.relname AS target_table,
                ARRAY(
                    SELECT a.attname 
                    FROM unnest(c.confkey) WITH ORDINALITY AS u(attnum, ord)
                    JOIN pg_attribute a ON a.attrelid = fcl.oid AND a.attnum = u.attnum
                    ORDER BY u.ord
                ) AS target_columns
            FROM pg_constraint c
            JOIN pg_class cl ON c.conrelid = cl.oid
            JOIN pg_namespace ns ON cl.relnamespace = ns.oid
            LEFT JOIN pg_class fcl ON c.confrelid = fcl.oid
            LEFT JOIN pg_namespace fns ON fcl.relnamespace = fns.oid
            WHERE c.contype IN ('p', 'u', 'f')
        """
        raw_keys = conn.execute(keys_query).fetchall()
        
        # 6. Get Indexes
        indexes_query = """
            SELECT
                ns.nspname AS schema,
                t.relname AS table_name,
                i.relname AS index_name,
                ARRAY(
                    SELECT a.attname
                    FROM unnest(ix.indkey) WITH ORDINALITY AS u(attnum, ord)
                    JOIN pg_attribute a ON a.attrelid = t.oid AND a.attnum = u.attnum
                    ORDER BY u.ord
                ) AS columns,
                ix.indisunique AS is_unique
            FROM pg_index ix
            JOIN pg_class i ON i.oid = ix.indexrelid
            JOIN pg_class t ON t.oid = ix.indrelid
            JOIN pg_namespace ns ON t.relnamespace = ns.oid
            WHERE t.relkind = 'r'
        """
        raw_indexes = conn.execute(indexes_query).fetchall()

        # Assemble
        for t in tables:
            schema = t["table_schema"]
            table = t["table_name"]
            key = f"{schema}.{table}"
            
            # Attach column comments
            cols = cols_by_table.get(key, [])
            for c in cols:
                c["comment"] = c_comments.get(f"{key}.{c['column_name']}", None)
                
            # Filter keys for this table
            table_keys = [k for k in raw_keys if k["schema"] == schema and k["table_name"] == table]
            pks = [k for k in table_keys if k["type"] == 'p']
            uks = [k for k in table_keys if k["type"] == 'u']
            fks = [k for k in table_keys if k["type"] == 'f']
            
            # Filter indexes
            idxs = [i for i in raw_indexes if i["schema"] == schema and i["table_name"] == table]
            
            tables_meta.append({
                "database_name": database_name,
                "schema_name": schema,
                "table_name": table,
                "table_comments": t_comments.get(key, None),
                "columns": cols,
                "primary_keys": pks[0]["columns"] if pks else [],
                "unique_constraints": [{"name": u["constraint_name"], "columns": u["columns"]} for u in uks],
                "foreign_keys": fks,
                "indexes": [{"name": i["index_name"], "columns": i["columns"], "is_unique": i["is_unique"]} for i in idxs]
            })
            
    return tables_meta
