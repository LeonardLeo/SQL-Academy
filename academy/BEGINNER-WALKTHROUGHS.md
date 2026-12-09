# Beginner project walkthroughs

Finish the [project briefs](PROJECTS.md) before opening these answers. Each example is one way to solve the task, not the only acceptable answer. Run the statements separately in the SQLite practice editor or a local SQL client connected to an exported training database. Results change with the data seed; check the relationships between the numbers rather than memorising them. The examples retain IDs where names might otherwise be ambiguous. All monetary values are in cents unless labelled otherwise.

For a larger detail table, use the exported database in a local client rather than relying on the browser's limited preview. See [the engineering guide](ENGINEERING.md) for the export command.

## B-P1: Catalogue and inventory briefing

Start by deciding what one row represents. The catalogue has one row per product; inventory has one row per store and product. Joining them before counting products would inflate the catalogue count.

### 1. Active catalogue

The active flag is an integer. Select the active products first, then rank the list by price and use the product ID to break display ties.

<!-- query:B-P1-active -->
```sql
SELECT product_id, name, list_price_cents
FROM products
WHERE active = 1
ORDER BY list_price_cents DESC, product_id;
```

Inactive products are deliberately excluded here, but included in the all-catalogue count below.

### 2. Lowest and highest active prices

Use a common table expression to calculate the boundaries once. Equality with the boundaries retains every tied product. A product can be both the cheapest and most expensive in a one-price catalogue.

<!-- query:B-P1-extremes -->
```sql
WITH bounds AS (
    SELECT MIN(list_price_cents) AS low, MAX(list_price_cents) AS high
    FROM products WHERE active = 1
)
SELECT p.product_id, p.name, p.list_price_cents,
       CASE WHEN p.list_price_cents = b.low THEN 1 ELSE 0 END AS is_lowest,
       CASE WHEN p.list_price_cents = b.high THEN 1 ELSE 0 END AS is_highest
FROM products p CROSS JOIN bounds b
WHERE p.active = 1 AND p.list_price_cents IN (b.low, b.high)
ORDER BY p.list_price_cents, p.product_id;
```

Do not use LIMIT 1 for an extreme if the task asks for every tie.

### 3. Catalogue counts

Start with categories so a category with no products is still represented. COUNT(product_id) counts matches, not the preserved category row.

<!-- query:B-P1-category -->
```sql
SELECT c.category_id, c.name, COUNT(p.product_id) AS products
FROM categories c LEFT JOIN products p ON p.category_id = c.category_id
GROUP BY c.category_id, c.name ORDER BY c.category_id;
```

Sum the product counts and compare with COUNT(*) from products.

### 4. Stock by store

Sum units rather than counting inventory rows. Keep the store ID and name together.

<!-- query:B-P1-stock -->
```sql
SELECT s.store_id, s.name, COALESCE(SUM(i.stock), 0) AS stock_units
FROM stores s LEFT JOIN inventory i ON i.store_id = s.store_id
GROUP BY s.store_id, s.name ORDER BY s.store_id;
```

The sum of store totals must equal the sum of inventory.stock.

### 5. Replenishment list

Use the stated convention that low means positive stock at or below the reorder point. Zero stock always needs a separate label, even when the reorder point is zero.

<!-- query:B-P1-low -->
```sql
SELECT store_id, product_id, stock, reorder_point,
       CASE WHEN stock = 0 THEN 'Out of stock' ELSE 'Low stock' END AS stock_status
FROM inventory
WHERE stock = 0 OR (stock > 0 AND stock <= reorder_point)
ORDER BY store_id, product_id;
```

Zero means a known empty stock position. NULL would mean an unknown value, not zero; this schema prohibits NULL stock. Do not assume an absent inventory row is an empty shelf.

## B-P2: Customer registration review

Use the customer table rather than orders. A registration is not a purchase. In particular, some customers do not have orders and some have no known region.

### 1. Customers by segment and region

Keep unknown regions using a left join. Group by both dimensions so the result can be reconciled as a single partition of customers.

<!-- query:B-P2-segment-region -->
```sql
SELECT c.segment, COALESCE(r.name, 'Unknown') AS region, COUNT(*) AS customers
FROM customers c LEFT JOIN regions r ON r.region_id = c.region_id
GROUP BY c.segment, COALESCE(r.name, 'Unknown')
ORDER BY c.segment, region;
```

Every customer contributes once. Sum the result by segment and compare to a direct segment count.

### 2. Annual registrations

The ISO date format makes the first four characters the registration year. The generator includes registrations before the order-history period, so do not silently discard 2022.

<!-- query:B-P2-year -->
```sql
SELECT substr(joined_on, 1, 4) AS year, COUNT(*) AS registrations
FROM customers GROUP BY substr(joined_on, 1, 4) ORDER BY year;
```

The sum over all years equals the customer count.

### 3. Monthly registrations

Keep the year as part of the month key; grouping by month number alone would combine different years.

<!-- query:B-P2-month -->
```sql
SELECT substr(joined_on, 1, 7) AS month, COUNT(*) AS registrations
FROM customers GROUP BY substr(joined_on, 1, 7) ORDER BY month;
```

This returns months with registrations. A full calendar series would need a calendar covering all registration dates, including dates before the current calendar begins. For a period filter, use joined_on >= '2024-01-01' AND joined_on < '2025-01-01'.

### 4. Known and unknown regions

COUNT(region_id) ignores NULL; COUNT(*) counts every row. Subtracting gives the missing-region count.

<!-- query:B-P2-known -->
```sql
SELECT COUNT(*) AS customers, COUNT(region_id) AS known_region,
       COUNT(*) - COUNT(region_id) AS unknown_region
FROM customers;
```

Known plus unknown must equal total. Unknown describes missing classification, not a region with zero customers.

## B-P3: Support desk workload

Closed means a recorded closing date. An unrated ticket is not a zero rating. State the denominator whenever reporting an average.

### 1. Ticket demand

Group topic and priority at ticket grain.

<!-- query:B-P3-demand -->
```sql
SELECT topic, priority, COUNT(*) AS tickets
FROM support_tickets GROUP BY topic, priority ORDER BY topic, priority;
```

Summing the counts must recover every ticket.

### 2. Current workload

Use conditional counts. A closed, unrated ticket belongs to both the closed and the unrated-closed counts, not to the open count.

<!-- query:B-P3-status -->
```sql
SELECT COUNT(*) AS total,
       COUNT(CASE WHEN closed_on IS NULL THEN 1 END) AS open_tickets,
       COUNT(closed_on) AS closed_tickets,
       COUNT(CASE WHEN closed_on IS NOT NULL AND satisfaction IS NULL THEN 1 END) AS unrated_closed
FROM support_tickets;
```

Open plus closed equals total. Unrated closed cannot exceed closed.

### 3. Ratings among closed tickets

For a completed-case satisfaction measure, explicitly restrict to closed tickets and count only recorded ratings.

<!-- query:B-P3-ratings -->
```sql
SELECT COUNT(*) AS closed_tickets, COUNT(satisfaction) AS rated_closed,
       AVG(satisfaction) AS mean_rating
FROM support_tickets WHERE closed_on IS NOT NULL;
```

If no closed ticket has a rating, the mean is NULL. Report it as unavailable, not zero. Rated plus unrated closed must equal all closed tickets.

## B-P4: Procurement status register

A purchase order header is one order, while its purchase lines describe items. Use headers for status and lateness; line joins would count some orders more than once.

### 1. Open order register

Filter by the declared order status, not the absence of a receipt date: cancelled orders may also lack a receipt.

<!-- query:B-P4-open -->
```sql
SELECT po_id, supplier_id, store_id, ordered_on, expected_on
FROM purchase_orders WHERE status = 'Open' ORDER BY expected_on, po_id;
```

The number of rows must match the open status count.

### 2. Supplier status totals

Include all suppliers even if they have no orders. Counting CASE expressions avoids treating the preserved left-join row as an order.

<!-- query:B-P4-status -->
```sql
SELECT s.supplier_id, s.name,
       COUNT(CASE WHEN p.status = 'Received' THEN 1 END) AS received,
       COUNT(CASE WHEN p.status = 'Open' THEN 1 END) AS open_orders,
       COUNT(CASE WHEN p.status = 'Cancelled' THEN 1 END) AS cancelled
FROM suppliers s LEFT JOIN purchase_orders p ON p.supplier_id = s.supplier_id
GROUP BY s.supplier_id, s.name ORDER BY s.supplier_id;
```

Sum all three columns over suppliers and compare with the purchase order header count.

### 3. Late received orders

Receipt on the expected date is on time. Restrict to received orders with a recorded receipt date; do not use today's date for this historical task.

<!-- query:B-P4-late-detail -->
```sql
SELECT po_id, supplier_id, expected_on, received_on
FROM purchase_orders
WHERE status = 'Received' AND received_on > expected_on
ORDER BY supplier_id, po_id;
```

Inspect the dates; every returned receipt must be strictly later than expected.

### 4. Late receipts per supplier

Keep suppliers with no late receipts by placing the qualifying condition inside the join.

<!-- query:B-P4-late-count -->
```sql
SELECT s.supplier_id, COUNT(p.po_id) AS late_receipts
FROM suppliers s LEFT JOIN purchase_orders p
  ON p.supplier_id = s.supplier_id
 AND p.status = 'Received' AND p.received_on > p.expected_on
GROUP BY s.supplier_id ORDER BY s.supplier_id;
```

The sum of late receipts equals the detail list length.

## B-P5: Digital activity snapshot

One session can contain many events. A customer can have many sessions, and anonymous sessions have no customer ID. The following totals describe visits and actions, not unique people.

### 1. Visits by device

Count session rows.

<!-- query:B-P5-device -->
```sql
SELECT device, COUNT(*) AS sessions
FROM web_sessions GROUP BY device ORDER BY device;
```

All device totals add up to the number of sessions.

### 2. Visits by source

A second breakdown of the same session population.

<!-- query:B-P5-source -->
```sql
SELECT source, COUNT(*) AS sessions
FROM web_sessions GROUP BY source ORDER BY source;
```

All source totals must equal the device total.

### 3. Identified and anonymous visits

A recorded customer ID identifies a session, not necessarily a distinct visitor. COUNT(customer_id) counts every identified session.

<!-- query:B-P5-identity -->
```sql
SELECT COUNT(*) AS sessions, COUNT(customer_id) AS identified,
       COUNT(*) - COUNT(customer_id) AS anonymous
FROM web_sessions;
```

Identified and anonymous sum to the session count. Do not group all anonymous sessions as one customer.

### 4. Actions by event type

Count event rows in the event table rather than joining them onto sessions.

<!-- query:B-P5-events -->
```sql
SELECT event_type, COUNT(*) AS events
FROM web_events GROUP BY event_type ORDER BY event_type;
```

Sum event counts and compare with web_events. This is a different denominator from sessions. A repeated event in a session contributes more than once to the event total.

## Review your submission

For each project, include the query, results, one independent reconciliation and a short explanation of the business meaning. If a check fails, inspect the row grain, joins and filters before adjusting the result. The walkthroughs do not award marks or replace the project rubrics. The automated examples test result correctness, not the quality of a learner's written explanation.
