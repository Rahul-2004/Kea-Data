# Logical plan review

This report contains plan-only model outputs; no SQL was generated or executed.

## retail_001 — retail / aggregation

Question: What is the total revenue from delivered purchases, broken down by merchandise department, for the top 10 departments by total sales value?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.sales_orders",
    "kea_data.retail.shipments",
    "kea_data.retail.order_items",
    "kea_data.retail.product_categories"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.sales_orders",
      "source_columns": [
        "order_id"
      ],
      "target_table": "kea_data.retail.shipments",
      "target_columns": [
        "order_id"
      ]
    },
    {
      "source_table": "kea_data.retail.sales_orders",
      "source_columns": [
        "order_id"
      ],
      "target_table": "kea_data.retail.order_items",
      "target_columns": [
        "order_id"
      ]
    },
    {
      "source_table": "kea_data.retail.order_items",
      "source_columns": [
        "product_id"
      ],
      "target_table": "kea_data.retail.product_categories",
      "target_columns": [
        "product_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "department",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.product_categories",
        "column": "department"
      },
      "description": ""
    },
    {
      "name": "total_revenue",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "total_amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "delivered"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_revenue",
      "function": "sum",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "total_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.product_categories",
      "column": "department"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "total_revenue",
      "direction": "desc"
    }
  ],
  "limit": 10,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The department column is available in the product_categories table.",
    "The join path between order_items and product_categories is valid."
  ]
}
```

Validation: invalid

- Error: Invalid table: retail.product_categories.
- Error: Invalid column: retail.product_categories.department.
- Error: Join is outside the FK graph: retail.order_items -> retail.product_categories.

Reference answer:

Home: total_revenue=649068.82 | Electronics: total_revenue=649047.32 | Grocery: total_revenue=648982.79 | Beauty: total_revenue=632281.53 | Office: total_revenue=624615.03 | Apparel: total_revenue=621727.90 | Sports: total_revenue=619359.65 | Pets: total_revenue=596881.54.

## retail_004 — retail / aggregation

Question: What is the average discount amount per order line across all brands, grouped by brand, for orders that have been delivered?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.order_items",
    "kea_data.retail.sales_orders",
    "kea_data.retail.shipments",
    "kea_data.retail.products"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.order_items",
      "source_columns": [
        "order_id"
      ],
      "target_table": "kea_data.retail.sales_orders",
      "target_columns": [
        "order_id"
      ]
    },
    {
      "source_table": "kea_data.retail.sales_orders",
      "source_columns": [
        "order_id"
      ],
      "target_table": "kea_data.retail.shipments",
      "target_columns": [
        "order_id"
      ]
    },
    {
      "source_table": "kea_data.retail.order_items",
      "source_columns": [
        "product_id"
      ],
      "target_table": "kea_data.retail.products",
      "target_columns": [
        "product_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "brand",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.products",
        "column": "brand"
      },
      "description": ""
    },
    {
      "name": "avg_discount_amount",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.order_items",
        "column": "discount_amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "delivered"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "avg_discount_amount",
      "function": "avg",
      "column": {
        "table": "kea_data.retail.order_items",
        "column": "discount_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.products",
      "column": "brand"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

Atlas: average_discount_per_order_line=5.4068575418994413 | Canyon: average_discount_per_order_line=5.0554484412470024 | Cedar & Co: average_discount_per_order_line=5.3355379599441081 | Harbor: average_discount_per_order_line=5.5438726173872617 | Juniper: average_discount_per_order_line=4.9465625000000000 | Lumen: average_discount_per_order_line=5.3274228761271951 | Mosaic: average_discount_per_order_line=5.0356827780384796 | Northstar: average_discount_per_order_line=5.5570701513067400.

## retail_011 — retail / date_period

Question: What is the monthly trend of total order value for delivered purchases over the last 12 months, grouped by month?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.sales_orders",
    "kea_data.retail.shipments"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.sales_orders",
      "source_columns": [
        "order_id"
      ],
      "target_table": "kea_data.retail.shipments",
      "target_columns": [
        "order_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "month",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "ordered_at"
      },
      "description": "Month of the order"
    },
    {
      "name": "total_order_value",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "total_amount"
      },
      "description": "Total order value"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "delivered"
      ]
    }
  ],
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "ordered_at"
      },
      "operation": "relative_period",
      "unit": "month",
      "start": "-12",
      "end": "0",
      "description": "Last 12 months"
    }
  ],
  "aggregations": [
    {
      "output_name": "total_order_value",
      "function": "sum",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "total_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.sales_orders",
      "column": "ordered_at"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "month",
      "direction": "asc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'ordered_at' column in the 'sales_orders' table can be used to extract the month for grouping."
  ]
}
```

Validation: valid


Reference answer:

The validated query returned 13 matching rows. The complete, untruncated answer is recorded in result.rows with columns: order_month, total_order_value.

## retail_020 — retail / date_period

Question: For each quarter of 2024, how many products were discontinued and what was their average list price?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're...discontinued_on date.']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The validated query returned no matching records.

## retail_022 — retail / ranking

Question: What are the top 5 brands by total quantity of units sold in delivered orders?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.order_items",
    "kea_data.retail.sales_orders",
    "kea_data.retail.shipments",
    "kea_data.retail.products"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.order_items",
      "source_columns": [
        "order_id"
      ],
      "target_table": "kea_data.retail.sales_orders",
      "target_columns": [
        "order_id"
      ]
    },
    {
      "source_table": "kea_data.retail.sales_orders",
      "source_columns": [
        "order_id"
      ],
      "target_table": "kea_data.retail.shipments",
      "target_columns": [
        "order_id"
      ]
    },
    {
      "source_table": "kea_data.retail.order_items",
      "source_columns": [
        "product_id"
      ],
      "target_table": "kea_data.retail.products",
      "target_columns": [
        "product_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "brand",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.products",
        "column": "brand"
      },
      "description": ""
    },
    {
      "name": "total_quantity",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.order_items",
        "column": "quantity"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "delivered"
      ]
    },
    {
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "delivered"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_quantity",
      "function": "sum",
      "column": {
        "table": "kea_data.retail.order_items",
        "column": "quantity"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.products",
      "column": "brand"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "total_quantity",
      "direction": "desc"
    }
  ],
  "limit": 5,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

Northstar: units_sold=5527 | Juniper: units_sold=5486 | Harbor: units_sold=5435 | Atlas: units_sold=5384 | Cedar & Co: units_sold=5371.

## retail_028 — retail / ranking

Question: Among loyalty members, which top 5 platinum-tier customers have the highest total spending on delivered orders?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.loyalty_accounts",
    "kea_data.retail.customers",
    "kea_data.retail.sales_orders",
    "kea_data.retail.order_items"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.loyalty_accounts",
      "source_columns": [
        "customer_id"
      ],
      "target_table": "kea_data.retail.customers",
      "target_columns": [
        "customer_id"
      ]
    },
    {
      "source_table": "kea_data.retail.customers",
      "source_columns": [
        "customer_id"
      ],
      "target_table": "kea_data.retail.sales_orders",
      "target_columns": [
        "customer_id"
      ]
    },
    {
      "source_table": "kea_data.retail.sales_orders",
      "source_columns": [
        "order_id"
      ],
      "target_table": "kea_data.retail.order_items",
      "target_columns": [
        "order_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "customer_id",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.customers",
        "column": "customer_id"
      },
      "description": ""
    },
    {
      "name": "first_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.customers",
        "column": "first_name"
      },
      "description": ""
    },
    {
      "name": "last_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.customers",
        "column": "last_name"
      },
      "description": ""
    },
    {
      "name": "total_spending",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.order_items",
        "column": "line_total"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "tier"
      },
      "operator": "=",
      "values": [
        "platinum"
      ]
    },
    {
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "delivered"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_spending",
      "function": "sum",
      "column": {
        "table": "kea_data.retail.order_items",
        "column": "line_total"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.customers",
      "column": "customer_id"
    },
    {
      "table": "kea_data.retail.customers",
      "column": "first_name"
    },
    {
      "table": "kea_data.retail.customers",
      "column": "last_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "total_spending",
      "direction": "desc"
    }
  ],
  "limit": 5,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

2487: customer_number=CUST-0002487, first_name=Noah, last_name=Chen, total_spending=7210.12 | 1531: customer_number=CUST-0001531, first_name=Ethan, last_name=Taylor, total_spending=7019.52 | 1179: customer_number=CUST-0001179, first_name=Noah, last_name=Chen, total_spending=6674.82 | 891: customer_number=CUST-0000891, first_name=Noah, last_name=Chen, total_spending=6657.25 | 535: customer_number=CUST-0000535, first_name=Ethan, last_name=Taylor, total_spending=6642.92.

## retail_043 — retail / advanced_multi_hop

Question: For each store in California, what is the total value of items sold from products whose parent merchandise category is Electronics, for delivered orders only?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.sales_orders",
    "kea_data.retail.order_items",
    "kea_data.retail.products",
    "kea_data.retail.product_categories"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.sales_orders",
      "source_columns": [
        "order_id"
      ],
      "target_table": "kea_data.retail.order_items",
      "target_columns": [
        "order_id"
      ]
    },
    {
      "source_table": "kea_data.retail.order_items",
      "source_columns": [
        "product_id"
      ],
      "target_table": "kea_data.retail.products",
      "target_columns": [
        "product_id"
      ]
    },
    {
      "source_table": "kea_data.retail.products",
      "source_columns": [
        "category_id"
      ],
      "target_table": "kea_data.retail.product_categories",
      "target_columns": [
        "category_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "store_id",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "store_id"
      },
      "description": ""
    },
    {
      "name": "total_value",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.order_items",
        "column": "line_total"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "delivered"
      ]
    },
    {
      "column": {
        "table": "kea_data.retail.product_categories",
        "column": "parent_category_id"
      },
      "operator": "=",
      "values": [
        null
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_value",
      "function": "sum",
      "column": {
        "table": "kea_data.retail.order_items",
        "column": "line_total"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.sales_orders",
      "column": "store_id"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The parent merchandise category for Electronics is assumed to be null, as it is the top-level category."
  ]
}
```

Validation: valid


Reference answer:

1: store_name=California Center, total_merchandise_value=16490.76 | 16: store_name=California Market, total_merchandise_value=13676.17.

## retail_044 — retail / advanced_multi_hop

Question: Which employees manage other staff members, and for each manager, what is the total delivered order revenue at their assigned store?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.employees",
    "kea_data.retail.sales_orders",
    "kea_data.retail.stores"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.employees",
      "source_columns": [
        "store_id"
      ],
      "target_table": "kea_data.retail.stores",
      "target_columns": [
        "store_id"
      ]
    },
    {
      "source_table": "kea_data.retail.stores",
      "source_columns": [
        "store_id"
      ],
      "target_table": "kea_data.retail.sales_orders",
      "target_columns": [
        "store_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "manager_employee_id",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.employees",
        "column": "employee_id"
      },
      "description": ""
    },
    {
      "name": "total_delivered_order_revenue",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "total_amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.employees",
        "column": "manager_employee_id"
      },
      "operator": "is_not_null",
      "values": []
    },
    {
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "delivered"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_delivered_order_revenue",
      "function": "sum",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "total_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.employees",
      "column": "employee_id"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'manager_employee_id' column in the 'employees' table indicates that the employee manages other staff members.",
    "The 'status' column in the 'sales_orders' table with a value of 'delivered' indicates that the order has been delivered."
  ]
}
```

Validation: valid


Reference answer:

The validated query returned 30 matching rows. The complete, untruncated answer is recorded in result.rows with columns: employee_id, first_name, last_name, job_title, store_id, store_name, direct_report_count, assigned_store_delivered_revenue.

## retail_031 — retail / status_failure

Question: How many orders currently have a payment failure status, and what is their total charged amount, broken down by payment method?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.payments",
    "kea_data.retail.sales_orders"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.payments",
      "source_columns": [
        "order_id"
      ],
      "target_table": "kea_data.retail.sales_orders",
      "target_columns": [
        "order_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "payment_method",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.payments",
        "column": "payment_method"
      },
      "description": ""
    },
    {
      "name": "total_charged_amount",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.payments",
        "column": "amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.payments",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "failed"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_charged_amount",
      "function": "sum",
      "column": {
        "table": "kea_data.retail.payments",
        "column": "amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.payments",
      "column": "payment_method"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The payment status 'failed' indicates a payment failure."
  ]
}
```

Validation: valid


Reference answer:

bank_transfer: payment_failed_order_count=155, total_charged_amount=136055.85 | credit_card: payment_failed_order_count=134, total_charged_amount=123792.07 | debit_card: payment_failed_order_count=141, total_charged_amount=119474.76 | gift_card: payment_failed_order_count=144, total_charged_amount=126591.97 | wallet: payment_failed_order_count=159, total_charged_amount=156905.52.

## retail_033 — retail / status_failure

Question: How many return requests are still pending without being received, and what is the average time since they were requested?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're... all pending returns.']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

pending_unreceived_return_count: 440; average_days_since_requested: 618.5113636363636364.

## logistics_003 — logistics / aggregation

Question: For each warehouse, what is the total quantity of products on hand and the total reserved quantity across all product lines?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.inventory_stock",
    "kea_data.logistics.warehouses"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.inventory_stock",
      "source_columns": [
        "warehouse_id"
      ],
      "target_table": "kea_data.logistics.warehouses",
      "target_columns": [
        "warehouse_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "warehouse_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.warehouses",
        "column": "warehouse_name"
      },
      "description": ""
    },
    {
      "name": "total_quantity_on_hand",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.inventory_stock",
        "column": "quantity_on_hand"
      },
      "description": ""
    },
    {
      "name": "total_reserved_quantity",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.inventory_stock",
        "column": "reserved_quantity"
      },
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_quantity_on_hand",
      "function": "sum",
      "column": {
        "table": "kea_data.logistics.inventory_stock",
        "column": "quantity_on_hand"
      },
      "distinct": false
    },
    {
      "output_name": "total_reserved_quantity",
      "function": "sum",
      "column": {
        "table": "kea_data.logistics.inventory_stock",
        "column": "reserved_quantity"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.warehouses",
      "column": "warehouse_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

All 30 warehouses are reported. Together they hold 3,004,247 units, of which 263,043 are reserved. The largest on-hand total is Chicago Fulfillment Center with 107,707 units.

## logistics_006 — logistics / aggregation

Question: For each operating region, what is the total number of delivery attempts and the overall number of successful deliveries?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.delivery_attempts",
    "kea_data.logistics.shipments",
    "kea_data.logistics.locations",
    "kea_data.logistics.regions"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.delivery_attempts",
      "source_columns": [
        "shipment_id"
      ],
      "target_table": "kea_data.logistics.shipments",
      "target_columns": [
        "shipment_id"
      ]
    },
    {
      "source_table": "kea_data.logistics.shipments",
      "source_columns": [
        "destination_location_id"
      ],
      "target_table": "kea_data.logistics.locations",
      "target_columns": [
        "location_id"
      ]
    },
    {
      "source_table": "kea_data.logistics.locations",
      "source_columns": [
        "region_id"
      ],
      "target_table": "kea_data.logistics.regions",
      "target_columns": [
        "region_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "region_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.regions",
        "column": "region_name"
      },
      "description": ""
    },
    {
      "name": "total_delivery_attempts",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "delivery_attempt_id"
      },
      "description": ""
    },
    {
      "name": "successful_deliveries",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "delivery_attempt_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "attempt_status"
      },
      "operator": "=",
      "values": [
        "delivered"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_delivery_attempts",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "delivery_attempt_id"
      },
      "distinct": false
    },
    {
      "output_name": "successful_deliveries",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "delivery_attempt_id"
      },
      "distinct": true
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.regions",
      "column": "region_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'attempt_status' column in the 'delivery_attempts' table contains the value 'delivered' for successful deliveries."
  ]
}
```

Validation: valid


Reference answer:

Across 20 destination regions there were 9,271 delivery attempts and 6,240 successful deliveries. Massachusetts had the most attempts (523).

## logistics_011 — logistics / date_period

Question: What is the monthly trend in total freight bookings over the past 12 months, measured by number of consignments booked?

Planner response:

```json
null
```

Validation: invalid

- Planner error: The schema covers too few material question concepts to support an answer.


Reference answer:

The complete monthly series is: month_start=2025-08-01, consignments_booked=252; month_start=2025-09-01, consignments_booked=256; month_start=2025-10-01, consignments_booked=284; month_start=2025-11-01, consignments_booked=265; month_start=2025-12-01, consignments_booked=310; month_start=2026-01-01, consignments_booked=264; month_start=2026-02-01, consignments_booked=248; month_start=2026-03-01, consignments_booked=272; month_start=2026-04-01, consignments_booked=274; month_start=2026-05-01, consignments_booked=304; month_start=2026-06-01, consignments_booked=277; month_start=2026-07-01, consignments_booked=271; month_start=2026-08-01, consignments_booked=0.

## logistics_015 — logistics / date_period

Question: What is the trend in the number of overdue invoices by month over the past year?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.invoices"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "month",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "issued_on"
      },
      "description": "Month of the invoice issue date"
    },
    {
      "name": "overdue_invoices_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "invoice_id"
      },
      "description": "Count of overdue invoices"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "overdue"
      ]
    }
  ],
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "issued_on"
      },
      "operation": "relative_period",
      "unit": "year",
      "start": "1",
      "end": null,
      "description": "Invoices issued in the past year"
    }
  ],
  "aggregations": [
    {
      "output_name": "overdue_invoices_count",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "invoice_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.invoices",
      "column": "issued_on"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "month",
      "direction": "asc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'issued_on' column in the invoices table can be used to extract the month for grouping.",
    "The 'status' column in the invoices table is used to filter for overdue invoices."
  ]
}
```

Validation: valid


Reference answer:

The complete monthly series is: month_start=2025-08-01, overdue_invoice_count=72; month_start=2025-09-01, overdue_invoice_count=56; month_start=2025-10-01, overdue_invoice_count=62; month_start=2025-11-01, overdue_invoice_count=60; month_start=2025-12-01, overdue_invoice_count=75; month_start=2026-01-01, overdue_invoice_count=84; month_start=2026-02-01, overdue_invoice_count=47; month_start=2026-03-01, overdue_invoice_count=61; month_start=2026-04-01, overdue_invoice_count=59; month_start=2026-05-01, overdue_invoice_count=73; month_start=2026-06-01, overdue_invoice_count=77; month_start=2026-07-01, overdue_invoice_count=72; month_start=2026-08-01, overdue_invoice_count=5.

## logistics_024 — logistics / ranking

Question: Which 10 destination cities receive the most shipments by volume?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipments",
    "kea_data.logistics.locations"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.shipments",
      "source_columns": [
        "destination_location_id"
      ],
      "target_table": "kea_data.logistics.locations",
      "target_columns": [
        "location_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "city",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.locations",
        "column": "city"
      },
      "description": "Destination city"
    },
    {
      "name": "total_shipments",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "shipment_id"
      },
      "description": "Total number of shipments"
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_shipments",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "shipment_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.locations",
      "column": "city"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "total_shipments",
      "direction": "desc"
    }
  ],
  "limit": 10,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The volume of shipments is determined by the count of shipment_id in the shipments table.",
    "The destination city is determined by the city column in the locations table."
  ]
}
```

Validation: valid


Reference answer:

The complete validated result is: city=Denver, shipment_count=642; city=Columbus, shipment_count=635; city=Phoenix, shipment_count=633; city=London, shipment_count=630; city=Boston, shipment_count=629; city=Raleigh, shipment_count=629; city=Vancouver, shipment_count=625; city=Toronto, shipment_count=622; city=Berlin, shipment_count=601; city=Atlanta, shipment_count=592.

## logistics_027 — logistics / ranking

Question: Rank the product categories by total shipped weight across all delivered consignments, and show the top 10.

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.product_categories",
    "kea_data.retail.products",
    "kea_data.retail.order_items",
    "kea_data.retail.shipments"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.products",
      "source_columns": [
        "category_id"
      ],
      "target_table": "kea_data.retail.product_categories",
      "target_columns": [
        "category_id"
      ]
    },
    {
      "source_table": "kea_data.retail.order_items",
      "source_columns": [
        "product_id"
      ],
      "target_table": "kea_data.retail.products",
      "target_columns": [
        "product_id"
      ]
    },
    {
      "source_table": "kea_data.retail.shipments",
      "source_columns": [
        "order_id"
      ],
      "target_table": "kea_data.retail.order_items",
      "target_columns": [
        "order_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "category_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.product_categories",
        "column": "category_name"
      },
      "description": ""
    },
    {
      "name": "total_shipped_weight",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.products",
        "column": "weight_kg"
      },
      "description": "Total shipped weight for the product category"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "delivered"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_shipped_weight",
      "function": "sum",
      "column": {
        "table": "kea_data.retail.products",
        "column": "weight_kg"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.product_categories",
      "column": "category_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "total_shipped_weight",
      "direction": "desc"
    }
  ],
  "limit": 10,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The weight_kg column in the products table represents the weight of each product unit.",
    "The status column in the shipments table indicates whether a shipment has been delivered."
  ]
}
```

Validation: invalid

- Error: Join is outside the FK graph: retail.shipments -> retail.order_items.
- Error: Missing bridge table: retail.sales_orders.

Reference answer:

The complete validated result is: category_id=39, category_name=Home Class 4, total_shipped_weight_kg=60286.400; category_id=37, category_name=Technology Class 4, total_shipped_weight_kg=59777.400; category_id=38, category_name=Automotive Class 4, total_shipped_weight_kg=59489.500; category_id=35, category_name=Healthcare Class 4, total_shipped_weight_kg=58442.800; category_id=34, category_name=Industrial Class 4, total_shipped_weight_kg=58091.800; category_id=24, category_name=Specialty Class 2, total_shipped_weight_kg=55487.100; category_id=28, category_name=Food Class 3, total_shipped_weight_kg=55090.800; category_id=18, category_name=Industrial Class 2, total_shipped_weight_kg=55053.100; category_id=32, category_name=Specialty Class 3, total_shipped_weight_kg=54455.600; category_id=19, category_name=Healthcare Class 2, total_shipped_weight_kg=54419.600.

## logistics_042 — logistics / advanced_multi_hop

Question: What is the storage utilization percentage for each warehouse, estimated as the total volume of on-hand products divided by the warehouse cubic capacity?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'logistics', ...nventory_stock table.']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

Utilization is reported for all 30 warehouses and ranges from 44.41% at Phoenix Fulfillment Center to 163.90% at Los Angeles Fulfillment Center. Values above 100% reflect the synthetic stock/capacity data rather than query fanout.

## logistics_045 — logistics / advanced_multi_hop

Question: For each driver who has a manager, what is the total number of deliveries they have completed and how does it compare to their manager's delivery count?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.drivers",
    "kea_data.logistics.delivery_attempts"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.delivery_attempts",
      "source_columns": [
        "driver_id"
      ],
      "target_table": "kea_data.logistics.drivers",
      "target_columns": [
        "driver_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "driver_id",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "driver_id"
      },
      "description": ""
    },
    {
      "name": "manager_driver_id",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "manager_driver_id"
      },
      "description": ""
    },
    {
      "name": "driver_deliveries",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "delivery_attempt_id"
      },
      "description": ""
    },
    {
      "name": "manager_deliveries",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "delivery_attempt_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "manager_driver_id"
      },
      "operator": "is_not_null",
      "values": []
    },
    {
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "attempt_status"
      },
      "operator": "=",
      "values": [
        "delivered"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "driver_deliveries",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "delivery_attempt_id"
      },
      "distinct": false
    },
    {
      "output_name": "manager_deliveries",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "delivery_attempt_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.drivers",
      "column": "driver_id"
    },
    {
      "table": "kea_data.logistics.drivers",
      "column": "manager_driver_id"
    }
  ],
  "derived_calculations": [
    {
      "output_name": "delivery_comparison",
      "kind": "ratio",
      "numerator": "driver_deliveries",
      "denominator": "manager_deliveries",
      "description": "Ratio of driver deliveries to manager deliveries"
    }
  ],
  "having": [],
  "order_by": [
    {
      "field": "driver_id",
      "direction": "asc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

All 860 drivers with a manager are reported: 392 completed more deliveries than their manager, 76 completed the same number, and 392 completed fewer. Exact employee/manager counts are in result.rows.

## logistics_031 — logistics / status_failure

Question: What percentage of all last-mile delivery attempts failed, and what are the most common failure reasons?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'logistics', ...ed delivery attempts."]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The complete validated result is: failure_reason=damaged reported, failure_count=722, failed_attempts=3031, all_attempts=9271, failed_attempt_percentage=32.69; failure_reason=address issue reported, failure_count=669, failed_attempts=3031, all_attempts=9271, failed_attempt_percentage=32.69; failure_reason=recipient unavailable reported, failure_count=660, failed_attempts=3031, all_attempts=9271, failed_attempt_percentage=32.69; failure_reason=refused reported, failure_count=631, failed_attempts=3031, all_attempts=9271, failed_attempt_percentage=32.69; failure_reason=Recipient refused return delivery, failure_count=349, failed_attempts=3031, all_attempts=9271, failed_attempt_percentage=32.69.

## logistics_033 — logistics / status_failure

Question: Which clients have suspended accounts, and how many unpaid or overdue invoices does each of those suspended accounts have?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.clients",
    "kea_data.logistics.invoices",
    "kea_data.logistics.shipments"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.shipments",
      "source_columns": [
        "client_id"
      ],
      "target_table": "kea_data.logistics.clients",
      "target_columns": [
        "client_id"
      ]
    },
    {
      "source_table": "kea_data.logistics.invoices",
      "source_columns": [
        "shipment_id"
      ],
      "target_table": "kea_data.logistics.shipments",
      "target_columns": [
        "shipment_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "client_id",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.clients",
        "column": "client_id"
      },
      "description": ""
    },
    {
      "name": "client_code",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.clients",
        "column": "client_code"
      },
      "description": ""
    },
    {
      "name": "legal_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.clients",
        "column": "legal_name"
      },
      "description": ""
    },
    {
      "name": "unpaid_invoices_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "invoice_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.clients",
        "column": "account_status"
      },
      "operator": "=",
      "values": [
        "suspended"
      ]
    },
    {
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "status"
      },
      "operator": "in",
      "values": [
        "unpaid",
        "overdue"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "unpaid_invoices_count",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "invoice_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.clients",
      "column": "client_id"
    },
    {
      "table": "kea_data.logistics.clients",
      "column": "client_code"
    },
    {
      "table": "kea_data.logistics.clients",
      "column": "legal_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "unpaid_invoices_count",
      "direction": "desc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid

- Warning: Value not present in supplied samples for logistics.invoices.status: unpaid.

Reference answer:

There are 27 suspended clients. They have 67 issued-or-overdue unpaid invoices, including 28 overdue invoices; the largest combined count is 5 for Delta Retail 0158.

## university_004 — university / aggregation

Question: What is the average assignment score by assignment type across all graded submissions?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.assignment_submissions",
    "kea_data.university.assignments"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.assignment_submissions",
      "source_columns": [
        "assignment_id"
      ],
      "target_table": "kea_data.university.assignments",
      "target_columns": [
        "assignment_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "assignment_type",
      "kind": "column",
      "column": {
        "table": "kea_data.university.assignments",
        "column": "assignment_type"
      },
      "description": ""
    },
    {
      "name": "avg_score",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.assignment_submissions",
        "column": "score"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.assignment_submissions",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "graded"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "avg_score",
      "function": "avg",
      "column": {
        "table": "kea_data.university.assignment_submissions",
        "column": "score"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.assignments",
      "column": "assignment_type"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'status' column in the 'assignment_submissions' table indicates whether a submission has been graded."
  ]
}
```

Validation: valid


Reference answer:

Validated results (3 rows): assignment_type=homework, graded_submission_count=8450, average_score=23.29; assignment_type=project, graded_submission_count=8280, average_score=77.67; assignment_type=quiz, graded_submission_count=8400, average_score=38.59.

## university_007 — university / aggregation

Question: For each campus, how many buildings of each type are active, and what is the total building capacity?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.buildings",
    "kea_data.university.campuses"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.buildings",
      "source_columns": [
        "campus_id"
      ],
      "target_table": "kea_data.university.campuses",
      "target_columns": [
        "campus_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "campus_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.campuses",
        "column": "campus_name"
      },
      "description": ""
    },
    {
      "name": "building_type",
      "kind": "column",
      "column": {
        "table": "kea_data.university.buildings",
        "column": "building_type"
      },
      "description": ""
    },
    {
      "name": "active_buildings_count",
      "kind": "aggregate",
      "column": null,
      "description": ""
    },
    {
      "name": "total_capacity",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.buildings",
        "column": "active"
      },
      "operator": "=",
      "values": [
        true
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "active_buildings_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.buildings",
        "column": "building_id"
      },
      "distinct": false
    },
    {
      "output_name": "total_capacity",
      "function": "sum",
      "column": {
        "table": "kea_data.university.buildings",
        "column": "capacity"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.campuses",
      "column": "campus_name"
    },
    {
      "table": "kea_data.university.buildings",
      "column": "building_type"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "campus_name",
      "direction": "asc"
    },
    {
      "field": "building_type",
      "direction": "asc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

The validated query returns 12 rows. The first three in the requested order are: campus_name=Canyon Campus, building_type=academic, active_building_count=7, total_building_capacity=3220; campus_name=Capitol Campus, building_type=administrative, active_building_count=7, total_building_capacity=2965; campus_name=Coastal Campus, building_type=administrative, active_building_count=7, total_building_capacity=5005. Complete values are in result.rows.

## university_016 — university / date_period

Question: How many faculty members were hired each year over the past 5 years, grouped by department?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.faculty",
    "kea_data.university.departments"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.faculty",
      "source_columns": [
        "department_id"
      ],
      "target_table": "kea_data.university.departments",
      "target_columns": [
        "department_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "year",
      "kind": "column",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "hired_on"
      },
      "description": "Year of hiring"
    },
    {
      "name": "department_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.departments",
        "column": "department_name"
      },
      "description": "Name of the department"
    },
    {
      "name": "faculty_count",
      "kind": "aggregate",
      "column": null,
      "description": "Number of faculty members hired"
    }
  ],
  "filters": [],
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.university.faculty",
        "column": "hired_on"
      },
      "operation": "relative_period",
      "unit": "year",
      "start": "-5",
      "end": "0",
      "description": "Past 5 years"
    }
  ],
  "aggregations": [
    {
      "output_name": "faculty_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "faculty_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.faculty",
      "column": "hired_on"
    },
    {
      "table": "kea_data.university.departments",
      "column": "department_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "year",
      "direction": "asc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'hired_on' column in the faculty table contains the date of hiring for each faculty member.",
    "The 'department_name' column in the departments table contains the names of the departments."
  ]
}
```

Validation: valid


Reference answer:

The validated query returns 63 rows. The first three in the requested order are: hire_year=2021, department_code=DPT-005, department_name=School of Design, faculty_hired=1; hire_year=2021, department_code=DPT-008, department_name=School of Engineering, faculty_hired=1; hire_year=2021, department_code=DPT-009, department_name=School of Nursing, faculty_hired=1. Complete values are in result.rows.

## university_017 — university / date_period

Question: What is the withdrawal rate by term for all terms in the 2024-25 academic year?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',...', 'direction': 'asc'}]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

Validated results (3 rows): term_code=2024-FA, term_name=Fall 2024, total_enrollments=2400, withdrawn_enrollments=308, withdrawal_rate_percent=12.83; term_code=2025-SP, term_name=Spring 2025, total_enrollments=2400, withdrawn_enrollments=302, withdrawal_rate_percent=12.58; term_code=2025-SU, term_name=Summer 2025, total_enrollments=2400, withdrawn_enrollments=297, withdrawal_rate_percent=12.38.

## university_026 — university / ranking

Question: Which 5 programs have received the most total scholarship funding across all academic years?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.scholarships",
    "kea_data.university.programs"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.scholarships",
      "source_columns": [
        "program_id"
      ],
      "target_table": "kea_data.university.programs",
      "target_columns": [
        "program_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "program_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.programs",
        "column": "program_name"
      },
      "description": ""
    },
    {
      "name": "total_scholarship_funding",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "award_amount"
      },
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_scholarship_funding",
      "function": "sum",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "award_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.programs",
      "column": "program_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "total_scholarship_funding",
      "direction": "desc"
    }
  ],
  "limit": 5,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The scholarships table contains the award_amount column which represents the financial aid awarded to students.",
    "The programs table contains the program_name column which represents the name of the programs.",
    "The scholarships table is linked to the programs table via the program_id column."
  ]
}
```

Validation: valid


Reference answer:

The validated query returns 5 rows. The first three in the requested order are: program_code=PRG-0038, program_name=Master in Engineering 38, total_disbursed_funding=217500.00; program_code=PRG-0058, program_name=Master in Engineering 58, total_disbursed_funding=217500.00; program_code=PRG-0098, program_name=Master in Engineering 98, total_disbursed_funding=217500.00. Complete values are in result.rows.

## university_029 — university / ranking

Question: Which 5 faculty advisors are currently advising the most students?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.student_advisors",
    "kea_data.university.faculty"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.student_advisors",
      "source_columns": [
        "faculty_id"
      ],
      "target_table": "kea_data.university.faculty",
      "target_columns": [
        "faculty_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "faculty_id",
      "kind": "column",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "faculty_id"
      },
      "description": ""
    },
    {
      "name": "first_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "first_name"
      },
      "description": ""
    },
    {
      "name": "last_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "last_name"
      },
      "description": ""
    },
    {
      "name": "student_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.student_advisors",
        "column": "student_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.student_advisors",
        "column": "active"
      },
      "operator": "=",
      "values": [
        "true"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "student_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.student_advisors",
        "column": "student_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.faculty",
      "column": "faculty_id"
    },
    {
      "table": "kea_data.university.faculty",
      "column": "first_name"
    },
    {
      "table": "kea_data.university.faculty",
      "column": "last_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "student_count",
      "direction": "desc"
    }
  ],
  "limit": 5,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

The validated query returns 5 rows. The first three in the requested order are: employee_number=FAC-000457, first_name=Daniel, last_name=Miller, current_advisee_count=11; employee_number=FAC-000354, first_name=Leila, last_name=Wong, current_advisee_count=10; employee_number=FAC-000057, first_name=Miles, last_name=Rodriguez, current_advisee_count=9. Complete values are in result.rows.

## university_041 — university / advanced_multi_hop

Question: For each campus, what is the pass rate across all courses in all departments, considering only completed and failed enrollments from the past two academic years?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',...', 'direction': 'asc'}]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The validated query returns 12 rows. The first three in the requested order are: campus_name=Canyon Campus, graded_outcome_count=710, passing_count=595, pass_rate_percent=83.80; campus_name=Capitol Campus, graded_outcome_count=734, passing_count=604, pass_rate_percent=82.29; campus_name=Coastal Campus, graded_outcome_count=723, passing_count=604, pass_rate_percent=83.54. Complete values are in result.rows.

## university_049 — university / advanced_multi_hop

Question: Among students who received a scholarship and subsequently withdrew from at least one course, what is the total scholarship amount and withdrawal count per program?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.scholarships",
    "kea_data.university.enrollments",
    "kea_data.university.programs"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.scholarships",
      "source_columns": [
        "student_id"
      ],
      "target_table": "kea_data.university.enrollments",
      "target_columns": [
        "student_id"
      ]
    },
    {
      "source_table": "kea_data.university.scholarships",
      "source_columns": [
        "program_id"
      ],
      "target_table": "kea_data.university.programs",
      "target_columns": [
        "program_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "program_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.programs",
        "column": "program_name"
      },
      "description": ""
    },
    {
      "name": "total_scholarship_amount",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "award_amount"
      },
      "description": ""
    },
    {
      "name": "withdrawal_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.enrollments",
        "column": "enrollment_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.enrollments",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "withdrawn"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_scholarship_amount",
      "function": "sum",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "award_amount"
      },
      "distinct": false
    },
    {
      "output_name": "withdrawal_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.enrollments",
        "column": "enrollment_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.programs",
      "column": "program_id"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The question implies that students who received a scholarship and withdrew from at least one course are distinct from those who did not withdraw. Therefore, we need to filter enrollments with status 'withdrawn'."
  ]
}
```

Validation: invalid

- Error: Join is outside the FK graph: university.scholarships -> university.enrollments.
- Error: Missing bridge table: university.students.
- Error: Aggregation grain mismatch: kea_data.university.programs.program_name is selected but not grouped.

Reference answer:

The validated query returns 30 rows. The first three in the requested order are: program_code=PRG-0038, program_name=Master in Engineering 38, total_scholarship_amount=87000.00, subsequent_withdrawal_count=9; program_code=PRG-0018, program_name=Master in Engineering 18, total_scholarship_amount=72500.00, subsequent_withdrawal_count=5; program_code=PRG-0098, program_name=Master in Engineering 98, total_scholarship_amount=72500.00, subsequent_withdrawal_count=6. Complete values are in result.rows.

## university_039 — university / status_failure

Question: What is the failure rate for each course, defined as the fraction of enrollments with a failed status, for courses with at least 10 total completed or failed enrollments?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',...10 total enrollments.']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The validated query returns 900 rows. The first three in the requested order are: course_code=CRS-37-0237, course_title=Psychology Topics 237, outcome_count=16, failed_count=7, failure_rate_percent=43.75; course_code=CRS-17-0117, course_title=Psychology Topics 117, outcome_count=15, failed_count=6, failure_rate_percent=40.00; course_code=CRS-26-0576, course_title=Mathematics Topics 576, outcome_count=15, failed_count=6, failure_rate_percent=40.00. Complete values are in result.rows.

## university_040 — university / status_failure

Question: How many students have an incomplete enrollment status without a final grade, and in which terms do those incomplete registrations occur?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.enrollments",
    "kea_data.university.sections",
    "kea_data.university.terms"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.enrollments",
      "source_columns": [
        "section_id"
      ],
      "target_table": "kea_data.university.sections",
      "target_columns": [
        "section_id"
      ]
    },
    {
      "source_table": "kea_data.university.sections",
      "source_columns": [
        "term_id"
      ],
      "target_table": "kea_data.university.terms",
      "target_columns": [
        "term_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "student_count",
      "kind": "aggregate",
      "column": null,
      "description": "Number of students with incomplete enrollment status without a final grade"
    },
    {
      "name": "term_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.terms",
        "column": "term_name"
      },
      "description": "Name of the term"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.enrollments",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "incomplete"
      ]
    },
    {
      "column": {
        "table": "kea_data.university.enrollments",
        "column": "final_grade"
      },
      "operator": "is_null",
      "values": []
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "student_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.enrollments",
        "column": "student_id"
      },
      "distinct": true
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.terms",
      "column": "term_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "term_name",
      "direction": "asc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'status' column in the enrollments table indicates the enrollment status of students.",
    "The 'final_grade' column in the enrollments table is null for students without a final grade.",
    "The 'term_name' column in the terms table provides the name of the academic term."
  ]
}
```

Validation: valid


Reference answer:

No matching rows were found. Incomplete registrations are enrollment rows with status incomplete and no final grade. Per-term distinct student counts answer how many students and show where they occur.
