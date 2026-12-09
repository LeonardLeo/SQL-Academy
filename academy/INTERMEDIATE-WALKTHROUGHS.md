# Intermediate project walkthroughs

Attempt the [original assignments](PROJECTS.md) first. These examples move from individual queries to connected business reports. Each output states its row grain and denominator. Run each marked SQL block separately against the same SQLite training dataset. Long detail tables are better inspected in an exported database with a local SQL client. Amounts are in integer cents unless otherwise stated; ratios and averages may be decimal. These examples do not grade your written submissions.

## I-P1: Retail performance review

Revenue is completed line value after discounts and before returns. An order can contain several lines, but a buyer and an order should not be counted once per line. Start with the order-level view and use direct line totals as a separate reconciliation.

### 1. Completed sales by store and month

The order_values view supplies one row per order. The report contains observed store/month groups; absent groups are not zero-filled.

<!-- query:I-P1-month -->
```sql
SELECT store_id, substr(ordered_on,1,7) AS month,
       COUNT(*) AS orders, COUNT(DISTINCT customer_id) AS buyers,
       SUM(units) AS units, SUM(net_cents) AS revenue_cents
FROM order_values
WHERE status='Completed'
GROUP BY store_id, substr(ordered_on,1,7)
ORDER BY store_id, month;
```

Sum revenue and units over the rows and compare with completed order lines directly. Do not add distinct buyers across months to calculate a yearly unique buyer count.

### 2. Products never sold

Define sold as appearing on a completed order. A cancelled order is not a sale. NOT EXISTS is safe even when another query contains NULLs.

<!-- query:I-P1-unsold -->
```sql
SELECT p.product_id,p.name
FROM products p
WHERE NOT EXISTS (
    SELECT 1 FROM order_lines l JOIN orders o ON o.order_id=l.order_id
    WHERE l.product_id=p.product_id AND o.status='Completed'
)
ORDER BY p.product_id;
```

The complement is the distinct set of products on completed orders. Both sets partition the full catalogue.

### 3. Customers without completed purchases

Start at the customer table to keep people who never ordered and those whose orders never completed.

<!-- query:I-P1-nobuyers -->
```sql
SELECT c.customer_id,c.name
FROM customers c
WHERE NOT EXISTS (
    SELECT 1 FROM orders o WHERE o.customer_id=c.customer_id AND o.status='Completed'
)
ORDER BY c.customer_id;
```

Add the count of distinct completed-order buyers to this list length; the total must equal the customer table count.

### 4. Average completed order value by channel

Calculate an average of order totals rather than an average of individual line values. Keep the number of orders and numerator for reconciliation.

<!-- query:I-P1-aov -->
```sql
SELECT channel,COUNT(*) AS orders,SUM(net_cents) AS revenue_cents,
       AVG(net_cents) AS average_order_cents
FROM order_values
WHERE status='Completed'
GROUP BY channel ORDER BY channel;
```

Overall average order value is total revenue divided by total orders, not the unweighted mean of channel averages.

## I-P2: Supplier catalogue and purchasing analysis

The supplier_products bridge has one row per supplier/product offer. Purchase orders have one row per order; purchase lines record the actual price paid. Current offers are not historical transaction costs.

### 1. Supplier offers

Join each dimension to the corresponding key on the bridge.

<!-- query:I-P2-offers -->
```sql
SELECT sp.product_id,p.name,sp.supplier_id,s.name,sp.wholesale_cents
FROM supplier_products sp
JOIN products p ON p.product_id=sp.product_id
JOIN suppliers s ON s.supplier_id=sp.supplier_id
ORDER BY sp.product_id,sp.supplier_id;
```

The number of rows equals the number of offers. A product can legitimately have multiple suppliers.

### 2. Received procurement spend

Use the price recorded on the purchase line and filter the purchase header by received status. Count distinct headers within each category; these category counts are not additive across categories.

<!-- query:I-P2-spend -->
```sql
SELECT po.supplier_id,p.category_id,
       COUNT(DISTINCT po.po_id) AS orders_in_category,
       SUM(l.quantity) AS units,
       SUM(l.quantity*l.unit_cost_cents) AS spend_cents
FROM purchase_orders po JOIN purchase_lines l ON l.po_id=po.po_id
JOIN products p ON p.product_id=l.product_id
WHERE po.status='Received'
GROUP BY po.supplier_id,p.category_id
ORDER BY po.supplier_id,p.category_id;
```

The spend sums to all received line spend. To count received orders overall, count headers, not the category counts.

### 3. Open supply by store and product

Preaggregate open purchase lines at the same composite grain used by inventory. These are units ordered, not confirmed future stock.

<!-- query:I-P2-open -->
```sql
SELECT po.store_id,l.product_id,SUM(l.quantity) AS open_units
FROM purchase_orders po JOIN purchase_lines l ON l.po_id=po.po_id
WHERE po.status='Open'
GROUP BY po.store_id,l.product_id ORDER BY po.store_id,l.product_id;
```

A later inventory join needs both store_id and product_id.

### 4. Lowest offer for every product

Retain ties and compare offers only within a product. Do not use the current offer price to recalculate historical procurement spend.

<!-- query:I-P2-cheapest -->
```sql
WITH best AS (
    SELECT product_id,MIN(wholesale_cents) AS cheapest
    FROM supplier_products GROUP BY product_id
)
SELECT sp.product_id,sp.supplier_id,sp.wholesale_cents
FROM supplier_products sp JOIN best b
 ON b.product_id=sp.product_id AND b.cheapest=sp.wholesale_cents
ORDER BY sp.product_id,sp.supplier_id;
```

Every listed offer must match the minimum for its product. An unoffered product is absent, not free.

### 5. Check historical supplier/product pairs

A purchase line's supplier comes from the header. Check the two-key match against the offer catalogue. A missing current offer is an exception to investigate, not proof of fraud.

<!-- query:I-P2-integrity -->
```sql
SELECT l.po_line_id,po.supplier_id,l.product_id
FROM purchase_lines l JOIN purchase_orders po ON po.po_id=l.po_id
LEFT JOIN supplier_products sp
 ON sp.supplier_id=po.supplier_id AND sp.product_id=l.product_id
WHERE sp.supplier_id IS NULL ORDER BY l.po_line_id;
```

Relationship diagram: suppliers (1) to (many) purchase_orders (1) to (many) purchase_lines; products (1) to (many) purchase_lines; suppliers and products also meet at the composite supplier_products bridge. This last check must not join on product_id alone.

## I-P3: Customer engagement overlap

Use unique customer IDs rather than event or order rows. The three sets are buyers (at least one completed order), support users (at least one ticket), and identified web visitors (at least one session with a known customer ID). These are observed behaviours, not conversion or causal claims.

### 1. Population sizes and memberships

UNION ALL here is intentional because the labels identify different sets. Within each set, remove duplicates.

<!-- query:I-P3-sets -->
```sql
WITH buyers AS (SELECT DISTINCT customer_id FROM orders WHERE status='Completed'),
support AS (SELECT DISTINCT customer_id FROM support_tickets),
visitors AS (SELECT DISTINCT customer_id FROM web_sessions WHERE customer_id IS NOT NULL)
SELECT 'Buyers' AS population,customer_id FROM buyers
UNION ALL SELECT 'Support',customer_id FROM support
UNION ALL SELECT 'Visitors',customer_id FROM visitors
ORDER BY population,customer_id;
```

No population contains a duplicate ID or NULL. A person may appear in several populations.

### 2. Shared, exclusive and combined sets

Use set operators on just the ID; including an inconsistent label inside INTERSECT would prevent valid matches.

<!-- query:I-P3-overlap -->
```sql
WITH b AS (SELECT customer_id FROM orders WHERE status='Completed'),
s AS (SELECT customer_id FROM support_tickets),
v AS (SELECT customer_id FROM web_sessions WHERE customer_id IS NOT NULL),
shared AS (SELECT customer_id FROM b INTERSECT SELECT customer_id FROM s),
only_buyers AS (SELECT customer_id FROM b EXCEPT SELECT customer_id FROM s EXCEPT SELECT customer_id FROM v),
combined AS (SELECT customer_id FROM b UNION SELECT customer_id FROM s UNION SELECT customer_id FROM v),
all_three AS (SELECT customer_id FROM shared INTERSECT SELECT customer_id FROM v)
SELECT 'All three' AS population,COUNT(*) AS customers FROM all_three
UNION ALL SELECT 'Any of three',COUNT(*) FROM combined
UNION ALL SELECT 'Buyers and support',COUNT(*) FROM shared
UNION ALL SELECT 'Buyers only',COUNT(*) FROM only_buyers
ORDER BY population;
```

All three cannot exceed any individual set. Any of three cannot exceed all customers. Buyers only excludes both support and visitors.

### 3. Segment breakdown

Join unique sets to the customer dimension. The group labels are different populations and should not be added together to estimate unique customers.

<!-- query:I-P3-segment -->
```sql
WITH b AS (SELECT DISTINCT customer_id FROM orders WHERE status='Completed'),
v AS (SELECT DISTINCT customer_id FROM web_sessions WHERE customer_id IS NOT NULL),
members AS (SELECT 'Buyers' AS population,customer_id FROM b
            UNION ALL SELECT 'Visitors',customer_id FROM v)
SELECT m.population,c.segment,COUNT(*) AS customers
FROM members m JOIN customers c ON c.customer_id=m.customer_id
GROUP BY m.population,c.segment ORDER BY m.population,c.segment;
```

Summing segment counts within a population recovers its distinct membership.

## I-P4: Campaign response analysis

The campaign budget belongs to a campaign header. Contacts have a composite key of campaign/customer, so the same person can be contacted in several campaigns. Response rate measures contact outcomes, not incremental sales caused by marketing.

### 1. Campaign-level response and budget

Aggregate contacts before joining the header. Zero-contact campaigns have no defined response rate and retain their budget.

<!-- query:I-P4-campaign -->
```sql
WITH a AS (
    SELECT campaign_id,COUNT(*) AS contacts,SUM(responded) AS respondents
    FROM campaign_contacts GROUP BY campaign_id
)
SELECT c.campaign_id,c.channel,c.budget_cents,
       COALESCE(a.contacts,0) AS contacts,COALESCE(a.respondents,0) AS respondents,
       100.0*a.respondents/NULLIF(a.contacts,0) AS response_pct
FROM campaigns c LEFT JOIN a ON a.campaign_id=c.campaign_id
ORDER BY c.campaign_id;
```

There is exactly one row per campaign. The sum of budgets equals the campaign table's budget total.

### 2. Channel-level comparison

Sum counts and budgets at campaign grain first; divide channel respondent totals by channel contact totals. This is a contact-weighted rate.

<!-- query:I-P4-channel -->
```sql
WITH a AS (
    SELECT campaign_id,COUNT(*) AS contacts,SUM(responded) AS respondents
    FROM campaign_contacts GROUP BY campaign_id
), totals AS (
    SELECT c.channel,SUM(c.budget_cents) AS budget_cents,
           SUM(COALESCE(a.contacts,0)) AS contacts,
           SUM(COALESCE(a.respondents,0)) AS respondents
    FROM campaigns c LEFT JOIN a ON a.campaign_id=c.campaign_id GROUP BY c.channel
)
SELECT channel,budget_cents,contacts,respondents,
       100.0*respondents/NULLIF(contacts,0) AS response_pct
FROM totals ORDER BY channel;
```

Each channel is an aggregation of campaign counts. A customer contacted twice contributes two contacts.

### 3. Above-average response rates

Choose the mean across nonempty campaigns: each campaign has equal weight. Exclude empty campaigns from the mean. This differs from the overall contact-weighted rate.

<!-- query:I-P4-above -->
```sql
WITH rates AS (
    SELECT campaign_id,100.0*SUM(responded)/COUNT(*) AS response_pct
    FROM campaign_contacts GROUP BY campaign_id
), benchmark AS (SELECT AVG(response_pct) AS mean_pct FROM rates)
SELECT r.campaign_id,r.response_pct,b.mean_pct
FROM rates r CROSS JOIN benchmark b
WHERE r.response_pct>b.mean_pct ORDER BY r.campaign_id;
```

A campaign tied with the mean is not above average. Small campaigns can have volatile rates; this comparison is descriptive.

## I-P5: Database quality profile

A quality rule needs a population, a test and a meaning. A zero count is still evidence that a rule ran. The following register checks surplus duplicate rows (not the number of duplicate groups), required identifiers, orphan links and date logic. Optional missing values such as customer region, open-ticket closing date or undelivered dispatch are valid states. A missing settlement on a completed order is a reconciliation signal, not an integrity violation by itself.

### 1. Profile integrity with a single register

Use the original tables, not prefiltered views. Each rule counts its tested rows; the duplicate measures count surplus rows above one per key. Counts are not additive across rules because a row can fail several rules.

<!-- query:I-P5-register -->
```sql
SELECT 'customers.duplicate_key' AS rule,COUNT(*) AS population,
       COUNT(*)-COUNT(DISTINCT customer_id) AS exceptions FROM customers
UNION ALL SELECT 'orders.duplicate_key',COUNT(*),COUNT(*)-COUNT(DISTINCT order_id) FROM orders
UNION ALL SELECT 'returns.duplicate_key',COUNT(*),COUNT(*)-COUNT(DISTINCT return_id) FROM returns
UNION ALL SELECT 'inventory.duplicate_key',COUNT(*),COUNT(*)-(SELECT COUNT(*) FROM
       (SELECT store_id,product_id FROM inventory GROUP BY store_id,product_id)) FROM inventory
UNION ALL SELECT 'contacts.duplicate_key',COUNT(*),COUNT(*)-(SELECT COUNT(*) FROM
       (SELECT campaign_id,customer_id FROM campaign_contacts GROUP BY campaign_id,customer_id)) FROM campaign_contacts
UNION ALL SELECT 'customers.missing_required',COUNT(*),
       COUNT(CASE WHEN customer_id IS NULL OR joined_on IS NULL OR name IS NULL THEN 1 END) FROM customers
UNION ALL SELECT 'orders.orphan_customer',COUNT(*),
       COUNT(CASE WHEN NOT EXISTS (SELECT 1 FROM customers c WHERE c.customer_id=o.customer_id) THEN 1 END) FROM orders o
UNION ALL SELECT 'orders.before_registration',COUNT(*),
       COUNT(CASE WHEN o.ordered_on<c.joined_on THEN 1 END) FROM orders o JOIN customers c ON c.customer_id=o.customer_id
UNION ALL SELECT 'returns.orphan_line',COUNT(*),
       COUNT(CASE WHEN NOT EXISTS (SELECT 1 FROM order_lines l WHERE l.line_id=r.line_id) THEN 1 END) FROM returns r
UNION ALL SELECT 'returns.invalid_quantity',COUNT(*),
       COUNT(CASE WHEN r.quantity<=0 OR r.quantity>l.quantity THEN 1 END) FROM returns r JOIN order_lines l ON l.line_id=r.line_id
UNION ALL SELECT 'returns.before_sale',COUNT(*),
       COUNT(CASE WHEN r.returned_on<o.ordered_on THEN 1 END) FROM returns r JOIN order_lines l ON l.line_id=r.line_id JOIN orders o ON o.order_id=l.order_id
UNION ALL SELECT 'tickets.closed_before_opened',COUNT(*),
       COUNT(CASE WHEN closed_on<opened_on THEN 1 END) FROM support_tickets WHERE closed_on IS NOT NULL
UNION ALL SELECT 'tickets.orphan_order',COUNT(*),
       COUNT(CASE WHEN NOT EXISTS (SELECT 1 FROM orders o WHERE o.order_id=t.order_id) THEN 1 END) FROM support_tickets t WHERE t.order_id IS NOT NULL
UNION ALL SELECT 'shipments.orphan_order',COUNT(*),
       COUNT(CASE WHEN NOT EXISTS (SELECT 1 FROM orders o WHERE o.order_id=s.order_id) THEN 1 END) FROM shipment_events s
UNION ALL SELECT 'shipments.delivery_before_dispatch',COUNT(*),
       COUNT(CASE WHEN d.shipment_event_id IS NULL OR a.event_on<d.event_on THEN 1 END)
FROM shipment_events a LEFT JOIN shipment_events d ON d.order_id=a.order_id AND d.event_type='Dispatched'
WHERE a.event_type='Delivered'
ORDER BY rule;
```

Read this alongside the declared schema. Primary keys and foreign keys enforce many checks in normal operation; the register still demonstrates what must be checked when importing external data. The last rule treats a delivery without a dispatch as an exception.

### 2. Context register for valid missingness and settlement gaps

Separate signals from errors. Check only completed orders for settlement; do not confuse a failed payment attempt with a settled payment.

<!-- query:I-P5-context -->
```sql
SELECT 'customers.unknown_region' AS signal,COUNT(*) AS population,
       COUNT(CASE WHEN region_id IS NULL THEN 1 END) AS observed FROM customers
UNION ALL SELECT 'tickets.open',COUNT(*),COUNT(CASE WHEN closed_on IS NULL THEN 1 END) FROM support_tickets
UNION ALL SELECT 'orders.no_settlement',COUNT(*),
       COUNT(CASE WHEN NOT EXISTS (SELECT 1 FROM payments p WHERE p.order_id=o.order_id AND p.status='Settled') THEN 1 END)
FROM orders o WHERE o.status='Completed'
UNION ALL SELECT 'shipments.awaiting_delivery',COUNT(*),
       COUNT(CASE WHEN NOT EXISTS (SELECT 1 FROM shipment_events a WHERE a.order_id=d.order_id AND a.event_type='Delivered') THEN 1 END)
FROM shipment_events d WHERE d.event_type='Dispatched'
ORDER BY signal;
```

An integrity register and an operational exceptions register have different meanings. Report both populations and counts, including zero. A settlement gap may exist even if some payment was settled; the advanced reconciliation project addresses partial payments.

## Submit and review

Keep the original rubric. Each report should state its population, grain, unit of measure and assumptions. Explain at least one reconciliation using a calculation independent of the original query. Where a result is absent or NULL, describe why it is not zero. These examples cover the SQL outputs; a learner must still prepare their own interpretation and presentation.
