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
    "kea_data.retail.order_items"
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
    }
  ],
  "selected_fields": [
    {
      "name": "total_revenue",
      "kind": "aggregate",
      "column": null,
      "description": "Total revenue from delivered purchases"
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
        "table": "kea_data.retail.order_items",
        "column": "line_total"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.order_items",
      "column": "product_id"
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
    "The merchandise department is not directly available in the provided tables. Assuming that the product_id in the order_items table can be used to identify the department."
  ]
}
```

Validation: valid


Reference answer:

Home: total_revenue=649068.82 | Electronics: total_revenue=649047.32 | Grocery: total_revenue=648982.79 | Beauty: total_revenue=632281.53 | Office: total_revenue=624615.03 | Apparel: total_revenue=621727.90 | Sports: total_revenue=619359.65 | Pets: total_revenue=596881.54.

## retail_002 — retail / aggregation

Question: How many orders were placed through each sales channel, and what was the average basket value per channel, excluding cancelled and payment-failed orders?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.sales_orders"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "channel",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "channel"
      },
      "description": ""
    },
    {
      "name": "order_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "order_id"
      },
      "description": ""
    },
    {
      "name": "avg_basket_value",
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
        "table": "kea_data.retail.sales_orders",
        "column": "status"
      },
      "operator": "not_in",
      "values": [
        "cancelled",
        "payment_failed"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "order_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "order_id"
      },
      "distinct": false
    },
    {
      "output_name": "avg_basket_value",
      "function": "avg",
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
      "column": "channel"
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

marketplace: order_count=1097, average_basket_value=929.8226618049225160 | mobile: order_count=2084, average_basket_value=907.1517994241842610 | store: order_count=3055, average_basket_value=904.7271260229132570 | web: order_count=4205, average_basket_value=920.5118858501783591.

## retail_003 — retail / aggregation

Question: For each state where stores operate, what is the total shipping cost incurred on delivered orders and how many shipments were made?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.shipments",
    "kea_data.retail.sales_orders",
    "kea_data.retail.stores",
    "kea_data.retail.regions"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.shipments",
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
        "region_id"
      ],
      "target_table": "kea_data.retail.regions",
      "target_columns": [
        "region_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "state_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.regions",
        "column": "state_name"
      },
      "description": ""
    },
    {
      "name": "total_shipping_cost",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "shipping_cost"
      },
      "description": ""
    },
    {
      "name": "number_of_shipments",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "shipment_id"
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
      "output_name": "total_shipping_cost",
      "function": "sum",
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "shipping_cost"
      },
      "distinct": false
    },
    {
      "output_name": "number_of_shipments",
      "function": "count",
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "shipment_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.regions",
      "column": "state_name"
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

The validated query returned 15 matching rows. The complete, untruncated answer is recorded in result.rows with columns: state_code, state_name, total_shipping_cost, shipment_count.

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

## retail_005 — retail / aggregation

Question: How many distinct shoppers have placed orders at each store location, and what is the total charged amount per store?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.sales_orders",
    "kea_data.retail.stores"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.sales_orders",
      "source_columns": [
        "store_id"
      ],
      "target_table": "kea_data.retail.stores",
      "target_columns": [
        "store_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "store_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.stores",
        "column": "store_name"
      },
      "description": ""
    },
    {
      "name": "distinct_shoppers",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "customer_id"
      },
      "description": ""
    },
    {
      "name": "total_charged_amount",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "total_amount"
      },
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "distinct_shoppers",
      "function": "count",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "customer_id"
      },
      "distinct": true
    },
    {
      "output_name": "total_charged_amount",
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
      "table": "kea_data.retail.stores",
      "column": "store_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The question is asking for the count of distinct shoppers and the sum of total charged amounts grouped by store name."
  ]
}
```

Validation: valid


Reference answer:

The validated query returned 30 matching rows. The complete, untruncated answer is recorded in result.rows with columns: store_id, store_name, distinct_shoppers, total_charged_amount.

## retail_006 — retail / aggregation

Question: What is the total refund amount grouped by return reason for returns that have been fully refunded?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.returns"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "return_reason",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "return_reason"
      },
      "description": ""
    },
    {
      "name": "total_refund_amount",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "refund_amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.returns",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "refunded"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_refund_amount",
      "function": "sum",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "refund_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.returns",
      "column": "return_reason"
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

changed_mind: total_refund_amount=11630.51 | damaged: total_refund_amount=12135.62 | late_delivery: total_refund_amount=12427.98 | not_as_described: total_refund_amount=10603.57 | other: total_refund_amount=10683.74 | wrong_item: total_refund_amount=10425.86.

## retail_007 — retail / aggregation

Question: For each rewards tier in the loyalty program, what is the average points balance and how many members are currently active?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.loyalty_accounts"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "tier",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "tier"
      },
      "description": ""
    },
    {
      "name": "avg_points_balance",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "points_balance"
      },
      "description": ""
    },
    {
      "name": "active_members_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "active"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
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
      "output_name": "avg_points_balance",
      "function": "avg",
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "points_balance"
      },
      "distinct": false
    },
    {
      "output_name": "active_members_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "loyalty_account_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.loyalty_accounts",
      "column": "tier"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "tier",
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

bronze: average_points_balance=1248.1921921921921922, active_member_count=333 | gold: average_points_balance=1282.1325966850828729, active_member_count=362 | platinum: average_points_balance=1263.0222841225626741, active_member_count=359 | silver: average_points_balance=1183.4843304843304843, active_member_count=351.

## retail_008 — retail / aggregation

Question: What is the total merchandise value sold per supplier, considering only delivered orders, for suppliers with more than 5 products in the catalog?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.order_items",
    "kea_data.retail.sales_orders",
    "kea_data.retail.shipments",
    "kea_data.retail.products",
    "kea_data.retail.suppliers"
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
    },
    {
      "source_table": "kea_data.retail.products",
      "source_columns": [
        "supplier_id"
      ],
      "target_table": "kea_data.retail.suppliers",
      "target_columns": [
        "supplier_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "supplier_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.suppliers",
        "column": "supplier_name"
      },
      "description": ""
    },
    {
      "name": "total_merchandise_value",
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
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_merchandise_value",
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
      "table": "kea_data.retail.suppliers",
      "column": "supplier_name"
    }
  ],
  "derived_calculations": [],
  "having": [
    {
      "metric": "total_merchandise_value",
      "operator": ">",
      "values": [
        0
      ]
    }
  ],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [
    {
      "name": "suppliers_with_more_than_5_products",
      "purpose": "Filter suppliers with more than 5 products"
    }
  ],
  "assumptions": [
    "The 'line_total' column in 'kea_data.retail.order_items' represents the merchandise value of each order item.",
    "The 'status' column in 'kea_data.retail.sales_orders' indicates whether an order has been delivered."
  ]
}
```

Validation: valid


Reference answer:

The validated query returned 60 matching rows. The complete, untruncated answer is recorded in result.rows with columns: supplier_id, supplier_name, total_merchandise_value.

## retail_009 — retail / aggregation

Question: What is the average number of line items per order, grouped by sales channel, for non-cancelled purchases?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.sales_orders",
    "kea_data.retail.order_items"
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
    }
  ],
  "selected_fields": [
    {
      "name": "channel",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "channel"
      },
      "description": ""
    },
    {
      "name": "avg_line_items",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.order_items",
        "column": "order_item_id"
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
      "operator": "!=",
      "values": [
        "cancelled"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "avg_line_items",
      "function": "avg",
      "column": {
        "table": "kea_data.retail.order_items",
        "column": "order_item_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.sales_orders",
      "column": "channel"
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

marketplace: average_line_items_per_order=3.0094664371772806 | mobile: average_line_items_per_order=2.9725420726306466 | store: average_line_items_per_order=2.9896088019559902 | web: average_line_items_per_order=2.9745649263721553.

## retail_010 — retail / aggregation

Question: How many products are currently below their replenishment threshold at each store, grouped by store name and state?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.inventory_stock",
    "kea_data.retail.stores",
    "kea_data.retail.regions"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.inventory_stock",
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
        "region_id"
      ],
      "target_table": "kea_data.retail.regions",
      "target_columns": [
        "region_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "store_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.stores",
        "column": "store_name"
      },
      "description": ""
    },
    {
      "name": "state_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.regions",
        "column": "state_name"
      },
      "description": ""
    },
    {
      "name": "products_below_threshold",
      "kind": "aggregate",
      "column": null,
      "description": "Number of products below their replenishment threshold"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.inventory_stock",
        "column": "quantity_on_hand"
      },
      "operator": "<",
      "values": [
        {
          "table": "kea_data.retail.inventory_stock",
          "column": "reorder_point"
        }
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "products_below_threshold",
      "function": "count",
      "column": {
        "table": "kea_data.retail.inventory_stock",
        "column": "product_id"
      },
      "distinct": true
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.stores",
      "column": "store_name"
    },
    {
      "table": "kea_data.retail.regions",
      "column": "state_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "store_name",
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

The validated query returned 30 matching rows. The complete, untruncated answer is recorded in result.rows with columns: store_id, store_name, state_code, products_below_reorder_point.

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
        "table": "kea_data.retail.sales_orders",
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

## retail_012 — retail / date_period

Question: How many new customer accounts were registered each quarter over the past two years?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're... by quarter and year.']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

2024-07-01: new_customer_count=109 | 2024-10-01: new_customer_count=166 | 2025-01-01: new_customer_count=165 | 2025-04-01: new_customer_count=177 | 2025-07-01: new_customer_count=171 | 2025-10-01: new_customer_count=166 | 2026-01-01: new_customer_count=182 | 2026-04-01: new_customer_count=182 | 2026-07-01: new_customer_count=57.

## retail_013 — retail / date_period

Question: What is the average number of days between when an order is placed and when it is delivered, broken down by sales channel, for orders placed in 2025?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're...', 'direction': 'asc'}]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

marketplace: average_days_to_delivery=5.8987341772151899 | mobile: average_days_to_delivery=5.9715189873417722 | web: average_days_to_delivery=6.0244648318042813.

## retail_014 — retail / date_period

Question: For each month in 2025, how many return requests were submitted and what was the total refund amount for approved returns?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're...', 'direction': 'asc'}]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

2025-01-01: return_request_count=24, approved_refund_amount=null | 2025-02-01: return_request_count=28, approved_refund_amount=null | 2025-03-01: return_request_count=27, approved_refund_amount=null | 2025-04-01: return_request_count=29, approved_refund_amount=null | 2025-05-01: return_request_count=25, approved_refund_amount=null | 2025-06-01: return_request_count=21, approved_refund_amount=null | 2025-07-01: return_request_count=22, approved_refund_amount=null | 2025-08-01: return_request_count=26, approved_refund_amount=null | 2025-09-01: return_request_count=31, approved_refund_amount=null | 2025-10-01: return_request_count=26, approved_refund_amount=null | 2025-11-01: return_request_count=19, approved_refund_amount=null | 2025-12-01: return_request_count=27, approved_refund_amount=null.

## retail_015 — retail / date_period

Question: Which shoppers joined the loyalty program in the first half of 2024 and have made at least 3 purchases since enrolling?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.loyalty_accounts",
    "kea_data.retail.sales_orders"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.loyalty_accounts",
      "source_columns": [
        "customer_id"
      ],
      "target_table": "kea_data.retail.sales_orders",
      "target_columns": [
        "customer_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "customer_id",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "customer_id"
      },
      "description": ""
    },
    {
      "name": "enrolled_at",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "enrolled_at"
      },
      "description": ""
    },
    {
      "name": "order_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "order_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "ordered_at"
      },
      "operator": ">=",
      "values": [
        "2024-01-01"
      ]
    },
    {
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "ordered_at"
      },
      "operator": "<",
      "values": [
        "2024-07-01"
      ]
    }
  ],
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "enrolled_at"
      },
      "operation": "between",
      "unit": null,
      "start": "2024-01-01",
      "end": "2024-06-30",
      "description": ""
    }
  ],
  "aggregations": [
    {
      "output_name": "order_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "order_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.loyalty_accounts",
      "column": "customer_id"
    },
    {
      "table": "kea_data.retail.loyalty_accounts",
      "column": "enrolled_at"
    }
  ],
  "derived_calculations": [],
  "having": [
    {
      "metric": "order_count",
      "operator": ">=",
      "values": [
        3
      ]
    }
  ],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The join between loyalty_accounts and sales_orders is valid through the customer_id field.",
    "The date range for the first half of 2024 is from January 1, 2024, to June 30, 2024."
  ]
}
```

Validation: invalid

- Error: Join is outside the FK graph: retail.loyalty_accounts -> retail.sales_orders.
- Error: Missing bridge table: retail.customers.

Reference answer:

The validated query returned 113 matching rows. The complete, untruncated answer is recorded in result.rows with columns: customer_id, customer_number, first_name, last_name, enrolled_at, purchase_count_since_enrollment.

## retail_016 — retail / date_period

Question: How has the number of failed payment attempts changed month over month during 2025?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.payments"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "month",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.payments",
        "column": "processed_at"
      },
      "description": "Month of the payment attempt"
    },
    {
      "name": "failed_payment_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.payments",
        "column": "payment_id"
      },
      "description": "Count of failed payment attempts"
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
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.retail.payments",
        "column": "processed_at"
      },
      "operation": "between",
      "unit": "month",
      "start": "2025-01-01",
      "end": "2025-12-31",
      "description": "Filter for payments processed during 2025"
    }
  ],
  "aggregations": [
    {
      "output_name": "failed_payment_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.payments",
        "column": "payment_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.payments",
      "column": "processed_at"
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
    "The 'processed_at' column in the payments table contains the timestamp of when the payment was processed, which can be used to extract the month for grouping."
  ]
}
```

Validation: valid


Reference answer:

2025-01-01: failed_attempt_count=18, month_over_month_change=null, month_over_month_percent_change=null | 2025-02-01: failed_attempt_count=12, month_over_month_change=-6, month_over_month_percent_change=-33.3333333333333333 | 2025-03-01: failed_attempt_count=16, month_over_month_change=4, month_over_month_percent_change=33.3333333333333333 | 2025-04-01: failed_attempt_count=20, month_over_month_change=4, month_over_month_percent_change=25.0000000000000000 | 2025-05-01: failed_attempt_count=15, month_over_month_change=-5, month_over_month_percent_change=-25.0000000000000000 | 2025-06-01: failed_attempt_count=14, month_over_month_change=-1, month_over_month_percent_change=-6.6666666666666667 | 2025-07-01: failed_attempt_count=21, month_over_month_change=7, month_over_month_percent_change=50.0000000000000000 | 2025-08-01: failed_attempt_count=19, month_over_month_change=-2, month_over_month_percent_change=-9.5238095238095238 | 2025-09-01: failed_attempt_count=14, month_over_month_change=-5, month_over_month_percent_change=-26.3157894736842105 | 2025-10-01: failed_attempt_count=17, month_over_month_change=3, month_over_month_percent_change=21.4285714285714286 | 2025-11-01: failed_attempt_count=21, month_over_month_change=4, month_over_month_percent_change=23.5294117647058824 | 2025-12-01: failed_attempt_count=17, month_over_month_change=-4, month_over_month_percent_change=-19.0476190476190476.

## retail_017 — retail / date_period

Question: What is the year-over-year growth in the number of delivered orders for each state, comparing 2024 to 2025?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.shipments",
    "kea_data.retail.sales_orders",
    "kea_data.retail.customer_addresses",
    "kea_data.retail.regions"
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
        "shipping_address_id"
      ],
      "target_table": "kea_data.retail.customer_addresses",
      "target_columns": [
        "address_id"
      ]
    },
    {
      "source_table": "kea_data.retail.customer_addresses",
      "source_columns": [
        "region_id"
      ],
      "target_table": "kea_data.retail.regions",
      "target_columns": [
        "region_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "state_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.regions",
        "column": "state_name"
      },
      "description": ""
    },
    {
      "name": "year",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "delivered_at"
      },
      "description": ""
    },
    {
      "name": "delivered_orders_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "shipment_id"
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
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "delivered_at"
      },
      "operation": "between",
      "unit": null,
      "start": "2024-01-01",
      "end": "2024-12-31",
      "description": ""
    },
    {
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "delivered_at"
      },
      "operation": "between",
      "unit": null,
      "start": "2025-01-01",
      "end": "2025-12-31",
      "description": ""
    }
  ],
  "aggregations": [
    {
      "output_name": "delivered_orders_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "shipment_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.regions",
      "column": "state_name"
    },
    {
      "table": "kea_data.retail.shipments",
      "column": "delivered_at"
    }
  ],
  "derived_calculations": [
    {
      "output_name": "year_over_year_growth",
      "kind": "percentage",
      "numerator": "delivered_orders_count_2025",
      "denominator": "delivered_orders_count_2024",
      "description": "Year-over-year growth in the number of delivered orders"
    }
  ],
  "having": [],
  "order_by": [
    {
      "field": "state_name",
      "direction": "asc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [
    {
      "name": "delivered_orders_2024",
      "purpose": "Filter and aggregate delivered orders for the year 2024"
    },
    {
      "name": "delivered_orders_2025",
      "purpose": "Filter and aggregate delivered orders for the year 2025"
    }
  ],
  "assumptions": [
    "The year-over-year growth is calculated as the percentage difference between the number of delivered orders in 2025 and 2024 for each state."
  ]
}
```

Validation: invalid

- Error: Undefined ratio: year_over_year_growth references unknown numerator or denominator.

Reference answer:

The validated query returned 15 matching rows. The complete, untruncated answer is recorded in result.rows with columns: state_code, orders_2024, orders_2025, absolute_growth, year_over_year_growth_percent.

## retail_018 — retail / date_period

Question: How many days on average does it take for returned merchandise to be received after a return is requested, for returns submitted in 2025?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.returns"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "avg_days_to_receive",
      "kind": "aggregate",
      "column": null,
      "description": "Average days from return request to merchandise receipt"
    }
  ],
  "filters": [],
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.retail.returns",
        "column": "requested_at"
      },
      "operation": "between",
      "unit": "year",
      "start": "2025-01-01",
      "end": "2025-12-31",
      "description": "Returns submitted in 2025"
    }
  ],
  "aggregations": [
    {
      "output_name": "avg_days_to_receive",
      "function": "avg",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "date_difference"
      },
      "distinct": false
    }
  ],
  "group_by": [],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The column 'date_difference' is assumed to represent the difference in days between 'requested_at' and 'received_at' for each return."
  ]
}
```

Validation: invalid

- Error: Invalid column: retail.returns.date_difference.

Reference answer:

average_days_to_receive_return: 6.0079365079365079.

## retail_019 — retail / date_period

Question: What is the average order value by day of the week for web channel orders placed in the last 6 months?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.sales_orders"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "day_of_week",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "ordered_at"
      },
      "description": "Day of the week for the order"
    },
    {
      "name": "avg_order_value",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "total_amount"
      },
      "description": "Average order value"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "channel"
      },
      "operator": "=",
      "values": [
        "web"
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
      "start": "-6",
      "end": "0",
      "description": "Orders placed in the last 6 months"
    }
  ],
  "aggregations": [
    {
      "output_name": "avg_order_value",
      "function": "avg",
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
      "field": "day_of_week",
      "direction": "asc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'ordered_at' column in the 'sales_orders' table contains the timestamp of the order placement.",
    "The 'total_amount' column in the 'sales_orders' table represents the order value."
  ]
}
```

Validation: valid


Reference answer:

1: day_name=Monday, average_order_value=905.8850574712643678, order_count=87 | 2: day_name=Tuesday, average_order_value=965.7992682926829268, order_count=82 | 3: day_name=Wednesday, average_order_value=959.4034615384615385, order_count=78 | 4: day_name=Thursday, average_order_value=1037.9539759036144578, order_count=83 | 5: day_name=Friday, average_order_value=906.3523958333333333, order_count=96 | 6: day_name=Saturday, average_order_value=809.8420253164556962, order_count=79 | 7: day_name=Sunday, average_order_value=993.6853571428571429, order_count=84.

## retail_020 — retail / date_period

Question: For each quarter of 2024, how many products were discontinued and what was their average list price?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're...price of the product.']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The validated query returned no matching records.

## retail_021 — retail / ranking

Question: Which 10 shoppers have spent the most on delivered purchases overall, and what is their total spending?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.sales_orders",
    "kea_data.retail.shipments",
    "kea_data.retail.customers"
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
        "customer_id"
      ],
      "target_table": "kea_data.retail.customers",
      "target_columns": [
        "customer_id"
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
      "output_name": "total_spending",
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
  "limit": 10,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

492: customer_number=CUST-0000492, first_name=Ava, last_name=Patel, total_spending=9405.29 | 1262: customer_number=CUST-0001262, first_name=Maya, last_name=Wilson, total_spending=9313.50 | 2316: customer_number=CUST-0002316, first_name=Ava, last_name=Patel, total_spending=9199.98 | 868: customer_number=CUST-0000868, first_name=Priya, last_name=Davis, total_spending=8686.18 | 2465: customer_number=CUST-0002465, first_name=Mateo, last_name=Smith, total_spending=8291.59 | 1845: customer_number=CUST-0001845, first_name=Arjun, last_name=Khan, total_spending=8160.92 | 2151: customer_number=CUST-0002151, first_name=Noah, last_name=Chen, total_spending=7801.83 | 1498: customer_number=CUST-0001498, first_name=Sofia, last_name=Garcia, total_spending=7682.21 | 1101: customer_number=CUST-0001101, first_name=Arjun, last_name=Khan, total_spending=7675.07 | 1365: customer_number=CUST-0001365, first_name=Arjun, last_name=Khan, total_spending=7655.93.

## retail_022 — retail / ranking

Question: What are the top 5 brands by total quantity of units sold in delivered orders?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.order_items",
    "kea_data.retail.sales_orders",
    "kea_data.retail.shipments"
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
  "assumptions": [
    "The brand column is assumed to be available in the products table, even though it was not found in the provided schema. The join path is assumed to be valid based on the foreign key graph provided."
  ]
}
```

Validation: invalid

- Error: Invalid column: retail.products.brand.
- Error: Referenced table omitted from required_tables: retail.products.

Reference answer:

Northstar: units_sold=5527 | Juniper: units_sold=5486 | Harbor: units_sold=5435 | Atlas: units_sold=5384 | Cedar & Co: units_sold=5371.

## retail_023 — retail / ranking

Question: Which 5 stores have the highest ratio of cancelled orders to total orders?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're...e to get store names."]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

19: store_name=Florida Center, cancelled_order_count=30, total_order_count=267, cancellation_ratio_percent=11.2359550561797753 | 14: store_name=Pennsylvania Market, cancelled_order_count=26, total_order_count=257, cancellation_ratio_percent=10.1167315175097276 | 28: store_name=Oregon Market, cancelled_order_count=27, total_order_count=273, cancellation_ratio_percent=9.8901098901098901 | 9: store_name=Massachusetts Center, cancelled_order_count=29, total_order_count=295, cancellation_ratio_percent=9.8305084745762712 | 21: store_name=Washington Center, cancelled_order_count=24, total_order_count=268, cancellation_ratio_percent=8.9552238805970149.

## retail_024 — retail / ranking

Question: What are the bottom 5 merchandise categories by total revenue from delivered orders?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.shipments",
    "kea_data.retail.sales_orders",
    "kea_data.retail.order_items",
    "kea_data.retail.products",
    "kea_data.retail.product_categories"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.shipments",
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
      "name": "category_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.product_categories",
        "column": "category_name"
      },
      "description": ""
    },
    {
      "name": "total_revenue",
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
        "table": "kea_data.retail.order_items",
        "column": "line_total"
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
      "field": "total_revenue",
      "direction": "asc"
    }
  ],
  "limit": 5,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The revenue for each merchandise category is calculated by summing the line_total from the order_items table for products in that category.",
    "Only orders with a status of 'delivered' in the shipments table are considered for revenue calculation."
  ]
}
```

Validation: valid


Reference answer:

21: category_name=Sports 2, total_revenue=114138.88 | 19: category_name=Apparel 2, total_revenue=127515.30 | 22: category_name=Grocery 2, total_revenue=133200.39 | 18: category_name=Home 2, total_revenue=134073.22 | 24: category_name=Office 2, total_revenue=136946.99.

## retail_025 — retail / ranking

Question: Which 10 products have the highest gross margin percentage, calculated as the difference between list price and unit cost divided by list price?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're...identify the products']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

394: sku=SKU-0000394, product_name=Atlas Apparel Item 0394, brand=Atlas, gross_margin_percent=44.1449031171019377 | 879: sku=SKU-0000879, product_name=Lumen Office Item 0879, brand=Lumen, gross_margin_percent=44.1449031171019377 | 104: sku=SKU-0000104, product_name=Northstar Electronics Item 0104, brand=Northstar, gross_margin_percent=44.1417910447761194 | 589: sku=SKU-0000589, product_name=Harbor Grocery Item 0589, brand=Harbor, gross_margin_percent=44.1417910447761194 | 299: sku=SKU-0000299, product_name=Cedar & Co Beauty Item 0299, brand=Cedar & Co, gross_margin_percent=44.1393168117883456 | 784: sku=SKU-0000784, product_name=Northstar Electronics Item 0784, brand=Northstar, gross_margin_percent=44.1393168117883456 | 114: sku=SKU-0000114, product_name=Atlas Apparel Item 0114, brand=Atlas, gross_margin_percent=44.1386518028218080 | 599: sku=SKU-0000599, product_name=Lumen Office Item 0599, brand=Lumen, gross_margin_percent=44.1386518028218080 | 309: sku=SKU-0000309, product_name=Harbor Grocery Item 0309, brand=Harbor, gross_margin_percent=44.1375888870514305 | 794: sku=SKU-0000794, product_name=Atlas Apparel Item 0794, brand=Atlas, gross_margin_percent=44.1375888870514305.

## retail_026 — retail / ranking

Question: Rank the states by their average order value for delivered purchases and show the top 10.

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.sales_orders",
    "kea_data.retail.shipments",
    "kea_data.retail.customer_addresses",
    "kea_data.retail.regions"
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
        "shipping_address_id"
      ],
      "target_table": "kea_data.retail.customer_addresses",
      "target_columns": [
        "address_id"
      ]
    },
    {
      "source_table": "kea_data.retail.customer_addresses",
      "source_columns": [
        "region_id"
      ],
      "target_table": "kea_data.retail.regions",
      "target_columns": [
        "region_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "state_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.regions",
        "column": "state_name"
      },
      "description": ""
    },
    {
      "name": "avg_order_value",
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
      "output_name": "avg_order_value",
      "function": "avg",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "total_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.regions",
      "column": "state_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "avg_order_value",
      "direction": "desc"
    }
  ],
  "limit": 10,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

OR: state_name=Oregon, average_order_value=972.7267639257294430, delivered_order_count=377 | WA: state_name=Washington, average_order_value=942.6786893203883495, delivered_order_count=412 | GA: state_name=Georgia, average_order_value=936.3726571428571429, delivered_order_count=350 | IL: state_name=Illinois, average_order_value=932.1828109452736318, delivered_order_count=402 | MA: state_name=Massachusetts, average_order_value=926.7170505617977528, delivered_order_count=356 | FL: state_name=Florida, average_order_value=923.9107989690721649, delivered_order_count=388 | AZ: state_name=Arizona, average_order_value=916.9439702233250620, delivered_order_count=403 | CO: state_name=Colorado, average_order_value=916.1469230769230769, delivered_order_count=403 | CA: state_name=California, average_order_value=909.7934239130434783, delivered_order_count=368 | PA: state_name=Pennsylvania, average_order_value=908.0030623306233062, delivered_order_count=369.

## retail_027 — retail / ranking

Question: Which 5 suppliers have the longest average lead time, and how many active products does each supply?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.suppliers",
    "kea_data.retail.products"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.suppliers",
      "source_columns": [
        "supplier_id"
      ],
      "target_table": "kea_data.retail.products",
      "target_columns": [
        "supplier_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "supplier_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.suppliers",
        "column": "supplier_name"
      },
      "description": ""
    },
    {
      "name": "avg_lead_time",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.suppliers",
        "column": "lead_time_days"
      },
      "description": ""
    },
    {
      "name": "active_product_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.products",
        "column": "product_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.products",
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
      "output_name": "avg_lead_time",
      "function": "avg",
      "column": {
        "table": "kea_data.retail.suppliers",
        "column": "lead_time_days"
      },
      "distinct": false
    },
    {
      "output_name": "active_product_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.products",
        "column": "product_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.suppliers",
      "column": "supplier_id"
    },
    {
      "table": "kea_data.retail.suppliers",
      "column": "supplier_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "avg_lead_time",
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

49: supplier_name=Juniper Supply 49, average_lead_time_days=56, active_product_count=16 | 48: supplier_name=Northstar Supply 48, average_lead_time_days=55, active_product_count=16 | 47: supplier_name=Lumen Supply 47, average_lead_time_days=54, active_product_count=16 | 46: supplier_name=Canyon Supply 46, average_lead_time_days=53, active_product_count=16 | 45: supplier_name=Harbor Supply 45, average_lead_time_days=52, active_product_count=16.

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

## retail_029 — retail / ranking

Question: Which 10 products have been returned most frequently, and what is the most common return reason for each?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.returns",
    "kea_data.retail.order_items",
    "kea_data.retail.products"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.returns",
      "source_columns": [
        "order_item_id"
      ],
      "target_table": "kea_data.retail.order_items",
      "target_columns": [
        "order_item_id"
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
      "name": "product_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.products",
        "column": "product_name"
      },
      "description": ""
    },
    {
      "name": "return_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "return_id"
      },
      "description": ""
    },
    {
      "name": "most_common_return_reason",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "return_reason"
      },
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "return_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "return_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.products",
      "column": "product_id"
    },
    {
      "table": "kea_data.retail.products",
      "column": "product_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "return_count",
      "direction": "desc"
    }
  ],
  "limit": 10,
  "distinct": false,
  "ctes": [
    {
      "name": "most_common_return_reason",
      "purpose": "To find the most common return reason for each product"
    }
  ],
  "assumptions": [
    "The most common return reason for each product can be determined by counting the occurrences of each return reason and selecting the one with the highest count."
  ]
}
```

Validation: invalid

- Error: Aggregation grain mismatch: kea_data.retail.returns.return_reason is selected but not grouped.

Reference answer:

148: sku=SKU-0000148, product_name=Mosaic Sports Item 0148, return_count=5, most_common_return_reason=other, most_common_reason_count=2 | 237: sku=SKU-0000237, product_name=Harbor Grocery Item 0237, return_count=5, most_common_return_reason=wrong_item, most_common_reason_count=2 | 494: sku=SKU-0000494, product_name=Canyon Pets Item 0494, return_count=5, most_common_return_reason=damaged, most_common_reason_count=1 | 864: sku=SKU-0000864, product_name=Northstar Electronics Item 0864, return_count=5, most_common_return_reason=changed_mind, most_common_reason_count=3 | 878: sku=SKU-0000878, product_name=Canyon Pets Item 0878, return_count=5, most_common_return_reason=late_delivery, most_common_reason_count=2 | 22: sku=SKU-0000022, product_name=Canyon Pets Item 0022, return_count=4, most_common_return_reason=wrong_item, most_common_reason_count=2 | 130: sku=SKU-0000130, product_name=Atlas Apparel Item 0130, return_count=4, most_common_return_reason=other, most_common_reason_count=2 | 253: sku=SKU-0000253, product_name=Harbor Grocery Item 0253, return_count=4, most_common_return_reason=not_as_described, most_common_reason_count=2 | 284: sku=SKU-0000284, product_name=Mosaic Sports Item 0284, return_count=4, most_common_return_reason=changed_mind, most_common_reason_count=1 | 291: sku=SKU-0000291, product_name=Cedar & Co Beauty Item 0291, return_count=4, most_common_return_reason=damaged, most_common_reason_count=3.

## retail_030 — retail / ranking

Question: What are the top 5 store locations by the number of distinct employees currently working there?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.employees",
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
    }
  ],
  "selected_fields": [
    {
      "name": "store_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.stores",
        "column": "store_name"
      },
      "description": ""
    },
    {
      "name": "distinct_employee_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.employees",
        "column": "employee_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.employees",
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
      "output_name": "distinct_employee_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.employees",
        "column": "employee_id"
      },
      "distinct": true
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.stores",
      "column": "store_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "distinct_employee_count",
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

1: store_name=California Center, city=Seattle, state_code=CA, active_employee_count=20 | 2: store_name=Texas Market, city=Denver, state_code=TX, active_employee_count=20 | 3: store_name=New York Center, city=Chicago, state_code=NY, active_employee_count=20 | 4: store_name=Florida Market, city=Boston, state_code=FL, active_employee_count=20 | 5: store_name=Illinois Center, city=Phoenix, state_code=IL, active_employee_count=20.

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
    },
    {
      "name": "order_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.payments",
        "column": "payment_id"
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
    },
    {
      "output_name": "order_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.payments",
        "column": "payment_id"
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
    "The 'status' column in the 'payments' table indicates the payment failure status."
  ]
}
```

Validation: valid


Reference answer:

bank_transfer: payment_failed_order_count=155, total_charged_amount=136055.85 | credit_card: payment_failed_order_count=134, total_charged_amount=123792.07 | debit_card: payment_failed_order_count=141, total_charged_amount=119474.76 | gift_card: payment_failed_order_count=144, total_charged_amount=126591.97 | wallet: payment_failed_order_count=159, total_charged_amount=156905.52.

## retail_032 — retail / status_failure

Question: What percentage of all shipments experienced a delivery failure or were returned to sender?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipments",
    "kea_data.logistics.delivery_attempts"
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
    }
  ],
  "selected_fields": [
    {
      "name": "total_shipments",
      "kind": "aggregate",
      "column": null,
      "description": ""
    },
    {
      "name": "failed_shipments",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "attempt_status"
      },
      "operator": "in",
      "values": [
        "address_issue",
        "damaged",
        "recipient_unavailable",
        "refused"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_shipments",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "shipment_id"
      },
      "distinct": true
    },
    {
      "output_name": "failed_shipments",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "delivery_attempt_id"
      },
      "distinct": true
    }
  ],
  "group_by": [],
  "derived_calculations": [
    {
      "output_name": "percentage_failed",
      "kind": "percentage",
      "numerator": "failed_shipments",
      "denominator": "total_shipments",
      "description": "Percentage of shipments that experienced a delivery failure or were returned to sender"
    }
  ],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "Delivery failures are indicated by attempt_status values: address_issue, damaged, recipient_unavailable, refused."
  ]
}
```

Validation: valid


Reference answer:

total_shipment_count: 6396; failed_or_returned_shipment_count: 0; failed_or_returned_percentage: 0.00000000000000000000.

## retail_033 — retail / status_failure

Question: How many return requests are still pending without being received, and what is the average time since they were requested?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.returns"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "pending_return_count",
      "kind": "aggregate",
      "column": null,
      "description": ""
    },
    {
      "name": "avg_time_since_requested",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.returns",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "requested"
      ]
    },
    {
      "column": {
        "table": "kea_data.retail.returns",
        "column": "received_at"
      },
      "operator": "is_null",
      "values": []
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "pending_return_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "return_id"
      },
      "distinct": false
    },
    {
      "output_name": "avg_time_since_requested",
      "function": "avg",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "requested_at"
      },
      "distinct": false
    }
  ],
  "group_by": [],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The average time since requested is calculated using the current timestamp as the reference point."
  ]
}
```

Validation: invalid

- Error: Invalid aggregation: AVG requires numeric column, got retail.returns.requested_at (timestamp with time zone).

Reference answer:

pending_unreceived_return_count: 440; average_days_since_requested: 618.5113636363636364.

## retail_034 — retail / status_failure

Question: Which shoppers have had their accounts blocked, and how many past orders did each of those blocked patrons place before being blocked?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.customers",
    "kea_data.retail.sales_orders"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.sales_orders",
      "source_columns": [
        "customer_id"
      ],
      "target_table": "kea_data.retail.customers",
      "target_columns": [
        "customer_id"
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
      "name": "customer_number",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.customers",
        "column": "customer_number"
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
      "name": "email",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.customers",
        "column": "email"
      },
      "description": ""
    },
    {
      "name": "order_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "order_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.customers",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "blocked"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "order_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "order_id"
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
      "column": "customer_number"
    },
    {
      "table": "kea_data.retail.customers",
      "column": "first_name"
    },
    {
      "table": "kea_data.retail.customers",
      "column": "last_name"
    },
    {
      "table": "kea_data.retail.customers",
      "column": "email"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "order_count",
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


Reference answer:

This cannot be computed from the retail schema because it does not store customers.blocked_at or a customer_status_history event timestamp.

## retail_035 — retail / status_failure

Question: How many customers who registered do not have a phone number on file, and of those, how many have placed at least one order?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.customers",
    "kea_data.retail.sales_orders"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.sales_orders",
      "source_columns": [
        "customer_id"
      ],
      "target_table": "kea_data.retail.customers",
      "target_columns": [
        "customer_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "total_customers_without_phone",
      "kind": "aggregate",
      "column": null,
      "description": ""
    },
    {
      "name": "customers_with_orders",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.customers",
        "column": "phone"
      },
      "operator": "is_null",
      "values": []
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_customers_without_phone",
      "function": "count",
      "column": {
        "table": "kea_data.retail.customers",
        "column": "customer_id"
      },
      "distinct": true
    },
    {
      "output_name": "customers_with_orders",
      "function": "count",
      "column": {
        "table": "kea_data.retail.customers",
        "column": "customer_id"
      },
      "distinct": true
    }
  ],
  "group_by": [],
  "derived_calculations": [],
  "having": [
    {
      "metric": "customers_with_orders",
      "operator": ">",
      "values": [
        0
      ]
    }
  ],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "Customers without a phone number are identified by the 'phone' column being null in the 'customers' table.",
    "Customers who have placed at least one order are identified by having at least one record in the 'sales_orders' table."
  ]
}
```

Validation: valid


Reference answer:

customers_without_phone: 0; customers_without_phone_with_order: 0.

## retail_036 — retail / status_failure

Question: What fraction of all payment attempts have failed, grouped by the failure reason code?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.delivery_attempts"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "failure_reason",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "failure_reason"
      },
      "description": ""
    },
    {
      "name": "total_payment_attempts",
      "kind": "aggregate",
      "column": null,
      "description": "Total number of payment attempts"
    },
    {
      "name": "failed_payment_attempts",
      "kind": "aggregate",
      "column": null,
      "description": "Number of failed payment attempts"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "attempt_status"
      },
      "operator": "!=",
      "values": [
        "delivered"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_payment_attempts",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "delivery_attempt_id"
      },
      "distinct": false
    },
    {
      "output_name": "failed_payment_attempts",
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
      "table": "kea_data.logistics.delivery_attempts",
      "column": "failure_reason"
    }
  ],
  "derived_calculations": [
    {
      "output_name": "failure_fraction",
      "kind": "ratio",
      "numerator": "failed_payment_attempts",
      "denominator": "total_payment_attempts",
      "description": "Fraction of payment attempts that failed"
    }
  ],
  "having": [],
  "order_by": [
    {
      "field": "failure_fraction",
      "direction": "desc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'attempt_status' column in the 'delivery_attempts' table indicates whether a payment attempt was successful or failed. A status of 'delivered' indicates a successful payment attempt, while any other status indicates a failed payment attempt."
  ]
}
```

Validation: valid


Reference answer:

failure_code: insufficient_funds; failed_attempt_count: 733; total_attempt_count: 12000; fraction_of_all_attempts: 0.06108333333333333333; percent_of_all_attempts: 6.1083333333333333.

## retail_037 — retail / status_failure

Question: How many loyalty accounts have no recorded last activity date, and what tier are those dormant accounts in?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.loyalty_accounts"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "count",
      "kind": "aggregate",
      "column": null,
      "description": "Count of loyalty accounts with no last activity date"
    },
    {
      "name": "tier",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "tier"
      },
      "description": "Tier of the loyalty account"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "last_activity_at"
      },
      "operator": "is_null",
      "values": []
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "count",
      "function": "count",
      "column": null,
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.loyalty_accounts",
      "column": "tier"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'last_activity_at' column in the 'loyalty_accounts' table indicates the last time the loyalty account was active. A null value in this column means the account has no recorded last activity date."
  ]
}
```

Validation: valid


Reference answer:

bronze: accounts_without_last_activity=39 | gold: accounts_without_last_activity=37 | platinum: accounts_without_last_activity=33 | silver: accounts_without_last_activity=38.

## retail_038 — retail / status_failure

Question: List all rejected return requests along with the original order total, the product name, and the buyer's name.

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.returns",
    "kea_data.retail.order_items",
    "kea_data.retail.products",
    "kea_data.retail.sales_orders"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.returns",
      "source_columns": [
        "order_item_id"
      ],
      "target_table": "kea_data.retail.order_items",
      "target_columns": [
        "order_item_id"
      ]
    },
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
      "name": "return_id",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "return_id"
      },
      "description": ""
    },
    {
      "name": "return_number",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "return_number"
      },
      "description": ""
    },
    {
      "name": "return_reason",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "return_reason"
      },
      "description": ""
    },
    {
      "name": "status",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "status"
      },
      "description": ""
    },
    {
      "name": "requested_at",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "requested_at"
      },
      "description": ""
    },
    {
      "name": "received_at",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "received_at"
      },
      "description": ""
    },
    {
      "name": "refund_amount",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "refund_amount"
      },
      "description": ""
    },
    {
      "name": "order_total",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "total_amount"
      },
      "description": ""
    },
    {
      "name": "product_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.products",
        "column": "product_name"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.returns",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "rejected"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [],
  "group_by": [],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The buyer's name is not directly available in the provided tables. The closest available information is the customer_id from the sales_orders table, which can be used to identify the buyer."
  ]
}
```

Validation: valid


Reference answer:

The validated query returned 220 matching rows. The complete, untruncated answer is recorded in result.rows with columns: return_id, return_number, requested_at, order_number, original_order_total, product_name, customer_id, first_name, last_name.

## retail_039 — retail / status_failure

Question: Which stores have had shipments that were cancelled after the label was created, and how many such cancellations occurred per store?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.shipments",
    "kea_data.retail.sales_orders",
    "kea_data.retail.stores"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.shipments",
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
        "store_id"
      ],
      "target_table": "kea_data.retail.stores",
      "target_columns": [
        "store_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "store_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.stores",
        "column": "store_name"
      },
      "description": ""
    },
    {
      "name": "cancellation_count",
      "kind": "aggregate",
      "column": null,
      "description": "Number of cancelled shipments after label creation"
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
        "cancelled"
      ]
    }
  ],
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "cancelled_at"
      },
      "operation": "between",
      "unit": null,
      "start": "label_created_at",
      "end": "now",
      "description": "Cancelled after label was created"
    }
  ],
  "aggregations": [
    {
      "output_name": "cancellation_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "shipment_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.stores",
      "column": "store_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "cancellation_count",
      "direction": "desc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'label_created_at' timestamp is not explicitly available in the schema, but it can be inferred from the shipment status transition to 'label_created'.",
    "The 'cancelled_at' timestamp in the sales_orders table is used to determine if a shipment was cancelled after the label was created."
  ]
}
```

Validation: valid

- Warning: Value not present in supplied samples for retail.shipments.status: cancelled.

Reference answer:

This cannot be computed from the retail schema because it does not store shipment status history with label_created_at and cancelled_at (or equivalent events).

## retail_040 — retail / status_failure

Question: How many corporate employees have no assigned home store, and what are their job titles?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.employees"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "count",
      "kind": "aggregate",
      "column": null,
      "description": "Count of corporate employees with no assigned home store"
    },
    {
      "name": "job_title",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.employees",
        "column": "job_title"
      },
      "description": "Job titles of corporate employees with no assigned home store"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.employees",
        "column": "store_id"
      },
      "operator": "is_null",
      "values": []
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "count",
      "function": "count",
      "column": null,
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.employees",
      "column": "job_title"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "Corporate employees are those without an assigned home store (store_id is null)."
  ]
}
```

Validation: valid


Reference answer:

job_title: Corporate Analyst; employee_count: 20; total_corporate_employees_without_store: 20.

## retail_041 — retail / advanced_multi_hop

Question: For each state, what is the total revenue from delivered web and mobile orders placed by loyalty members, broken down by loyalty tier?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.loyalty_accounts",
    "kea_data.retail.sales_orders",
    "kea_data.retail.shipments",
    "kea_data.retail.customer_addresses",
    "kea_data.retail.regions"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.loyalty_accounts",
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
      "target_table": "kea_data.retail.shipments",
      "target_columns": [
        "order_id"
      ]
    },
    {
      "source_table": "kea_data.retail.sales_orders",
      "source_columns": [
        "shipping_address_id"
      ],
      "target_table": "kea_data.retail.customer_addresses",
      "target_columns": [
        "address_id"
      ]
    },
    {
      "source_table": "kea_data.retail.customer_addresses",
      "source_columns": [
        "region_id"
      ],
      "target_table": "kea_data.retail.regions",
      "target_columns": [
        "region_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "state_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.regions",
        "column": "state_name"
      },
      "description": ""
    },
    {
      "name": "tier",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "tier"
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
        "table": "kea_data.retail.sales_orders",
        "column": "channel"
      },
      "operator": "in",
      "values": [
        "web",
        "mobile"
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
      "table": "kea_data.retail.regions",
      "column": "state_name"
    },
    {
      "table": "kea_data.retail.loyalty_accounts",
      "column": "tier"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'total_amount' column in the 'sales_orders' table represents the revenue for each order.",
    "The 'state_name' column in the 'regions' table is used to identify the state for each order.",
    "The 'tier' column in the 'loyalty_accounts' table is used to categorize customers by their loyalty tier."
  ]
}
```

Validation: invalid

- Error: Join is outside the FK graph: retail.loyalty_accounts -> retail.sales_orders.
- Error: Missing bridge table: retail.customers.

Reference answer:

The validated query returned 60 matching rows. The complete, untruncated answer is recorded in result.rows with columns: state_code, tier, total_revenue.

## retail_042 — retail / advanced_multi_hop

Question: Which merchandise departments have the highest return rate as a percentage of delivered order lines, considering only products supplied by active suppliers?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're...: 'desc'}], 'limit': 10}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

Pets: delivered_order_line_count=2223, returned_order_line_count=133, return_rate_percent=5.9829059829059829 | Grocery: delivered_order_line_count=2273, returned_order_line_count=134, return_rate_percent=5.8952925648922129 | Apparel: delivered_order_line_count=2263, returned_order_line_count=132, return_rate_percent=5.8329650905877154 | Office: delivered_order_line_count=2396, returned_order_line_count=135, return_rate_percent=5.6343906510851419 | Electronics: delivered_order_line_count=2272, returned_order_line_count=126, return_rate_percent=5.5457746478873239 | Home: delivered_order_line_count=2332, returned_order_line_count=129, return_rate_percent=5.5317324185248714 | Beauty: delivered_order_line_count=2433, returned_order_line_count=134, return_rate_percent=5.5076037813399096 | Sports: delivered_order_line_count=2266, returned_order_line_count=123, return_rate_percent=5.4280670785525154.

## retail_043 — retail / advanced_multi_hop

Question: For each store in California, what is the total value of items sold from products whose parent merchandise category is Electronics, for delivered orders only?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.stores",
    "kea_data.retail.sales_orders",
    "kea_data.retail.order_items",
    "kea_data.retail.products",
    "kea_data.retail.product_categories"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.stores",
      "source_columns": [
        "store_id"
      ],
      "target_table": "kea_data.retail.sales_orders",
      "target_columns": [
        "store_id"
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
        "table": "kea_data.retail.stores",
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
        "table": "kea_data.retail.stores",
        "column": "state"
      },
      "operator": "=",
      "values": [
        "CA"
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
    },
    {
      "column": {
        "table": "kea_data.retail.product_categories",
        "column": "category_name"
      },
      "operator": "=",
      "values": [
        "Electronics"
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
      "table": "kea_data.retail.stores",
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
    "The state column is assumed to be available in the stores table.",
    "The join path is assumed to be valid based on the provided foreign key graph."
  ]
}
```

Validation: invalid

- Error: Invalid table: retail.stores.
- Error: Invalid column: retail.stores.store_id.
- Error: Invalid column: retail.stores.state.
- Error: Join is outside the FK graph: retail.stores -> retail.sales_orders.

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
      "name": "employee_id",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.employees",
        "column": "employee_id"
      },
      "description": ""
    },
    {
      "name": "first_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.employees",
        "column": "first_name"
      },
      "description": ""
    },
    {
      "name": "last_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.employees",
        "column": "last_name"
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
    },
    {
      "table": "kea_data.retail.employees",
      "column": "first_name"
    },
    {
      "table": "kea_data.retail.employees",
      "column": "last_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "Employees with a manager_employee_id are considered managers.",
    "Only orders with status 'delivered' are considered for revenue calculation."
  ]
}
```

Validation: valid


Reference answer:

The validated query returned 30 matching rows. The complete, untruncated answer is recorded in result.rows with columns: employee_id, first_name, last_name, job_title, store_id, store_name, direct_report_count, assigned_store_delivered_revenue.

## retail_045 — retail / advanced_multi_hop

Question: For each brand, what percentage of delivered orders had a late delivery, where the shipment arrived after its estimated delivery date?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're...', 'direction': 'asc'}]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

Atlas: delivered_order_count=1339, late_delivered_order_count=604, late_delivery_percent=45.1082897684839432 | Canyon: delivered_order_count=1290, late_delivered_order_count=588, late_delivery_percent=45.5813953488372093 | Cedar & Co: delivered_order_count=1330, late_delivered_order_count=601, late_delivery_percent=45.1879699248120301 | Harbor: delivered_order_count=1352, late_delivered_order_count=613, late_delivery_percent=45.3402366863905325 | Juniper: delivered_order_count=1330, late_delivered_order_count=600, late_delivery_percent=45.1127819548872180 | Lumen: delivered_order_count=1289, late_delivered_order_count=572, late_delivery_percent=44.3754848719937936 | Mosaic: delivered_order_count=1283, late_delivered_order_count=589, late_delivery_percent=45.9080280592361652 | Northstar: delivered_order_count=1338, late_delivered_order_count=608, late_delivery_percent=45.4409566517189836.

## retail_046 — retail / advanced_multi_hop

Question: What is the total spending by shoppers in Texas who are platinum loyalty members, broken down by sub-category within the Apparel department hierarchy?

Planner response:

```json
null
```

Validation: invalid

- Planner error: The schema covers too few material question concepts to support an answer.


Reference answer:

27: subcategory_name=Apparel 3, total_spending=2020.47 | 35: subcategory_name=Apparel 4, total_spending=1504.96 | 19: subcategory_name=Apparel 2, total_spending=867.91 | 11: subcategory_name=Apparel 1, total_spending=530.00.

## retail_047 — retail / advanced_multi_hop

Question: For each store, show the number of active employees, the total on-hand inventory value calculated as quantity times list price, and the total delivered order revenue for 2025.

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're...ity times list price'}]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The validated query returned 30 matching rows. The complete, untruncated answer is recorded in result.rows with columns: store_id, store_name, active_employee_count, on_hand_inventory_value, delivered_revenue_2025.

## retail_048 — retail / advanced_multi_hop

Question: Which active shoppers have placed orders across more than one sales channel, received at least one refund, and are enrolled in the loyalty program?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.loyalty_accounts",
    "kea_data.retail.sales_orders",
    "kea_data.retail.returns",
    "kea_data.retail.order_items",
    "kea_data.retail.customers"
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
    },
    {
      "source_table": "kea_data.retail.order_items",
      "source_columns": [
        "order_item_id"
      ],
      "target_table": "kea_data.retail.returns",
      "target_columns": [
        "order_item_id"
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
      "name": "customer_number",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.customers",
        "column": "customer_number"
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
      "name": "email",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.customers",
        "column": "email"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.loyalty_accounts",
        "column": "active"
      },
      "operator": "=",
      "values": [
        "true"
      ]
    },
    {
      "column": {
        "table": "kea_data.retail.customers",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "active"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "order_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "order_id"
      },
      "distinct": true
    },
    {
      "output_name": "channel_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "channel"
      },
      "distinct": true
    },
    {
      "output_name": "return_count",
      "function": "count",
      "column": {
        "table": "kea_data.retail.returns",
        "column": "return_id"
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
      "column": "customer_number"
    },
    {
      "table": "kea_data.retail.customers",
      "column": "first_name"
    },
    {
      "table": "kea_data.retail.customers",
      "column": "last_name"
    },
    {
      "table": "kea_data.retail.customers",
      "column": "email"
    }
  ],
  "derived_calculations": [],
  "having": [
    {
      "metric": "channel_count",
      "operator": ">",
      "values": [
        1
      ]
    },
    {
      "metric": "return_count",
      "operator": ">",
      "values": [
        0
      ]
    }
  ],
  "order_by": [
    {
      "field": "last_name",
      "direction": "asc"
    },
    {
      "field": "first_name",
      "direction": "asc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'active' column in the loyalty_accounts table indicates whether the customer is enrolled in the loyalty program.",
    "The 'status' column in the customers table indicates whether the customer account is active."
  ]
}
```

Validation: valid


Reference answer:

The validated query returned 97 matching rows. The complete, untruncated answer is recorded in result.rows with columns: customer_id, customer_number, first_name, last_name, tier, distinct_sales_channels, refunded_return_count.

## retail_049 — retail / advanced_multi_hop

Question: For suppliers whose products have been returned with a reason of damaged, what is the average lead time and how many distinct products of theirs were returned as damaged?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.suppliers",
    "kea_data.retail.products",
    "kea_data.retail.order_items",
    "kea_data.retail.returns"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.suppliers",
      "source_columns": [
        "supplier_id"
      ],
      "target_table": "kea_data.retail.products",
      "target_columns": [
        "supplier_id"
      ]
    },
    {
      "source_table": "kea_data.retail.products",
      "source_columns": [
        "product_id"
      ],
      "target_table": "kea_data.retail.order_items",
      "target_columns": [
        "product_id"
      ]
    },
    {
      "source_table": "kea_data.retail.order_items",
      "source_columns": [
        "order_item_id"
      ],
      "target_table": "kea_data.retail.returns",
      "target_columns": [
        "order_item_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "supplier_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.suppliers",
        "column": "supplier_name"
      },
      "description": ""
    },
    {
      "name": "avg_lead_time",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.suppliers",
        "column": "lead_time_days"
      },
      "description": ""
    },
    {
      "name": "distinct_products_returned",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.products",
        "column": "product_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.retail.returns",
        "column": "return_reason"
      },
      "operator": "=",
      "values": [
        "damaged"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "avg_lead_time",
      "function": "avg",
      "column": {
        "table": "kea_data.retail.suppliers",
        "column": "lead_time_days"
      },
      "distinct": false
    },
    {
      "output_name": "distinct_products_returned",
      "function": "count",
      "column": {
        "table": "kea_data.retail.products",
        "column": "product_id"
      },
      "distinct": true
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.suppliers",
      "column": "supplier_id"
    },
    {
      "table": "kea_data.retail.suppliers",
      "column": "supplier_name"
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

The validated query returned 59 matching rows. The complete, untruncated answer is recorded in result.rows with columns: supplier_id, supplier_name, average_lead_time_days, distinct_products_returned_damaged.

## retail_050 — retail / advanced_multi_hop

Question: What is the total tax collected per state for delivered orders where the buyer's shipping address is in a different state than the store that processed the order?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.sales_orders",
    "kea_data.retail.shipments",
    "kea_data.retail.customer_addresses",
    "kea_data.retail.regions"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.sales_orders",
      "source_columns": [
        "shipping_address_id"
      ],
      "target_table": "kea_data.retail.customer_addresses",
      "target_columns": [
        "address_id"
      ]
    },
    {
      "source_table": "kea_data.retail.customer_addresses",
      "source_columns": [
        "region_id"
      ],
      "target_table": "kea_data.retail.regions",
      "target_columns": [
        "region_id"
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
    }
  ],
  "selected_fields": [
    {
      "name": "state_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.regions",
        "column": "state_name"
      },
      "description": ""
    },
    {
      "name": "total_tax",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "tax_amount"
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
      "output_name": "total_tax",
      "function": "sum",
      "column": {
        "table": "kea_data.retail.sales_orders",
        "column": "tax_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.retail.regions",
      "column": "state_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The question implies that the buyer's shipping address is in a different state than the store that processed the order. However, since the store information is not available in the provided tables, we are assuming that the question is only about the shipping address state and the tax collected in that state."
  ]
}
```

Validation: valid


Reference answer:

The validated query returned 15 matching rows. The complete, untruncated answer is recorded in result.rows with columns: shipping_state_code, shipping_state_name, total_tax_collected, delivered_order_count.

## university_001 — university / aggregation

Question: What is the total scholarship funding disbursed per academic year, grouped by degree level of the associated program?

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
      "name": "academic_year",
      "kind": "column",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "academic_year"
      },
      "description": ""
    },
    {
      "name": "degree_level",
      "kind": "column",
      "column": {
        "table": "kea_data.university.programs",
        "column": "degree_level"
      },
      "description": ""
    },
    {
      "name": "total_funding",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "award_amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "disbursed"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_funding",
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
      "table": "kea_data.university.scholarships",
      "column": "academic_year"
    },
    {
      "table": "kea_data.university.programs",
      "column": "degree_level"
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

The validated query returns 5 rows. The first three in the requested order are: academic_year=2025-26, degree_level=associate, disbursed_amount=440000.00; academic_year=2025-26, degree_level=bachelor, disbursed_amount=200000.00; academic_year=2025-26, degree_level=certificate, disbursed_amount=680000.00. Complete values are in result.rows.

## university_002 — university / aggregation

Question: How many course sections are offered per campus per term, and what is the average section capacity?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.sections",
    "kea_data.university.buildings",
    "kea_data.university.campuses"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.sections",
      "source_columns": [
        "building_id"
      ],
      "target_table": "kea_data.university.buildings",
      "target_columns": [
        "building_id"
      ]
    },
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
      "name": "term_id",
      "kind": "column",
      "column": {
        "table": "kea_data.university.sections",
        "column": "term_id"
      },
      "description": ""
    },
    {
      "name": "section_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.sections",
        "column": "section_id"
      },
      "description": ""
    },
    {
      "name": "avg_capacity",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.sections",
        "column": "capacity"
      },
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "section_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.sections",
        "column": "section_id"
      },
      "distinct": false
    },
    {
      "output_name": "avg_capacity",
      "function": "avg",
      "column": {
        "table": "kea_data.university.sections",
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
      "table": "kea_data.university.sections",
      "column": "term_id"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The term_id column in the sections table represents the term for each section."
  ]
}
```

Validation: valid


Reference answer:

The validated query returns 72 rows. The first three in the requested order are: campus_name=Downtown Campus, term_name=Spring 2023, start_date=2023-01-10, section_count=96, average_section_capacity=51.00; campus_name=Harbor Campus, term_name=Spring 2023, start_date=2023-01-10, section_count=96, average_section_capacity=45.00; campus_name=Innovation Campus, term_name=Spring 2023, start_date=2023-01-10, section_count=96, average_section_capacity=48.00. Complete values are in result.rows.

## university_003 — university / aggregation

Question: For each academic department, what is the total annual salary expenditure for active faculty?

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
      "name": "department_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.departments",
        "column": "department_name"
      },
      "description": ""
    },
    {
      "name": "total_annual_salary",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "annual_salary"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.faculty",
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
      "output_name": "total_annual_salary",
      "function": "sum",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "annual_salary"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.departments",
      "column": "department_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'active' column in the faculty table indicates whether the faculty member is currently active."
  ]
}
```

Validation: valid


Reference answer:

The validated query returns 50 rows. The first three in the requested order are: department_code=DPT-039, department_name=Nursing Studies 39, active_faculty_count=12, annual_salary_expenditure=1592100.00; department_code=DPT-038, department_name=Engineering Studies 38, active_faculty_count=12, annual_salary_expenditure=1574700.00; department_code=DPT-029, department_name=Nursing Studies 29, active_faculty_count=12, annual_salary_expenditure=1548600.00. Complete values are in result.rows.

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
  "order_by": [
    {
      "field": "assignment_type",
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

Validated results (3 rows): assignment_type=homework, graded_submission_count=8450, average_score=23.29; assignment_type=project, graded_submission_count=8280, average_score=77.67; assignment_type=quiz, graded_submission_count=8400, average_score=38.59.

## university_005 — university / aggregation

Question: How many students are enrolled in each degree program, grouped by degree level, for currently active students only?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.students",
    "kea_data.university.programs"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.students",
      "source_columns": [
        "declared_program_id"
      ],
      "target_table": "kea_data.university.programs",
      "target_columns": [
        "program_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "degree_level",
      "kind": "column",
      "column": {
        "table": "kea_data.university.programs",
        "column": "degree_level"
      },
      "description": ""
    },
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
      "name": "student_count",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.students",
        "column": "academic_status"
      },
      "operator": "=",
      "values": [
        "active"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "student_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.students",
        "column": "student_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.programs",
      "column": "degree_level"
    },
    {
      "table": "kea_data.university.programs",
      "column": "program_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "degree_level",
      "direction": "asc"
    },
    {
      "field": "program_name",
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

The validated query returns 120 rows. The first three in the requested order are: degree_level=associate, program_code=PRG-0091, program_name=Associate in Computer Science 91, active_student_count=23; degree_level=associate, program_code=PRG-0026, program_name=Associate in Mathematics 26, active_student_count=22; degree_level=associate, program_code=PRG-0076, program_name=Associate in Mathematics 76, active_student_count=22. Complete values are in result.rows.

## university_006 — university / aggregation

Question: What is the total number of completed credit hours earned by students in each department, based on completed enrollments?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.enrollments",
    "kea_data.university.students",
    "kea_data.university.programs",
    "kea_data.university.departments",
    "kea_data.university.courses"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.enrollments",
      "source_columns": [
        "student_id"
      ],
      "target_table": "kea_data.university.students",
      "target_columns": [
        "student_id"
      ]
    },
    {
      "source_table": "kea_data.university.students",
      "source_columns": [
        "declared_program_id"
      ],
      "target_table": "kea_data.university.programs",
      "target_columns": [
        "program_id"
      ]
    },
    {
      "source_table": "kea_data.university.programs",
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
      "name": "department_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.departments",
        "column": "department_name"
      },
      "description": ""
    },
    {
      "name": "total_credit_hours",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.courses",
        "column": "credits"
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
        "completed"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_credit_hours",
      "function": "sum",
      "column": {
        "table": "kea_data.university.courses",
        "column": "credits"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.departments",
      "column": "department_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The question implies that the credit hours for completed enrollments should be summed up for each department.",
    "The join path connects enrollments to departments via students and programs.",
    "The courses table is not directly needed for the join path but is required to get the credit hours."
  ]
}
```

Validation: invalid

- Error: Join path does not connect university.enrollments to university.courses.

Reference answer:

The validated query returns 50 rows. The first three in the requested order are: department_code=DPT-041, department_name=Computer Science Studies 41, completed_enrollment_count=311, completed_credit_hours=1139.00; department_code=DPT-029, department_name=Nursing Studies 29, completed_enrollment_count=310, completed_credit_hours=1120.00; department_code=DPT-003, department_name=School of Economics, completed_enrollment_count=312, completed_credit_hours=1116.00. Complete values are in result.rows.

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
      "column": null,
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
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

The validated query returns 12 rows. The first three in the requested order are: campus_name=Canyon Campus, building_type=academic, active_building_count=7, total_building_capacity=3220; campus_name=Capitol Campus, building_type=administrative, active_building_count=7, total_building_capacity=2965; campus_name=Coastal Campus, building_type=administrative, active_building_count=7, total_building_capacity=5005. Complete values are in result.rows.

## university_008 — university / aggregation

Question: What is the average budget per department, grouped by campus, for departments that have at least one active program?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.departments",
    "kea_data.university.campuses",
    "kea_data.university.programs"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.departments",
      "source_columns": [
        "campus_id"
      ],
      "target_table": "kea_data.university.campuses",
      "target_columns": [
        "campus_id"
      ]
    },
    {
      "source_table": "kea_data.university.departments",
      "source_columns": [
        "department_id"
      ],
      "target_table": "kea_data.university.programs",
      "target_columns": [
        "department_id"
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
      "name": "department_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.departments",
        "column": "department_name"
      },
      "description": ""
    },
    {
      "name": "avg_budget",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.departments",
        "column": "budget_amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.programs",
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
      "output_name": "avg_budget",
      "function": "avg",
      "column": {
        "table": "kea_data.university.departments",
        "column": "budget_amount"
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
      "table": "kea_data.university.departments",
      "column": "department_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The question asks for the average budget per department, grouped by campus, for departments that have at least one active program. This requires joining the departments, campuses, and programs tables, filtering for active programs, and then calculating the average budget per department grouped by campus."
  ]
}
```

Validation: valid


Reference answer:

The validated query returns 12 rows. The first three in the requested order are: campus_name=Canyon Campus, qualifying_department_count=4, average_department_budget=4175000.00; campus_name=Capitol Campus, qualifying_department_count=4, average_department_budget=3920000.00; campus_name=Coastal Campus, qualifying_department_count=4, average_department_budget=3155000.00. Complete values are in result.rows.

## university_009 — university / aggregation

Question: How many course prerequisites exist per department, and which departments have the most prerequisite requirements?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.course_prerequisites",
    "kea_data.university.courses",
    "kea_data.university.departments"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.course_prerequisites",
      "source_columns": [
        "course_id"
      ],
      "target_table": "kea_data.university.courses",
      "target_columns": [
        "course_id"
      ]
    },
    {
      "source_table": "kea_data.university.courses",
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
      "name": "department_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.departments",
        "column": "department_name"
      },
      "description": ""
    },
    {
      "name": "prerequisite_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.course_prerequisites",
        "column": "course_id"
      },
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "prerequisite_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.course_prerequisites",
        "column": "course_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.departments",
      "column": "department_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "prerequisite_count",
      "direction": "desc"
    }
  ],
  "limit": 10,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

The validated query returns 50 rows. The first three in the requested order are: department_code=DPT-001, department_name=School of Computer Science, prerequisite_requirement_count=32; department_code=DPT-002, department_name=School of Biology, prerequisite_requirement_count=32; department_code=DPT-003, department_name=School of Economics, prerequisite_requirement_count=32. Complete values are in result.rows.

## university_010 — university / aggregation

Question: For each faculty rank, what is the average annual salary and how many instructors hold that rank across all departments?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.faculty"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "rank",
      "kind": "column",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "rank"
      },
      "description": ""
    },
    {
      "name": "average_annual_salary",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "annual_salary"
      },
      "description": "Average annual salary for each faculty rank"
    },
    {
      "name": "instructor_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "faculty_id"
      },
      "description": "Number of instructors for each faculty rank"
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "average_annual_salary",
      "function": "avg",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "annual_salary"
      },
      "distinct": false
    },
    {
      "output_name": "instructor_count",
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
      "column": "rank"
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

The validated query returns 5 rows. The first three in the requested order are: rank=assistant_professor, faculty_count=120, average_annual_salary=118900.00; rank=associate_professor, faculty_count=120, average_annual_salary=120350.00; rank=lecturer, faculty_count=120, average_annual_salary=118175.00. Complete values are in result.rows.

## university_011 — university / date_period

Question: How many new students were admitted each academic term over the past three years?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.students",
    "kea_data.university.terms"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "term_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.terms",
        "column": "term_name"
      },
      "description": ""
    },
    {
      "name": "count",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.university.students",
        "column": "admitted_on"
      },
      "operation": "relative_period",
      "unit": "year",
      "start": "-3",
      "end": "0",
      "description": "Past three years"
    }
  ],
  "aggregations": [
    {
      "output_name": "count",
      "function": "count",
      "column": {
        "table": "kea_data.university.students",
        "column": "student_id"
      },
      "distinct": false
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
    "Assuming that the term_name column in the terms table can be used to group students by academic term."
  ]
}
```

Validation: invalid

- Error: Missing bridge table: university.enrollments.

Reference answer:

The validated query returns 9 rows. The first three in the requested order are: term_code=2023-FA, term_name=Fall 2023, new_student_count=188; term_code=2024-SP, term_name=Spring 2024, new_student_count=206; term_code=2024-SU, term_name=Summer 2024, new_student_count=104. Complete values are in result.rows.

## university_012 — university / date_period

Question: What is the term-over-term trend in total enrollment count for the Fall terms from 2023 through 2026?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.terms",
    "kea_data.university.enrollments",
    "kea_data.university.sections"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.sections",
      "source_columns": [
        "term_id"
      ],
      "target_table": "kea_data.university.terms",
      "target_columns": [
        "term_id"
      ]
    },
    {
      "source_table": "kea_data.university.enrollments",
      "source_columns": [
        "section_id"
      ],
      "target_table": "kea_data.university.sections",
      "target_columns": [
        "section_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "term_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.terms",
        "column": "term_name"
      },
      "description": ""
    },
    {
      "name": "total_enrollment",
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
        "table": "kea_data.university.terms",
        "column": "term_code"
      },
      "operator": "in",
      "values": [
        "2023-FA",
        "2024-FA",
        "2025-FA",
        "2026-FA"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_enrollment",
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
  "assumptions": []
}
```

Validation: valid


Reference answer:

The validated query returns 4 rows. The first three in the requested order are: term_code=2023-FA, term_name=Fall 2023, enrollment_count=2400; term_code=2024-FA, term_name=Fall 2024, enrollment_count=2400; term_code=2025-FA, term_name=Fall 2025, enrollment_count=2400. Complete values are in result.rows.

## university_013 — university / date_period

Question: How many assignments were due each month in the 2024-25 academic year, broken down by assignment type?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',...nd Spring 2025 terms.']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The validated query returns 9 rows. The first three in the requested order are: due_month=2024-07-01, assignment_type=homework, assignment_count=600; due_month=2024-07-01, assignment_type=quiz, assignment_count=600; due_month=2024-08-01, assignment_type=project, assignment_count=600. Complete values are in result.rows.

## university_014 — university / date_period

Question: What is the average time between when a student submits an assignment and when it is graded, for submissions in the Fall 2024 term?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
date_conditions.0.operation
  Input should be 'between', 'relative_period', 'bucket' or 'date_difference' [type=literal_error, input_value='=', input_type=str]
    For further information visit https://errors.pydantic.dev/2.13/v/literal_error


Reference answer:

This question cannot be computed from the available university data. The schema records submitted_at and whether a submission is graded, but it has no graded_at timestamp. Therefore elapsed time from submission to grading cannot be computed without inventing a grading time.

## university_015 — university / date_period

Question: For each academic year, what is the total scholarship award amount offered versus the amount actually disbursed?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.scholarships"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "academic_year",
      "kind": "column",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "academic_year"
      },
      "description": ""
    },
    {
      "name": "total_offered",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "award_amount"
      },
      "description": ""
    },
    {
      "name": "total_disbursed",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "award_amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "offered"
      ]
    },
    {
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "disbursed"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_offered",
      "function": "sum",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "award_amount"
      },
      "distinct": false
    },
    {
      "output_name": "total_disbursed",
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
      "table": "kea_data.university.scholarships",
      "column": "academic_year"
    }
  ],
  "derived_calculations": [
    {
      "output_name": "offered_vs_disbursed",
      "kind": "ratio",
      "numerator": "total_offered",
      "denominator": "total_disbursed",
      "description": "Ratio of total scholarship award amount offered versus the amount actually disbursed"
    }
  ],
  "having": [],
  "order_by": [
    {
      "field": "academic_year",
      "direction": "asc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [
    {
      "name": "offered_scholarships",
      "purpose": "Filter scholarships with status 'offered'"
    },
    {
      "name": "disbursed_scholarships",
      "purpose": "Filter scholarships with status 'disbursed'"
    }
  ],
  "assumptions": []
}
```

Validation: valid


Reference answer:

The validated query returns 4 rows. The first three in the requested order are: academic_year=2023-24, offered_amount=3150000.00, disbursed_amount=0.00; academic_year=2024-25, offered_amount=0.00, disbursed_amount=0.00; academic_year=2025-26, offered_amount=0.00, disbursed_amount=3825000.00. Complete values are in result.rows.

## university_016 — university / date_period

Question: How many faculty members were hired each year over the past 5 years, grouped by department?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',...e of each department."]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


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

## university_018 — university / date_period

Question: Among students who were admitted before 2024, how many have graduated and how many are still active?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.students"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "academic_status",
      "kind": "column",
      "column": {
        "table": "kea_data.university.students",
        "column": "academic_status"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.students",
        "column": "admitted_on"
      },
      "operator": "<",
      "values": [
        "2024-01-01"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "count",
      "function": "count",
      "column": {
        "table": "kea_data.university.students",
        "column": "student_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.students",
      "column": "academic_status"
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

Validated result: graduated_students=80, active_students=1577.

## university_019 — university / date_period

Question: How many late submissions occurred each term, and what percentage of all submissions were late?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',...s each academic term.']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The validated query returns 12 rows. The first three in the requested order are: term_code=2023-SP, term_name=Spring 2023, total_submissions=3059, late_submission_count=2043, late_submission_percent=66.79; term_code=2023-SU, term_name=Summer 2023, total_submissions=3035, late_submission_count=1995, late_submission_percent=65.73; term_code=2023-FA, term_name=Fall 2023, total_submissions=3073, late_submission_count=2060, late_submission_percent=67.04. Complete values are in result.rows.

## university_020 — university / date_period

Question: Which terms had the highest total number of course sections that were eventually cancelled?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.sections",
    "kea_data.university.terms"
  ],
  "join_path": [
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
      "name": "term_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.terms",
        "column": "term_name"
      },
      "description": ""
    },
    {
      "name": "total_cancelled_sections",
      "kind": "aggregate",
      "column": null,
      "description": "Total number of cancelled sections"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.sections",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "cancelled"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_cancelled_sections",
      "function": "count",
      "column": {
        "table": "kea_data.university.sections",
        "column": "section_id"
      },
      "distinct": false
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
      "field": "total_cancelled_sections",
      "direction": "desc"
    }
  ],
  "limit": 10,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

The validated query returns 12 rows. The first three in the requested order are: term_code=2023-FA, term_name=Fall 2023, cancelled_section_count=13; term_code=2024-SP, term_name=Spring 2024, cancelled_section_count=13; term_code=2024-SU, term_name=Summer 2024, cancelled_section_count=13. Complete values are in result.rows.

## university_021 — university / ranking

Question: Which 10 courses have the highest overall pass rate, based on completed and failed enrollment outcomes?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',... with a passing grade']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The validated query returns 10 rows. The first three in the requested order are: course_code=CRS-40-0740, course_title=Music Topics 740, graded_outcome_count=23, passing_count=23, pass_rate_percent=100.00; course_code=CRS-24-0174, course_title=History Topics 174, graded_outcome_count=22, passing_count=22, pass_rate_percent=100.00; course_code=CRS-42-0092, course_title=Biology Topics 092, graded_outcome_count=22, passing_count=22, pass_rate_percent=100.00. Complete values are in result.rows.

## university_022 — university / ranking

Question: Which 5 departments have the highest average student GPA for currently active students?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.students",
    "kea_data.university.programs",
    "kea_data.university.departments"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.students",
      "source_columns": [
        "declared_program_id"
      ],
      "target_table": "kea_data.university.programs",
      "target_columns": [
        "program_id"
      ]
    },
    {
      "source_table": "kea_data.university.programs",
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
      "name": "department_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.departments",
        "column": "department_name"
      },
      "description": ""
    },
    {
      "name": "avg_gpa",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.students",
        "column": "gpa"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.students",
        "column": "academic_status"
      },
      "operator": "=",
      "values": [
        "active"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "avg_gpa",
      "function": "avg",
      "column": {
        "table": "kea_data.university.students",
        "column": "gpa"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.departments",
      "column": "department_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "avg_gpa",
      "direction": "desc"
    }
  ],
  "limit": 5,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'gpa' column is assumed to exist in the 'students' table, even though it was not explicitly mentioned in the schema. This is a common field in student records and is necessary to answer the question."
  ]
}
```

Validation: invalid

- Error: Invalid column: university.students.gpa.

Reference answer:

This question cannot be computed from the available university data. The schema stores letter grades but neither a student GPA nor an institution-specific letter-grade-to-grade-points scale. Computing GPA would require inventing an unstated grade-point mapping, so the requested department ranking is not determinable.

## university_023 — university / ranking

Question: Who are the top 10 students by total credits earned from completed courses?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.students",
    "kea_data.university.enrollments",
    "kea_data.university.sections",
    "kea_data.university.courses"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.enrollments",
      "source_columns": [
        "student_id"
      ],
      "target_table": "kea_data.university.students",
      "target_columns": [
        "student_id"
      ]
    },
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
        "course_id"
      ],
      "target_table": "kea_data.university.courses",
      "target_columns": [
        "course_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "student_id",
      "kind": "column",
      "column": {
        "table": "kea_data.university.students",
        "column": "student_id"
      },
      "description": ""
    },
    {
      "name": "first_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.students",
        "column": "first_name"
      },
      "description": ""
    },
    {
      "name": "last_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.students",
        "column": "last_name"
      },
      "description": ""
    },
    {
      "name": "total_credits",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.courses",
        "column": "credits"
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
        "completed"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_credits",
      "function": "sum",
      "column": {
        "table": "kea_data.university.courses",
        "column": "credits"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.students",
      "column": "student_id"
    },
    {
      "table": "kea_data.university.students",
      "column": "first_name"
    },
    {
      "table": "kea_data.university.students",
      "column": "last_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "total_credits",
      "direction": "desc"
    }
  ],
  "limit": 10,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

The validated query returns 10 rows. The first three in the requested order are: student_number=STU-0000401, first_name=Isaac, last_name=Miller, total_credits_earned=40.00; student_number=STU-0001988, first_name=Anika, last_name=Baker, total_credits_earned=38.00; student_number=STU-0000962, first_name=Mei, last_name=Lopez, total_credits_earned=36.00. Complete values are in result.rows.

## university_024 — university / ranking

Question: Which 5 instructors teach the most course sections across all terms?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.sections",
    "kea_data.university.faculty"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.sections",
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
      "name": "section_count",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "section_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.sections",
        "column": "section_id"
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
      "field": "section_count",
      "direction": "desc"
    }
  ],
  "limit": 5,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The question asks for the top 5 instructors by the number of course sections they teach across all terms. The sections table contains the faculty_id for each section, and the faculty table contains the instructor details."
  ]
}
```

Validation: valid


Reference answer:

The validated query returns 5 rows. The first three in the requested order are: employee_number=FAC-000091, first_name=Jonah, last_name=Singh, section_count=23; employee_number=FAC-000092, first_name=Anika, last_name=Rao, section_count=22; employee_number=FAC-000414, first_name=Leila, last_name=Wong, section_count=22. Complete values are in result.rows.

## university_025 — university / ranking

Question: What are the bottom 5 courses by average submission score across all graded assignments?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.assignment_submissions",
    "kea_data.university.assignments",
    "kea_data.university.sections",
    "kea_data.university.courses"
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
    },
    {
      "source_table": "kea_data.university.assignments",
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
        "course_id"
      ],
      "target_table": "kea_data.university.courses",
      "target_columns": [
        "course_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "course_title",
      "kind": "column",
      "column": {
        "table": "kea_data.university.courses",
        "column": "course_title"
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
      "table": "kea_data.university.courses",
      "column": "course_id"
    },
    {
      "table": "kea_data.university.courses",
      "column": "course_title"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "avg_score",
      "direction": "asc"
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

The validated query returns 5 rows. The first three in the requested order are: course_code=CRS-34-0184, course_title=History Topics 184, graded_submission_count=27, average_submission_score=36.48; course_code=CRS-49-0899, course_title=Nursing Topics 899, graded_submission_count=24, average_submission_score=36.80; course_code=CRS-07-0257, course_title=Psychology Topics 257, graded_submission_count=27, average_submission_score=36.99. Complete values are in result.rows.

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
  "assumptions": []
}
```

Validation: valid


Reference answer:

The validated query returns 5 rows. The first three in the requested order are: program_code=PRG-0038, program_name=Master in Engineering 38, total_disbursed_funding=217500.00; program_code=PRG-0058, program_name=Master in Engineering 58, total_disbursed_funding=217500.00; program_code=PRG-0098, program_name=Master in Engineering 98, total_disbursed_funding=217500.00. Complete values are in result.rows.

## university_027 — university / ranking

Question: Rank the campuses by the total number of international students enrolled in active programs and show all of them.

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.students",
    "kea_data.university.programs",
    "kea_data.university.departments",
    "kea_data.university.campuses"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.students",
      "source_columns": [
        "declared_program_id"
      ],
      "target_table": "kea_data.university.programs",
      "target_columns": [
        "program_id"
      ]
    },
    {
      "source_table": "kea_data.university.programs",
      "source_columns": [
        "department_id"
      ],
      "target_table": "kea_data.university.departments",
      "target_columns": [
        "department_id"
      ]
    },
    {
      "source_table": "kea_data.university.departments",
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
      "name": "total_international_students",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.students",
        "column": "student_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.students",
        "column": "academic_status"
      },
      "operator": "=",
      "values": [
        "active"
      ]
    },
    {
      "column": {
        "table": "kea_data.university.students",
        "column": "international_student"
      },
      "operator": "=",
      "values": [
        true
      ]
    },
    {
      "column": {
        "table": "kea_data.university.programs",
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
      "output_name": "total_international_students",
      "function": "count",
      "column": {
        "table": "kea_data.university.students",
        "column": "student_id"
      },
      "distinct": true
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.campuses",
      "column": "campus_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "total_international_students",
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


Reference answer:

The validated query returns 12 rows. The first three in the requested order are: campus_name=Coastal Campus, international_student_count=69; campus_name=Piedmont Campus, international_student_count=69; campus_name=Canyon Campus, international_student_count=67. Complete values are in result.rows.

## university_028 — university / ranking

Question: Which 10 sections had the highest enrollment relative to their capacity, expressed as a fill rate percentage?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',...filled by enrollments']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The validated query returns 10 rows. The first three in the requested order are: section_id=60, course_code=CRS-10-0060, section_number=006, term_name=Fall 2026, capacity=20, enrollment_count=4, fill_rate_percent=20.00; section_id=120, course_code=CRS-20-0120, section_number=012, term_name=Fall 2026, capacity=20, enrollment_count=4, fill_rate_percent=20.00; section_id=180, course_code=CRS-30-0180, section_number=018, term_name=Fall 2026, capacity=20, enrollment_count=4, fill_rate_percent=20.00. Complete values are in result.rows.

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
    },
    {
      "column": {
        "table": "kea_data.university.faculty",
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
      "distinct": true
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
  "assumptions": [
    "Only active advisors and students are considered.",
    "The count of distinct student_id represents the number of students each advisor is currently advising."
  ]
}
```

Validation: valid


Reference answer:

The validated query returns 5 rows. The first three in the requested order are: employee_number=FAC-000457, first_name=Daniel, last_name=Miller, current_advisee_count=11; employee_number=FAC-000354, first_name=Leila, last_name=Wong, current_advisee_count=10; employee_number=FAC-000057, first_name=Miles, last_name=Rodriguez, current_advisee_count=9. Complete values are in result.rows.

## university_030 — university / ranking

Question: What are the top 10 departments by the total number of distinct courses offered in their catalog?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.courses",
    "kea_data.university.departments"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.courses",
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
      "name": "department_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.departments",
        "column": "department_name"
      },
      "description": ""
    },
    {
      "name": "distinct_courses_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.courses",
        "column": "course_id"
      },
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "distinct_courses_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.courses",
        "column": "course_id"
      },
      "distinct": true
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.departments",
      "column": "department_id"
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
      "field": "distinct_courses_count",
      "direction": "desc"
    }
  ],
  "limit": 10,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

The validated query returns 10 rows. The first three in the requested order are: department_code=DPT-001, department_name=School of Computer Science, catalog_course_count=18; department_code=DPT-002, department_name=School of Biology, catalog_course_count=18; department_code=DPT-003, department_name=School of Economics, catalog_course_count=18. Complete values are in result.rows.

## university_031 — university / status_failure

Question: How many students currently have an academic status of suspended or on leave, grouped by their declared program?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.students",
    "kea_data.university.programs"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.students",
      "source_columns": [
        "declared_program_id"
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
      "name": "student_count",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.students",
        "column": "academic_status"
      },
      "operator": "in",
      "values": [
        "suspended",
        "on leave"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "student_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.students",
        "column": "student_id"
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
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid

- Warning: Value not present in supplied samples for university.students.academic_status: suspended, on leave.

Reference answer:

The validated query returns 89 rows. The first three in the requested order are: program_code=[undeclared], program_name=Undeclared, affected_student_count=9; program_code=PRG-0001, program_name=Associate in Computer Science 01, affected_student_count=1; program_code=PRG-0002, program_name=Bachelor in Biology 02, affected_student_count=1. Complete values are in result.rows.

## university_032 — university / status_failure

Question: What percentage of all enrollments ended in withdrawal, and what is the average time between enrollment and withdrawal?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 2 validation errors for LogicalPlan
date_conditions.0.start
  Input should be a valid string [type=string_type, input_value={'table': 'kea_data.unive...'column': 'enrolled_at'}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/string_type
date_conditions.0.end
  Input should be a valid string [type=string_type, input_value={'table': 'kea_data.unive...column': 'withdrawn_at'}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/string_type


Reference answer:

Validated result: total_enrollments=28800, withdrawn_enrollments=3752, withdrawal_percent=13.03, average_days_to_withdrawal=34.57.

## university_033 — university / status_failure

Question: How many scholarships have been revoked or cancelled, and what was the total award amount that was not disbursed as a result?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.scholarships"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "count_of_revoked_scholarships",
      "kind": "aggregate",
      "column": null,
      "description": ""
    },
    {
      "name": "total_award_amount",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "cancelled"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "count_of_revoked_scholarships",
      "function": "count",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "scholarship_id"
      },
      "distinct": false
    },
    {
      "output_name": "total_award_amount",
      "function": "sum",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "award_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The status 'cancelled' is used to indicate revoked or cancelled scholarships."
  ]
}
```

Validation: valid


Reference answer:

This question cannot be computed from the available university data. The scholarship status constraint models cancelled but not revoked. Because the question asks for the combined impact of revoked or cancelled awards, revoked awards cannot be identified or measured without inventing a mapping to another status.

## university_034 — university / status_failure

Question: Which course sections were cancelled, and how many students had already enrolled in those sections before cancellation?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.sections",
    "kea_data.university.enrollments"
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
    }
  ],
  "selected_fields": [
    {
      "name": "section_id",
      "kind": "column",
      "column": {
        "table": "kea_data.university.sections",
        "column": "section_id"
      },
      "description": ""
    },
    {
      "name": "course_id",
      "kind": "column",
      "column": {
        "table": "kea_data.university.sections",
        "column": "course_id"
      },
      "description": ""
    },
    {
      "name": "section_number",
      "kind": "column",
      "column": {
        "table": "kea_data.university.sections",
        "column": "section_number"
      },
      "description": ""
    },
    {
      "name": "student_count",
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
        "table": "kea_data.university.sections",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "cancelled"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "student_count",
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
      "table": "kea_data.university.sections",
      "column": "section_id"
    },
    {
      "table": "kea_data.university.sections",
      "column": "course_id"
    },
    {
      "table": "kea_data.university.sections",
      "column": "section_number"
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

This question cannot be computed from the available university data. Cancelled sections can be identified, and their enrollment rows can be counted, but the schema has no cancellation timestamp. It is therefore impossible to determine whether any enrollment occurred before cancellation, which is central to the question.

## university_035 — university / status_failure

Question: How many students have no declared degree program, and of those undeclared learners, how many have completed at least one course?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.students",
    "kea_data.university.enrollments"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.students",
      "source_columns": [
        "student_id"
      ],
      "target_table": "kea_data.university.enrollments",
      "target_columns": [
        "student_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "undeclared_students_count",
      "kind": "aggregate",
      "column": null,
      "description": ""
    },
    {
      "name": "completed_courses_count",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.students",
        "column": "declared_program_id"
      },
      "operator": "is_null",
      "values": []
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "undeclared_students_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.students",
        "column": "student_id"
      },
      "distinct": true
    },
    {
      "output_name": "completed_courses_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.enrollments",
        "column": "enrollment_id"
      },
      "distinct": true
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.students",
      "column": "student_id"
    }
  ],
  "derived_calculations": [],
  "having": [
    {
      "metric": "completed_courses_count",
      "operator": ">",
      "values": [
        0
      ]
    }
  ],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'enrollments' table contains a record for each student enrollment in a course section, and the 'status' column indicates whether the enrollment is completed."
  ]
}
```

Validation: valid


Reference answer:

Validated result: undeclared_student_count=272, undeclared_with_completed_course_count=272.

## university_036 — university / status_failure

Question: How many assignment submissions are missing a graded score, grouped by the course department and assignment type?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.assignment_submissions",
    "kea_data.university.assignments",
    "kea_data.university.sections",
    "kea_data.university.courses",
    "kea_data.university.departments"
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
    },
    {
      "source_table": "kea_data.university.assignments",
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
        "course_id"
      ],
      "target_table": "kea_data.university.courses",
      "target_columns": [
        "course_id"
      ]
    },
    {
      "source_table": "kea_data.university.courses",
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
      "name": "department_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.departments",
        "column": "department_name"
      },
      "description": ""
    },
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
      "name": "missing_graded_score_count",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.assignment_submissions",
        "column": "score"
      },
      "operator": "is_null",
      "values": []
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "missing_graded_score_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.assignment_submissions",
        "column": "submission_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.departments",
      "column": "department_name"
    },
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
    "The question asks for assignment submissions missing a graded score, which corresponds to the 'score' column in the 'assignment_submissions' table being null.",
    "The 'department_name' column in the 'departments' table represents the course department.",
    "The 'assignment_type' column in the 'assignments' table represents the assignment type."
  ]
}
```

Validation: valid


Reference answer:

The validated query returns 150 rows. The first three in the requested order are: department_code=DPT-001, department_name=School of Computer Science, assignment_type=homework, submissions_without_score=116; department_code=DPT-001, department_name=School of Computer Science, assignment_type=project, submissions_without_score=109; department_code=DPT-001, department_name=School of Computer Science, assignment_type=quiz, submissions_without_score=118. Complete values are in result.rows.

## university_037 — university / status_failure

Question: Which sections have no assigned instructor, and for each, what is the course title and term?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.sections",
    "kea_data.university.courses",
    "kea_data.university.terms"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.sections",
      "source_columns": [
        "course_id"
      ],
      "target_table": "kea_data.university.courses",
      "target_columns": [
        "course_id"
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
      "name": "section_id",
      "kind": "column",
      "column": {
        "table": "kea_data.university.sections",
        "column": "section_id"
      },
      "description": ""
    },
    {
      "name": "course_title",
      "kind": "column",
      "column": {
        "table": "kea_data.university.courses",
        "column": "course_title"
      },
      "description": ""
    },
    {
      "name": "term_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.terms",
        "column": "term_name"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.sections",
        "column": "faculty_id"
      },
      "operator": "is_null",
      "values": []
    }
  ],
  "date_conditions": [],
  "aggregations": [],
  "group_by": [],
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

The validated query returns 153 rows. The first three in the requested order are: section_id=3901, course_code=CRS-01-0301, course_title=Computer Science Topics 301, section_number=391, term_code=2023-SP, term_name=Spring 2023, status=cancelled; section_id=6157, course_code=CRS-07-0757, course_title=Psychology Topics 757, section_number=616, term_code=2023-SP, term_name=Spring 2023, status=cancelled; section_id=2209, course_code=CRS-09-0409, course_title=Nursing Topics 409, section_number=221, term_code=2023-SP, term_name=Spring 2023, status=cancelled. Complete values are in result.rows.

## university_038 — university / status_failure

Question: How many faculty members have left the university, and what is the average tenure duration in years for those who departed?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',... the tenure duration."]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

Validated result: departed_faculty_count=14, average_tenure_years=6.43.

## university_039 — university / status_failure

Question: What is the failure rate for each course, defined as the fraction of enrollments with a failed status, for courses with at least 10 total completed or failed enrollments?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',...r failed enrollments.']}, input_type=dict]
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
      "description": ""
    },
    {
      "name": "term_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.terms",
        "column": "term_name"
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
  "assumptions": []
}
```

Validation: valid


Reference answer:

No matching rows were found. Incomplete registrations are enrollment rows with status incomplete and no final grade. Per-term distinct student counts answer how many students and show where they occur.

## university_041 — university / advanced_multi_hop

Question: For each campus, what is the pass rate across all courses in all departments, considering only completed and failed enrollments from the past two academic years?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',...mpleted' or 'failed'."]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The validated query returns 12 rows. The first three in the requested order are: campus_name=Canyon Campus, graded_outcome_count=710, passing_count=595, pass_rate_percent=83.80; campus_name=Capitol Campus, graded_outcome_count=734, passing_count=604, pass_rate_percent=82.29; campus_name=Coastal Campus, graded_outcome_count=723, passing_count=604, pass_rate_percent=83.54. Complete values are in result.rows.

## university_042 — university / advanced_multi_hop

Question: Which departments that are sub-departments of a parent department have the highest total scholarship disbursement for their associated programs?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.departments",
    "kea_data.university.programs",
    "kea_data.university.scholarships"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.departments",
      "source_columns": [
        "department_id"
      ],
      "target_table": "kea_data.university.programs",
      "target_columns": [
        "department_id"
      ]
    },
    {
      "source_table": "kea_data.university.programs",
      "source_columns": [
        "program_id"
      ],
      "target_table": "kea_data.university.scholarships",
      "target_columns": [
        "program_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "department_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.departments",
        "column": "department_name"
      },
      "description": ""
    },
    {
      "name": "total_scholarship_disbursement",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "award_amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.departments",
        "column": "parent_department_id"
      },
      "operator": "is_not_null",
      "values": []
    },
    {
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "disbursed"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_scholarship_disbursement",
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
      "table": "kea_data.university.departments",
      "column": "department_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "total_scholarship_disbursement",
      "direction": "desc"
    }
  ],
  "limit": 10,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

The validated query returns 40 rows. The first three in the requested order are: parent_department_code=DPT-008, parent_department_name=School of Engineering, child_department_code=DPT-018, child_department_name=Engineering Studies 18, total_disbursed_amount=362500.00; parent_department_code=DPT-004, parent_department_name=School of History, child_department_code=DPT-014, child_department_name=History Studies 14, total_disbursed_amount=287500.00; parent_department_code=DPT-008, parent_department_name=School of Engineering, child_department_code=DPT-038, child_department_name=Engineering Studies 38, total_disbursed_amount=217500.00. Complete values are in result.rows.

## university_043 — university / advanced_multi_hop

Question: For active students advised by professors with a rank of full professor, what is the average GPA and total credits earned, grouped by the advisor's department?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.students",
    "kea_data.university.student_advisors",
    "kea_data.university.faculty",
    "kea_data.university.departments"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.student_advisors",
      "source_columns": [
        "student_id"
      ],
      "target_table": "kea_data.university.students",
      "target_columns": [
        "student_id"
      ]
    },
    {
      "source_table": "kea_data.university.student_advisors",
      "source_columns": [
        "faculty_id"
      ],
      "target_table": "kea_data.university.faculty",
      "target_columns": [
        "faculty_id"
      ]
    },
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
      "name": "average_gpa",
      "kind": "aggregate",
      "column": null,
      "description": ""
    },
    {
      "name": "total_credits",
      "kind": "aggregate",
      "column": null,
      "description": ""
    },
    {
      "name": "department_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.departments",
        "column": "department_name"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.students",
        "column": "academic_status"
      },
      "operator": "=",
      "values": [
        "active"
      ]
    },
    {
      "column": {
        "table": "kea_data.university.faculty",
        "column": "rank"
      },
      "operator": "=",
      "values": [
        "professor"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "average_gpa",
      "function": "avg",
      "column": {
        "table": "kea_data.university.students",
        "column": "gpa"
      },
      "distinct": false
    },
    {
      "output_name": "total_credits",
      "function": "sum",
      "column": {
        "table": "kea_data.university.students",
        "column": "total_credits"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.departments",
      "column": "department_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'gpa' and 'total_credits' columns exist in the 'kea_data.university.students' table."
  ]
}
```

Validation: invalid

- Error: Invalid column: university.students.gpa.
- Error: Invalid column: university.students.total_credits.

Reference answer:

This question cannot be computed from the available university data. The requested GPA portion cannot be computed because the schema has no GPA and no defined letter-grade-to-grade-points mapping. Although completed credits could be summed, supplying only that proxy would not answer the combined GPA-and-credits question.

## university_044 — university / advanced_multi_hop

Question: What is the average assignment score for students in bachelor programs, broken down by campus and assignment type, for the Fall 2024 term only?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.assignment_submissions",
    "kea_data.university.assignments",
    "kea_data.university.students",
    "kea_data.university.campuses",
    "kea_data.university.sections",
    "kea_data.university.buildings"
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
    },
    {
      "source_table": "kea_data.university.assignments",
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
        "building_id"
      ],
      "target_table": "kea_data.university.buildings",
      "target_columns": [
        "building_id"
      ]
    },
    {
      "source_table": "kea_data.university.buildings",
      "source_columns": [
        "campus_id"
      ],
      "target_table": "kea_data.university.campuses",
      "target_columns": [
        "campus_id"
      ]
    },
    {
      "source_table": "kea_data.university.assignment_submissions",
      "source_columns": [
        "student_id"
      ],
      "target_table": "kea_data.university.students",
      "target_columns": [
        "student_id"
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
        "table": "kea_data.university.students",
        "column": "declared_program_id"
      },
      "operator": "is_not_null",
      "values": []
    }
  ],
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.university.sections",
        "column": "term_id"
      },
      "operation": "relative_period",
      "unit": "academic_term",
      "start": "Fall 2024",
      "end": "Fall 2024",
      "description": ""
    }
  ],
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
      "table": "kea_data.university.campuses",
      "column": "campus_name"
    },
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
    "The term_id column in the sections table can be used to filter for the Fall 2024 term.",
    "The declared_program_id column in the students table indicates that a student is in a bachelor program."
  ]
}
```

Validation: invalid

- Error: Invalid date operation: university.sections.term_id is smallint, not a date or timestamp.

Reference answer:

The validated query returns 30 rows. The first three in the requested order are: campus_name=Canyon Campus, assignment_type=homework, graded_submission_count=9, average_assignment_score=24.96; campus_name=Canyon Campus, assignment_type=project, graded_submission_count=18, average_assignment_score=70.86; campus_name=Canyon Campus, assignment_type=quiz, graded_submission_count=24, average_assignment_score=37.57. Complete values are in result.rows.

## university_045 — university / advanced_multi_hop

Question: Which faculty members teach sections in a department different from their own home department, and how many such cross-department sections does each teach?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',..., 'direction': 'desc'}]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

No matching rows were found. A faculty member's home department is faculty.department_id; the taught department is the department owning the section's course. The query groups once per faculty member, counts all cross-department sections, and retains the distinct taught-department codes for transparency.

## university_046 — university / advanced_multi_hop

Question: For each building used by in-person sections, what is the total number of students enrolled in those sections and the average section fill rate?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'university',...nrolled in a section.']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The validated query returns 84 rows. The first three in the requested order are: building_code=BLD-045, building_name=Hawthorne Hall 45, total_enrollment_records=184, average_section_fill_rate_percent=10.27; building_code=BLD-061, building_name=Newton Hall 61, total_enrollment_records=184, average_section_fill_rate_percent=8.72; building_code=BLD-023, building_name=Kepler Hall 23, total_enrollment_records=172, average_section_fill_rate_percent=8.44. Complete values are in result.rows.

## university_047 — university / advanced_multi_hop

Question: Which courses have prerequisites, and for each, how many students who enrolled in the prerequisite course failed it?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.course_prerequisites",
    "kea_data.university.enrollments",
    "kea_data.university.sections",
    "kea_data.university.courses"
  ],
  "join_path": [
    {
      "source_table": "kea_data.university.course_prerequisites",
      "source_columns": [
        "course_id"
      ],
      "target_table": "kea_data.university.courses",
      "target_columns": [
        "course_id"
      ]
    },
    {
      "source_table": "kea_data.university.course_prerequisites",
      "source_columns": [
        "prerequisite_course_id"
      ],
      "target_table": "kea_data.university.courses",
      "target_columns": [
        "course_id"
      ]
    },
    {
      "source_table": "kea_data.university.courses",
      "source_columns": [
        "course_id"
      ],
      "target_table": "kea_data.university.sections",
      "target_columns": [
        "course_id"
      ]
    },
    {
      "source_table": "kea_data.university.sections",
      "source_columns": [
        "section_id"
      ],
      "target_table": "kea_data.university.enrollments",
      "target_columns": [
        "section_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "course_title",
      "kind": "column",
      "column": {
        "table": "kea_data.university.courses",
        "column": "course_title"
      },
      "description": ""
    },
    {
      "name": "failed_students_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.university.enrollments",
        "column": "student_id"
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
        "failed"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "failed_students_count",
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
      "table": "kea_data.university.courses",
      "column": "course_title"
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

The validated query returns 800 rows. The first three in the requested order are: course_code=CRS-13-0113, course_title=Economics Topics 113, prerequisite_course_count=2, students_who_failed_a_prerequisite=13; course_code=CRS-34-0484, course_title=History Topics 484, prerequisite_course_count=2, students_who_failed_a_prerequisite=13; course_code=CRS-14-0114, course_title=History Topics 114, prerequisite_course_count=2, students_who_failed_a_prerequisite=12. Complete values are in result.rows.

## university_048 — university / advanced_multi_hop

Question: For departments on the Main Campus, what is the total scholarship amount disbursed to students in master-level programs, broken down by department?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.scholarships",
    "kea_data.university.programs",
    "kea_data.university.departments",
    "kea_data.university.campuses"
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
    },
    {
      "source_table": "kea_data.university.programs",
      "source_columns": [
        "department_id"
      ],
      "target_table": "kea_data.university.departments",
      "target_columns": [
        "department_id"
      ]
    },
    {
      "source_table": "kea_data.university.departments",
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
      "name": "department_name",
      "kind": "column",
      "column": {
        "table": "kea_data.university.departments",
        "column": "department_name"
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
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.campuses",
        "column": "campus_name"
      },
      "operator": "=",
      "values": [
        "Main Campus"
      ]
    },
    {
      "column": {
        "table": "kea_data.university.programs",
        "column": "degree_level"
      },
      "operator": "=",
      "values": [
        "master"
      ]
    },
    {
      "column": {
        "table": "kea_data.university.scholarships",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "disbursed"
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
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.departments",
      "column": "department_name"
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

- Warning: Value not present in supplied samples for university.campuses.campus_name: Main Campus.

Reference answer:

No matching rows were found. The requested campus label is applied exactly, master programs are owned by its departments, and only disbursed program-associated awards are summed. The loaded data has no campus named Main Campus, so an empty result is the correct data answer rather than substituting a different campus.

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
      "column": null,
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
    "The scholarships table has a direct relationship with the enrollments table through the student_id column.",
    "The scholarships table has a direct relationship with the programs table through the program_id column."
  ]
}
```

Validation: invalid

- Error: Join is outside the FK graph: university.scholarships -> university.enrollments.
- Error: Missing bridge table: university.students.
- Error: Aggregation grain mismatch: kea_data.university.programs.program_name is selected but not grouped.

Reference answer:

The validated query returns 30 rows. The first three in the requested order are: program_code=PRG-0038, program_name=Master in Engineering 38, total_scholarship_amount=87000.00, subsequent_withdrawal_count=9; program_code=PRG-0018, program_name=Master in Engineering 18, total_scholarship_amount=72500.00, subsequent_withdrawal_count=5; program_code=PRG-0098, program_name=Master in Engineering 98, total_scholarship_amount=72500.00, subsequent_withdrawal_count=6. Complete values are in result.rows.

## university_050 — university / advanced_multi_hop

Question: For each faculty member who manages other faculty, how many direct reports do they have, and what is the combined salary of their team including themselves?

Planner response:

```json
{
  "dataset": "university",
  "required_tables": [
    "kea_data.university.faculty"
  ],
  "join_path": [],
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
      "name": "direct_reports_count",
      "kind": "aggregate",
      "column": null,
      "description": "Number of direct reports"
    },
    {
      "name": "combined_salary",
      "kind": "aggregate",
      "column": null,
      "description": "Combined salary of the team including the manager"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.university.faculty",
        "column": "manager_faculty_id"
      },
      "operator": "is_not_null",
      "values": []
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "direct_reports_count",
      "function": "count",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "faculty_id"
      },
      "distinct": false
    },
    {
      "output_name": "combined_salary",
      "function": "sum",
      "column": {
        "table": "kea_data.university.faculty",
        "column": "annual_salary"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.university.faculty",
      "column": "faculty_id"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The question refers to faculty members who manage other faculty, which implies they are managers. The filter is applied to ensure we only consider faculty members who have a manager_faculty_id.",
    "The direct reports count is calculated by counting the number of faculty members who have a manager_faculty_id matching the faculty_id of the manager.",
    "The combined salary is calculated by summing the annual_salary of the manager and their direct reports."
  ]
}
```

Validation: valid


Reference answer:

The validated query returns 50 rows. The first three in the requested order are: employee_number=FAC-000001, first_name=Daniel, last_name=Miller, direct_report_count=11, team_salary_including_manager=1322400.00; employee_number=FAC-000002, first_name=Mei, last_name=Kim, direct_report_count=11, team_salary_including_manager=1339800.00; employee_number=FAC-000003, first_name=Owen, last_name=Turner, direct_report_count=11, team_salary_including_manager=1357200.00. Complete values are in result.rows.

## logistics_001 — logistics / aggregation

Question: What is the total billed freight revenue per client industry, excluding voided invoices?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.invoices",
    "kea_data.logistics.shipments",
    "kea_data.logistics.clients"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.invoices",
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
        "client_id"
      ],
      "target_table": "kea_data.logistics.clients",
      "target_columns": [
        "client_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "client_industry",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.clients",
        "column": "industry"
      },
      "description": ""
    },
    {
      "name": "total_billed_freight_revenue",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "freight_amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "status"
      },
      "operator": "!=",
      "values": [
        "void"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_billed_freight_revenue",
      "function": "sum",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "freight_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.clients",
      "column": "industry"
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

The complete validated result is: industry=food, billed_freight_revenue=730376.42; industry=healthcare, billed_freight_revenue=728575.73; industry=retail, billed_freight_revenue=722932.46; industry=manufacturing, billed_freight_revenue=714409.83; industry=technology, billed_freight_revenue=699259.59.

## logistics_002 — logistics / aggregation

Question: How many consignments were booked at each priority level, and what is the average total weight per priority level?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipments"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "priority_level",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "priority_level"
      },
      "description": ""
    },
    {
      "name": "consignment_count",
      "kind": "aggregate",
      "column": null,
      "description": "Count of consignments booked at each priority level"
    },
    {
      "name": "average_weight",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "total_weight_kg"
      },
      "description": "Average total weight per priority level"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "booked"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "consignment_count",
      "function": "count",
      "column": null,
      "distinct": false
    },
    {
      "output_name": "average_weight",
      "function": "avg",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "total_weight_kg"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.shipments",
      "column": "priority_level"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The priority_level column exists in the shipments table. This assumption is made because the question asks for consignments booked at each priority level, and the shipments table is the only table that contains information about consignments."
  ]
}
```

Validation: invalid

- Error: Invalid column: logistics.shipments.priority_level.

Reference answer:

This question cannot be computed exactly from the logistics schema. logistics.shipments has no priority or service-priority column; logistics.carriers.service_level describes a carrier, not an individual consignment.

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
      "column": null,
      "description": ""
    },
    {
      "name": "total_reserved_quantity",
      "kind": "aggregate",
      "column": null,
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
  "assumptions": [
    "The question asks for the total quantity of products on hand and the total reserved quantity across all product lines for each warehouse.",
    "The inventory_stock table contains the quantity_on_hand and reserved_quantity columns needed for the aggregations.",
    "The warehouses table contains the warehouse_name column needed for grouping and display."
  ]
}
```

Validation: valid


Reference answer:

All 30 warehouses are reported. Together they hold 3,004,247 units, of which 263,043 are reserved. The largest on-hand total is Chicago Fulfillment Center with 107,707 units.

## logistics_004 — logistics / aggregation

Question: What is the average fuel surcharge amount per shipment, grouped by the carrier that operates the assigned vehicle?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.invoices",
    "kea_data.logistics.shipments",
    "kea_data.logistics.vehicles",
    "kea_data.logistics.carriers"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.invoices",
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
        "assigned_vehicle_id"
      ],
      "target_table": "kea_data.logistics.vehicles",
      "target_columns": [
        "vehicle_id"
      ]
    },
    {
      "source_table": "kea_data.logistics.vehicles",
      "source_columns": [
        "carrier_id"
      ],
      "target_table": "kea_data.logistics.carriers",
      "target_columns": [
        "carrier_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "carrier_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.carriers",
        "column": "carrier_name"
      },
      "description": "Name of the carrier that operates the assigned vehicle"
    },
    {
      "name": "avg_fuel_surcharge",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "fuel_surcharge_amount"
      },
      "description": "Average fuel surcharge amount per shipment"
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "avg_fuel_surcharge",
      "function": "avg",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "fuel_surcharge_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.carriers",
      "column": "carrier_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'fuel_surcharge_amount' column in the 'invoices' table represents the fuel surcharge amount per shipment.",
    "The 'carrier_name' column in the 'carriers' table uniquely identifies each carrier."
  ]
}
```

Validation: valid


Reference answer:

Fuel-surcharge averages are reported for 40 carriers. They range from 30.70 for Drift Transport 18 to 34.52 for Beacon Transport 01.

## logistics_005 — logistics / aggregation

Question: How many distinct products are shipped by each client, and what is the total declared value of all their shipments?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.clients",
    "kea_data.logistics.shipments",
    "kea_data.logistics.shipment_items",
    "kea_data.logistics.products"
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
      "source_table": "kea_data.logistics.shipment_items",
      "source_columns": [
        "shipment_id"
      ],
      "target_table": "kea_data.logistics.shipments",
      "target_columns": [
        "shipment_id"
      ]
    },
    {
      "source_table": "kea_data.logistics.shipment_items",
      "source_columns": [
        "product_id"
      ],
      "target_table": "kea_data.logistics.products",
      "target_columns": [
        "product_id"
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
      "name": "distinct_products",
      "kind": "aggregate",
      "column": null,
      "description": "Number of distinct products shipped by each client"
    },
    {
      "name": "total_declared_value",
      "kind": "aggregate",
      "column": null,
      "description": "Total declared value of all shipments by each client"
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "distinct_products",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.products",
        "column": "product_id"
      },
      "distinct": true
    },
    {
      "output_name": "total_declared_value",
      "function": "sum",
      "column": {
        "table": "kea_data.logistics.shipment_items",
        "column": "unit_declared_value"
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
      "field": "client_id",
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

All 2200 clients are reported across 12,000 shipments with total declared value 92464701.20. The highest client total is Apex Industries 0800 at 141707.50.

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
  "order_by": [
    {
      "field": "region_name",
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

Across 20 destination regions there were 9,271 delivery attempts and 6,240 successful deliveries. Massachusetts had the most attempts (523).

## logistics_007 — logistics / aggregation

Question: What is the total number of tracking events by event type across all shipments?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipment_events"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "event_type",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.shipment_events",
        "column": "event_type"
      },
      "description": ""
    },
    {
      "name": "total_events",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_events",
      "function": "count",
      "column": null,
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.shipment_events",
      "column": "event_type"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "total_events",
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


Reference answer:

The complete validated result is: event_type=booked, tracking_event_count=12000; event_type=departed, tracking_event_count=12000; event_type=picked_up, tracking_event_count=12000; event_type=delivered, tracking_event_count=5720; event_type=arrived, tracking_event_count=3892; event_type=exception, tracking_event_count=1692; event_type=cancelled, tracking_event_count=696.

## logistics_008 — logistics / aggregation

Question: For each vehicle type in the fleet, how many active vehicles are available and what is their average weight capacity?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.vehicles"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "vehicle_type",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.vehicles",
        "column": "vehicle_type"
      },
      "description": ""
    },
    {
      "name": "active_vehicle_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.vehicles",
        "column": "vehicle_id"
      },
      "description": "Number of active vehicles of each type"
    },
    {
      "name": "average_weight_capacity",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.vehicles",
        "column": "capacity_kg"
      },
      "description": "Average weight capacity of active vehicles of each type"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.vehicles",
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
      "output_name": "active_vehicle_count",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.vehicles",
        "column": "vehicle_id"
      },
      "distinct": false
    },
    {
      "output_name": "average_weight_capacity",
      "function": "avg",
      "column": {
        "table": "kea_data.logistics.vehicles",
        "column": "capacity_kg"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.vehicles",
      "column": "vehicle_type"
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

The complete validated result is: vehicle_type=box_truck, active_vehicle_count=117, average_capacity_kg=9260.77; vehicle_type=cargo_bike, active_vehicle_count=117, average_capacity_kg=10700.77; vehicle_type=refrigerated_truck, active_vehicle_count=117, average_capacity_kg=10118.21; vehicle_type=semi_truck, active_vehicle_count=116, average_capacity_kg=9627.24; vehicle_type=van, active_vehicle_count=117, average_capacity_kg=8678.21.

## logistics_009 — logistics / aggregation

Question: What is the average invoice total per shipment for each client account status, excluding void invoices?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.invoices",
    "kea_data.logistics.shipments",
    "kea_data.logistics.clients"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.invoices",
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
        "client_id"
      ],
      "target_table": "kea_data.logistics.clients",
      "target_columns": [
        "client_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "account_status",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.clients",
        "column": "account_status"
      },
      "description": ""
    },
    {
      "name": "avg_invoice_total",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "total_amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "status"
      },
      "operator": "!=",
      "values": [
        "void"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "avg_invoice_total",
      "function": "avg",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "total_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.clients",
      "column": "account_status"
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

The complete validated result is: account_status=active, invoiced_shipments=10558, average_invoice_total=317.98; account_status=inactive, invoiced_shipments=267, average_invoice_total=321.42; account_status=prospect, invoiced_shipments=346, average_invoice_total=323.11; account_status=suspended, invoiced_shipments=133, average_invoice_total=305.88.

## logistics_010 — logistics / aggregation

Question: How many drivers are employed by each transport provider, grouped by driver license class?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.drivers",
    "kea_data.logistics.carriers"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.drivers",
      "source_columns": [
        "carrier_id"
      ],
      "target_table": "kea_data.logistics.carriers",
      "target_columns": [
        "carrier_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "carrier_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.carriers",
        "column": "carrier_name"
      },
      "description": ""
    },
    {
      "name": "license_class",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "license_class"
      },
      "description": ""
    },
    {
      "name": "driver_count",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "driver_count",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "driver_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.carriers",
      "column": "carrier_name"
    },
    {
      "table": "kea_data.logistics.drivers",
      "column": "license_class"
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

The carrier/license breakdown contains 120 groups and reconciles to 900 driver records. Complete per-carrier and license-class counts are in result.rows.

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

## logistics_012 — logistics / date_period

Question: How has the total billed revenue changed quarter over quarter during 2025, excluding voided invoices?

Planner response:

```json
null
```

Validation: invalid

- Planner error: The schema covers too few material question concepts to support an answer.


Reference answer:

The complete validated 2025 quarterly result is: quarter_start=2025-01-01, billed_revenue=243465.79, previous_quarter_revenue=263119.98, quarter_over_quarter_change_pct=-7.47; quarter_start=2025-04-01, billed_revenue=250139.35, previous_quarter_revenue=243465.79, quarter_over_quarter_change_pct=2.74; quarter_start=2025-07-01, billed_revenue=250031.49, previous_quarter_revenue=250139.35, quarter_over_quarter_change_pct=-0.04; quarter_start=2025-10-01, billed_revenue=259837.01, previous_quarter_revenue=250031.49, quarter_over_quarter_change_pct=3.92.

## logistics_013 — logistics / date_period

Question: What is the average number of days between booking and delivery for successfully delivered shipments in each quarter of 2025?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're...etermine the quarter."]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The complete validated result is: booked_quarter=2025-01-01, delivered_shipment_count=416, average_booking_to_delivery_days=4.30; booked_quarter=2025-04-01, delivered_shipment_count=389, average_booking_to_delivery_days=4.24; booked_quarter=2025-07-01, delivered_shipment_count=403, average_booking_to_delivery_days=4.24; booked_quarter=2025-10-01, delivered_shipment_count=403, average_booking_to_delivery_days=4.33.

## logistics_014 — logistics / date_period

Question: How many shipments were picked up within 24 hours of booking versus those that took longer, for each month in 2025?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipments"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "month",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "booked_at"
      },
      "description": "Month of booking"
    },
    {
      "name": "count_within_24h",
      "kind": "aggregate",
      "column": null,
      "description": "Count of shipments picked up within 24 hours of booking"
    },
    {
      "name": "count_over_24h",
      "kind": "aggregate",
      "column": null,
      "description": "Count of shipments picked up after 24 hours of booking"
    }
  ],
  "filters": [],
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "booked_at"
      },
      "operation": "between",
      "unit": "year",
      "start": "2025-01-01",
      "end": "2025-12-31",
      "description": "Filter for shipments booked in 2025"
    }
  ],
  "aggregations": [
    {
      "output_name": "count_within_24h",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "shipment_id"
      },
      "distinct": false
    },
    {
      "output_name": "count_over_24h",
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
      "table": "kea_data.logistics.shipments",
      "column": "booked_at"
    }
  ],
  "derived_calculations": [],
  "having": [
    {
      "metric": "count_within_24h",
      "operator": ">",
      "values": [
        0
      ]
    },
    {
      "metric": "count_over_24h",
      "operator": ">",
      "values": [
        0
      ]
    }
  ],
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
    "The 'booked_at' column in the 'shipments' table can be used to extract the month for grouping.",
    "The 'picked_up_at' column in the 'shipments' table is used to determine if a shipment was picked up within 24 hours of booking."
  ]
}
```

Validation: valid


Reference answer:

The complete monthly series is: month_start=2025-01-01, picked_up_within_24_hours=144, picked_up_after_24_hours=123, not_yet_picked_up=26; month_start=2025-02-01, picked_up_within_24_hours=127, picked_up_after_24_hours=101, not_yet_picked_up=22; month_start=2025-03-01, picked_up_within_24_hours=165, picked_up_after_24_hours=98, not_yet_picked_up=30; month_start=2025-04-01, picked_up_within_24_hours=179, picked_up_after_24_hours=98, not_yet_picked_up=24; month_start=2025-05-01, picked_up_within_24_hours=137, picked_up_after_24_hours=86, not_yet_picked_up=33; month_start=2025-06-01, picked_up_within_24_hours=139, picked_up_after_24_hours=112, not_yet_picked_up=26; month_start=2025-07-01, picked_up_within_24_hours=170, picked_up_after_24_hours=99, not_yet_picked_up=40; month_start=2025-08-01, picked_up_within_24_hours=120, picked_up_after_24_hours=108, not_yet_picked_up=31; month_start=2025-09-01, picked_up_within_24_hours=141, picked_up_after_24_hours=89, not_yet_picked_up=26; month_start=2025-10-01, picked_up_within_24_hours=154, picked_up_after_24_hours=97, not_yet_picked_up=33; month_start=2025-11-01, picked_up_within_24_hours=128, picked_up_after_24_hours=109, not_yet_picked_up=28; month_start=2025-12-01, picked_up_within_24_hours=167, picked_up_after_24_hours=109, not_yet_picked_up=34.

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
      "name": "overdue_invoices",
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
      "unit": "month",
      "start": "-12",
      "end": "0",
      "description": "Past year"
    }
  ],
  "aggregations": [
    {
      "output_name": "overdue_invoices",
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
  "assumptions": []
}
```

Validation: valid


Reference answer:

The complete monthly series is: month_start=2025-08-01, overdue_invoice_count=72; month_start=2025-09-01, overdue_invoice_count=56; month_start=2025-10-01, overdue_invoice_count=62; month_start=2025-11-01, overdue_invoice_count=60; month_start=2025-12-01, overdue_invoice_count=75; month_start=2026-01-01, overdue_invoice_count=84; month_start=2026-02-01, overdue_invoice_count=47; month_start=2026-03-01, overdue_invoice_count=61; month_start=2026-04-01, overdue_invoice_count=59; month_start=2026-05-01, overdue_invoice_count=73; month_start=2026-06-01, overdue_invoice_count=77; month_start=2026-07-01, overdue_invoice_count=72; month_start=2026-08-01, overdue_invoice_count=5.

## logistics_016 — logistics / date_period

Question: For shipments booked in 2025, what percentage were delivered on or before the promised delivery date?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 2 validation errors for LogicalPlan
date_conditions.1.operation
  Input should be 'between', 'relative_period', 'bucket' or 'date_difference' [type=literal_error, input_value='<=', input_type=str]
    For further information visit https://errors.pydantic.dev/2.13/v/literal_error
date_conditions.1.start
  Input should be a valid string [type=string_type, input_value={'table': 'kea_data.logis... 'promised_delivery_at'}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/string_type


Reference answer:

The result is shipments_booked=3353, delivered_on_or_before_promise=799, percentage_of_booked_shipments_delivered_on_time=23.83.

## logistics_017 — logistics / date_period

Question: How many new client accounts were registered each quarter over the past two years, and what is the average credit limit for clients registered in each quarter?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'logistics', ... limit in US dollars."]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

This question cannot be computed exactly from the logistics schema. logistics.clients has contracted_on (contract date) but no account registration or creation timestamp. Treating contract date as registration date would invent an unsupported business equivalence.

## logistics_018 — logistics / date_period

Question: What is the average age of vehicles in the fleet by vehicle type, based on their model year?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.vehicles"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "vehicle_type",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.vehicles",
        "column": "vehicle_type"
      },
      "description": ""
    },
    {
      "name": "average_age",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.vehicles",
        "column": "model_year"
      },
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "average_age",
      "function": "avg",
      "column": {
        "table": "kea_data.logistics.vehicles",
        "column": "model_year"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.vehicles",
      "column": "vehicle_type"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "vehicle_type",
      "direction": "asc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The current year is 2023 for calculating the average age of vehicles."
  ]
}
```

Validation: valid


Reference answer:

The complete validated result is: vehicle_type=box_truck, vehicle_count=120, average_approximate_age_years=11.08; vehicle_type=cargo_bike, vehicle_count=120, average_approximate_age_years=11.05; vehicle_type=refrigerated_truck, vehicle_count=120, average_approximate_age_years=11.18; vehicle_type=semi_truck, vehicle_count=120, average_approximate_age_years=11.13; vehicle_type=van, vehicle_count=120, average_approximate_age_years=10.93.

## logistics_019 — logistics / date_period

Question: For each month in 2025, what is the total freight amount invoiced and the total tax amount collected?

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
      "description": ""
    },
    {
      "name": "total_freight_amount",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "freight_amount"
      },
      "description": ""
    },
    {
      "name": "total_tax_amount",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "tax_amount"
      },
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "issued_on"
      },
      "operation": "between",
      "unit": null,
      "start": "2025-01-01",
      "end": "2025-12-31",
      "description": ""
    }
  ],
  "aggregations": [
    {
      "output_name": "total_freight_amount",
      "function": "sum",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "freight_amount"
      },
      "distinct": false
    },
    {
      "output_name": "total_tax_amount",
      "function": "sum",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "tax_amount"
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
  "assumptions": []
}
```

Validation: valid


Reference answer:

The complete monthly series is: month_start=2025-01-01, freight_amount_invoiced=54387.71, tax_amount_collected=1311.12; month_start=2025-02-01, freight_amount_invoiced=42496.94, tax_amount_collected=829.77; month_start=2025-03-01, freight_amount_invoiced=52789.99, tax_amount_collected=946.80; month_start=2025-04-01, freight_amount_invoiced=55761.37, tax_amount_collected=813.60; month_start=2025-05-01, freight_amount_invoiced=50442.71, tax_amount_collected=1041.87; month_start=2025-06-01, freight_amount_invoiced=51597.69, tax_amount_collected=1012.92; month_start=2025-07-01, freight_amount_invoiced=56788.10, tax_amount_collected=958.39; month_start=2025-08-01, freight_amount_invoiced=53156.15, tax_amount_collected=1218.90; month_start=2025-09-01, freight_amount_invoiced=52224.42, tax_amount_collected=927.64; month_start=2025-10-01, freight_amount_invoiced=45419.58, tax_amount_collected=736.50; month_start=2025-11-01, freight_amount_invoiced=57940.60, tax_amount_collected=1131.39; month_start=2025-12-01, freight_amount_invoiced=59081.45, tax_amount_collected=1099.68.

## logistics_020 — logistics / date_period

Question: How many drivers were hired each year over the past 5 years, grouped by their employing carrier?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.drivers",
    "kea_data.logistics.carriers"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.drivers",
      "source_columns": [
        "carrier_id"
      ],
      "target_table": "kea_data.logistics.carriers",
      "target_columns": [
        "carrier_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "carrier_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.carriers",
        "column": "carrier_name"
      },
      "description": ""
    },
    {
      "name": "year",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "hired_on"
      },
      "description": ""
    },
    {
      "name": "driver_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "driver_id"
      },
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [
    {
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "hired_on"
      },
      "operation": "relative_period",
      "unit": "year",
      "start": "-5",
      "end": "0",
      "description": ""
    }
  ],
  "aggregations": [
    {
      "output_name": "driver_count",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "driver_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.carriers",
      "column": "carrier_name"
    },
    {
      "table": "kea_data.logistics.drivers",
      "column": "hired_on"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "carrier_name",
      "direction": "asc"
    },
    {
      "field": "year",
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

The exact five-year window contains 234 hires across calendar years 2021 through 2025 and 134 year/carrier groups. Complete groups are in result.rows.

## logistics_021 — logistics / ranking

Question: Which top 10 clients have the highest total billed freight charges across all non-void invoices?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.invoices",
    "kea_data.logistics.shipments",
    "kea_data.logistics.clients"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.invoices",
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
        "client_id"
      ],
      "target_table": "kea_data.logistics.clients",
      "target_columns": [
        "client_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "client_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.clients",
        "column": "legal_name"
      },
      "description": ""
    },
    {
      "name": "total_freight_charges",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "freight_amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "status"
      },
      "operator": "!=",
      "values": [
        "void"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_freight_charges",
      "function": "sum",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "freight_amount"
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
      "column": "legal_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "total_freight_charges",
      "direction": "desc"
    }
  ],
  "limit": 10,
  "distinct": false,
  "ctes": [],
  "assumptions": []
}
```

Validation: valid


Reference answer:

The complete validated result is: client_id=800, legal_name=Apex Industries 0800, non_void_invoice_count=13, total_billed_freight_charges=5460.54; client_id=1555, legal_name=Apex Industries 1555, non_void_invoice_count=14, total_billed_freight_charges=5245.10; client_id=370, legal_name=Apex Industries 0370, non_void_invoice_count=10, total_billed_freight_charges=4727.19; client_id=466, legal_name=Bluebird Trading 0466, non_void_invoice_count=10, total_billed_freight_charges=4477.21; client_id=71, legal_name=Bluebird Trading 0071, non_void_invoice_count=10, total_billed_freight_charges=4292.48; client_id=45, legal_name=Apex Industries 0045, non_void_invoice_count=11, total_billed_freight_charges=4194.99; client_id=2109, legal_name=Evergreen Labs 2109, non_void_invoice_count=10, total_billed_freight_charges=4185.93; client_id=1553, legal_name=Delta Retail 1553, non_void_invoice_count=9, total_billed_freight_charges=4099.97; client_id=1268, legal_name=Delta Retail 1268, non_void_invoice_count=11, total_billed_freight_charges=4053.03; client_id=1309, legal_name=Evergreen Labs 1309, non_void_invoice_count=14, total_billed_freight_charges=4034.50.

## logistics_022 — logistics / ranking

Question: Which 5 carriers have the highest number of successfully delivered shipments?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipments",
    "kea_data.logistics.carriers",
    "kea_data.logistics.vehicles",
    "kea_data.logistics.delivery_attempts"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.shipments",
      "source_columns": [
        "assigned_vehicle_id"
      ],
      "target_table": "kea_data.logistics.vehicles",
      "target_columns": [
        "vehicle_id"
      ]
    },
    {
      "source_table": "kea_data.logistics.vehicles",
      "source_columns": [
        "carrier_id"
      ],
      "target_table": "kea_data.logistics.carriers",
      "target_columns": [
        "carrier_id"
      ]
    },
    {
      "source_table": "kea_data.logistics.delivery_attempts",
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
      "name": "carrier_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.carriers",
        "column": "carrier_name"
      },
      "description": "Name of the carrier"
    },
    {
      "name": "successful_deliveries",
      "kind": "aggregate",
      "column": null,
      "description": "Count of successful deliveries"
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
      "output_name": "successful_deliveries",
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
      "table": "kea_data.logistics.carriers",
      "column": "carrier_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "successful_deliveries",
      "direction": "desc"
    }
  ],
  "limit": 5,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'attempt_status' column in the 'delivery_attempts' table indicates successful deliveries with the value 'delivered'."
  ]
}
```

Validation: valid


Reference answer:

The complete validated result is: carrier_id=16, carrier_name=Beacon Transport 16, successfully_delivered_shipments=191; carrier_id=19, carrier_name=Express Transport 19, successfully_delivered_shipments=171; carrier_id=5, carrier_name=Arrow Transport 05, successfully_delivered_shipments=166; carrier_id=27, carrier_name=Compass Transport 27, successfully_delivered_shipments=164; carrier_id=2, carrier_name=Compass Transport 02, successfully_delivered_shipments=162.

## logistics_023 — logistics / ranking

Question: What are the top 5 warehouses by total inventory value, calculated as quantity on hand times the product's declared unit value?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'retail', 're...value of the product."]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The complete validated result is: warehouse_id=25, warehouse_name=Chicago Fulfillment Center, total_inventory_value=51067633.10; warehouse_id=30, warehouse_name=Phoenix Fulfillment Center, total_inventory_value=50769356.10; warehouse_id=2, warehouse_name=Houston Fulfillment Center, total_inventory_value=50442950.40; warehouse_id=23, warehouse_name=New York Fulfillment Center, total_inventory_value=49999634.00; warehouse_id=11, warehouse_name=Raleigh Fulfillment Center, total_inventory_value=49820630.90.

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
      "name": "destination_city",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.locations",
        "column": "city"
      },
      "description": ""
    },
    {
      "name": "total_shipments",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_shipments",
      "function": "count",
      "column": null,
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
  "assumptions": []
}
```

Validation: valid


Reference answer:

The complete validated result is: city=Denver, shipment_count=642; city=Columbus, shipment_count=635; city=Phoenix, shipment_count=633; city=London, shipment_count=630; city=Boston, shipment_count=629; city=Raleigh, shipment_count=629; city=Vancouver, shipment_count=625; city=Toronto, shipment_count=622; city=Berlin, shipment_count=601; city=Atlanta, shipment_count=592.

## logistics_025 — logistics / ranking

Question: Which 5 drivers have completed the most successful delivery attempts?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.delivery_attempts",
    "kea_data.logistics.drivers"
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
      "name": "first_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "first_name"
      },
      "description": ""
    },
    {
      "name": "last_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "last_name"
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
      "output_name": "successful_deliveries",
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
      "column": "first_name"
    },
    {
      "table": "kea_data.logistics.drivers",
      "column": "last_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "successful_deliveries",
      "direction": "desc"
    }
  ],
  "limit": 5,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'attempt_status' column in the 'delivery_attempts' table contains the value 'delivered' for successful delivery attempts."
  ]
}
```

Validation: valid


Reference answer:

The complete validated result is: driver_id=503, first_name=Leo, last_name=Young, successful_delivery_attempts=17; driver_id=736, first_name=Sana, last_name=Hughes, successful_delivery_attempts=17; driver_id=43, first_name=Ravi, last_name=Young, successful_delivery_attempts=15; driver_id=139, first_name=Ravi, last_name=Young, successful_delivery_attempts=15; driver_id=376, first_name=Sana, last_name=Hughes, successful_delivery_attempts=15.

## logistics_026 — logistics / ranking

Question: What are the bottom 5 clients by on-time delivery rate, for clients with at least 10 delivered shipments?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'logistics', ...omised delivery time.']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The complete validated result is: client_id=273, legal_name=Delta Retail 0273, delivered_shipments=10, on_time_shipments=8, on_time_delivery_rate_pct=80.00; client_id=1368, legal_name=Delta Retail 1368, delivered_shipments=10, on_time_shipments=8, on_time_delivery_rate_pct=80.00; client_id=1611, legal_name=Bluebird Trading 1611, delivered_shipments=10, on_time_shipments=8, on_time_delivery_rate_pct=80.00.

## logistics_027 — logistics / ranking

Question: Rank the product categories by total shipped weight across all delivered consignments, and show the top 10.

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.shipments",
    "kea_data.retail.sales_orders",
    "kea_data.retail.order_items",
    "kea_data.retail.products",
    "kea_data.retail.product_categories"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.shipments",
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
  "assumptions": []
}
```

Validation: valid


Reference answer:

The complete validated result is: category_id=39, category_name=Home Class 4, total_shipped_weight_kg=60286.400; category_id=37, category_name=Technology Class 4, total_shipped_weight_kg=59777.400; category_id=38, category_name=Automotive Class 4, total_shipped_weight_kg=59489.500; category_id=35, category_name=Healthcare Class 4, total_shipped_weight_kg=58442.800; category_id=34, category_name=Industrial Class 4, total_shipped_weight_kg=58091.800; category_id=24, category_name=Specialty Class 2, total_shipped_weight_kg=55487.100; category_id=28, category_name=Food Class 3, total_shipped_weight_kg=55090.800; category_id=18, category_name=Industrial Class 2, total_shipped_weight_kg=55053.100; category_id=32, category_name=Specialty Class 3, total_shipped_weight_kg=54455.600; category_id=19, category_name=Healthcare Class 2, total_shipped_weight_kg=54419.600.

## logistics_028 — logistics / ranking

Question: Which 5 regions have the highest average invoice total per shipment?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.invoices",
    "kea_data.logistics.shipments",
    "kea_data.logistics.locations",
    "kea_data.logistics.regions"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.invoices",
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
        "origin_location_id"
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
      "name": "avg_invoice_total",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "total_amount"
      },
      "description": ""
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "avg_invoice_total",
      "function": "avg",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "total_amount"
      },
      "distinct": false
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
  "order_by": [
    {
      "field": "avg_invoice_total",
      "direction": "desc"
    }
  ],
  "limit": 5,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The question asks for the regions with the highest average invoice total per shipment. This requires joining the invoices table with the shipments table to get the shipment details, then joining the shipments table with the locations table to get the location details, and finally joining the locations table with the regions table to get the region details. The average invoice total per region is calculated by grouping the invoices by region and calculating the average of the total_amount column."
  ]
}
```

Validation: valid


Reference answer:

The complete validated result is: region_id=2, region_name=Texas, invoiced_shipments=538, average_invoice_total=331.10; region_id=17, region_name=British Columbia, invoiced_shipments=586, average_invoice_total=328.24; region_id=4, region_name=Florida, invoiced_shipments=547, average_invoice_total=326.32; region_id=11, region_name=North Carolina, invoiced_shipments=608, average_invoice_total=325.70; region_id=15, region_name=Virginia, invoiced_shipments=543, average_invoice_total=324.57.

## logistics_029 — logistics / ranking

Question: Which 5 vehicles have transported the most shipments by count?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipments",
    "kea_data.logistics.vehicles"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.shipments",
      "source_columns": [
        "assigned_vehicle_id"
      ],
      "target_table": "kea_data.logistics.vehicles",
      "target_columns": [
        "vehicle_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "vehicle_number",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.vehicles",
        "column": "vehicle_number"
      },
      "description": ""
    },
    {
      "name": "shipment_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "shipment_id"
      },
      "description": "Count of shipments transported by each vehicle"
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "shipment_count",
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
      "table": "kea_data.logistics.vehicles",
      "column": "vehicle_number"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "shipment_count",
      "direction": "desc"
    }
  ],
  "limit": 5,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'assigned_vehicle_id' in the shipments table refers to the 'vehicle_id' in the vehicles table.",
    "The 'vehicle_number' in the vehicles table uniquely identifies each vehicle."
  ]
}
```

Validation: valid


Reference answer:

The complete validated result is: vehicle_id=56, vehicle_number=VH-000056, vehicle_type=box_truck, shipment_count=115; vehicle_id=251, vehicle_number=VH-000251, vehicle_type=box_truck, shipment_count=114; vehicle_id=369, vehicle_number=VH-000369, vehicle_type=cargo_bike, shipment_count=113; vehicle_id=5, vehicle_number=VH-000005, vehicle_type=van, shipment_count=111; vehicle_id=128, vehicle_number=VH-000128, vehicle_type=refrigerated_truck, shipment_count=110.

## logistics_030 — logistics / ranking

Question: What are the top 10 shipments by total declared value of their line items?

Planner response:

```json
{
  "dataset": "retail",
  "required_tables": [
    "kea_data.retail.shipments",
    "kea_data.retail.sales_orders",
    "kea_data.retail.order_items"
  ],
  "join_path": [
    {
      "source_table": "kea_data.retail.shipments",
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
      "target_table": "kea_data.retail.order_items",
      "target_columns": [
        "order_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "shipment_id",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "shipment_id"
      },
      "description": ""
    },
    {
      "name": "tracking_number",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.shipments",
        "column": "tracking_number"
      },
      "description": ""
    },
    {
      "name": "total_declared_value",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.order_items",
        "column": "line_total"
      },
      "description": "Total declared value of line items"
    }
  ],
  "filters": [],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_declared_value",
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
      "table": "kea_data.retail.shipments",
      "column": "shipment_id"
    },
    {
      "table": "kea_data.retail.shipments",
      "column": "tracking_number"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "total_declared_value",
      "direction": "desc"
    }
  ],
  "limit": 10,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'line_total' column in the 'order_items' table represents the declared value of each line item.",
    "The 'shipment_id' and 'tracking_number' columns in the 'shipments' table uniquely identify each shipment."
  ]
}
```

Validation: valid


Reference answer:

The complete validated result is: shipment_id=4026, shipment_number=SHP-2023-00004026, line_item_declared_value=26109.70; shipment_id=3765, shipment_number=SHP-2026-00003765, line_item_declared_value=25801.40; shipment_id=494, shipment_number=SHP-2026-00000494, line_item_declared_value=25658.30; shipment_id=3004, shipment_number=SHP-2023-00003004, line_item_declared_value=25361.10; shipment_id=7266, shipment_number=SHP-2024-00007266, line_item_declared_value=25351.30; shipment_id=3782, shipment_number=SHP-2026-00003782, line_item_declared_value=25330.20; shipment_id=8792, shipment_number=SHP-2023-00008792, line_item_declared_value=25028.70; shipment_id=3071, shipment_number=SHP-2025-00003071, line_item_declared_value=24919.60; shipment_id=9753, shipment_number=SHP-2024-00009753, line_item_declared_value=24869.60; shipment_id=10581, shipment_number=SHP-2024-00010581, line_item_declared_value=24804.90.

## logistics_031 — logistics / status_failure

Question: What percentage of all last-mile delivery attempts failed, and what are the most common failure reasons?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'logistics', ...': 'desc'}], 'limit': 5}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The complete validated result is: failure_reason=damaged reported, failure_count=722, failed_attempts=3031, all_attempts=9271, failed_attempt_percentage=32.69; failure_reason=address issue reported, failure_count=669, failed_attempts=3031, all_attempts=9271, failed_attempt_percentage=32.69; failure_reason=recipient unavailable reported, failure_count=660, failed_attempts=3031, all_attempts=9271, failed_attempt_percentage=32.69; failure_reason=refused reported, failure_count=631, failed_attempts=3031, all_attempts=9271, failed_attempt_percentage=32.69; failure_reason=Recipient refused return delivery, failure_count=349, failed_attempts=3031, all_attempts=9271, failed_attempt_percentage=32.69.

## logistics_032 — logistics / status_failure

Question: How many shipments are currently in each status, and what is the total declared value for shipments that have failed or been cancelled?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipments"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "status",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "status"
      },
      "description": ""
    },
    {
      "name": "count",
      "kind": "aggregate",
      "column": null,
      "description": "Count of shipments in each status"
    },
    {
      "name": "total_declared_value",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "declared_value"
      },
      "description": "Total declared value for shipments in each status"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "status"
      },
      "operator": "in",
      "values": [
        "cancelled",
        "delivery_failed"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "count",
      "function": "count",
      "column": null,
      "distinct": false
    },
    {
      "output_name": "total_declared_value",
      "function": "sum",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "declared_value"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.shipments",
      "column": "status"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The question asks for the count of shipments in each status and the total declared value for shipments that have failed or been cancelled. The 'shipments' table contains the necessary columns for both parts of the question."
  ]
}
```

Validation: valid


Reference answer:

The complete validated result is: status=booked, shipment_count=629, failed_or_cancelled_declared_value=12777086.80; status=cancelled, shipment_count=696, failed_or_cancelled_declared_value=12777086.80; status=delivered, shipment_count=5720, failed_or_cancelled_declared_value=12777086.80; status=delivery_failed, shipment_count=1000, failed_or_cancelled_declared_value=12777086.80; status=in_transit, shipment_count=1443, failed_or_cancelled_declared_value=12777086.80; status=out_for_delivery, shipment_count=990, failed_or_cancelled_declared_value=12777086.80; status=picked_up, shipment_count=830, failed_or_cancelled_declared_value=12777086.80; status=returned, shipment_count=692, failed_or_cancelled_declared_value=12777086.80.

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
  "order_by": [],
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

## logistics_034 — logistics / status_failure

Question: How many shipments have no assigned vehicle, and of those unassigned loads, what is the total weight and how many are express or overnight priority?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipments"
  ],
  "join_path": [],
  "selected_fields": [
    {
      "name": "unassigned_shipments_count",
      "kind": "aggregate",
      "column": null,
      "description": "Count of shipments with no assigned vehicle"
    },
    {
      "name": "total_weight_unassigned",
      "kind": "aggregate",
      "column": null,
      "description": "Total weight of unassigned shipments"
    },
    {
      "name": "express_or_overnight_count",
      "kind": "aggregate",
      "column": null,
      "description": "Count of express or overnight priority shipments among unassigned"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "assigned_vehicle_id"
      },
      "operator": "is_null",
      "values": []
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "unassigned_shipments_count",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "shipment_id"
      },
      "distinct": false
    },
    {
      "output_name": "total_weight_unassigned",
      "function": "sum",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "total_weight_kg"
      },
      "distinct": false
    },
    {
      "output_name": "express_or_overnight_count",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "shipment_id"
      },
      "distinct": false
    }
  ],
  "group_by": [],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "Express or overnight priority shipments are identified by their status being 'express' or 'overnight'",
    "The 'status' column in the shipments table contains values that can indicate express or overnight priority"
  ]
}
```

Validation: valid


Reference answer:

This question cannot be computed exactly from the logistics schema. logistics.shipments has no shipment priority column, so the requested express-or-overnight subset cannot be identified. assigned_vehicle_id and total_weight_kg only support the first two parts, not the complete question.

## logistics_035 — logistics / status_failure

Question: What is the total value of invoices that are overdue and still unpaid, grouped by the client's industry?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.invoices",
    "kea_data.logistics.shipments",
    "kea_data.logistics.clients"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.invoices",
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
        "client_id"
      ],
      "target_table": "kea_data.logistics.clients",
      "target_columns": [
        "client_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "industry",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.clients",
        "column": "industry"
      },
      "description": ""
    },
    {
      "name": "total_value",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "total_amount"
      },
      "description": ""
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
    },
    {
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "paid_on"
      },
      "operator": "is_null",
      "values": []
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_value",
      "function": "sum",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "total_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.clients",
      "column": "industry"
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

The complete validated result is: industry=healthcare, overdue_unpaid_invoice_count=572, overdue_unpaid_invoice_value=187981.53; industry=food, overdue_unpaid_invoice_count=570, overdue_unpaid_invoice_value=184694.68; industry=technology, overdue_unpaid_invoice_count=566, overdue_unpaid_invoice_value=183919.62; industry=manufacturing, overdue_unpaid_invoice_count=557, overdue_unpaid_invoice_value=180767.61; industry=retail, overdue_unpaid_invoice_count=569, overdue_unpaid_invoice_value=178037.43.

## logistics_036 — logistics / status_failure

Question: How many delivery attempts were refused by the recipient, and for each refused attempt, what was the shipment priority level?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.delivery_attempts",
    "kea_data.logistics.shipments"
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
    }
  ],
  "selected_fields": [
    {
      "name": "refused_attempts_count",
      "kind": "aggregate",
      "column": null,
      "description": "Count of delivery attempts refused by the recipient"
    },
    {
      "name": "priority_level",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "priority_level"
      },
      "description": "Shipment priority level"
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
        "refused"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "refused_attempts_count",
      "function": "count",
      "column": null,
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.shipments",
      "column": "priority_level"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The priority_level column exists in the shipments table. This assumption is made based on the question asking for the shipment priority level for each refused attempt."
  ]
}
```

Validation: invalid

- Error: Invalid column: logistics.shipments.priority_level.

Reference answer:

This question cannot be computed exactly from the logistics schema. Refused attempts can be counted from delivery_attempts.attempt_status, but logistics.shipments has no priority field, so the requested priority for each refused attempt cannot be returned without inventing a proxy.

## logistics_037 — logistics / status_failure

Question: Which warehouses have products where the reserved quantity equals the quantity on hand, indicating no available stock, and how many such product lines are fully reserved at each?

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
      "name": "count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.inventory_stock",
        "column": "inventory_stock_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.inventory_stock",
        "column": "reserved_quantity"
      },
      "operator": "=",
      "values": [
        {
          "table": "kea_data.logistics.inventory_stock",
          "column": "quantity_on_hand"
        }
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "count",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.inventory_stock",
        "column": "inventory_stock_id"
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

The result is warehouse_id=28, warehouse_name=Atlanta Fulfillment Center, fully_reserved_product_lines=1.

## logistics_038 — logistics / status_failure

Question: How many shipments were returned, and what was the average number of delivery attempts made before the return for each?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipments",
    "kea_data.logistics.delivery_attempts"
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
    }
  ],
  "selected_fields": [
    {
      "name": "returned_shipments_count",
      "kind": "aggregate",
      "column": null,
      "description": ""
    },
    {
      "name": "avg_delivery_attempts",
      "kind": "aggregate",
      "column": null,
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "status"
      },
      "operator": "=",
      "values": [
        "returned"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "returned_shipments_count",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "shipment_id"
      },
      "distinct": false
    },
    {
      "output_name": "avg_delivery_attempts",
      "function": "avg",
      "column": {
        "table": "kea_data.logistics.delivery_attempts",
        "column": "delivery_attempt_id"
      },
      "distinct": false
    }
  ],
  "group_by": [],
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

This question cannot be computed exactly from the logistics schema. The current shipment status can identify returned shipments, but there is no returned_at timestamp or returned tracking-event type. Therefore the database cannot establish which delivery attempts occurred before the return, which is required for the requested average.

## logistics_039 — logistics / status_failure

Question: How many drivers have been terminated, and which carriers had the most driver terminations?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.drivers",
    "kea_data.logistics.carriers"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.drivers",
      "source_columns": [
        "carrier_id"
      ],
      "target_table": "kea_data.logistics.carriers",
      "target_columns": [
        "carrier_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "terminated_drivers_count",
      "kind": "aggregate",
      "column": null,
      "description": "Count of terminated drivers"
    },
    {
      "name": "carrier_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.carriers",
        "column": "carrier_name"
      },
      "description": "Name of the carrier"
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "active"
      },
      "operator": "=",
      "values": [
        "false"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "terminated_drivers_count",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "driver_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.carriers",
      "column": "carrier_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "terminated_drivers_count",
      "direction": "desc"
    }
  ],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'active' column in the drivers table indicates whether a driver is terminated (false) or active (true)."
  ]
}
```

Validation: valid


Reference answer:

This question cannot be computed exactly from the logistics schema. logistics.drivers stores only an active boolean and no employment status, terminated_on date, or termination reason. Inactive cannot safely be equated with terminated, so driver terminations by carrier are not computable.

## logistics_040 — logistics / status_failure

Question: What percentage of shipments had an exception tracking event, and what is the average declared value of those shipments?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'logistics', ...ify exception events."]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

The result is all_shipments=12000, shipments_with_exception=1692, shipment_exception_percentage=14.10, average_declared_value_of_exception_shipments=7383.67.

## logistics_041 — logistics / advanced_multi_hop

Question: For each carrier, what is the on-time delivery rate calculated as the share of delivered attempts occurring on or before the promised delivery timestamp, for shipments booked in 2025?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'logistics', ...f delivered attempts.']}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

All 40 carriers are reported. Collectively 1213 of 1627 delivered attempts were on time (74.55%). Carrier rates range from 63.64% (Beacon Transport 26) to 92.31% (Drift Transport 33).

## logistics_042 — logistics / advanced_multi_hop

Question: What is the storage utilization percentage for each warehouse, estimated as the total volume of on-hand products divided by the warehouse cubic capacity?

Planner response:

```json
null
```

Validation: invalid

- Planner error: ValidationError: 1 validation error for LogicalPlan
  Value error, Only an aggregate selected field may repeat its matching aggregation output name. [type=value_error, input_value={'dataset': 'logistics', ...ty of each warehouse."]}, input_type=dict]
    For further information visit https://errors.pydantic.dev/2.13/v/value_error


Reference answer:

Utilization is reported for all 30 warehouses and ranges from 44.41% at Phoenix Fulfillment Center to 163.90% at Los Angeles Fulfillment Center. Values above 100% reflect the synthetic stock/capacity data rather than query fanout.

## logistics_043 — logistics / advanced_multi_hop

Question: For each product category and its parent category, what is the total weight shipped and total declared value across all delivered consignments?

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
      "source_table": "kea_data.retail.product_categories",
      "source_columns": [
        "category_id"
      ],
      "target_table": "kea_data.retail.products",
      "target_columns": [
        "category_id"
      ]
    },
    {
      "source_table": "kea_data.retail.products",
      "source_columns": [
        "product_id"
      ],
      "target_table": "kea_data.retail.order_items",
      "target_columns": [
        "product_id"
      ]
    },
    {
      "source_table": "kea_data.retail.order_items",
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
      "name": "category_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.product_categories",
        "column": "category_name"
      },
      "description": ""
    },
    {
      "name": "parent_category_name",
      "kind": "column",
      "column": {
        "table": "kea_data.retail.product_categories",
        "column": "category_name"
      },
      "description": "Name of the parent category"
    },
    {
      "name": "total_weight_shipped",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.products",
        "column": "weight_kg"
      },
      "description": "Total weight shipped for the category"
    },
    {
      "name": "total_declared_value",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.retail.order_items",
        "column": "line_total"
      },
      "description": "Total declared value for the category"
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
      "output_name": "total_weight_shipped",
      "function": "sum",
      "column": {
        "table": "kea_data.retail.products",
        "column": "weight_kg"
      },
      "distinct": false
    },
    {
      "output_name": "total_declared_value",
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
      "table": "kea_data.retail.product_categories",
      "column": "category_id"
    },
    {
      "table": "kea_data.retail.product_categories",
      "column": "parent_category_id"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The parent category name is derived from the product_categories table using the parent_category_id.",
    "The total weight shipped is calculated by summing the weight_kg from the products table.",
    "The total declared value is calculated by summing the line_total from the order_items table.",
    "Only delivered shipments are considered for the calculations."
  ]
}
```

Validation: invalid

- Error: Join is outside the FK graph: retail.order_items -> retail.shipments.
- Error: Missing bridge table: retail.sales_orders.
- Error: Aggregation grain mismatch: kea_data.retail.product_categories.category_name is selected but not grouped.

Reference answer:

The 32 product-bearing category/parent pairs total 1705744.800 kg shipped and 44229514.80 in declared value across delivered consignments. Complete category values are in result.rows.

## logistics_044 — logistics / advanced_multi_hop

Question: Which clients in the healthcare industry have shipments delivered to locations in the New York region, and what is the total invoice amount for those deliveries?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.clients",
    "kea_data.logistics.shipments",
    "kea_data.logistics.locations",
    "kea_data.logistics.invoices"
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
      "name": "client_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.clients",
        "column": "legal_name"
      },
      "description": ""
    },
    {
      "name": "total_invoice_amount",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "total_amount"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.clients",
        "column": "industry"
      },
      "operator": "=",
      "values": [
        "healthcare"
      ]
    },
    {
      "column": {
        "table": "kea_data.logistics.locations",
        "column": "city"
      },
      "operator": "=",
      "values": [
        "New York"
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "total_invoice_amount",
      "function": "sum",
      "column": {
        "table": "kea_data.logistics.invoices",
        "column": "total_amount"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.clients",
      "column": "legal_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [],
  "assumptions": [
    "The 'city' column in the 'locations' table can be used to identify locations in the New York region."
  ]
}
```

Validation: valid


Reference answer:

There are 46 healthcare clients with qualifying delivered shipments to New York, totaling 17650.75 in non-void invoices. The highest client total is Cedar Supply 1187 at 1285.05.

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
      "name": "driver_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "first_name"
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
      "column": "first_name"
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
      "description": "Ratio of driver's deliveries to manager's deliveries"
    }
  ],
  "having": [],
  "order_by": [
    {
      "field": "driver_name",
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

## logistics_046 — logistics / advanced_multi_hop

Question: What is the reserved stock ratio for each warehouse and product category, showing only combinations where the reservation pressure exceeds 50 percent?

Planner response:

```json
null
```

Validation: invalid

- Planner error: The schema covers too few material question concepts to support an answer.


Reference answer:

The result is warehouse_id=20, warehouse_name=London Fulfillment Center, category_id=30, category_name=Automotive Class 3, reserved_quantity=81, quantity_on_hand=130, reserved_stock_ratio_pct=62.31.

## logistics_047 — logistics / advanced_multi_hop

Question: For shipments originating from warehouses in the West Coast region and delivered by refrigerated trucks, what is the total declared value and number of shipment items?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipments",
    "kea_data.logistics.shipment_items",
    "kea_data.logistics.warehouses",
    "kea_data.logistics.locations",
    "kea_data.logistics.regions"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.shipments",
      "source_columns": [
        "warehouse_id"
      ],
      "target_table": "kea_data.logistics.warehouses",
      "target_columns": [
        "warehouse_id"
      ]
    },
    {
      "source_table": "kea_data.logistics.warehouses",
      "source_columns": [
        "location_id"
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
    },
    {
      "source_table": "kea_data.logistics.shipments",
      "source_columns": [
        "shipment_id"
      ],
      "target_table": "kea_data.logistics.shipment_items",
      "target_columns": [
        "shipment_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "total_declared_value",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "declared_value"
      },
      "description": ""
    },
    {
      "name": "total_shipment_items",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.shipment_items",
        "column": "shipment_item_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.regions",
        "column": "region_name"
      },
      "operator": "=",
      "values": [
        "West Coast"
      ]
    },
    {
      "column": {
        "table": "kea_data.logistics.warehouses",
        "column": "temperature_controlled"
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
      "output_name": "total_declared_value",
      "function": "sum",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "declared_value"
      },
      "distinct": false
    },
    {
      "output_name": "total_shipment_items",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.shipment_items",
        "column": "shipment_item_id"
      },
      "distinct": false
    }
  ],
  "group_by": [],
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

- Warning: Value not present in supplied samples for logistics.regions.region_name: West Coast.

Reference answer:

This question cannot be computed exactly from the logistics schema. The regions table contains states/provinces/countries but no coast or macro-region classification and no row named West Coast. Defining West Coast membership (for example, California/Oregon/Washington) would add an unstated mapping not present in the dataset.

## logistics_048 — logistics / advanced_multi_hop

Question: For locations that serve as both pickup and delivery points, how many shipments originated from each and how many were delivered to each, along with the associated client name?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipments",
    "kea_data.logistics.locations",
    "kea_data.logistics.clients"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.shipments",
      "source_columns": [
        "origin_location_id"
      ],
      "target_table": "kea_data.logistics.locations",
      "target_columns": [
        "location_id"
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
      "source_table": "kea_data.logistics.shipments",
      "source_columns": [
        "client_id"
      ],
      "target_table": "kea_data.logistics.clients",
      "target_columns": [
        "client_id"
      ]
    }
  ],
  "selected_fields": [
    {
      "name": "location_id",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.locations",
        "column": "location_id"
      },
      "description": ""
    },
    {
      "name": "location_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.locations",
        "column": "location_name"
      },
      "description": ""
    },
    {
      "name": "client_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.clients",
        "column": "legal_name"
      },
      "description": ""
    },
    {
      "name": "origin_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "shipment_id"
      },
      "description": ""
    },
    {
      "name": "destination_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "shipment_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.locations",
        "column": "location_id"
      },
      "operator": "in",
      "values": [
        {
          "table": "kea_data.logistics.shipments",
          "column": "origin_location_id"
        },
        {
          "table": "kea_data.logistics.shipments",
          "column": "destination_location_id"
        }
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "origin_count",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "shipment_id"
      },
      "distinct": false
    },
    {
      "output_name": "destination_count",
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
      "column": "location_id"
    },
    {
      "table": "kea_data.logistics.locations",
      "column": "location_name"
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
      "field": "location_name",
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

The query found 395 location-client pairs where the same client used the location both as an origin and as a destination. Complete origin and destination counts for each pair are in result.rows.

## logistics_049 — logistics / advanced_multi_hop

Question: Which carriers have vehicles based at warehouses in different regions than the carrier's drivers' home locations, and how many such cross-region vehicle assignments exist?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.carriers",
    "kea_data.logistics.drivers",
    "kea_data.logistics.locations",
    "kea_data.logistics.regions",
    "kea_data.logistics.vehicles",
    "kea_data.logistics.warehouses"
  ],
  "join_path": [
    {
      "source_table": "kea_data.logistics.vehicles",
      "source_columns": [
        "carrier_id"
      ],
      "target_table": "kea_data.logistics.carriers",
      "target_columns": [
        "carrier_id"
      ]
    },
    {
      "source_table": "kea_data.logistics.vehicles",
      "source_columns": [
        "home_warehouse_id"
      ],
      "target_table": "kea_data.logistics.warehouses",
      "target_columns": [
        "warehouse_id"
      ]
    },
    {
      "source_table": "kea_data.logistics.warehouses",
      "source_columns": [
        "location_id"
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
    },
    {
      "source_table": "kea_data.logistics.carriers",
      "source_columns": [
        "carrier_id"
      ],
      "target_table": "kea_data.logistics.drivers",
      "target_columns": [
        "carrier_id"
      ]
    },
    {
      "source_table": "kea_data.logistics.drivers",
      "source_columns": [
        "home_location_id"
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
      "name": "carrier_name",
      "kind": "column",
      "column": {
        "table": "kea_data.logistics.carriers",
        "column": "carrier_name"
      },
      "description": ""
    },
    {
      "name": "vehicle_count",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.vehicles",
        "column": "vehicle_id"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.vehicles",
        "column": "active"
      },
      "operator": "=",
      "values": [
        "true"
      ]
    },
    {
      "column": {
        "table": "kea_data.logistics.drivers",
        "column": "active"
      },
      "operator": "=",
      "values": [
        "true"
      ]
    },
    {
      "column": {
        "table": "kea_data.logistics.locations",
        "column": "region_id"
      },
      "operator": "!=",
      "values": [
        {
          "table": "kea_data.logistics.locations",
          "column": "region_id"
        }
      ]
    }
  ],
  "date_conditions": [],
  "aggregations": [
    {
      "output_name": "vehicle_count",
      "function": "count",
      "column": {
        "table": "kea_data.logistics.vehicles",
        "column": "vehicle_id"
      },
      "distinct": false
    }
  ],
  "group_by": [
    {
      "table": "kea_data.logistics.carriers",
      "column": "carrier_name"
    }
  ],
  "derived_calculations": [],
  "having": [],
  "order_by": [
    {
      "field": "carrier_name",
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

All 40 carriers have at least one qualifying cross-region default-vehicle assignment, totaling 675 assignments. The maximum is 20, shared by Compass Transport 02, Drift Transport 03, Beacon Transport 06, Compass Transport 12, Express Transport 14, Arrow Transport 15, Beacon Transport 16, Drift Transport 18.

## logistics_050 — logistics / advanced_multi_hop

Question: For each client, what is the average time from booking to delivery for express-priority shipments versus standard-priority shipments, showing only clients with at least 5 delivered shipments in each priority?

Planner response:

```json
{
  "dataset": "logistics",
  "required_tables": [
    "kea_data.logistics.shipments",
    "kea_data.logistics.clients"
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
      "name": "avg_express_time",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "delivered_at"
      },
      "description": ""
    },
    {
      "name": "avg_standard_time",
      "kind": "aggregate",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "delivered_at"
      },
      "description": ""
    }
  ],
  "filters": [
    {
      "column": {
        "table": "kea_data.logistics.shipments",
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
      "output_name": "avg_express_time",
      "function": "avg",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "delivered_at"
      },
      "distinct": false
    },
    {
      "output_name": "avg_standard_time",
      "function": "avg",
      "column": {
        "table": "kea_data.logistics.shipments",
        "column": "delivered_at"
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
  "having": [
    {
      "metric": "count_express",
      "operator": ">=",
      "values": [
        5
      ]
    },
    {
      "metric": "count_standard",
      "operator": ">=",
      "values": [
        5
      ]
    }
  ],
  "order_by": [],
  "limit": null,
  "distinct": false,
  "ctes": [
    {
      "name": "express_shipments",
      "purpose": "Filter and count express-priority shipments"
    },
    {
      "name": "standard_shipments",
      "purpose": "Filter and count standard-priority shipments"
    }
  ],
  "assumptions": [
    "Express-priority shipments are identified by a specific column or value in the shipments table.",
    "Standard-priority shipments are identified by a specific column or value in the shipments table."
  ]
}
```

Validation: invalid

- Error: Invalid aggregation: AVG requires numeric column, got logistics.shipments.delivered_at (timestamp with time zone).
- Error: Invalid HAVING metric: count_express is not an aggregate or derived output.
- Error: Invalid HAVING metric: count_standard is not an aggregate or derived output.

Reference answer:

This question cannot be computed exactly from the logistics schema. logistics.shipments has no priority field, so express-priority versus standard-priority shipment cohorts cannot be formed. carriers.service_level is a carrier attribute and cannot substitute for per-shipment priority.
