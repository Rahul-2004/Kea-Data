# SQL Generation Evaluation Report

## Metric Result
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ ━━━━━━━━━━━━━━━━━━━━
Structurally valid SQL, answerable questions 146 / 146 (100.00%)
──────────────────────────────────────────────────── ────────────────────
SQL responses parsed, answerable questions 146 / 146
──────────────────────────────────────────────────── ────────────────────
Mode used (valid_plan): 97
──────────────────────────────────────────────────── ────────────────────
Mode used (parse_failure_recovery): 31
──────────────────────────────────────────────────── ────────────────────
Mode used (invalid_plan_recovery): 18
──────────────────────────────────────────────────── ────────────────────

By category:
aggregation (30/30, 100.00% valid)
date_period (28/28, 100.00% valid)
ranking (30/30, 100.00% valid)
status_failure (30/30, 100.00% valid)
advanced_multi_hop (28/28, 100.00% valid)

## Detailed Results

### retail_001 - aggregation
**Question**: What is the total revenue from delivered purchases, broken down by merchandise department, for the top 10 departments by total sales value?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT oi.product_id AS merchandise_department, SUM(oi.line_total) AS total_revenue FROM retail.sales_orders so JOIN retail.shipments s ON so.order_id = s.order_id JOIN retail.order_items oi ON so.order_id = oi.order_id WHERE s.status = 'delivered' GROUP BY oi.product_id ORDER BY total_revenue DESC LIMIT 10;
```

### retail_002 - aggregation
**Question**: How many orders were placed through each sales channel, and what was the average basket value per channel, excluding cancelled and payment-failed orders?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT channel, COUNT(order_id) AS order_count, AVG(total_amount) AS avg_basket_value FROM retail.sales_orders WHERE status NOT IN ('cancelled', 'payment_failed') GROUP BY channel;
```

### retail_003 - aggregation
**Question**: For each state where stores operate, what is the total shipping cost incurred on delivered orders and how many shipments were made?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT r.state_name, SUM(s.shipping_cost) AS total_shipping_cost, COUNT(s.shipment_id) AS number_of_shipments FROM retail.shipments s JOIN retail.sales_orders so ON s.order_id = so.order_id JOIN retail.stores st ON so.store_id = st.store_id JOIN retail.regions r ON st.region_id = r.region_id WHERE s.status = 'delivered' GROUP BY r.state_name;
```

### retail_004 - aggregation
**Question**: What is the average discount amount per order line across all brands, grouped by brand, for orders that have been delivered?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT p.brand, AVG(oi.discount_amount) AS avg_discount_amount FROM retail.order_items oi JOIN retail.sales_orders so ON oi.order_id = so.order_id JOIN retail.shipments s ON so.order_id = s.order_id JOIN retail.products p ON oi.product_id = p.product_id WHERE s.status = 'delivered' GROUP BY p.brand;
```

### retail_005 - aggregation
**Question**: How many distinct shoppers have placed orders at each store location, and what is the total charged amount per store?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT s.store_name, COUNT(DISTINCT so.customer_id) AS distinct_shoppers, SUM(so.total_amount) AS total_charged_amount FROM retail.sales_orders so JOIN retail.stores s ON so.store_id = s.store_id GROUP BY s.store_name;
```

### retail_006 - aggregation
**Question**: What is the total refund amount grouped by return reason for returns that have been fully refunded?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT return_reason, SUM(refund_amount) AS total_refund_amount FROM retail.returns WHERE status = 'refunded' GROUP BY return_reason;
```

### retail_007 - aggregation
**Question**: For each rewards tier in the loyalty program, what is the average points balance and how many members are currently active?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT tier, AVG(points_balance) AS avg_points_balance, COUNT(loyalty_account_id) AS active_members_count FROM retail.loyalty_accounts WHERE active = true GROUP BY tier ORDER BY tier ASC;
```

### retail_008 - aggregation
**Question**: What is the total merchandise value sold per supplier, considering only delivered orders, for suppliers with more than 5 products in the catalog?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
WITH suppliers_with_more_than_5_products AS (
    SELECT s.supplier_id, s.supplier_name
    FROM retail.suppliers s
    JOIN retail.products p ON s.supplier_id = p.supplier_id
    GROUP BY s.supplier_id, s.supplier_name
    HAVING COUNT(p.product_id) > 5
)
SELECT s.supplier_name, SUM(oi.line_total) AS total_merchandise_value
FROM retail.order_items oi
JOIN retail.sales_orders so ON oi.order_id = so.order_id
JOIN retail.shipments sh ON so.order_id = sh.order_id
JOIN retail.products p ON oi.product_id = p.product_id
JOIN suppliers_with_more_than_5_products s ON p.supplier_id = s.supplier_id
WHERE so.status = 'delivered'
GROUP BY s.supplier_name
HAVING SUM(oi.line_total) > 0;
```

### retail_009 - aggregation
**Question**: What is the average number of line items per order, grouped by sales channel, for non-cancelled purchases?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT so.channel, AVG(COUNT(oi.order_item_id)) AS avg_line_items FROM retail.sales_orders so JOIN retail.order_items oi ON so.order_id = oi.order_id WHERE so.status != 'cancelled' GROUP BY so.channel;
```

### retail_010 - aggregation
**Question**: How many products are currently below their replenishment threshold at each store, grouped by store name and state?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT s.store_name, r.state_name, COUNT(DISTINCT i.product_id) AS products_below_threshold FROM retail.inventory_stock i JOIN retail.stores s ON i.store_id = s.store_id JOIN retail.regions r ON s.region_id = r.region_id WHERE i.quantity_on_hand < i.reorder_point GROUP BY s.store_name, r.state_name ORDER BY s.store_name ASC;
```

### retail_011 - date_period
**Question**: What is the monthly trend of total order value for delivered purchases over the last 12 months, grouped by month?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT DATE_TRUNC('month', so.ordered_at) AS month, SUM(so.total_amount) AS total_order_value FROM retail.sales_orders so JOIN retail.shipments s ON so.order_id = s.order_id WHERE so.status = 'delivered' AND so.ordered_at >= CURRENT_DATE - INTERVAL '12 months' AND so.ordered_at < CURRENT_DATE GROUP BY DATE_TRUNC('month', so.ordered_at) ORDER BY month ASC;
```

### retail_012 - date_period
**Question**: How many new customer accounts were registered each quarter over the past two years?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT DATE_TRUNC('quarter', c.joined_at) AS quarter, EXTRACT(YEAR FROM c.joined_at) AS year, COUNT(c.customer_id) AS new_customer_accounts FROM retail.customers c WHERE c.joined_at >= DATE_TRUNC('quarter', CURRENT_DATE) - INTERVAL '2 years' GROUP BY quarter, year ORDER BY year, quarter;
```

### retail_013 - date_period
**Question**: What is the average number of days between when an order is placed and when it is delivered, broken down by sales channel, for orders placed in 2025?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT so.channel AS sales_channel, AVG(DATE_PART('day', s.delivered_at - so.ordered_at)) AS average_days_to_deliver FROM retail.sales_orders so JOIN retail.shipments s ON so.order_id = s.order_id WHERE EXTRACT(YEAR FROM so.ordered_at) = 2025 AND s.delivered_at IS NOT NULL GROUP BY so.channel;
```

### retail_014 - date_period
**Question**: For each month in 2025, how many return requests were submitted and what was the total refund amount for approved returns?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT DATE_TRUNC('month', r.requested_at) AS month, COUNT(r.return_id) AS return_requests, SUM(r.refund_amount) AS total_refund_amount FROM retail.returns r WHERE DATE_TRUNC('year', r.requested_at) = DATE_TRUNC('year', '2025-01-01'::timestamp) AND r.status = 'approved' GROUP BY DATE_TRUNC('month', r.requested_at) ORDER BY month;
```

### retail_015 - date_period
**Question**: Which shoppers joined the loyalty program in the first half of 2024 and have made at least 3 purchases since enrolling?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
WITH customer_orders AS (
    SELECT
        la.customer_id,
        la.enrolled_at,
        COUNT(so.order_id) AS order_count
    FROM
        retail.loyalty_accounts la
    JOIN
        retail.sales_orders so ON la.customer_id = so.customer_id
    WHERE
        la.enrolled_at BETWEEN '2024-01-01' AND '2024-06-30'
        AND so.ordered_at >= la.enrolled_at
    GROUP BY
        la.customer_id, la.enrolled_at
    HAVING
        COUNT(so.order_id) >= 3
)
SELECT
    customer_id,
    enrolled_at,
    order_count
FROM
    customer_orders;
```

### retail_016 - date_period
**Question**: How has the number of failed payment attempts changed month over month during 2025?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT DATE_TRUNC('month', processed_at) AS month, COUNT(payment_id) AS failed_payment_count FROM retail.payments WHERE status = 'failed' AND processed_at BETWEEN '2025-01-01' AND '2025-12-31' GROUP BY DATE_TRUNC('month', processed_at) ORDER BY month ASC;
```

### retail_017 - date_period
**Question**: What is the year-over-year growth in the number of delivered orders for each state, comparing 2024 to 2025?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
WITH delivered_orders_2024 AS (
    SELECT
        r.state_name,
        COUNT(DISTINCT s.shipment_id) AS delivered_orders_count
    FROM
        retail.shipments s
    JOIN
        retail.sales_orders so ON s.order_id = so.order_id
    JOIN
        retail.customer_addresses ca ON so.shipping_address_id = ca.address_id
    JOIN
        retail.regions r ON ca.region_id = r.region_id
    WHERE
        s.status = 'delivered'
        AND s.delivered_at BETWEEN '2024-01-01' AND '2024-12-31'
    GROUP BY
        r.state_name
),

delivered_orders_2025 AS (
    SELECT
        r.state_name,
        COUNT(DISTINCT s.shipment_id) AS delivered_orders_count
    FROM
        retail.shipments s
    JOIN
        retail.sales_orders so ON s.order_id = so.order_id
    JOIN
        retail.customer_addresses ca ON so.shipping_address_id = ca.address_id
    JOIN
        retail.regions r ON ca.region_id = r.region_id
    WHERE
        s.status = 'delivered'
        AND s.delivered_at BETWEEN '2025-01-01' AND '2025-12-31'
    GROUP BY
        r.state_name
)

SELECT
    d2024.state_name,
    d2024.delivered_orders_count AS delivered_orders_count_2024,
    d2025.delivered_orders_count AS delivered_orders_count_2025,
    ROUND(
        (
            (d2025.delivered_orders_count - d2024.delivered_orders_count) * 100.0
        ) / NULLIF(d2024.delivered_orders_count, 0),
        2
    ) AS year_over_year_growth
FROM
    delivered_orders_2024 d2024
JOIN
    delivered_orders_2025 d2025 ON d2024.state_name = d2025.state_name
ORDER BY
    d2024.state_name ASC;
```

### retail_018 - date_period
**Question**: How many days on average does it take for returned merchandise to be received after a return is requested, for returns submitted in 2025?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT AVG(EXTRACT(EPOCH FROM (received_at - requested_at)) / 86400) AS avg_days_to_receive FROM retail.returns WHERE requested_at BETWEEN '2025-01-01' AND '2025-12-31' AND received_at IS NOT NULL;
```

### retail_019 - date_period
**Question**: What is the average order value by day of the week for web channel orders placed in the last 6 months?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT EXTRACT(DOW FROM ordered_at) AS day_of_week, AVG(total_amount) AS avg_order_value FROM retail.sales_orders WHERE channel = 'web' AND ordered_at >= CURRENT_DATE - INTERVAL '6 months' GROUP BY EXTRACT(DOW FROM ordered_at) ORDER BY day_of_week ASC;
```

### retail_020 - date_period
**Question**: For each quarter of 2024, how many products were discontinued and what was their average list price?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT DATE_TRUNC('quarter', discontinued_on) AS quarter, COUNT(*) AS discontinued_products, AVG(list_price) AS average_list_price FROM retail.products WHERE discontinued_on BETWEEN '2024-01-01' AND '2024-12-31' GROUP BY DATE_TRUNC('quarter', discontinued_on) ORDER BY quarter;
```

### retail_021 - ranking
**Question**: Which 10 shoppers have spent the most on delivered purchases overall, and what is their total spending?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.customer_id, c.first_name, c.last_name, SUM(so.total_amount) AS total_spending FROM retail.sales_orders so JOIN retail.shipments s ON so.order_id = s.order_id JOIN retail.customers c ON so.customer_id = c.customer_id WHERE s.status = 'delivered' GROUP BY c.customer_id, c.first_name, c.last_name ORDER BY total_spending DESC LIMIT 10;
```

### retail_022 - ranking
**Question**: What are the top 5 brands by total quantity of units sold in delivered orders?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT p.brand, SUM(oi.quantity) AS total_quantity FROM retail.order_items oi JOIN retail.sales_orders so ON oi.order_id = so.order_id JOIN retail.shipments s ON so.order_id = s.order_id JOIN retail.products p ON oi.product_id = p.product_id WHERE so.status = 'delivered' GROUP BY p.brand ORDER BY total_quantity DESC LIMIT 5;
```

### retail_023 - ranking
**Question**: Which 5 stores have the highest ratio of cancelled orders to total orders?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH order_counts AS (
  SELECT
    so.store_id,
    COUNT(CASE WHEN so.status = 'cancelled' THEN 1 END) AS cancelled_orders,
    COUNT(*) AS total_orders
  FROM retail.sales_orders so
  GROUP BY so.store_id
)
SELECT
  s.store_name,
  oc.cancelled_orders,
  oc.total_orders,
  ROUND((oc.cancelled_orders::numeric / NULLIF(oc.total_orders, 0)) * 100.0, 2) AS cancellation_percentage
FROM order_counts oc
JOIN retail.stores s ON oc.store_id = s.store_id
ORDER BY cancellation_percentage DESC
LIMIT 5;
```

### retail_024 - ranking
**Question**: What are the bottom 5 merchandise categories by total revenue from delivered orders?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT pc.category_name, SUM(oi.line_total) AS total_revenue FROM retail.shipments s JOIN retail.sales_orders so ON s.order_id = so.order_id JOIN retail.order_items oi ON so.order_id = oi.order_id JOIN retail.products p ON oi.product_id = p.product_id JOIN retail.product_categories pc ON p.category_id = pc.category_id WHERE s.status = 'delivered' GROUP BY pc.category_name ORDER BY total_revenue ASC LIMIT 5;
```

### retail_025 - ranking
**Question**: Which 10 products have the highest gross margin percentage, calculated as the difference between list price and unit cost divided by list price?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT product_name, brand, (list_price - unit_cost) / list_price AS gross_margin_percentage FROM retail.products ORDER BY gross_margin_percentage DESC LIMIT 10;
```

### retail_026 - ranking
**Question**: Rank the states by their average order value for delivered purchases and show the top 10.
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT r.state_name, AVG(so.total_amount) AS avg_order_value FROM retail.sales_orders so JOIN retail.shipments s ON so.order_id = s.order_id JOIN retail.customer_addresses ca ON so.shipping_address_id = ca.address_id JOIN retail.regions r ON ca.region_id = r.region_id WHERE s.status = 'delivered' GROUP BY r.state_name ORDER BY avg_order_value DESC LIMIT 10;
```

### retail_027 - ranking
**Question**: Which 5 suppliers have the longest average lead time, and how many active products does each supply?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT s.supplier_name, AVG(s.lead_time_days) AS avg_lead_time, COUNT(p.product_id) AS active_product_count FROM retail.suppliers s JOIN retail.products p ON s.supplier_id = p.supplier_id WHERE p.active = true GROUP BY s.supplier_id, s.supplier_name ORDER BY avg_lead_time DESC LIMIT 5;
```

### retail_028 - ranking
**Question**: Among loyalty members, which top 5 platinum-tier customers have the highest total spending on delivered orders?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.customer_id, c.first_name, c.last_name, SUM(oi.line_total) AS total_spending FROM retail.loyalty_accounts la JOIN retail.customers c ON la.customer_id = c.customer_id JOIN retail.sales_orders so ON c.customer_id = so.customer_id JOIN retail.order_items oi ON so.order_id = oi.order_id WHERE la.tier = 'platinum' AND so.status = 'delivered' GROUP BY c.customer_id, c.first_name, c.last_name ORDER BY total_spending DESC LIMIT 5;
```

### retail_029 - ranking
**Question**: Which 10 products have been returned most frequently, and what is the most common return reason for each?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
WITH most_common_return_reason AS (
  SELECT
    r.order_item_id,
    r.return_reason,
    COUNT(*) AS reason_count,
    ROW_NUMBER() OVER (PARTITION BY r.order_item_id ORDER BY COUNT(*) DESC) AS rank
  FROM
    retail.returns r
  GROUP BY
    r.order_item_id, r.return_reason
)
SELECT
  p.product_name,
  COUNT(DISTINCT r.return_id) AS return_count,
  mcrr.return_reason AS most_common_return_reason
FROM
  retail.products p
JOIN
  retail.order_items oi ON p.product_id = oi.product_id
JOIN
  retail.returns r ON oi.order_item_id = r.order_item_id
JOIN
  most_common_return_reason mcrr ON r.order_item_id = mcrr.order_item_id AND mcrr.rank = 1
GROUP BY
  p.product_name, mcrr.return_reason
ORDER BY
  return_count DESC
LIMIT 10;
```

### retail_030 - ranking
**Question**: What are the top 5 store locations by the number of distinct employees currently working there?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT s.store_name, COUNT(DISTINCT e.employee_id) AS distinct_employee_count FROM retail.stores s JOIN retail.employees e ON s.store_id = e.store_id WHERE e.active = true GROUP BY s.store_name ORDER BY distinct_employee_count DESC LIMIT 5;
```

### retail_031 - status_failure
**Question**: How many orders currently have a payment failure status, and what is their total charged amount, broken down by payment method?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT p.payment_method, COUNT(DISTINCT p.order_id) AS order_count, SUM(p.amount) AS total_charged_amount FROM retail.payments p JOIN retail.sales_orders o ON p.order_id = o.order_id WHERE p.status = 'failed' GROUP BY p.payment_method;
```

### retail_032 - status_failure
**Question**: What percentage of all shipments experienced a delivery failure or were returned to sender?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT (COUNT(DISTINCT da.delivery_attempt_id) * 100.0 / NULLIF(COUNT(DISTINCT s.shipment_id), 0)) AS percentage_failed FROM logistics.shipments s LEFT JOIN logistics.delivery_attempts da ON s.shipment_id = da.shipment_id WHERE da.attempt_status IN ('address_issue', 'damaged', 'recipient_unavailable', 'refused')
```

### retail_033 - status_failure
**Question**: How many return requests are still pending without being received, and what is the average time since they were requested?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT COUNT(return_id) AS pending_return_count, AVG(EXTRACT(EPOCH FROM (CURRENT_TIMESTAMP - requested_at))) AS avg_time_since_requested FROM retail.returns WHERE status = 'requested' AND received_at IS NULL;
```

### retail_034 - status_failure
**Question**: Which shoppers have had their accounts blocked, and how many past orders did each of those blocked patrons place before being blocked?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.customer_id, c.customer_number, c.first_name, c.last_name, c.email, COUNT(so.order_id) AS order_count FROM retail.customers c JOIN retail.sales_orders so ON c.customer_id = so.customer_id WHERE c.status = 'blocked' GROUP BY c.customer_id, c.customer_number, c.first_name, c.last_name, c.email ORDER BY order_count DESC;
```

### retail_035 - status_failure
**Question**: How many customers who registered do not have a phone number on file, and of those, how many have placed at least one order?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
WITH customers_without_phone AS (
  SELECT DISTINCT c.customer_id
  FROM retail.customers c
  WHERE c.phone IS NULL
)
SELECT
  COUNT(DISTINCT cwp.customer_id) AS total_customers_without_phone,
  COUNT(DISTINCT CASE WHEN so.order_id IS NOT NULL THEN cwp.customer_id END) AS customers_with_orders
FROM customers_without_phone cwp
LEFT JOIN retail.sales_orders so ON cwp.customer_id = so.customer_id;
```

### retail_036 - status_failure
**Question**: What fraction of all payment attempts have failed, grouped by the failure reason code?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT failure_reason, COUNT(*) AS total_payment_attempts, COUNT(*) FILTER (WHERE attempt_status != 'delivered') AS failed_payment_attempts, COUNT(*) FILTER (WHERE attempt_status != 'delivered') * 1.0 / COUNT(*) AS failure_fraction FROM logistics.delivery_attempts WHERE attempt_status != 'delivered' GROUP BY failure_reason ORDER BY failure_fraction DESC;
```

### retail_037 - status_failure
**Question**: How many loyalty accounts have no recorded last activity date, and what tier are those dormant accounts in?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT COUNT(*) AS count, tier FROM retail.loyalty_accounts WHERE last_activity_at IS NULL GROUP BY tier;
```

### retail_038 - status_failure
**Question**: List all rejected return requests along with the original order total, the product name, and the buyer's name.
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT r.return_id, r.return_number, r.return_reason, r.status, r.requested_at, r.received_at, r.refund_amount, so.total_amount AS order_total, p.product_name, c.customer_name AS buyer_name FROM retail.returns r JOIN retail.order_items oi ON r.order_item_id = oi.order_item_id JOIN retail.sales_orders so ON oi.order_id = so.order_id JOIN retail.products p ON oi.product_id = p.product_id JOIN retail.customers c ON so.customer_id = c.customer_id WHERE r.status = 'rejected';
```

### retail_039 - status_failure
**Question**: Which stores have had shipments that were cancelled after the label was created, and how many such cancellations occurred per store?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT s.store_name, COUNT(DISTINCT sh.shipment_id) AS cancellation_count FROM retail.shipments sh JOIN retail.sales_orders so ON sh.order_id = so.order_id JOIN retail.stores s ON so.store_id = s.store_id WHERE sh.status = 'cancelled' AND so.cancelled_at > (SELECT MAX(shipped_at) FROM retail.shipments WHERE order_id = sh.order_id) GROUP BY s.store_name ORDER BY cancellation_count DESC;
```

### retail_040 - status_failure
**Question**: How many corporate employees have no assigned home store, and what are their job titles?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT COUNT(*) AS count, job_title FROM retail.employees WHERE store_id IS NULL GROUP BY job_title;
```

### retail_041 - advanced_multi_hop
**Question**: For each state, what is the total revenue from delivered web and mobile orders placed by loyalty members, broken down by loyalty tier?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT r.state_name, la.tier, SUM(so.total_amount) AS total_revenue FROM retail.loyalty_accounts la JOIN retail.customers c ON la.customer_id = c.customer_id JOIN retail.sales_orders so ON c.customer_id = so.customer_id JOIN retail.shipments s ON so.order_id = s.order_id JOIN retail.customer_addresses ca ON so.shipping_address_id = ca.address_id JOIN retail.regions r ON ca.region_id = r.region_id WHERE so.channel IN ('web', 'mobile') AND s.status = 'delivered' GROUP BY r.state_name, la.tier ORDER BY r.state_name, la.tier;
```

### retail_042 - advanced_multi_hop
**Question**: Which merchandise departments have the highest return rate as a percentage of delivered order lines, considering only products supplied by active suppliers?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH delivered_order_lines AS (
    SELECT
        oi.order_item_id,
        oi.product_id,
        oi.quantity,
        p.category_id,
        pc.category_name
    FROM
        retail.order_items oi
    JOIN
        retail.products p ON oi.product_id = p.product_id
    JOIN
        retail.product_categories pc ON p.category_id = pc.category_id
    JOIN
        retail.sales_orders so ON oi.order_id = so.order_id
    JOIN
        retail.shipments s ON so.order_id = s.order_id
    WHERE
        s.delivered_at IS NOT NULL
        AND p.supplier_id IN (
            SELECT supplier_id FROM retail.suppliers WHERE active = TRUE
        )
),
returned_order_lines AS (
    SELECT
        r.order_item_id,
        COUNT(*) AS return_count
    FROM
        retail.returns r
    GROUP BY
        r.order_item_id
)
SELECT
    dol.category_name,
    SUM(dol.quantity) AS total_delivered_quantity,
    COALESCE(SUM(rol.return_count), 0) AS total_return_count,
    (COALESCE(SUM(rol.return_count), 0) * 100.0 / NULLIF(SUM(dol.quantity), 0)) AS return_rate_percentage
FROM
    delivered_order_lines dol
LEFT JOIN
    returned_order_lines rol ON dol.order_item_id = rol.order_item_id
GROUP BY
    dol.category_name
ORDER BY
    return_rate_percentage DESC;
```

### retail_043 - advanced_multi_hop
**Question**: For each store in California, what is the total value of items sold from products whose parent merchandise category is Electronics, for delivered orders only?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT s.store_id, SUM(oi.line_total) AS total_value FROM retail.stores s JOIN retail.sales_orders so ON s.store_id = so.store_id JOIN retail.order_items oi ON so.order_id = oi.order_id JOIN retail.products p ON oi.product_id = p.product_id JOIN retail.product_categories pc ON p.category_id = pc.category_id WHERE s.state = 'CA' AND so.status = 'delivered' AND pc.category_name = 'Electronics' GROUP BY s.store_id;
```

### retail_044 - advanced_multi_hop
**Question**: Which employees manage other staff members, and for each manager, what is the total delivered order revenue at their assigned store?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT e.employee_id, e.first_name, e.last_name, SUM(so.total_amount) AS total_delivered_order_revenue FROM retail.employees e JOIN retail.stores s ON e.store_id = s.store_id JOIN retail.sales_orders so ON s.store_id = so.store_id WHERE e.manager_employee_id IS NOT NULL AND so.status = 'delivered' GROUP BY e.employee_id, e.first_name, e.last_name;
```

### retail_045 - advanced_multi_hop
**Question**: For each brand, what percentage of delivered orders had a late delivery, where the shipment arrived after its estimated delivery date?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH brand_deliveries AS (
  SELECT
    p.brand,
    COUNT(DISTINCT s.order_id) AS total_delivered_orders,
    SUM(CASE WHEN s.delivered_at > s.estimated_delivery_date THEN 1 ELSE 0 END) AS late_deliveries
  FROM
    retail.shipments s
  JOIN
    retail.sales_orders so ON s.order_id = so.order_id
  JOIN
    retail.order_items oi ON so.order_id = oi.order_id
  JOIN
    retail.products p ON oi.product_id = p.product_id
  WHERE
    s.status = 'delivered'
    AND s.delivered_at IS NOT NULL
    AND s.estimated_delivery_date IS NOT NULL
  GROUP BY
    p.brand
)
SELECT
  brand,
  ROUND((late_deliveries * 100.0 / NULLIF(total_delivered_orders, 0)), 2) AS late_delivery_percentage
FROM
  brand_deliveries
ORDER BY
  brand;
```

### retail_047 - advanced_multi_hop
**Question**: For each store, show the number of active employees, the total on-hand inventory value calculated as quantity times list price, and the total delivered order revenue for 2025.
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH active_employees AS (
    SELECT store_id, COUNT(*) AS active_employee_count
    FROM retail.employees
    WHERE active = TRUE
    GROUP BY store_id
),

inventory_value AS (
    SELECT i.store_id, SUM(i.quantity_on_hand * p.list_price) AS total_inventory_value
    FROM retail.inventory_stock i
    JOIN retail.products p ON i.product_id = p.product_id
    GROUP BY i.store_id
),

delivered_orders AS (
    SELECT so.store_id, SUM(oi.quantity * oi.unit_price) AS total_delivered_revenue
    FROM retail.sales_orders so
    JOIN retail.order_items oi ON so.order_id = oi.order_id
    WHERE so.status = 'delivered'
    AND EXTRACT(YEAR FROM so.ordered_at) = 2025
    GROUP BY so.store_id
)

SELECT s.store_id, s.store_name, ae.active_employee_count, iv.total_inventory_value, do.total_delivered_revenue
FROM retail.stores s
LEFT JOIN active_employees ae ON s.store_id = ae.store_id
LEFT JOIN inventory_value iv ON s.store_id = iv.store_id
LEFT JOIN delivered_orders do ON s.store_id = do.store_id;
```

### retail_048 - advanced_multi_hop
**Question**: Which active shoppers have placed orders across more than one sales channel, received at least one refund, and are enrolled in the loyalty program?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.customer_id, c.customer_number, c.first_name, c.last_name, c.email FROM retail.loyalty_accounts la JOIN retail.customers c ON la.customer_id = c.customer_id JOIN retail.sales_orders so ON c.customer_id = so.customer_id JOIN retail.order_items oi ON so.order_id = oi.order_id JOIN retail.returns r ON oi.order_item_id = r.order_item_id WHERE la.active = true AND c.status = 'active' GROUP BY c.customer_id, c.customer_number, c.first_name, c.last_name, c.email HAVING COUNT(DISTINCT so.channel) > 1 AND COUNT(r.return_id) > 0 ORDER BY c.last_name ASC, c.first_name ASC;
```

### retail_049 - advanced_multi_hop
**Question**: For suppliers whose products have been returned with a reason of damaged, what is the average lead time and how many distinct products of theirs were returned as damaged?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT s.supplier_name, AVG(s.lead_time_days) AS avg_lead_time, COUNT(DISTINCT p.product_id) AS distinct_products_returned FROM retail.suppliers s JOIN retail.products p ON s.supplier_id = p.supplier_id JOIN retail.order_items oi ON p.product_id = oi.product_id JOIN retail.returns r ON oi.order_item_id = r.order_item_id WHERE r.return_reason = 'damaged' GROUP BY s.supplier_id, s.supplier_name;
```

### retail_050 - advanced_multi_hop
**Question**: What is the total tax collected per state for delivered orders where the buyer's shipping address is in a different state than the store that processed the order?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT r.state_name, SUM(so.tax_amount) AS total_tax FROM retail.sales_orders so JOIN retail.shipments s ON so.order_id = s.order_id JOIN retail.customer_addresses ca ON so.shipping_address_id = ca.address_id JOIN retail.regions r ON ca.region_id = r.region_id JOIN retail.stores st ON so.store_id = st.store_id WHERE s.status = 'delivered' AND so.status = 'delivered' AND r.region_id != st.region_id GROUP BY r.state_name;
```

### university_001 - aggregation
**Question**: What is the total scholarship funding disbursed per academic year, grouped by degree level of the associated program?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT s.academic_year, p.degree_level, SUM(s.award_amount) AS total_funding FROM university.scholarships s JOIN university.programs p ON s.program_id = p.program_id WHERE s.status = 'disbursed' GROUP BY s.academic_year, p.degree_level;
```

### university_002 - aggregation
**Question**: How many course sections are offered per campus per term, and what is the average section capacity?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.campus_name, s.term_id, COUNT(s.section_id) AS section_count, AVG(s.capacity) AS avg_capacity FROM university.sections s JOIN university.buildings b ON s.building_id = b.building_id JOIN university.campuses c ON b.campus_id = c.campus_id GROUP BY c.campus_name, s.term_id;
```

### university_003 - aggregation
**Question**: For each academic department, what is the total annual salary expenditure for active faculty?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT d.department_name, SUM(f.annual_salary) AS total_annual_salary FROM university.faculty f JOIN university.departments d ON f.department_id = d.department_id WHERE f.active = true GROUP BY d.department_name;
```

### university_004 - aggregation
**Question**: What is the average assignment score by assignment type across all graded submissions?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT a.assignment_type, AVG(s.score) AS avg_score FROM university.assignments a JOIN university.assignment_submissions s ON a.assignment_id = s.assignment_id WHERE s.status = 'graded' GROUP BY a.assignment_type ORDER BY a.assignment_type ASC;
```

### university_005 - aggregation
**Question**: How many students are enrolled in each degree program, grouped by degree level, for currently active students only?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT p.degree_level, p.program_name, COUNT(s.student_id) AS student_count FROM university.students s JOIN university.programs p ON s.declared_program_id = p.program_id WHERE s.academic_status = 'active' GROUP BY p.degree_level, p.program_name ORDER BY p.degree_level ASC, p.program_name ASC;
```

### university_006 - aggregation
**Question**: What is the total number of completed credit hours earned by students in each department, based on completed enrollments?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT d.department_name, SUM(c.credits) AS total_credit_hours FROM university.enrollments e JOIN university.students s ON e.student_id = s.student_id JOIN university.programs p ON s.declared_program_id = p.program_id JOIN university.departments d ON p.department_id = d.department_id JOIN university.sections sec ON e.section_id = sec.section_id JOIN university.courses c ON sec.course_id = c.course_id WHERE e.status = 'completed' GROUP BY d.department_name;
```

### university_007 - aggregation
**Question**: For each campus, how many buildings of each type are active, and what is the total building capacity?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.campus_name, b.building_type, COUNT(b.building_id) AS active_buildings_count, SUM(b.capacity) AS total_capacity FROM university.buildings b JOIN university.campuses c ON b.campus_id = c.campus_id WHERE b.active = true GROUP BY c.campus_name, b.building_type;
```

### university_008 - aggregation
**Question**: What is the average budget per department, grouped by campus, for departments that have at least one active program?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.campus_name, d.department_name, AVG(d.budget_amount) AS avg_budget FROM university.departments d JOIN university.campuses c ON d.campus_id = c.campus_id JOIN university.programs p ON d.department_id = p.department_id WHERE p.active = true GROUP BY c.campus_name, d.department_name;
```

### university_009 - aggregation
**Question**: How many course prerequisites exist per department, and which departments have the most prerequisite requirements?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT d.department_name, COUNT(cp.course_id) AS prerequisite_count FROM university.course_prerequisites cp JOIN university.courses c ON cp.course_id = c.course_id JOIN university.departments d ON c.department_id = d.department_id GROUP BY d.department_name ORDER BY prerequisite_count DESC LIMIT 10;
```

### university_010 - aggregation
**Question**: For each faculty rank, what is the average annual salary and how many instructors hold that rank across all departments?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT rank, AVG(annual_salary) AS average_annual_salary, COUNT(faculty_id) AS instructor_count FROM university.faculty GROUP BY rank;
```

### university_011 - date_period
**Question**: How many new students were admitted each academic term over the past three years?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT t.term_name, COUNT(s.student_id) AS count FROM university.students s JOIN university.enrollments e ON s.student_id = e.student_id JOIN university.sections sec ON e.section_id = sec.section_id JOIN university.terms t ON sec.term_id = t.term_id WHERE s.admitted_on >= CURRENT_DATE - INTERVAL '3 years' GROUP BY t.term_name ORDER BY t.term_name ASC;
```

### university_012 - date_period
**Question**: What is the term-over-term trend in total enrollment count for the Fall terms from 2023 through 2026?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT t.term_name, COUNT(e.enrollment_id) AS total_enrollment FROM university.terms t JOIN university.sections s ON t.term_id = s.term_id JOIN university.enrollments e ON s.section_id = e.section_id WHERE t.term_code IN ('2023-FA', '2024-FA', '2025-FA', '2026-FA') GROUP BY t.term_name ORDER BY t.term_name ASC;
```

### university_013 - date_period
**Question**: How many assignments were due each month in the 2024-25 academic year, broken down by assignment type?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT DATE_TRUNC('month', a.due_at) AS month, a.assignment_type, COUNT(a.assignment_id) AS assignment_count FROM university.assignments a JOIN university.sections s ON a.section_id = s.section_id JOIN university.terms t ON s.term_id = t.term_id WHERE t.term_code IN ('2024FA', '2025SP') GROUP BY DATE_TRUNC('month', a.due_at), a.assignment_type ORDER BY DATE_TRUNC('month', a.due_at), a.assignment_type;
```

### university_014 - date_period
**Question**: What is the average time between when a student submits an assignment and when it is graded, for submissions in the Fall 2024 term?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT AVG(graded_at - submitted_at) AS average_time_to_grade FROM (SELECT asub.submitted_at, asub.graded_at FROM university.assignment_submissions asub JOIN university.assignments a ON asub.assignment_id = a.assignment_id JOIN university.sections s ON a.section_id = s.section_id JOIN university.terms t ON s.term_id = t.term_id WHERE t.term_name = 'Fall 2024' AND asub.submitted_at IS NOT NULL AND asub.graded_at IS NOT NULL) AS submission_times;
```

### university_015 - date_period
**Question**: For each academic year, what is the total scholarship award amount offered versus the amount actually disbursed?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
WITH offered_scholarships AS (
  SELECT academic_year, SUM(award_amount) AS total_offered
  FROM university.scholarships
  WHERE status = 'offered'
  GROUP BY academic_year
),

disbursed_scholarships AS (
  SELECT academic_year, SUM(award_amount) AS total_disbursed
  FROM university.scholarships
  WHERE status = 'disbursed'
  GROUP BY academic_year
)

SELECT o.academic_year, o.total_offered, d.total_disbursed,
       o.total_offered / NULLIF(d.total_disbursed, 0) AS offered_vs_disbursed
FROM offered_scholarships o
JOIN disbursed_scholarships d ON o.academic_year = d.academic_year
ORDER BY o.academic_year ASC;
```

### university_016 - date_period
**Question**: How many faculty members were hired each year over the past 5 years, grouped by department?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT EXTRACT(YEAR FROM f.hired_on) AS year, d.department_name, COUNT(f.faculty_id) AS faculty_count FROM university.faculty f JOIN university.departments d ON f.department_id = d.department_id WHERE f.hired_on >= CURRENT_DATE - INTERVAL '5 years' GROUP BY EXTRACT(YEAR FROM f.hired_on), d.department_name ORDER BY year, d.department_name;
```

### university_017 - date_period
**Question**: What is the withdrawal rate by term for all terms in the 2024-25 academic year?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH term_enrollments AS (
  SELECT
    t.term_id,
    t.term_name,
    COUNT(DISTINCT e.student_id) AS total_enrollments,
    COUNT(DISTINCT CASE WHEN e.status = 'withdrawn' THEN e.student_id END) AS withdrawn_enrollments
  FROM university.terms t
  JOIN university.sections s ON t.term_id = s.term_id
  JOIN university.enrollments e ON s.section_id = e.section_id
  WHERE t.term_code LIKE '2024-%'
  GROUP BY t.term_id, t.term_name
)
SELECT
  term_id,
  term_name,
  total_enrollments,
  withdrawn_enrollments,
  ROUND((withdrawn_enrollments * 100.0 / NULLIF(total_enrollments, 0)), 2) AS withdrawal_rate
FROM term_enrollments
ORDER BY term_id;
```

### university_018 - date_period
**Question**: Among students who were admitted before 2024, how many have graduated and how many are still active?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT academic_status, COUNT(student_id) AS count FROM university.students WHERE admitted_on < '2024-01-01' GROUP BY academic_status;
```

### university_019 - date_period
**Question**: How many late submissions occurred each term, and what percentage of all submissions were late?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH late_submissions AS (
    SELECT
        t.term_id,
        t.term_name,
        COUNT(*) AS late_count,
        COUNT(*) * 100.0 / NULLIF(SUM(COUNT(*)) OVER (PARTITION BY t.term_id), 0) AS late_percentage
    FROM
        university.assignment_submissions s
    JOIN
        university.assignments a ON s.assignment_id = a.assignment_id
    JOIN
        university.sections sec ON a.section_id = sec.section_id
    JOIN
        university.terms t ON sec.term_id = t.term_id
    WHERE
        s.submitted_at > a.due_at
    GROUP BY
        t.term_id, t.term_name
)
SELECT
    term_name,
    late_count,
    late_percentage
FROM
    late_submissions
ORDER BY
    term_id;
```

### university_020 - date_period
**Question**: Which terms had the highest total number of course sections that were eventually cancelled?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT t.term_name, COUNT(s.section_id) AS total_cancelled_sections FROM university.sections s JOIN university.terms t ON s.term_id = t.term_id WHERE s.status = 'cancelled' GROUP BY t.term_name ORDER BY total_cancelled_sections DESC LIMIT 10;
```

### university_021 - ranking
**Question**: Which 10 courses have the highest overall pass rate, based on completed and failed enrollment outcomes?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT c.course_id, c.course_code, c.course_title, (SUM(CASE WHEN e.final_grade IS NOT NULL AND e.final_grade >= 'C' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(e.enrollment_id), 0)) AS pass_rate FROM university.courses c JOIN university.sections s ON c.course_id = s.course_id JOIN university.enrollments e ON s.section_id = e.section_id WHERE e.final_grade IS NOT NULL GROUP BY c.course_id, c.course_code, c.course_title ORDER BY pass_rate DESC LIMIT 10;
```

### university_022 - ranking
**Question**: Which 5 departments have the highest average student GPA for currently active students?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT d.department_name, AVG(s.gpa) AS avg_gpa FROM university.students s JOIN university.programs p ON s.declared_program_id = p.program_id JOIN university.departments d ON p.department_id = d.department_id WHERE s.academic_status = 'active' GROUP BY d.department_name ORDER BY avg_gpa DESC LIMIT 5;
```

### university_023 - ranking
**Question**: Who are the top 10 students by total credits earned from completed courses?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT s.student_id, s.first_name, s.last_name, SUM(c.credits) AS total_credits FROM university.students s JOIN university.enrollments e ON s.student_id = e.student_id JOIN university.sections sec ON e.section_id = sec.section_id JOIN university.courses c ON sec.course_id = c.course_id WHERE e.status = 'completed' GROUP BY s.student_id, s.first_name, s.last_name ORDER BY total_credits DESC LIMIT 10;
```

### university_024 - ranking
**Question**: Which 5 instructors teach the most course sections across all terms?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT f.faculty_id, f.first_name, f.last_name, COUNT(s.section_id) AS section_count FROM university.faculty f JOIN university.sections s ON f.faculty_id = s.faculty_id GROUP BY f.faculty_id, f.first_name, f.last_name ORDER BY section_count DESC LIMIT 5;
```

### university_025 - ranking
**Question**: What are the bottom 5 courses by average submission score across all graded assignments?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.course_title, AVG(asub.score) AS avg_score FROM university.assignment_submissions asub JOIN university.assignments a ON asub.assignment_id = a.assignment_id JOIN university.sections s ON a.section_id = s.section_id JOIN university.courses c ON s.course_id = c.course_id WHERE asub.status = 'graded' GROUP BY c.course_id, c.course_title ORDER BY avg_score ASC LIMIT 5;
```

### university_026 - ranking
**Question**: Which 5 programs have received the most total scholarship funding across all academic years?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT p.program_name, SUM(s.award_amount) AS total_scholarship_funding FROM university.scholarships s JOIN university.programs p ON s.program_id = p.program_id GROUP BY p.program_name ORDER BY total_scholarship_funding DESC LIMIT 5;
```

### university_027 - ranking
**Question**: Rank the campuses by the total number of international students enrolled in active programs and show all of them.
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.campus_name, COUNT(DISTINCT s.student_id) AS total_international_students FROM university.students s JOIN university.programs p ON s.declared_program_id = p.program_id JOIN university.departments d ON p.department_id = d.department_id JOIN university.campuses c ON d.campus_id = c.campus_id WHERE s.academic_status = 'active' AND s.international_student = true AND p.active = true GROUP BY c.campus_name ORDER BY total_international_students DESC;
```

### university_028 - ranking
**Question**: Which 10 sections had the highest enrollment relative to their capacity, expressed as a fill rate percentage?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH section_enrollments AS (SELECT s.section_id, s.section_number, s.capacity, COUNT(e.enrollment_id) AS enrollment_count FROM university.sections s JOIN university.enrollments e ON s.section_id = e.section_id GROUP BY s.section_id, s.section_number, s.capacity) SELECT section_id, section_number, capacity, enrollment_count, (enrollment_count::FLOAT / capacity) * 100 AS fill_rate_percentage FROM section_enrollments ORDER BY fill_rate_percentage DESC LIMIT 10;
```

### university_029 - ranking
**Question**: Which 5 faculty advisors are currently advising the most students?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT f.faculty_id, f.first_name, f.last_name, COUNT(DISTINCT sa.student_id) AS student_count FROM university.student_advisors sa JOIN university.faculty f ON sa.faculty_id = f.faculty_id WHERE sa.active = true AND f.active = true GROUP BY f.faculty_id, f.first_name, f.last_name ORDER BY student_count DESC LIMIT 5;
```

### university_030 - ranking
**Question**: What are the top 10 departments by the total number of distinct courses offered in their catalog?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT d.department_name, COUNT(DISTINCT c.course_id) AS distinct_courses_count FROM university.departments d JOIN university.courses c ON d.department_id = c.department_id GROUP BY d.department_id, d.department_name ORDER BY distinct_courses_count DESC LIMIT 10;
```

### university_031 - status_failure
**Question**: How many students currently have an academic status of suspended or on leave, grouped by their declared program?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT p.program_name, COUNT(s.student_id) AS student_count FROM university.students s JOIN university.programs p ON s.declared_program_id = p.program_id WHERE s.academic_status IN ('suspended', 'on leave') GROUP BY p.program_name;
```

### university_032 - status_failure
**Question**: What percentage of all enrollments ended in withdrawal, and what is the average time between enrollment and withdrawal?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT
    (COUNT(CASE WHEN status = 'withdrawn' THEN 1 END) * 100.0 / COUNT(*)) AS withdrawal_percentage,
    AVG(EXTRACT(EPOCH FROM (withdrawn_at - enrolled_at)) / 86400) AS average_days_between_enrollment_and_withdrawal
FROM
    university.enrollments
WHERE
    withdrawn_at IS NOT NULL;
```

### university_033 - status_failure
**Question**: How many scholarships have been revoked or cancelled, and what was the total award amount that was not disbursed as a result?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT COUNT(scholarship_id) AS count_of_revoked_scholarships, SUM(award_amount) AS total_award_amount FROM university.scholarships WHERE status = 'cancelled';
```

### university_034 - status_failure
**Question**: Which course sections were cancelled, and how many students had already enrolled in those sections before cancellation?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT s.section_id, s.course_id, s.section_number, COUNT(e.enrollment_id) AS student_count FROM university.sections s JOIN university.enrollments e ON s.section_id = e.section_id WHERE s.status = 'cancelled' GROUP BY s.section_id, s.course_id, s.section_number;
```

### university_035 - status_failure
**Question**: How many students have no declared degree program, and of those undeclared learners, how many have completed at least one course?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
WITH undeclared_students AS (
  SELECT s.student_id
  FROM university.students s
  WHERE s.declared_program_id IS NULL
),
completed_enrollments AS (
  SELECT DISTINCT e.student_id
  FROM university.enrollments e
  JOIN undeclared_students us ON e.student_id = us.student_id
  WHERE e.status = 'completed'
)
SELECT
  COUNT(DISTINCT us.student_id) AS undeclared_students_count,
  COUNT(DISTINCT ce.student_id) AS completed_courses_count
FROM undeclared_students us
LEFT JOIN completed_enrollments ce ON us.student_id = ce.student_id;
```

### university_036 - status_failure
**Question**: How many assignment submissions are missing a graded score, grouped by the course department and assignment type?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT d.department_name, a.assignment_type, COUNT(asub.submission_id) AS missing_graded_score_count FROM university.assignment_submissions asub JOIN university.assignments a ON asub.assignment_id = a.assignment_id JOIN university.sections s ON a.section_id = s.section_id JOIN university.courses c ON s.course_id = c.course_id JOIN university.departments d ON c.department_id = d.department_id WHERE asub.score IS NULL GROUP BY d.department_name, a.assignment_type;
```

### university_037 - status_failure
**Question**: Which sections have no assigned instructor, and for each, what is the course title and term?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT s.section_id, c.course_title, t.term_name FROM university.sections s JOIN university.courses c ON s.course_id = c.course_id JOIN university.terms t ON s.term_id = t.term_id WHERE s.faculty_id IS NULL;
```

### university_038 - status_failure
**Question**: How many faculty members have left the university, and what is the average tenure duration in years for those who departed?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT COUNT(*) AS faculty_members_left, AVG(EXTRACT(YEAR FROM AGE(left_on, hired_on))) AS average_tenure_years FROM university.faculty WHERE left_on IS NOT NULL;
```

### university_039 - status_failure
**Question**: What is the failure rate for each course, defined as the fraction of enrollments with a failed status, for courses with at least 10 total completed or failed enrollments?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH course_enrollments AS ( SELECT s.course_id, c.course_code, c.course_title, COUNT(e.enrollment_id) AS total_enrollments, SUM(CASE WHEN e.status = 'failed' THEN 1 ELSE 0 END) AS failed_enrollments FROM university.sections s JOIN university.enrollments e ON s.section_id = e.section_id JOIN university.courses c ON s.course_id = c.course_id GROUP BY s.course_id, c.course_code, c.course_title HAVING COUNT(e.enrollment_id) >= 10 ) SELECT course_code, course_title, (failed_enrollments::FLOAT / total_enrollments) * 100.0 AS failure_rate FROM course_enrollments ORDER BY failure_rate DESC;
```

### university_040 - status_failure
**Question**: How many students have an incomplete enrollment status without a final grade, and in which terms do those incomplete registrations occur?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT COUNT(DISTINCT e.student_id) AS student_count, t.term_name FROM university.enrollments e JOIN university.sections s ON e.section_id = s.section_id JOIN university.terms t ON s.term_id = t.term_id WHERE e.status = 'incomplete' AND e.final_grade IS NULL GROUP BY t.term_name ORDER BY t.term_name ASC;
```

### university_041 - advanced_multi_hop
**Question**: For each campus, what is the pass rate across all courses in all departments, considering only completed and failed enrollments from the past two academic years?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH recent_enrollments AS (
  SELECT
    e.enrollment_id,
    e.student_id,
    e.section_id,
    e.status,
    e.final_grade,
    s.course_id,
    s.term_id,
    t.academic_year,
    t.start_date,
    t.end_date
  FROM
    university.enrollments e
    JOIN university.sections s ON e.section_id = s.section_id
    JOIN university.terms t ON s.term_id = t.term_id
  WHERE
    e.status IN ('completed', 'failed')
    AND t.start_date >= DATE_TRUNC('year', CURRENT_DATE) - INTERVAL '2 years'
    AND t.end_date <= CURRENT_DATE
),
pass_rates AS (
  SELECT
    c.campus_id,
    c.campus_name,
    COUNT(DISTINCT CASE WHEN re.final_grade IN ('A', 'B', 'C', 'D') THEN re.enrollment_id END) AS passed,
    COUNT(DISTINCT re.enrollment_id) AS total_enrollments,
    (COUNT(DISTINCT CASE WHEN re.final_grade IN ('A', 'B', 'C', 'D') THEN re.enrollment_id END) * 100.0 / NULLIF(COUNT(DISTINCT re.enrollment_id), 0)) AS pass_rate
  FROM
    university.campuses c
    JOIN university.departments d ON c.campus_id = d.campus_id
    JOIN university.courses co ON d.department_id = co.department_id
    JOIN recent_enrollments re ON co.course_id = re.course_id
  GROUP BY
    c.campus_id, c.campus_name
)
SELECT
  campus_id,
  campus_name,
  passed,
  total_enrollments,
  ROUND(pass_rate, 2) AS pass_rate
FROM
  pass_rates
ORDER BY
  campus_id;
```

### university_042 - advanced_multi_hop
**Question**: Which departments that are sub-departments of a parent department have the highest total scholarship disbursement for their associated programs?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT d.department_name, SUM(s.award_amount) AS total_scholarship_disbursement FROM university.departments d JOIN university.programs p ON d.department_id = p.department_id JOIN university.scholarships s ON p.program_id = s.program_id WHERE d.parent_department_id IS NOT NULL AND s.status = 'disbursed' GROUP BY d.department_name ORDER BY total_scholarship_disbursement DESC LIMIT 10;
```

### university_043 - advanced_multi_hop
**Question**: For active students advised by professors with a rank of full professor, what is the average GPA and total credits earned, grouped by the advisor's department?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT d.department_name, AVG(s.gpa) AS average_gpa, SUM(s.total_credits) AS total_credits FROM university.students s JOIN university.student_advisors sa ON s.student_id = sa.student_id JOIN university.faculty f ON sa.faculty_id = f.faculty_id JOIN university.departments d ON f.department_id = d.department_id WHERE s.academic_status = 'active' AND f.rank = 'professor' GROUP BY d.department_name;
```

### university_044 - advanced_multi_hop
**Question**: What is the average assignment score for students in bachelor programs, broken down by campus and assignment type, for the Fall 2024 term only?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT c.campus_name, a.assignment_type, AVG(asub.score) AS avg_score FROM university.assignment_submissions asub JOIN university.assignments a ON asub.assignment_id = a.assignment_id JOIN university.sections s ON a.section_id = s.section_id JOIN university.buildings b ON s.building_id = b.building_id JOIN university.campuses c ON b.campus_id = c.campus_id JOIN university.students st ON asub.student_id = st.student_id WHERE st.declared_program_id IS NOT NULL AND s.term_id = (SELECT term_id FROM university.terms WHERE term_name = 'Fall 2024') GROUP BY c.campus_name, a.assignment_type;
```

### university_045 - advanced_multi_hop
**Question**: Which faculty members teach sections in a department different from their own home department, and how many such cross-department sections does each teach?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT f.faculty_id, f.first_name, f.last_name, COUNT(s.section_id) AS cross_department_sections_count FROM university.faculty f JOIN university.sections s ON f.faculty_id = s.faculty_id JOIN university.courses c ON s.course_id = c.course_id WHERE f.department_id != c.department_id GROUP BY f.faculty_id, f.first_name, f.last_name ORDER BY cross_department_sections_count DESC;
```

### university_046 - advanced_multi_hop
**Question**: For each building used by in-person sections, what is the total number of students enrolled in those sections and the average section fill rate?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT b.building_name, COUNT(DISTINCT e.student_id) AS total_students, AVG(100.0 * COUNT(DISTINCT e.student_id) / s.capacity) AS avg_fill_rate FROM university.sections s JOIN university.buildings b ON s.building_id = b.building_id JOIN university.enrollments e ON s.section_id = e.section_id WHERE s.delivery_mode = 'in-person' GROUP BY b.building_name, s.capacity;
```

### university_047 - advanced_multi_hop
**Question**: Which courses have prerequisites, and for each, how many students who enrolled in the prerequisite course failed it?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.course_title, COUNT(DISTINCT e.student_id) AS failed_students_count FROM university.course_prerequisites cp JOIN university.courses c ON cp.course_id = c.course_id JOIN university.courses pc ON cp.prerequisite_course_id = pc.course_id JOIN university.sections s ON pc.course_id = s.course_id JOIN university.enrollments e ON s.section_id = e.section_id WHERE e.status = 'failed' GROUP BY c.course_title;
```

### university_048 - advanced_multi_hop
**Question**: For departments on the Main Campus, what is the total scholarship amount disbursed to students in master-level programs, broken down by department?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT d.department_name, SUM(s.award_amount) AS total_scholarship_amount FROM university.scholarships s JOIN university.programs p ON s.program_id = p.program_id JOIN university.departments d ON p.department_id = d.department_id JOIN university.campuses c ON d.campus_id = c.campus_id WHERE c.campus_name = 'Main Campus' AND p.degree_level = 'master' AND s.status = 'disbursed' GROUP BY d.department_name;
```

### university_049 - advanced_multi_hop
**Question**: Among students who received a scholarship and subsequently withdrew from at least one course, what is the total scholarship amount and withdrawal count per program?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT p.program_name, SUM(s.award_amount) AS total_scholarship_amount, COUNT(e.enrollment_id) AS withdrawal_count FROM university.scholarships s JOIN university.students st ON s.student_id = st.student_id JOIN university.enrollments e ON st.student_id = e.student_id JOIN university.programs p ON s.program_id = p.program_id WHERE e.status = 'withdrawn' GROUP BY p.program_id, p.program_name;
```

### university_050 - advanced_multi_hop
**Question**: For each faculty member who manages other faculty, how many direct reports do they have, and what is the combined salary of their team including themselves?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT f.faculty_id, COUNT(DISTINCT dr.faculty_id) AS direct_reports_count, SUM(f.annual_salary) + SUM(COALESCE(dr.annual_salary, 0)) AS combined_salary FROM university.faculty f LEFT JOIN university.faculty dr ON f.faculty_id = dr.manager_faculty_id WHERE f.manager_faculty_id IS NOT NULL GROUP BY f.faculty_id;
```

### logistics_001 - aggregation
**Question**: What is the total billed freight revenue per client industry, excluding voided invoices?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.industry AS client_industry, SUM(i.freight_amount) AS total_billed_freight_revenue FROM logistics.invoices i JOIN logistics.shipments s ON i.shipment_id = s.shipment_id JOIN logistics.clients c ON s.client_id = c.client_id WHERE i.status != 'void' GROUP BY c.industry;
```

### logistics_002 - aggregation
**Question**: How many consignments were booked at each priority level, and what is the average total weight per priority level?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT priority_level, COUNT(*) AS consignment_count, AVG(total_weight_kg) AS average_weight FROM logistics.shipments WHERE status = 'booked' GROUP BY priority_level;
```

### logistics_003 - aggregation
**Question**: For each warehouse, what is the total quantity of products on hand and the total reserved quantity across all product lines?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT w.warehouse_name, SUM(i.quantity_on_hand) AS total_quantity_on_hand, SUM(i.reserved_quantity) AS total_reserved_quantity FROM logistics.inventory_stock i JOIN logistics.warehouses w ON i.warehouse_id = w.warehouse_id GROUP BY w.warehouse_name;
```

### logistics_004 - aggregation
**Question**: What is the average fuel surcharge amount per shipment, grouped by the carrier that operates the assigned vehicle?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.carrier_name, AVG(i.fuel_surcharge_amount) AS avg_fuel_surcharge FROM logistics.invoices i JOIN logistics.shipments s ON i.shipment_id = s.shipment_id JOIN logistics.vehicles v ON s.assigned_vehicle_id = v.vehicle_id JOIN logistics.carriers c ON v.carrier_id = c.carrier_id GROUP BY c.carrier_name;
```

### logistics_005 - aggregation
**Question**: How many distinct products are shipped by each client, and what is the total declared value of all their shipments?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.client_id, c.client_code, c.legal_name, COUNT(DISTINCT p.product_id) AS distinct_products, SUM(si.unit_declared_value) AS total_declared_value FROM logistics.clients c JOIN logistics.shipments s ON c.client_id = s.client_id JOIN logistics.shipment_items si ON s.shipment_id = si.shipment_id JOIN logistics.products p ON si.product_id = p.product_id GROUP BY c.client_id, c.client_code, c.legal_name ORDER BY c.client_id ASC;
```

### logistics_006 - aggregation
**Question**: For each operating region, what is the total number of delivery attempts and the overall number of successful deliveries?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT r.region_name, COUNT(da.delivery_attempt_id) AS total_delivery_attempts, COUNT(DISTINCT CASE WHEN da.attempt_status = 'delivered' THEN da.delivery_attempt_id END) AS successful_deliveries FROM logistics.delivery_attempts da JOIN logistics.shipments s ON da.shipment_id = s.shipment_id JOIN logistics.locations l ON s.destination_location_id = l.location_id JOIN logistics.regions r ON l.region_id = r.region_id GROUP BY r.region_name ORDER BY r.region_name ASC;
```

### logistics_007 - aggregation
**Question**: What is the total number of tracking events by event type across all shipments?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT event_type, COUNT(*) AS total_events FROM logistics.shipment_events GROUP BY event_type ORDER BY total_events DESC;
```

### logistics_008 - aggregation
**Question**: For each vehicle type in the fleet, how many active vehicles are available and what is their average weight capacity?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT vehicle_type, COUNT(vehicle_id) AS active_vehicle_count, AVG(capacity_kg) AS average_weight_capacity FROM logistics.vehicles WHERE active = true GROUP BY vehicle_type;
```

### logistics_009 - aggregation
**Question**: What is the average invoice total per shipment for each client account status, excluding void invoices?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.account_status, AVG(i.total_amount) AS avg_invoice_total FROM logistics.invoices i JOIN logistics.shipments s ON i.shipment_id = s.shipment_id JOIN logistics.clients c ON s.client_id = c.client_id WHERE i.status != 'void' GROUP BY c.account_status;
```

### logistics_010 - aggregation
**Question**: How many drivers are employed by each transport provider, grouped by driver license class?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.carrier_name, d.license_class, COUNT(d.driver_id) AS driver_count FROM logistics.carriers c JOIN logistics.drivers d ON c.carrier_id = d.carrier_id GROUP BY c.carrier_name, d.license_class;
```

### logistics_013 - date_period
**Question**: What is the average number of days between booking and delivery for successfully delivered shipments in each quarter of 2025?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH successfully_delivered_shipments AS (
    SELECT
        s.order_id,
        so.ordered_at,
        s.delivered_at,
        DATE_TRUNC('quarter', s.delivered_at) AS quarter
    FROM
        retail.shipments s
    JOIN
        retail.sales_orders so ON s.order_id = so.order_id
    WHERE
        s.status = 'delivered'
        AND s.delivered_at IS NOT NULL
        AND EXTRACT(YEAR FROM s.delivered_at) = 2025
)
SELECT
    quarter,
    AVG(delivered_at - ordered_at) AS avg_days_between_booking_and_delivery
FROM
    successfully_delivered_shipments
GROUP BY
    quarter
ORDER BY
    quarter;
```

### logistics_014 - date_period
**Question**: How many shipments were picked up within 24 hours of booking versus those that took longer, for each month in 2025?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT DATE_TRUNC('month', s.booked_at) AS month, COUNT(CASE WHEN s.picked_up_at <= s.booked_at + INTERVAL '24 hours' THEN s.shipment_id END) AS count_within_24h, COUNT(CASE WHEN s.picked_up_at > s.booked_at + INTERVAL '24 hours' THEN s.shipment_id END) AS count_over_24h FROM logistics.shipments s WHERE s.booked_at BETWEEN '2025-01-01' AND '2025-12-31' GROUP BY DATE_TRUNC('month', s.booked_at) HAVING COUNT(CASE WHEN s.picked_up_at <= s.booked_at + INTERVAL '24 hours' THEN s.shipment_id END) > 0 AND COUNT(CASE WHEN s.picked_up_at > s.booked_at + INTERVAL '24 hours' THEN s.shipment_id END) > 0 ORDER BY month ASC;
```

### logistics_015 - date_period
**Question**: What is the trend in the number of overdue invoices by month over the past year?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT DATE_TRUNC('month', issued_on) AS month, COUNT(invoice_id) AS overdue_invoices FROM logistics.invoices WHERE status = 'overdue' AND issued_on >= CURRENT_DATE - INTERVAL '1 year' GROUP BY DATE_TRUNC('month', issued_on) ORDER BY month ASC;
```

### logistics_016 - date_period
**Question**: For shipments booked in 2025, what percentage were delivered on or before the promised delivery date?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT (COUNT(CASE WHEN s.delivered_at <= s.promised_delivery_at THEN 1 END) * 100.0 / COUNT(*)) AS on_time_percentage FROM logistics.shipments s WHERE EXTRACT(YEAR FROM s.booked_at) = 2025;
```

### logistics_017 - date_period
**Question**: How many new client accounts were registered each quarter over the past two years, and what is the average credit limit for clients registered in each quarter?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT DATE_TRUNC('quarter', contracted_on) AS quarter, COUNT(client_id) AS new_client_accounts, AVG(credit_limit) AS average_credit_limit FROM logistics.clients WHERE contracted_on >= CURRENT_DATE - INTERVAL '2 years' GROUP BY DATE_TRUNC('quarter', contracted_on) ORDER BY quarter;
```

### logistics_018 - date_period
**Question**: What is the average age of vehicles in the fleet by vehicle type, based on their model year?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT vehicle_type, AVG(2023 - model_year) AS average_age FROM logistics.vehicles GROUP BY vehicle_type ORDER BY vehicle_type ASC;
```

### logistics_019 - date_period
**Question**: For each month in 2025, what is the total freight amount invoiced and the total tax amount collected?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT DATE_TRUNC('month', issued_on) AS month, SUM(freight_amount) AS total_freight_amount, SUM(tax_amount) AS total_tax_amount FROM logistics.invoices WHERE issued_on >= '2025-01-01' AND issued_on < '2026-01-01' GROUP BY DATE_TRUNC('month', issued_on) ORDER BY month ASC;
```

### logistics_020 - date_period
**Question**: How many drivers were hired each year over the past 5 years, grouped by their employing carrier?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.carrier_name, EXTRACT(YEAR FROM d.hired_on) AS year, COUNT(d.driver_id) AS driver_count FROM logistics.drivers d JOIN logistics.carriers c ON d.carrier_id = c.carrier_id WHERE d.hired_on >= CURRENT_DATE - INTERVAL '5 years' GROUP BY c.carrier_name, EXTRACT(YEAR FROM d.hired_on) ORDER BY c.carrier_name ASC, year ASC;
```

### logistics_021 - ranking
**Question**: Which top 10 clients have the highest total billed freight charges across all non-void invoices?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.legal_name AS client_name, SUM(i.freight_amount) AS total_freight_charges FROM logistics.invoices i JOIN logistics.shipments s ON i.shipment_id = s.shipment_id JOIN logistics.clients c ON s.client_id = c.client_id WHERE i.status != 'void' GROUP BY c.client_id, c.legal_name ORDER BY total_freight_charges DESC LIMIT 10;
```

### logistics_022 - ranking
**Question**: Which 5 carriers have the highest number of successfully delivered shipments?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.carrier_name, COUNT(da.delivery_attempt_id) AS successful_deliveries FROM logistics.carriers c JOIN logistics.vehicles v ON c.carrier_id = v.carrier_id JOIN logistics.shipments s ON v.vehicle_id = s.assigned_vehicle_id JOIN logistics.delivery_attempts da ON s.shipment_id = da.shipment_id WHERE da.attempt_status = 'delivered' GROUP BY c.carrier_name ORDER BY successful_deliveries DESC LIMIT 5;
```

### logistics_023 - ranking
**Question**: What are the top 5 warehouses by total inventory value, calculated as quantity on hand times the product's declared unit value?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT s.store_id, s.store_name, SUM(i.quantity_on_hand * p.list_price) AS total_inventory_value FROM retail.inventory_stock i JOIN retail.stores s ON i.store_id = s.store_id JOIN retail.products p ON i.product_id = p.product_id GROUP BY s.store_id, s.store_name ORDER BY total_inventory_value DESC LIMIT 5;
```

### logistics_024 - ranking
**Question**: Which 10 destination cities receive the most shipments by volume?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT l.city AS destination_city, COUNT(s.shipment_id) AS total_shipments FROM logistics.shipments s JOIN logistics.locations l ON s.destination_location_id = l.location_id GROUP BY l.city ORDER BY total_shipments DESC LIMIT 10;
```

### logistics_025 - ranking
**Question**: Which 5 drivers have completed the most successful delivery attempts?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT d.driver_id, d.first_name, d.last_name, COUNT(da.delivery_attempt_id) AS successful_deliveries FROM logistics.drivers d JOIN logistics.delivery_attempts da ON d.driver_id = da.driver_id WHERE da.attempt_status = 'delivered' GROUP BY d.driver_id, d.first_name, d.last_name ORDER BY successful_deliveries DESC LIMIT 5;
```

### logistics_026 - ranking
**Question**: What are the bottom 5 clients by on-time delivery rate, for clients with at least 10 delivered shipments?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH client_delivery_stats AS ( SELECT s.client_id, c.legal_name, COUNT(DISTINCT s.shipment_id) AS total_shipments, SUM(CASE WHEN s.delivered_at IS NOT NULL AND s.delivered_at <= s.promised_delivery_at THEN 1 ELSE 0 END) AS on_time_deliveries FROM logistics.shipments s JOIN logistics.clients c ON s.client_id = c.client_id WHERE s.delivered_at IS NOT NULL GROUP BY s.client_id, c.legal_name HAVING COUNT(DISTINCT s.shipment_id) >= 10 ) SELECT client_id, legal_name, total_shipments, on_time_deliveries, (on_time_deliveries * 100.0 / total_shipments) AS on_time_delivery_rate FROM client_delivery_stats ORDER BY on_time_delivery_rate ASC LIMIT 5;
```

### logistics_027 - ranking
**Question**: Rank the product categories by total shipped weight across all delivered consignments, and show the top 10.
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT pc.category_name, SUM(p.weight_kg) AS total_shipped_weight FROM retail.shipments s JOIN retail.sales_orders so ON s.order_id = so.order_id JOIN retail.order_items oi ON so.order_id = oi.order_id JOIN retail.products p ON oi.product_id = p.product_id JOIN retail.product_categories pc ON p.category_id = pc.category_id WHERE s.status = 'delivered' GROUP BY pc.category_name ORDER BY total_shipped_weight DESC LIMIT 10;
```

### logistics_028 - ranking
**Question**: Which 5 regions have the highest average invoice total per shipment?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT r.region_name, AVG(i.total_amount) AS avg_invoice_total FROM logistics.invoices i JOIN logistics.shipments s ON i.shipment_id = s.shipment_id JOIN logistics.locations l ON s.origin_location_id = l.location_id JOIN logistics.regions r ON l.region_id = r.region_id GROUP BY r.region_name ORDER BY avg_invoice_total DESC LIMIT 5;
```

### logistics_029 - ranking
**Question**: Which 5 vehicles have transported the most shipments by count?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT v.vehicle_number, COUNT(s.shipment_id) AS shipment_count FROM logistics.shipments s JOIN logistics.vehicles v ON s.assigned_vehicle_id = v.vehicle_id GROUP BY v.vehicle_number ORDER BY shipment_count DESC LIMIT 5;
```

### logistics_030 - ranking
**Question**: What are the top 10 shipments by total declared value of their line items?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT s.shipment_id, s.tracking_number, SUM(oi.line_total) AS total_declared_value FROM retail.shipments s JOIN retail.sales_orders so ON s.order_id = so.order_id JOIN retail.order_items oi ON so.order_id = oi.order_id GROUP BY s.shipment_id, s.tracking_number ORDER BY total_declared_value DESC LIMIT 10;
```

### logistics_031 - status_failure
**Question**: What percentage of all last-mile delivery attempts failed, and what are the most common failure reasons?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH total_attempts AS (SELECT COUNT(*) AS total FROM logistics.delivery_attempts), failed_attempts AS (SELECT COUNT(*) AS failed, failure_reason FROM logistics.delivery_attempts WHERE attempt_status = 'failed' GROUP BY failure_reason) SELECT (failed_attempts.failed::float / total_attempts.total::float) * 100.0 AS failure_percentage, failed_attempts.failure_reason AS most_common_failure_reason FROM failed_attempts, total_attempts ORDER BY failed_attempts.failed DESC LIMIT 1;
```

### logistics_032 - status_failure
**Question**: How many shipments are currently in each status, and what is the total declared value for shipments that have failed or been cancelled?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT status, COUNT(*) AS count, SUM(declared_value) AS total_declared_value FROM logistics.shipments GROUP BY status;
```

### logistics_033 - status_failure
**Question**: Which clients have suspended accounts, and how many unpaid or overdue invoices does each of those suspended accounts have?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.client_id, c.client_code, c.legal_name, COUNT(i.invoice_id) AS unpaid_invoices_count FROM logistics.clients c JOIN logistics.shipments s ON c.client_id = s.client_id JOIN logistics.invoices i ON s.shipment_id = i.shipment_id WHERE c.account_status = 'suspended' AND i.status IN ('unpaid', 'overdue') GROUP BY c.client_id, c.client_code, c.legal_name;
```

### logistics_034 - status_failure
**Question**: How many shipments have no assigned vehicle, and of those unassigned loads, what is the total weight and how many are express or overnight priority?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT COUNT(*) AS unassigned_shipments_count, SUM(total_weight_kg) AS total_weight_unassigned, COUNT(*) FILTER (WHERE status IN ('express', 'overnight')) AS express_or_overnight_count FROM logistics.shipments WHERE assigned_vehicle_id IS NULL;
```

### logistics_035 - status_failure
**Question**: What is the total value of invoices that are overdue and still unpaid, grouped by the client's industry?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.industry, SUM(i.total_amount) AS total_value FROM logistics.invoices i JOIN logistics.shipments s ON i.shipment_id = s.shipment_id JOIN logistics.clients c ON s.client_id = c.client_id WHERE i.status = 'overdue' AND i.paid_on IS NULL GROUP BY c.industry;
```

### logistics_036 - status_failure
**Question**: How many delivery attempts were refused by the recipient, and for each refused attempt, what was the shipment priority level?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT COUNT(da.delivery_attempt_id) AS refused_attempts_count, s.status AS priority_level FROM logistics.delivery_attempts da JOIN logistics.shipments s ON da.shipment_id = s.shipment_id WHERE da.attempt_status = 'refused' GROUP BY s.status;
```

### logistics_037 - status_failure
**Question**: Which warehouses have products where the reserved quantity equals the quantity on hand, indicating no available stock, and how many such product lines are fully reserved at each?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT w.warehouse_name, COUNT(i.inventory_stock_id) AS count FROM logistics.inventory_stock i JOIN logistics.warehouses w ON i.warehouse_id = w.warehouse_id WHERE i.reserved_quantity = i.quantity_on_hand GROUP BY w.warehouse_name;
```

### logistics_038 - status_failure
**Question**: How many shipments were returned, and what was the average number of delivery attempts made before the return for each?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT COUNT(DISTINCT s.shipment_id) AS returned_shipments_count, AVG(COUNT(da.delivery_attempt_id)) AS avg_delivery_attempts FROM logistics.shipments s JOIN logistics.delivery_attempts da ON s.shipment_id = da.shipment_id WHERE s.status = 'returned' GROUP BY s.shipment_id;
```

### logistics_039 - status_failure
**Question**: How many drivers have been terminated, and which carriers had the most driver terminations?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT COUNT(d.driver_id) AS terminated_drivers_count, c.carrier_name FROM logistics.drivers d JOIN logistics.carriers c ON d.carrier_id = c.carrier_id WHERE d.active = false GROUP BY c.carrier_name ORDER BY terminated_drivers_count DESC;
```

### logistics_040 - status_failure
**Question**: What percentage of shipments had an exception tracking event, and what is the average declared value of those shipments?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH exception_shipments AS ( SELECT DISTINCT s.shipment_id, s.declared_value FROM logistics.shipments s JOIN logistics.shipment_events se ON s.shipment_id = se.shipment_id WHERE se.event_type = 'exception' ) SELECT (COUNT(*) * 100.0 / (SELECT COUNT(*) FROM logistics.shipments)) AS percentage_with_exception, AVG(declared_value) AS average_declared_value FROM exception_shipments;
```

### logistics_041 - advanced_multi_hop
**Question**: For each carrier, what is the on-time delivery rate calculated as the share of delivered attempts occurring on or before the promised delivery timestamp, for shipments booked in 2025?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
WITH delivery_attempts_with_carrier AS (
    SELECT
        da.delivery_attempt_id,
        da.shipment_id,
        da.attempted_at,
        da.attempt_status,
        c.carrier_id,
        c.carrier_name
    FROM
        logistics.delivery_attempts da
    JOIN
        logistics.shipments s ON da.shipment_id = s.shipment_id
    JOIN
        logistics.vehicles v ON s.assigned_vehicle_id = v.vehicle_id
    JOIN
        logistics.carriers c ON v.carrier_id = c.carrier_id
    WHERE
        EXTRACT(YEAR FROM s.booked_at) = 2025
        AND da.attempt_status = 'delivered'
),

on_time_deliveries AS (
    SELECT
        carrier_id,
        carrier_name,
        COUNT(delivery_attempt_id) AS total_delivered_attempts,
        SUM(CASE WHEN attempted_at <= s.promised_delivery_at THEN 1 ELSE 0 END) AS on_time_deliveries
    FROM
        delivery_attempts_with_carrier da
    JOIN
        logistics.shipments s ON da.shipment_id = s.shipment_id
    GROUP BY
        carrier_id, carrier_name
)

SELECT
    carrier_name,
    total_delivered_attempts,
    on_time_deliveries,
    (on_time_deliveries * 100.0 / NULLIF(total_delivered_attempts, 0)) AS on_time_delivery_rate
FROM
    on_time_deliveries
ORDER BY
    carrier_name;
```

### logistics_042 - advanced_multi_hop
**Question**: What is the storage utilization percentage for each warehouse, estimated as the total volume of on-hand products divided by the warehouse cubic capacity?
**Mode**: parse_failure_recovery
**Valid**: True
**SQL**:
```sql
SELECT w.warehouse_id, w.warehouse_name, (SUM(i.quantity_on_hand * p.unit_volume_m3) / w.capacity_cubic_meters) * 100.0 AS storage_utilization_percentage FROM logistics.warehouses w JOIN logistics.inventory_stock i ON w.warehouse_id = i.warehouse_id JOIN logistics.products p ON i.product_id = p.product_id GROUP BY w.warehouse_id, w.warehouse_name, w.capacity_cubic_meters ORDER BY storage_utilization_percentage DESC;
```

### logistics_043 - advanced_multi_hop
**Question**: For each product category and its parent category, what is the total weight shipped and total declared value across all delivered consignments?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
SELECT pc.category_name, parent_pc.category_name AS parent_category_name, SUM(p.weight_kg) AS total_weight_shipped, SUM(oi.line_total) AS total_declared_value FROM retail.product_categories pc JOIN retail.products p ON pc.category_id = p.category_id JOIN retail.order_items oi ON p.product_id = oi.product_id JOIN retail.sales_orders so ON oi.order_id = so.order_id JOIN retail.shipments s ON so.order_id = s.order_id LEFT JOIN retail.product_categories parent_pc ON pc.parent_category_id = parent_pc.category_id WHERE s.status = 'delivered' GROUP BY pc.category_id, pc.category_name, parent_pc.category_name;
```

### logistics_044 - advanced_multi_hop
**Question**: Which clients in the healthcare industry have shipments delivered to locations in the New York region, and what is the total invoice amount for those deliveries?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.legal_name AS client_name, SUM(i.total_amount) AS total_invoice_amount FROM logistics.clients c JOIN logistics.shipments s ON c.client_id = s.client_id JOIN logistics.locations l ON s.destination_location_id = l.location_id JOIN logistics.invoices i ON s.shipment_id = i.shipment_id WHERE c.industry = 'healthcare' AND l.city = 'New York' GROUP BY c.legal_name;
```

### logistics_045 - advanced_multi_hop
**Question**: For each driver who has a manager, what is the total number of deliveries they have completed and how does it compare to their manager's delivery count?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
WITH driver_deliveries AS (
    SELECT
        d.driver_id,
        d.first_name AS driver_name,
        d.manager_driver_id,
        COUNT(da.delivery_attempt_id) AS driver_deliveries
    FROM
        logistics.drivers d
    JOIN
        logistics.delivery_attempts da ON d.driver_id = da.driver_id
    WHERE
        d.manager_driver_id IS NOT NULL
        AND da.attempt_status = 'delivered'
    GROUP BY
        d.driver_id, d.first_name, d.manager_driver_id
),
manager_deliveries AS (
    SELECT
        d.driver_id AS manager_driver_id,
        COUNT(da.delivery_attempt_id) AS manager_deliveries
    FROM
        logistics.drivers d
    JOIN
        logistics.delivery_attempts da ON d.driver_id = da.driver_id
    WHERE
        da.attempt_status = 'delivered'
    GROUP BY
        d.driver_id
)
SELECT
    dd.driver_id,
    dd.driver_name,
    dd.driver_deliveries,
    mm.manager_deliveries,
    ROUND((dd.driver_deliveries::FLOAT / NULLIF(mm.manager_deliveries, 0)) * 100, 2) AS delivery_comparison_percentage
FROM
    driver_deliveries dd
JOIN
    manager_deliveries mm ON dd.manager_driver_id = mm.manager_driver_id
ORDER BY
    dd.driver_name ASC;
```

### logistics_047 - advanced_multi_hop
**Question**: For shipments originating from warehouses in the West Coast region and delivered by refrigerated trucks, what is the total declared value and number of shipment items?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT SUM(s.declared_value) AS total_declared_value, COUNT(si.shipment_item_id) AS total_shipment_items FROM logistics.shipments s JOIN logistics.warehouses w ON s.warehouse_id = w.warehouse_id JOIN logistics.locations l ON w.location_id = l.location_id JOIN logistics.regions r ON l.region_id = r.region_id JOIN logistics.shipment_items si ON s.shipment_id = si.shipment_id WHERE r.region_name = 'West Coast' AND w.temperature_controlled = true;
```

### logistics_048 - advanced_multi_hop
**Question**: For locations that serve as both pickup and delivery points, how many shipments originated from each and how many were delivered to each, along with the associated client name?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT l.location_id, l.location_name, c.legal_name AS client_name, COUNT(CASE WHEN s.origin_location_id = l.location_id THEN s.shipment_id END) AS origin_count, COUNT(CASE WHEN s.destination_location_id = l.location_id THEN s.shipment_id END) AS destination_count FROM logistics.shipments s JOIN logistics.locations l ON s.origin_location_id = l.location_id OR s.destination_location_id = l.location_id JOIN logistics.clients c ON s.client_id = c.client_id GROUP BY l.location_id, l.location_name, c.legal_name ORDER BY l.location_name ASC;
```

### logistics_049 - advanced_multi_hop
**Question**: Which carriers have vehicles based at warehouses in different regions than the carrier's drivers' home locations, and how many such cross-region vehicle assignments exist?
**Mode**: valid_plan
**Valid**: True
**SQL**:
```sql
SELECT c.carrier_name, COUNT(v.vehicle_id) AS vehicle_count FROM logistics.carriers c JOIN logistics.vehicles v ON c.carrier_id = v.carrier_id AND v.active = true JOIN logistics.warehouses w ON v.home_warehouse_id = w.warehouse_id JOIN logistics.locations l ON w.location_id = l.location_id JOIN logistics.regions r ON l.region_id = r.region_id JOIN logistics.drivers d ON c.carrier_id = d.carrier_id AND d.active = true JOIN logistics.locations dl ON d.home_location_id = dl.location_id JOIN logistics.regions dr ON dl.region_id = dr.region_id WHERE r.region_id != dr.region_id GROUP BY c.carrier_name ORDER BY c.carrier_name ASC;
```

### logistics_050 - advanced_multi_hop
**Question**: For each client, what is the average time from booking to delivery for express-priority shipments versus standard-priority shipments, showing only clients with at least 5 delivered shipments in each priority?
**Mode**: invalid_plan_recovery
**Valid**: True
**SQL**:
```sql
WITH express_shipments AS (
  SELECT
    s.client_id,
    AVG(s.delivered_at - s.booked_at) AS avg_express_time,
    COUNT(*) AS count_express
  FROM logistics.shipments s
  JOIN logistics.shipment_events se ON s.shipment_id = se.shipment_id
  WHERE s.status = 'delivered'
    AND se.event_type = 'express_priority'
  GROUP BY s.client_id
),
standard_shipments AS (
  SELECT
    s.client_id,
    AVG(s.delivered_at - s.booked_at) AS avg_standard_time,
    COUNT(*) AS count_standard
  FROM logistics.shipments s
  JOIN logistics.shipment_events se ON s.shipment_id = se.shipment_id
  WHERE s.status = 'delivered'
    AND se.event_type = 'standard_priority'
  GROUP BY s.client_id
)
SELECT
  c.client_id,
  c.client_code,
  c.legal_name,
  es.avg_express_time,
  ss.avg_standard_time
FROM logistics.clients c
JOIN express_shipments es ON c.client_id = es.client_id
JOIN standard_shipments ss ON c.client_id = ss.client_id
WHERE es.count_express >= 5
  AND ss.count_standard >= 5;
```
