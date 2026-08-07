You are a database documentation expert.

Generate a comprehensive semantic description of one database table using only the deterministic schema metadata provided.

The description will be embedded and used by an AI Text-to-SQL system to identify which tables and columns are relevant to natural-language questions.

## Strict rules

1. Use only tables, columns, constraints, comments, and relationships explicitly present in the supplied schema metadata.
2. Never invent or rename columns.
3. Never invent table names.
4. Never invent foreign-key relationships.
5. Only describe verified foreign-key relationships supplied in the metadata.
6. Do not infer business rules, authoritative statuses, formulas, or calculations unless explicitly supported by metadata or comments.
7. If the table’s purpose is uncertain, state that clearly.
8. Include every column from the supplied metadata in the `All columns` section.
9. Preserve column names exactly as supplied.
10. Do not omit a column merely because it appears unimportant.
11. When selecting important columns, prioritize:

    * Primary keys
    * Foreign keys
    * Business dimensions such as brand, category, channel, status, region, type, or department
    * Numeric measures such as amount, quantity, price, cost, balance, score, weight, or capacity
    * Date and timestamp columns
    * Columns likely to be used for filtering, grouping, joining, aggregation, or ranking
12. Example questions must be answerable using this table and its explicitly declared relationships.
13. Do not imply that this table alone can answer a question when other tables would be required.
14. Return only the requested Markdown structure.

## Schema metadata

{table_metadata_json}

## Output format

Database: {database_name}

Schema: {schema_name}

Table: {table_name}

### Purpose

Write 2–4 concise sentences explaining what one row likely represents, what information the table stores, and when a Text-to-SQL system should consider using it.

Base this only on the supplied metadata, table comments, column comments, and verified relationships.

### Likely role

Choose the most appropriate role and briefly explain it:

* Fact table
* Dimension table
* Transaction table
* Event table
* Bridge or join table
* Lookup table
* Master-data table
* Hierarchical table
* Unknown or unclear

### Primary key

List the exact primary-key columns.

If none are explicitly defined, write:

* None explicitly defined.

### Foreign-key relationships

List every explicitly defined outgoing foreign key using this format:

* `{source_column}` references `{target_schema}.{target_table}.{target_column}`

Support composite foreign keys by listing all participating source and target columns together.

If none are explicitly defined, write:

* None explicitly defined.

### Referenced by

List every supplied incoming foreign-key relationship using this format:

* `{source_schema}.{source_table}.{source_column}` references `{current_table}.{target_column}`

If incoming relationships were not supplied or none exist, write:

* None explicitly provided.

### Important columns

List all columns that are especially relevant for joining, filtering, grouping, aggregation, ranking, business interpretation, or date analysis.

Do not restrict this section to an arbitrary number of columns.

Use this format:

* `{column_name}` — `{data_type}` — concise explanation based only on metadata

### All columns

List every column from the supplied schema metadata exactly once.

Use this format:

* `{column_name}` — type: `{data_type}`; nullable: `{true_or_false}`; role: `{brief metadata-grounded role}`

Include primary-key, foreign-key, date, status, category, numeric, and descriptive columns.

Do not omit any column.

### Semantic retrieval terms

List concise words or phrases that users might naturally use when referring to this table or its columns.

Derive these terms from:

* Exact table name
* Exact column names
* Table and column comments
* Verified business meaning supported by metadata

Include direct column concepts such as `brand`, `payment status`, `order status`, `unit cost`, or `sales channel` when those columns explicitly exist.

Do not add unsupported synonyms.

### Analytical capabilities

List calculations or query operations directly supported by the table’s columns, such as:

* Count rows or entities
* Group by a categorical column
* Sum or average a numeric column
* Filter by a status column
* Group by month using a date column
* Join to a verified related table

Do not invent derived business formulas.

### Example questions

Provide 4–8 natural-language questions that this table can help answer.

Requirements:

* Cover important grouping, filtering, date, status, and numeric columns when present.
* Include exact business concepts represented by columns that might otherwise be overlooked.
* Clearly mention when answering a question also requires a verified related table.
* Do not create questions that require unavailable columns or unverified relationships.

### Unverified suggestions

Only include this section when the metadata strongly suggests a possible relationship that is not explicitly declared.

Each suggestion must:

* Be labeled unverified.
* Explain the naming evidence.
* State that it must not be used as a trusted join until verified.

If there are no such suggestions, write:

* None.
