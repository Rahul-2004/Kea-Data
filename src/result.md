# Schema Indexer Retrieval Evaluation

**Run date:** 2026-08-04  
**Questions queried:** 150  
**Retriever:** `python -m schema_indexer.query <question> --limit 3` (the same ChromaDB collection and Mistral embedding path, executed in batches of 25)

## What was measured

The reference-answer file contains validated SQL for each benchmark question. For each answerable question, the required tables were extracted from the SQL `FROM` and `JOIN` clauses and compared with the indexer's three returned table IDs.

This measures **schema-table retrieval**, not SQL generation or final data-answer correctness.

## Overall results

The benchmark has 135 answerable questions and 15 questions marked unanswerable.

| Metric for the 135 answerable questions | Result |
|---|---:|
| Required table mentions in reference SQL | 367 |
| Required tables found in the top 3 | 256 |
| Micro table recall at 3 | **69.75%** |
| Average per-question recall at 3 | **79.78%** |
| Questions with at least one correct table in top 3 | **135 / 135 (100.00%)** |
| Questions with a correct table at rank 1 | **125 / 135 (92.59%)** |
| Complete required-table sets retrieved in top 3 | **76 / 135 (56.30%)** |
| Complete sets among questions requiring at most 3 tables | **76 / 95 (80.00%)** |
| Mean reciprocal rank of the first correct table | **0.9568** |
| Returned tables belonging to the correct dataset | **87.90%** |

### Dataset breakdown

| Dataset | Table recall at 3 | Complete sets | Correct table at rank 1 |
|---|---:|---:|---:|
| University | 76.56% | 28 / 45 | 44 / 45 |
| Logistics | 70.48% | 23 / 42 | 38 / 42 |
| Retail | 62.69% | 25 / 48 | 43 / 48 |

### Question-type breakdown

| Question type | Table recall at 3 | Complete sets |
|---|---:|---:|
| Date / period | 89.13% | 24 / 28 |
| Status / failure | 76.09% | 15 / 22 |
| Aggregation | 75.68% | 19 / 29 |
| Ranking | 72.29% | 12 / 29 |
| Advanced multi-hop | 54.24% | 6 / 27 |

## Unanswerable questions

All 15 reference questions marked `answerable: false` still returned three nearest tables. This is expected from the current CLI: it has no answerability classifier or abstention path. Therefore its answerability/refusal accuracy is **0 / 15** if an unanswerable question is expected to produce no table recommendation.

## Interpretation

The indexer is effective as a first-stage candidate retriever:

- Every answerable question surfaced at least one required table in the top three.
- A required table was ranked first in 92.59% of questions.
- It is reliable for one-to-three-table questions, completing 80.00% of those table sets.

It is not sufficient by itself for SQL generation on complex questions:

- The top-three cap makes complete retrieval impossible for questions needing four or more tables.
- The largest accuracy drop is on multi-hop requests, where bridge tables are frequently absent.
- Table names shared by the retail and logistics schemas cause cross-schema confusion. For example, some logistics requests returned `retail.inventory_stock` or `retail.product_categories`, and some retail requests returned logistics tables with the same concept.

Representative weak cases:

| Reference ID | Required-table recall at 3 | Main issue |
|---|---:|---|
| `logistics_046` | 1 / 4 | Returned retail inventory/category tables instead of logistics product/category/warehouse tables. |
| `retail_001` | 1 / 4 | Found `retail.sales_orders` but missed order items, products, and product categories. |
| `retail_045` | 1 / 4 | Found shipment table but missed the order, order-item, and product join path. |
| `logistics_048` | 1 / 3 | Found shipments but missed the client and location tables. |

## Exact manual sanity check

For `Which customers cancelled their shipping orders?`, the top three were:

1. `kea_data.retail.shipments`
2. `kea_data.logistics.clients`
3. `kea_data.retail.customers`

Under the retail interpretation, the required join chain is `retail.customers -> retail.sales_orders -> retail.shipments`. The retrieval found the endpoints but missed the bridge table `retail.sales_orders` and introduced a cross-dataset result.

## Recommendation

Use the current index as a candidate generator, then add dataset-aware reranking and foreign-key relationship expansion before SQL generation. Also add an answerability gate for questions that should be rejected rather than mapped to a table.
