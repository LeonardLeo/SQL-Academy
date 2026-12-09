# Advanced project walkthroughs

Attempt the [project briefs](PROJECTS.md) before using these references. The advanced projects connect aggregation, dates, joins and window functions. Query blocks run separately on SQLite. Several outputs exceed the browser preview; export the training database for full inspection. These are descriptive reports on fictional data. Amounts are integer cents unless labelled otherwise.

## A-P1: Order and payment audit

Revenue and payments are separate facts. One order can have several lines and several payments; joining both directly can multiply both totals. A failed attempt is not settlement. A positive difference means recorded completed revenue exceeds settled payments, before returns; it is not necessarily a recoverable debt.

### 1. Order-level reconciliation

Aggregate settled payments first and join one result per order to the one-row-per-order view. Keep completed orders without settlement.

<!-- query:A-P1-order -->
```sql
WITH settled AS (
    SELECT order_id,SUM(amount_cents) AS paid FROM payments
    WHERE status='Settled' GROUP BY order_id
), audit AS (
    SELECT o.order_id,o.store_id,o.net_cents AS revenue,
           COALESCE(s.paid,0) AS paid,o.net_cents-COALESCE(s.paid,0) AS difference
    FROM order_values o LEFT JOIN settled s ON s.order_id=o.order_id
    WHERE o.status='Completed'
)
SELECT order_id,store_id,revenue,paid,difference FROM audit ORDER BY order_id;
```

Independently sum completed line values and settled payments for completed orders.

### 2. Store reconciliation

Reuse the exact same order grain before grouping by store. Counts remain order counts.

<!-- query:A-P1-store -->
```sql
WITH settled AS (
    SELECT order_id,SUM(amount_cents) AS paid FROM payments
    WHERE status='Settled' GROUP BY order_id
), audit AS (
    SELECT o.order_id,o.store_id,o.net_cents AS revenue,
           COALESCE(s.paid,0) AS paid,o.net_cents-COALESCE(s.paid,0) AS difference
    FROM order_values o LEFT JOIN settled s ON s.order_id=o.order_id
    WHERE o.status='Completed'
)
SELECT store_id,COUNT(*) AS orders,SUM(revenue),SUM(paid),SUM(difference)
FROM audit GROUP BY store_id ORDER BY store_id;
```

The sum of differences equals total revenue minus total paid. Do not subtract returns here: these are settlement comparisons, not net revenue.

### 3. Returned-unit rates

Aggregate sold units and returned units separately. Restrict both to completed orders. Include unsold products and leave their rate undefined.

<!-- query:A-P1-returns -->
```sql
WITH sold AS (
    SELECT l.product_id,SUM(l.quantity) AS units FROM order_lines l
    JOIN orders o ON o.order_id=l.order_id WHERE o.status='Completed' GROUP BY l.product_id
), returned AS (
    SELECT l.product_id,SUM(r.quantity) AS units FROM returns r
    JOIN order_lines l ON l.line_id=r.line_id JOIN orders o ON o.order_id=l.order_id
    WHERE o.status='Completed' GROUP BY l.product_id
)
SELECT p.product_id,COALESCE(s.units,0) AS sold,COALESCE(r.units,0) AS returned,
       100.0*COALESCE(r.units,0)/NULLIF(s.units,0) AS return_pct
FROM products p LEFT JOIN sold s ON s.product_id=p.product_id
LEFT JOIN returned r ON r.product_id=p.product_id ORDER BY p.product_id;
```

For valid data, returns cannot exceed completed sold units. A percentage of units is not a percentage of orders or revenue.

### 4. Diagnose direct join multiplication

The deliberately wrong direct join is confined to a diagnostic comparison. Compare its row count and sums with independently preaggregated facts. A left join retains an order with no settled payment.

<!-- query:A-P1-fanout -->
```sql
WITH naive AS (
    SELECT o.order_id,COUNT(*) AS joined_rows,SUM(l.net_cents) AS joined_revenue,
           COALESCE(SUM(p.amount_cents),0) AS joined_paid
    FROM orders o JOIN line_values l ON l.order_id=o.order_id
    LEFT JOIN payments p ON p.order_id=o.order_id AND p.status='Settled'
    WHERE o.status='Completed' GROUP BY o.order_id
), lines AS (
    SELECT order_id,COUNT(*) AS line_rows,SUM(net_cents) AS revenue FROM line_values GROUP BY order_id
), paid AS (
    SELECT order_id,COUNT(*) AS payment_rows,SUM(amount_cents) AS paid FROM payments
    WHERE status='Settled' GROUP BY order_id
)
SELECT n.order_id,l.line_rows,COALESCE(p.payment_rows,0) AS payment_rows,n.joined_rows,
       n.joined_revenue,l.revenue,n.joined_paid,COALESCE(p.paid,0)
FROM naive n JOIN lines l ON l.order_id=n.order_id LEFT JOIN paid p ON p.order_id=n.order_id
WHERE n.joined_rows<>l.line_rows OR n.joined_paid<>COALESCE(p.paid,0)
ORDER BY n.order_id;
```

An order with three lines and two settled payments produces six joined rows. Its revenue is doubled and payments tripled. Correct by keeping the original grains, not by SUM(DISTINCT amount), which would wrongly discard legitimate equal-valued payments.

### 5. Ranked exceptions

Rank nonzero differences by absolute size, with a stable order ID tie-breaker. Preserve signed differences to distinguish under- and over-settlement.

<!-- query:A-P1-exceptions -->
```sql
WITH settled AS (
    SELECT order_id,SUM(amount_cents) AS paid FROM payments
    WHERE status='Settled' GROUP BY order_id
), audit AS (
    SELECT o.order_id,o.store_id,o.net_cents AS revenue,
           COALESCE(s.paid,0) AS paid,o.net_cents-COALESCE(s.paid,0) AS difference
    FROM order_values o LEFT JOIN settled s ON s.order_id=o.order_id
    WHERE o.status='Completed'
)
SELECT order_id,store_id,revenue,paid,difference,
       ROW_NUMBER() OVER (ORDER BY ABS(difference) DESC,order_id) AS position
FROM audit WHERE difference<>0 ORDER BY position;
```

Investigate the source facts before interpreting differences as errors.

## A-P2: Calendar-based inventory activity

Choose store 1 and product 1. The calendar is the reporting spine, not the movement table. A day with no movement still exists. The reporting period is 2023–2025; some later receipts can fall outside it. Movement totals are not the inventory snapshot or a closing balance.

### 1. Daily movement and rolling sales

Aggregate movements before joining to calendar. Sales are stored as negative deltas; display sold units as positive. Use ROWS, not a seven-row window over sparse events.

<!-- query:A-P2-daily -->
```sql
WITH movement AS (
    SELECT moved_on,SUM(delta) AS net,
           SUM(CASE WHEN reason='Receipt' THEN delta ELSE 0 END) AS receipt,
           SUM(CASE WHEN reason='Sale' THEN -delta ELSE 0 END) AS sold,
           SUM(CASE WHEN reason='Adjustment' THEN delta ELSE 0 END) AS adjustment
    FROM stock_movements WHERE store_id=1 AND product_id=1 GROUP BY moved_on
), daily AS (
    SELECT c.day,c.month,COALESCE(m.net,0) AS net,
           COALESCE(m.receipt,0) AS receipt,COALESCE(m.sold,0) AS sold,
           COALESCE(m.adjustment,0) AS adjustment
    FROM calendar c LEFT JOIN movement m ON m.moved_on=c.day
)
SELECT day,receipt,sold,adjustment,net,
       SUM(sold) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS trailing_7d_sales,
       SUM(net) OVER (ORDER BY day ROWS UNBOUNDED PRECEDING) AS cumulative_net
FROM daily ORDER BY day;
```

There is one row per calendar day. Net equals receipt minus sold plus adjustment. The first six days use only observed calendar days, not an invented prior history.

### 2. Highest net movement magnitude

Use magnitude for the largest change, preserving the sign and all ties. If no movements occurred, no meaningful peak is reported.

<!-- query:A-P2-peak -->
```sql
WITH movement AS (
    SELECT moved_on,SUM(delta) AS net,
           SUM(CASE WHEN reason='Receipt' THEN delta ELSE 0 END) AS receipt,
           SUM(CASE WHEN reason='Sale' THEN -delta ELSE 0 END) AS sold,
           SUM(CASE WHEN reason='Adjustment' THEN delta ELSE 0 END) AS adjustment
    FROM stock_movements WHERE store_id=1 AND product_id=1 GROUP BY moved_on
), daily AS (
    SELECT c.day,c.month,COALESCE(m.net,0) AS net,
           COALESCE(m.receipt,0) AS receipt,COALESCE(m.sold,0) AS sold,
           COALESCE(m.adjustment,0) AS adjustment
    FROM calendar c LEFT JOIN movement m ON m.moved_on=c.day
)
SELECT day,net FROM daily
WHERE net<>0 AND ABS(net)=(SELECT MAX(ABS(net)) FROM daily)
ORDER BY day;
```

A large negative change can be more important than a small positive change.

### 3. Month-to-month sales change

Aggregate from the complete daily spine before applying LAG. The first month has no earlier comparison; a zero previous month has no percentage growth denominator.

<!-- query:A-P2-month -->
```sql
WITH movement AS (
    SELECT moved_on,SUM(delta) AS net,
           SUM(CASE WHEN reason='Receipt' THEN delta ELSE 0 END) AS receipt,
           SUM(CASE WHEN reason='Sale' THEN -delta ELSE 0 END) AS sold,
           SUM(CASE WHEN reason='Adjustment' THEN delta ELSE 0 END) AS adjustment
    FROM stock_movements WHERE store_id=1 AND product_id=1 GROUP BY moved_on
), daily AS (
    SELECT c.day,c.month,COALESCE(m.net,0) AS net,
           COALESCE(m.receipt,0) AS receipt,COALESCE(m.sold,0) AS sold,
           COALESCE(m.adjustment,0) AS adjustment
    FROM calendar c LEFT JOIN movement m ON m.moved_on=c.day
), monthly AS (
    SELECT month,SUM(sold) AS sold FROM daily GROUP BY month
), comparison AS (
    SELECT month,sold,LAG(sold) OVER (ORDER BY month) AS previous FROM monthly
)
SELECT month,sold,previous,sold-previous AS unit_change,
       100.0*(sold-previous)/NULLIF(previous,0) AS change_pct
FROM comparison ORDER BY month;
```

Sum monthly sales and compare with daily sales. Do not interpret a change from zero as a finite percentage.

## A-P3: Service and fulfilment review

Closure rate uses all tickets. Resolution SLA uses closed tickets only and defines on time as elapsed calendar days at most three. Open tickets have no final resolution duration. A delivery must match the dispatch for the same order.

### 1. Closure and resolution SLA by priority

Separate the denominators and exclude invalid negative durations from the SLA measure while reporting their count.

<!-- query:A-P3-sla -->
```sql
WITH durations AS (
    SELECT priority,closed_on,
           CAST(julianday(closed_on)-julianday(opened_on) AS INTEGER) AS days
    FROM support_tickets
)
SELECT priority,COUNT(*) AS tickets,COUNT(closed_on) AS closed,
       COUNT(CASE WHEN days>=0 THEN 1 END) AS valid_closed,
       COUNT(CASE WHEN days BETWEEN 0 AND 3 THEN 1 END) AS on_time,
       COUNT(CASE WHEN days<0 THEN 1 END) AS invalid_closed,
       100.0*COUNT(closed_on)/COUNT(*) AS closure_pct,
       100.0*COUNT(CASE WHEN days BETWEEN 0 AND 3 THEN 1 END)/
         NULLIF(COUNT(CASE WHEN days>=0 THEN 1 END),0) AS sla_pct
FROM durations GROUP BY priority ORDER BY priority;
```

Closure and SLA rates answer different questions. An invalid closing date is not a good service result.

### 2. Median resolution time

Sort valid closed-ticket durations and calculate the middle one or two observations. The median is NULL if no valid closures exist.

<!-- query:A-P3-median -->
```sql
WITH durations AS (
    SELECT ticket_id,CAST(julianday(closed_on)-julianday(opened_on) AS INTEGER) AS days
    FROM support_tickets WHERE closed_on>=opened_on
), ordered AS (
    SELECT days,ROW_NUMBER() OVER (ORDER BY days,ticket_id) AS rn,COUNT(*) OVER () AS n
    FROM durations
)
SELECT AVG(days) AS median_days FROM ordered WHERE rn IN ((n+1)/2,(n+2)/2);
```

For durations 1, 3, 4, 8 the median is 3.5, not 4 or the average of all four.

### 3. Rank longest tickets

Use RANK to retain ties and ticket ID only for deterministic output order.

<!-- query:A-P3-longest -->
```sql
WITH durations AS (
    SELECT ticket_id,priority,CAST(julianday(closed_on)-julianday(opened_on) AS INTEGER) AS days
    FROM support_tickets WHERE closed_on>=opened_on
)
SELECT ticket_id,priority,days,RANK() OVER (ORDER BY days DESC) AS duration_rank
FROM durations ORDER BY duration_rank,ticket_id;
```

Open and invalid tickets are not ranked. Equal durations receive equal ranks.

### 4. Dispatch and delivery register

Use a left join on order ID and retain undispatched orders outside this shipment population. An undelivered dispatch has a NULL duration, not zero.

<!-- query:A-P3-transit -->
```sql
WITH dispatched AS (
    SELECT order_id,event_on FROM shipment_events WHERE event_type='Dispatched'
), delivered AS (
    SELECT order_id,event_on FROM shipment_events WHERE event_type='Delivered'
), transit AS (
    SELECT o.store_id,d.order_id,d.event_on AS dispatch_on,a.event_on AS delivery_on,
           CASE WHEN a.event_on IS NOT NULL AND a.event_on>=d.event_on
                THEN CAST(julianday(a.event_on)-julianday(d.event_on) AS INTEGER) END AS days,
           CASE WHEN a.event_on IS NULL THEN 'Undelivered'
                WHEN a.event_on<d.event_on THEN 'Invalid chronology'
                ELSE 'Delivered' END AS status
    FROM dispatched d JOIN orders o ON o.order_id=d.order_id
    LEFT JOIN delivered a ON a.order_id=d.order_id
)
SELECT store_id,order_id,dispatch_on,delivery_on,days,status
FROM transit ORDER BY store_id,order_id;
```

Inspect undelivered dispatches separately. A delivery without a dispatch is flagged in the intermediate integrity register.

### 5. Transit summary by store

Average only valid delivered transit durations and report counts by status.

<!-- query:A-P3-store -->
```sql
WITH dispatched AS (
    SELECT order_id,event_on FROM shipment_events WHERE event_type='Dispatched'
), delivered AS (
    SELECT order_id,event_on FROM shipment_events WHERE event_type='Delivered'
), transit AS (
    SELECT o.store_id,d.order_id,d.event_on AS dispatch_on,a.event_on AS delivery_on,
           CASE WHEN a.event_on IS NOT NULL AND a.event_on>=d.event_on
                THEN CAST(julianday(a.event_on)-julianday(d.event_on) AS INTEGER) END AS days,
           CASE WHEN a.event_on IS NULL THEN 'Undelivered'
                WHEN a.event_on<d.event_on THEN 'Invalid chronology'
                ELSE 'Delivered' END AS status
    FROM dispatched d JOIN orders o ON o.order_id=d.order_id
    LEFT JOIN delivered a ON a.order_id=d.order_id
)
SELECT store_id,COUNT(*) AS dispatches,
       COUNT(CASE WHEN status='Delivered' THEN 1 END) AS delivered,
       COUNT(CASE WHEN status='Undelivered' THEN 1 END) AS undelivered,
       COUNT(CASE WHEN status='Invalid chronology' THEN 1 END) AS invalid,
       AVG(days) AS mean_transit_days
FROM transit GROUP BY store_id ORDER BY store_id;
```

All three status counts sum to dispatches. The duration average uses delivered valid records only.

## A-P4: Digital funnel analysis

These are presence flags at session grain, not an ordered funnel. A purchase event describes website activity, not a verified retail transaction. The mastery project introduces ordered event sequences. Repeated product views can increase event counts but cannot increase the number of sessions at a stage.

### 1. Stage flags and repeated views

Preaggregate events and left join to sessions so even a session with no events remains in the denominator.

<!-- query:A-P4-session -->
```sql
WITH events AS (
    SELECT session_id,
           MAX(CASE WHEN event_type='Product view' THEN 1 ELSE 0 END) AS viewed,
           MAX(CASE WHEN event_type='Add to cart' THEN 1 ELSE 0 END) AS cart,
           MAX(CASE WHEN event_type='Checkout' THEN 1 ELSE 0 END) AS checkout,
           MAX(CASE WHEN event_type='Purchase' THEN 1 ELSE 0 END) AS purchased,
           SUM(CASE WHEN event_type='Product view' THEN 1 ELSE 0 END) AS views
    FROM web_events GROUP BY session_id
), sessions AS (
    SELECT s.session_id,s.device,s.source,substr(s.started_on,1,7) AS month,
           COALESCE(e.viewed,0) AS viewed,COALESCE(e.cart,0) AS cart,
           COALESCE(e.checkout,0) AS checkout,COALESCE(e.purchased,0) AS purchased,
           COALESCE(e.views,0) AS views
    FROM web_sessions s LEFT JOIN events e ON e.session_id=s.session_id
)
SELECT session_id,device,source,month,viewed,cart,checkout,purchased,views
FROM sessions ORDER BY session_id;
```

The stage flags are binary. The views column counts events and can exceed one.

### 2. Stage totals and checkout abandonment

Abandonment means a checkout session without a purchase event. The denominator is checkout sessions, not all visits. A repeated-view session has more than one product-view event.

<!-- query:A-P4-device-source -->
```sql
WITH events AS (
    SELECT session_id,
           MAX(CASE WHEN event_type='Product view' THEN 1 ELSE 0 END) AS viewed,
           MAX(CASE WHEN event_type='Add to cart' THEN 1 ELSE 0 END) AS cart,
           MAX(CASE WHEN event_type='Checkout' THEN 1 ELSE 0 END) AS checkout,
           MAX(CASE WHEN event_type='Purchase' THEN 1 ELSE 0 END) AS purchased,
           SUM(CASE WHEN event_type='Product view' THEN 1 ELSE 0 END) AS views
    FROM web_events GROUP BY session_id
), sessions AS (
    SELECT s.session_id,s.device,s.source,substr(s.started_on,1,7) AS month,
           COALESCE(e.viewed,0) AS viewed,COALESCE(e.cart,0) AS cart,
           COALESCE(e.checkout,0) AS checkout,COALESCE(e.purchased,0) AS purchased,
           COALESCE(e.views,0) AS views
    FROM web_sessions s LEFT JOIN events e ON e.session_id=s.session_id
)
SELECT device,source,COUNT(*) AS sessions,SUM(viewed) AS viewed,SUM(cart) AS cart,
       SUM(checkout) AS checkout,SUM(purchased) AS purchased,
       SUM(CASE WHEN checkout=1 AND purchased=0 THEN 1 ELSE 0 END) AS abandoned,
       SUM(CASE WHEN views>1 THEN 1 ELSE 0 END) AS repeated_view_sessions,
       100.0*SUM(CASE WHEN checkout=1 AND purchased=0 THEN 1 ELSE 0 END)/
           NULLIF(SUM(checkout),0) AS checkout_abandonment_pct
FROM sessions GROUP BY device,source ORDER BY device,source;
```

Stage counts cannot exceed sessions. Presence flags need not be nested in arbitrary real data; do not subtract purchase sessions from checkout sessions without checking their overlap.

### 3. Monthly session conversion

Compare purchase-event sessions with all sessions in each month. Months without sessions are not represented by this observed-group report.

<!-- query:A-P4-month -->
```sql
WITH events AS (
    SELECT session_id,
           MAX(CASE WHEN event_type='Product view' THEN 1 ELSE 0 END) AS viewed,
           MAX(CASE WHEN event_type='Add to cart' THEN 1 ELSE 0 END) AS cart,
           MAX(CASE WHEN event_type='Checkout' THEN 1 ELSE 0 END) AS checkout,
           MAX(CASE WHEN event_type='Purchase' THEN 1 ELSE 0 END) AS purchased,
           SUM(CASE WHEN event_type='Product view' THEN 1 ELSE 0 END) AS views
    FROM web_events GROUP BY session_id
), sessions AS (
    SELECT s.session_id,s.device,s.source,substr(s.started_on,1,7) AS month,
           COALESCE(e.viewed,0) AS viewed,COALESCE(e.cart,0) AS cart,
           COALESCE(e.checkout,0) AS checkout,COALESCE(e.purchased,0) AS purchased,
           COALESCE(e.views,0) AS views
    FROM web_sessions s LEFT JOIN events e ON e.session_id=s.session_id
)
SELECT month,COUNT(*) AS sessions,SUM(purchased) AS purchase_sessions,
       100.0*SUM(purchased)/COUNT(*) AS conversion_pct
FROM sessions GROUP BY month ORDER BY month;
```

A session contributes once, including anonymous sessions.

### 4. Source conversion rankings

Rank source rates with a stable source-name tie-breaker. The result is a descriptive ranking, not a causal evaluation of marketing channels.

<!-- query:A-P4-source-rank -->
```sql
WITH events AS (
    SELECT session_id,
           MAX(CASE WHEN event_type='Product view' THEN 1 ELSE 0 END) AS viewed,
           MAX(CASE WHEN event_type='Add to cart' THEN 1 ELSE 0 END) AS cart,
           MAX(CASE WHEN event_type='Checkout' THEN 1 ELSE 0 END) AS checkout,
           MAX(CASE WHEN event_type='Purchase' THEN 1 ELSE 0 END) AS purchased,
           SUM(CASE WHEN event_type='Product view' THEN 1 ELSE 0 END) AS views
    FROM web_events GROUP BY session_id
), sessions AS (
    SELECT s.session_id,s.device,s.source,substr(s.started_on,1,7) AS month,
           COALESCE(e.viewed,0) AS viewed,COALESCE(e.cart,0) AS cart,
           COALESCE(e.checkout,0) AS checkout,COALESCE(e.purchased,0) AS purchased,
           COALESCE(e.views,0) AS views
    FROM web_sessions s LEFT JOIN events e ON e.session_id=s.session_id
), totals AS (
    SELECT source,COUNT(*) AS sessions,SUM(purchased) AS purchase_sessions,
           100.0*SUM(purchased)/COUNT(*) AS conversion_pct FROM sessions GROUP BY source
)
SELECT source,sessions,purchase_sessions,conversion_pct,
       ROW_NUMBER() OVER (ORDER BY conversion_pct DESC,source) AS position
FROM totals ORDER BY position;
```

Compare denominators alongside rates; a small sample can have an extreme rate.

## A-P5: Product and supplier ranking

Rank after computing product revenue. Include products with no completed sales at zero revenue. Rank offers by wholesale price within a product, not across products of very different price levels.

### 1. Compare ranking functions

RANK leaves gaps after ties; DENSE_RANK does not. ROW_NUMBER breaks ties by product ID. Do not include product ID in the RANK ordering or it would destroy ties.

<!-- query:A-P5-ranks -->
```sql
WITH sales AS (
    SELECT l.product_id,SUM(l.net_cents) AS revenue
    FROM line_values l JOIN orders o ON o.order_id=l.order_id
    WHERE o.status='Completed' GROUP BY l.product_id
), totals AS (
    SELECT p.category_id,p.product_id,COALESCE(s.revenue,0) AS revenue
    FROM products p LEFT JOIN sales s ON s.product_id=p.product_id
), ranked AS (
    SELECT category_id,product_id,revenue,
           RANK() OVER (PARTITION BY category_id ORDER BY revenue DESC) AS competition_rank,
           DENSE_RANK() OVER (PARTITION BY category_id ORDER BY revenue DESC) AS dense_rank,
           ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY revenue DESC,product_id) AS position
    FROM totals
)
SELECT category_id,product_id,revenue,competition_rank,dense_rank,position
FROM ranked ORDER BY category_id,position;
```

For revenues 100, 100, 50 the ranks are 1,1,3 and dense ranks 1,1,2; row numbers are 1,2,3.

### 2. Exactly three products per category where available

Filter the deterministic row number, not the competition rank, to limit each category to three.

<!-- query:A-P5-top -->
```sql
WITH sales AS (
    SELECT l.product_id,SUM(l.net_cents) AS revenue
    FROM line_values l JOIN orders o ON o.order_id=l.order_id
    WHERE o.status='Completed' GROUP BY l.product_id
), totals AS (
    SELECT p.category_id,p.product_id,COALESCE(s.revenue,0) AS revenue
    FROM products p LEFT JOIN sales s ON s.product_id=p.product_id
), ranked AS (
    SELECT category_id,product_id,revenue,
           RANK() OVER (PARTITION BY category_id ORDER BY revenue DESC) AS competition_rank,
           DENSE_RANK() OVER (PARTITION BY category_id ORDER BY revenue DESC) AS dense_rank,
           ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY revenue DESC,product_id) AS position
    FROM totals
)
SELECT category_id,product_id,revenue,position FROM ranked
WHERE position<=3 ORDER BY category_id,position;
```

A category with fewer than three products returns fewer rows. This rule deliberately selects one of any tied boundary products by ID.

### 3. Supplier price percentile rank

PERCENT_RANK is (RANK-1)/(partition size-1), with zero for a single offer. Sort cheapest first so a lower value indicates a cheaper relative offer. Ties receive identical ranks.

<!-- query:A-P5-percentile -->
```sql
SELECT product_id,supplier_id,wholesale_cents,
       RANK() OVER (PARTITION BY product_id ORDER BY wholesale_cents) AS price_rank,
       PERCENT_RANK() OVER (PARTITION BY product_id ORDER BY wholesale_cents) AS price_percentile
FROM supplier_products ORDER BY product_id,wholesale_cents,supplier_id;
```

A percentile rank is not a discount or a probability of reliability. A product with two equally cheapest offers assigns both rank 1.

## Review the reports

Each assignment should include SQL, results, a metric definition and an independent check. Make the grain visible before joining. Retain invalid or missing states where appropriate and document the population excluded from each measure. These references cover SQLite outputs, not a cross-engine port or automatic grading of the written project.
