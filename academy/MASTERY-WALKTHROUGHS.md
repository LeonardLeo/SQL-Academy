# Mastery project walkthroughs

Attempt the [project briefs](PROJECTS.md) first. These examples connect multiple fact tables, explicitly define observation windows and demonstrate reproducibility. The SQL is for SQLite except the five portable audit statements in M-P5. Run each marked block separately. Use a local client with an exported training database for full tables. Unless specified, money is in cents, and the reporting horizon is the training calendar, ending December 2025. These are synthetic-data analyses, not causal or financial assertions.

## M-P1: Customer lifecycle and financial exposure

A first purchase is the earliest completed order, not registration. Next-month retention concerns the immediately following calendar month, not the following 30 days. December 2025 first-purchase cohorts lack a full subsequent month in this dataset, so exclude them from the eligible retention calculation.

### 1. Eligible first-purchase cohorts

Deduplicate customer/month pairs before joining to the following month. Preserve members who do not return.

<!-- query:M-P1-cohort -->
```sql
WITH purchases AS (
    SELECT DISTINCT customer_id,substr(ordered_on,1,7) AS month
    FROM orders WHERE status='Completed'
), firsts AS (
    SELECT customer_id,MIN(month) AS cohort FROM purchases GROUP BY customer_id
), eligible AS (
    SELECT customer_id,cohort FROM firsts WHERE cohort<'2025-12'
)
SELECT e.cohort,COUNT(*) AS members,COUNT(p.customer_id) AS retained,
       100.0*COUNT(p.customer_id)/COUNT(*) AS retention_pct
FROM eligible e LEFT JOIN purchases p ON p.customer_id=e.customer_id
 AND p.month=strftime('%Y-%m',date(e.cohort||'-01','+1 month'))
GROUP BY e.cohort ORDER BY e.cohort;
```

Retained cannot exceed members. A cohort with no returns has zero retention; a censored cohort is not assigned zero.

### 2. Return-adjusted product revenue and simplified margin

Subtract returned units at the original discounted unit price. Treat returned stock as reversing its original cost for this simplified margin; handling, damage, tax and payment fees are not represented. The schema permits only one return row per line. Rank within category after aggregation.

<!-- query:M-P1-product -->
```sql
WITH financial AS (
    SELECT l.product_id,o.store_id,
           l.net_cents AS revenue,l.cost_total_cents AS cost,
           COALESCE(r.quantity,0)*l.unit_price_cents*(100-l.discount_pct)/100 AS returned_value,
           COALESCE(r.quantity,0)*l.unit_cost_cents AS returned_cost
    FROM line_values l JOIN orders o ON o.order_id=l.order_id
    LEFT JOIN returns r ON r.line_id=l.line_id WHERE o.status='Completed'
), totals AS (
    SELECT p.category_id,p.product_id,
           COALESCE(SUM(f.revenue-f.returned_value),0) AS adjusted_revenue,
           COALESCE(SUM(f.revenue-f.returned_value-f.cost+f.returned_cost),0) AS margin
    FROM products p LEFT JOIN financial f ON f.product_id=p.product_id
    GROUP BY p.category_id,p.product_id
)
SELECT category_id,product_id,adjusted_revenue,margin,
       RANK() OVER (PARTITION BY category_id ORDER BY adjusted_revenue DESC) AS revenue_rank
FROM totals ORDER BY category_id,revenue_rank,product_id;
```

Before analysis check returned units against sold units. Because original list prices are multiples of 100 cents, the line-level integer arithmetic is consistent on this data. Different fractional-cent conventions would need explicit rounding rules.

### 3. Return-adjusted store revenue and margin

The same line-level measures can be grouped by store without changing their definition. Keep stores with no completed sales.

<!-- query:M-P1-store -->
```sql
WITH financial AS (
    SELECT l.product_id,o.store_id,
           l.net_cents AS revenue,l.cost_total_cents AS cost,
           COALESCE(r.quantity,0)*l.unit_price_cents*(100-l.discount_pct)/100 AS returned_value,
           COALESCE(r.quantity,0)*l.unit_cost_cents AS returned_cost
    FROM line_values l JOIN orders o ON o.order_id=l.order_id
    LEFT JOIN returns r ON r.line_id=l.line_id WHERE o.status='Completed'
), totals AS (
    SELECT s.store_id,COALESCE(SUM(f.revenue-f.returned_value),0) AS adjusted_revenue,
           COALESCE(SUM(f.revenue-f.returned_value-f.cost+f.returned_cost),0) AS margin
    FROM stores s LEFT JOIN financial f ON f.store_id=s.store_id GROUP BY s.store_id
)
SELECT store_id,adjusted_revenue,margin,RANK() OVER (ORDER BY adjusted_revenue DESC) AS revenue_rank
FROM totals ORDER BY revenue_rank,store_id;
```

Sum product and store revenue independently; they should agree, as should margin. Returns are attributed to original sales irrespective of the return date; this is not a period cash-flow report.

### 4. Customer settlement exposure

Use pre-return completed revenue and settled payments as separate facts. Include nonbuyers at zero. A positive gap is not proof of a debt.

<!-- query:M-P1-exposure -->
```sql
WITH settlement AS (
    SELECT order_id,SUM(amount_cents) AS paid FROM payments
    WHERE status='Settled' GROUP BY order_id
), totals AS (
    SELECT o.customer_id,COUNT(*) AS orders,SUM(o.net_cents) AS revenue,
           SUM(COALESCE(s.paid,0)) AS paid
    FROM order_values o LEFT JOIN settlement s ON s.order_id=o.order_id
    WHERE o.status='Completed' GROUP BY o.customer_id
)
SELECT c.customer_id,COALESCE(t.orders,0) AS orders,COALESCE(t.revenue,0) AS revenue,
       COALESCE(t.paid,0) AS paid,COALESCE(t.revenue,0)-COALESCE(t.paid,0) AS exposure
FROM customers c LEFT JOIN totals t ON t.customer_id=c.customer_id ORDER BY c.customer_id;
```

Reconcile with the advanced order-level audit. A buyer's exposure can be zero while their revenue is large.

### 5. Top 20 completed-order buyers

Rank by completed revenue before returns and exclude nonbuyers. Break display ties using customer ID.

<!-- query:M-P1-top -->
```sql
WITH settlement AS (
    SELECT order_id,SUM(amount_cents) AS paid FROM payments
    WHERE status='Settled' GROUP BY order_id
), totals AS (
    SELECT o.customer_id,COUNT(*) AS orders,SUM(o.net_cents) AS revenue,
           SUM(COALESCE(s.paid,0)) AS paid
    FROM order_values o LEFT JOIN settlement s ON s.order_id=o.order_id
    WHERE o.status='Completed' GROUP BY o.customer_id
)
SELECT customer_id,orders,revenue,paid,revenue-paid AS exposure,
       ROW_NUMBER() OVER (ORDER BY revenue DESC,customer_id) AS position
FROM totals ORDER BY position LIMIT 20;
```

Top buyer ranking measures purchase value, not creditworthiness. Verify with a second seed and use the plan comparison instructions in M-P5.

## M-P2: Supplier reliability and replenishment scenario

Receipt performance uses received orders with a known receipt date, not purchase lines. Historical weighted cost uses received line quantities as weights. These averages mix products, so compare within product when assessing prices. The stock snapshot is independent of movements; open supply is a planning assumption, not a guaranteed arrival.

### 1. Supplier scorecard and regional rank

Rank observed on-time rates within region. Unobserved suppliers have NULL rate and no reliability rank; they are not treated as poor performers.

<!-- query:M-P2-score -->
```sql
WITH receipt AS (
    SELECT supplier_id,COUNT(*) AS received,
           SUM(CASE WHEN received_on<=expected_on THEN 1 ELSE 0 END) AS on_time
    FROM purchase_orders WHERE status='Received' AND received_on IS NOT NULL
    GROUP BY supplier_id
), cost AS (
    SELECT p.supplier_id,SUM(l.quantity) AS units,SUM(l.quantity*l.unit_cost_cents) AS spend
    FROM purchase_orders p JOIN purchase_lines l ON l.po_id=p.po_id
    WHERE p.status='Received' GROUP BY p.supplier_id
), scores AS (
    SELECT s.supplier_id,s.region_id,COALESCE(r.received,0) AS received,
           COALESCE(r.on_time,0) AS on_time,1.0*r.on_time/NULLIF(r.received,0) AS reliability,
           COALESCE(c.units,0) AS units,COALESCE(c.spend,0) AS spend,
           1.0*c.spend/NULLIF(c.units,0) AS weighted_cost
    FROM suppliers s LEFT JOIN receipt r ON r.supplier_id=s.supplier_id
    LEFT JOIN cost c ON c.supplier_id=s.supplier_id
), ranked AS (
    SELECT supplier_id,RANK() OVER (PARTITION BY region_id ORDER BY reliability DESC) AS reliability_rank
    FROM scores WHERE received>0
)
SELECT s.supplier_id,s.region_id,s.received,s.on_time,s.reliability,s.units,s.spend,s.weighted_cost,
       r.reliability_rank
FROM scores s LEFT JOIN ranked r ON r.supplier_id=s.supplier_id ORDER BY s.supplier_id;
```

Sum received counts at header grain and total spend at line grain. Reliability is a fraction from 0 to 1. Report counts next to rates.

### 2. Stock and open supply at composite grain

For planning, assume every open unit arrives. Remaining shortfall is the positive difference between reorder point and stock plus open units. The MAX expression is SQLite's scalar maximum.

<!-- query:M-P2-shortfall -->
```sql
WITH open_supply AS (
    SELECT p.store_id,l.product_id,SUM(l.quantity) AS units
    FROM purchase_orders p JOIN purchase_lines l ON l.po_id=p.po_id
    WHERE p.status='Open' GROUP BY p.store_id,l.product_id
), planning AS (
    SELECT i.store_id,i.product_id,i.stock,i.reorder_point,COALESCE(o.units,0) AS open_units,
           MAX(i.reorder_point-i.stock-COALESCE(o.units,0),0) AS shortfall
    FROM inventory i LEFT JOIN open_supply o ON o.store_id=i.store_id AND o.product_id=i.product_id
)
SELECT store_id,product_id,stock,reorder_point,open_units,shortfall
FROM planning ORDER BY store_id,product_id;
```

The output has exactly one row per inventory combination. Confirm the sum of open units against the purchase lines for matched store/product pairs.

### 3. Minimum-cost replenishment scenario

Value the remaining shortfall using the cheapest current offer. Missing offers stay NULL; they are not valued at zero. This estimates a hypothetical purchase cost before transport, capacity and minimum order constraints.

<!-- query:M-P2-scenario -->
```sql
WITH open_supply AS (
    SELECT p.store_id,l.product_id,SUM(l.quantity) AS units
    FROM purchase_orders p JOIN purchase_lines l ON l.po_id=p.po_id
    WHERE p.status='Open' GROUP BY p.store_id,l.product_id
), planning AS (
    SELECT i.store_id,i.product_id,i.stock,i.reorder_point,COALESCE(o.units,0) AS open_units,
           MAX(i.reorder_point-i.stock-COALESCE(o.units,0),0) AS shortfall
    FROM inventory i LEFT JOIN open_supply o ON o.store_id=i.store_id AND o.product_id=i.product_id
), best AS (
    SELECT product_id,MIN(wholesale_cents) AS min_cost FROM supplier_products GROUP BY product_id
)
SELECT p.store_id,p.product_id,p.shortfall,b.min_cost,
       p.shortfall*b.min_cost AS scenario_cost
FROM planning p LEFT JOIN best b ON b.product_id=p.product_id
WHERE p.shortfall>0 ORDER BY p.store_id,p.product_id;
```

Report how many shortfalls cannot be priced. No baseline purchase decision or realised saving is implied.

## M-P3: Behavioural lifecycle and campaign association

An ordered funnel requires a view, then a cart after that view, a checkout after that cart and a purchase after that checkout. Choosing the earliest qualifying event at each step preserves the longest possible remaining sequence. The stages describe session events, not same-product paths or verified sales. Anonymous sessions remain separate sessions.

### 1. Earliest qualifying stage positions

Find each stage after the previous qualifying stage. A purchase that precedes checkout does not qualify unless a later purchase exists.

<!-- query:M-P3-sequence -->
```sql
WITH viewed AS (
    SELECT session_id,MIN(event_no) AS view_no FROM web_events
    WHERE event_type='Product view' GROUP BY session_id
), cart AS (
    SELECT e.session_id,MIN(e.event_no) AS cart_no FROM web_events e
    JOIN viewed v ON v.session_id=e.session_id AND e.event_no>v.view_no
    WHERE e.event_type='Add to cart' GROUP BY e.session_id
), checkout AS (
    SELECT e.session_id,MIN(e.event_no) AS checkout_no FROM web_events e
    JOIN cart c ON c.session_id=e.session_id AND e.event_no>c.cart_no
    WHERE e.event_type='Checkout' GROUP BY e.session_id
), purchase AS (
    SELECT e.session_id,MIN(e.event_no) AS purchase_no FROM web_events e
    JOIN checkout c ON c.session_id=e.session_id AND e.event_no>c.checkout_no
    WHERE e.event_type='Purchase' GROUP BY e.session_id
), funnel AS (
    SELECT s.session_id,s.device,s.source,v.view_no,c.cart_no,k.checkout_no,p.purchase_no
    FROM web_sessions s LEFT JOIN viewed v ON v.session_id=s.session_id
    LEFT JOIN cart c ON c.session_id=s.session_id LEFT JOIN checkout k ON k.session_id=s.session_id
    LEFT JOIN purchase p ON p.session_id=s.session_id
)
SELECT session_id,device,source,view_no,cart_no,checkout_no,purchase_no
FROM funnel ORDER BY session_id;
```

Whenever a later stage is non-NULL, the earlier positions must be strictly increasing.

### 2. Ordered funnel by source

Count non-NULL qualifying positions. These stage counts are nested by construction.

<!-- query:M-P3-funnel -->
```sql
WITH viewed AS (
    SELECT session_id,MIN(event_no) AS view_no FROM web_events
    WHERE event_type='Product view' GROUP BY session_id
), cart AS (
    SELECT e.session_id,MIN(e.event_no) AS cart_no FROM web_events e
    JOIN viewed v ON v.session_id=e.session_id AND e.event_no>v.view_no
    WHERE e.event_type='Add to cart' GROUP BY e.session_id
), checkout AS (
    SELECT e.session_id,MIN(e.event_no) AS checkout_no FROM web_events e
    JOIN cart c ON c.session_id=e.session_id AND e.event_no>c.cart_no
    WHERE e.event_type='Checkout' GROUP BY e.session_id
), purchase AS (
    SELECT e.session_id,MIN(e.event_no) AS purchase_no FROM web_events e
    JOIN checkout c ON c.session_id=e.session_id AND e.event_no>c.checkout_no
    WHERE e.event_type='Purchase' GROUP BY e.session_id
), funnel AS (
    SELECT s.session_id,s.device,s.source,v.view_no,c.cart_no,k.checkout_no,p.purchase_no
    FROM web_sessions s LEFT JOIN viewed v ON v.session_id=s.session_id
    LEFT JOIN cart c ON c.session_id=s.session_id LEFT JOIN checkout k ON k.session_id=s.session_id
    LEFT JOIN purchase p ON p.session_id=s.session_id
)
SELECT source,COUNT(*) AS sessions,COUNT(view_no) AS viewed,COUNT(cart_no) AS cart,
       COUNT(checkout_no) AS checkout,COUNT(purchase_no) AS purchase,
       100.0*COUNT(purchase_no)/COUNT(*) AS conversion_pct
FROM funnel GROUP BY source ORDER BY source;
```

Each later stage is at most its preceding stage. Compare with the advanced unordered presence flags; equality on the generated dataset does not prove equivalence.

### 3. Identified visitor cohorts and repeat visits

Build cohorts from the first observed session. Count customers with at least two sessions at any time in the observed period, and separately count those returning next month. Exclude December 2025 cohorts from the next-month denominator (the whole row here is restricted to eligible cohorts).

<!-- query:M-P3-cohort -->
```sql
WITH visits AS (
    SELECT customer_id,COUNT(*) AS sessions,MIN(substr(started_on,1,7)) AS cohort
    FROM web_sessions WHERE customer_id IS NOT NULL GROUP BY customer_id
), months AS (
    SELECT DISTINCT customer_id,substr(started_on,1,7) AS month
    FROM web_sessions WHERE customer_id IS NOT NULL
)
SELECT v.cohort,COUNT(*) AS members,COUNT(CASE WHEN v.sessions>=2 THEN 1 END) AS repeat_visitors,
       COUNT(m.customer_id) AS next_month_visitors
FROM visits v LEFT JOIN months m ON m.customer_id=v.customer_id
 AND m.month=strftime('%Y-%m',date(v.cohort||'-01','+1 month'))
WHERE v.cohort<'2025-12'
GROUP BY v.cohort ORDER BY v.cohort;
```

The repeat-visits measure has unequal follow-up across cohorts; it is not a like-for-like retention rate. First observed does not establish first-ever.

### 4. Contacts with purchases within 30 days

A contact qualifies if at least one completed order occurs on the contact date through day 30 inclusive. Restrict contacts to those with complete follow-up through the observation cutoff. EXISTS counts each contact once.

<!-- query:M-P3-campaign -->
```sql
WITH eligible AS (
    SELECT campaign_id,customer_id,contacted_on,responded FROM campaign_contacts
    WHERE date(contacted_on,'+30 days')<='2025-12-31'
), flags AS (
    SELECT e.campaign_id,e.responded,
           CASE WHEN EXISTS (
               SELECT 1 FROM orders o WHERE o.customer_id=e.customer_id AND o.status='Completed'
                 AND o.ordered_on>=e.contacted_on AND o.ordered_on<=date(e.contacted_on,'+30 days')
           ) THEN 1 ELSE 0 END AS bought
    FROM eligible e
)
SELECT c.campaign_id,COUNT(f.campaign_id) AS eligible_contacts,COALESCE(SUM(f.responded),0) AS responses,
       COALESCE(SUM(f.bought),0) AS buyers,
       100.0*SUM(f.responded)/NULLIF(COUNT(f.campaign_id),0) AS response_pct,
       100.0*SUM(f.bought)/NULLIF(COUNT(f.campaign_id),0) AS associated_purchase_pct
FROM campaigns c LEFT JOIN flags f ON f.campaign_id=c.campaign_id
GROUP BY c.campaign_id ORDER BY c.campaign_id;
```

A response is not a purchase. Customers may belong to several campaigns and a purchase may be associated with more than one contact. No control group or attribution design is present, so the observed association cannot establish causation.

## M-P4: Historical price and service lifecycle

A price record applies from its effective date until the next record, exclusive. The final interval is open-ended. Preserve unmatched historical sales rather than replacing missing reference prices with current prices. The recorded transaction price remains the actual line price before discount.

### 1. Price validity intervals

LEAD finds the next effective date within each product. The composite primary key prevents identical effective dates for a product.

<!-- query:M-P4-intervals -->
```sql
WITH intervals AS (
    SELECT product_id,effective_on AS valid_from,
           LEAD(effective_on) OVER (PARTITION BY product_id ORDER BY effective_on) AS valid_to,
           price_cents
    FROM price_history
)
SELECT product_id,valid_from,valid_to,price_cents FROM intervals ORDER BY product_id,valid_from;
```

Adjacent intervals touch without overlapping. A date equal to valid_to belongs to the following interval.

### 2. Match a historical sale to its applicable reference price

Join on product and a half-open date interval. The left join preserves lines that have no earlier reference price. Compare the reference with the recorded unit price, not net revenue.

<!-- query:M-P4-asof -->
```sql
WITH intervals AS (
    SELECT product_id,effective_on AS valid_from,
           LEAD(effective_on) OVER (PARTITION BY product_id ORDER BY effective_on) AS valid_to,
           price_cents
    FROM price_history
)
SELECT l.line_id,l.product_id,o.ordered_on,l.unit_price_cents,i.price_cents AS reference_price,
       l.unit_price_cents-i.price_cents AS unit_difference
FROM order_lines l JOIN orders o ON o.order_id=l.order_id
LEFT JOIN intervals i ON i.product_id=l.product_id AND o.ordered_on>=i.valid_from
 AND (o.ordered_on<i.valid_to OR i.valid_to IS NULL)
ORDER BY l.line_id;
```

There must be one result per line. An unmatched line has NULL reference price and difference; do not overwrite the transaction price.

### 3. Month-end open-ticket backlog

A ticket is open at month end if it has opened by that date and has not closed on or before it. Use the calendar to retain every month.

<!-- query:M-P4-backlog -->
```sql
WITH month_ends AS (SELECT month,MAX(day) AS last_day FROM calendar GROUP BY month)
SELECT m.month,COUNT(t.ticket_id) AS open_tickets
FROM month_ends m LEFT JOIN support_tickets t ON t.opened_on<=m.last_day
 AND (t.closed_on IS NULL OR t.closed_on>m.last_day)
GROUP BY m.month ORDER BY m.month;
```

A ticket closed on month end is excluded. Tickets opened after month end are excluded. This describes end-of-day backlog, not the maximum queue length during the day.

### 4. Delivery-to-ticket window

Only directly linked order tickets are eligible for a delivery-relative window. Preserve unlinked tickets and linked orders without a delivery, and distinguish before-delivery openings. A ticket within seven days is a descriptive association.

<!-- query:M-P4-window -->
```sql
SELECT t.ticket_id,t.order_id,t.opened_on,d.event_on AS delivered_on,
       CAST(julianday(t.opened_on)-julianday(d.event_on) AS INTEGER) AS elapsed_days,
       CASE WHEN t.order_id IS NULL THEN 'Unlinked'
            WHEN d.event_on IS NULL THEN 'No delivery'
            WHEN t.opened_on<d.event_on THEN 'Before delivery'
            WHEN julianday(t.opened_on)-julianday(d.event_on)<=7 THEN 'Within 7 days'
            ELSE 'After 7 days' END AS window_status
FROM support_tickets t LEFT JOIN shipment_events d ON d.order_id=t.order_id AND d.event_type='Delivered'
ORDER BY t.ticket_id;
```

Zero days means the same date; NULL means elapsed time cannot be calculated. The ticket may be unrelated to delivery despite its timing.

## M-P5: Cross-engine analytical and integrity audit

The five queries below are deliberately portable: they avoid date formatting functions, LIMIT/TOP and engine-specific scalar MAX. Their SQL is identical on SQLite, PostgreSQL and SQL Server with the academy's native schema. They use ordered outputs and exact integer totals to simplify comparison. The native verifier must run against a separately provisioned matching dataset; SQLite tests alone do not establish native equivalence.

### 1. Independent order/line view reconciliation

Compute line counts, units and revenue independently before comparing the order view. Return a single exception count. This validates consistency with the derived view, not an external accounting system.

<!-- query:M-P5-lines -->
```sql
WITH facts AS (
    SELECT order_id,SUM(quantity) AS units,
           SUM(quantity*unit_price_cents*(100-discount_pct)/100) AS revenue
    FROM order_lines GROUP BY order_id
)
SELECT COUNT(*) AS compared,
       COUNT(CASE WHEN v.order_id IS NULL OR v.net_cents<>COALESCE(f.revenue,0)
                    OR v.units<>COALESCE(f.units,0) THEN 1 END) AS exceptions
FROM orders o LEFT JOIN facts f ON f.order_id=o.order_id
LEFT JOIN order_values v ON v.order_id=o.order_id;
```

The compared population is all order headers. A missing view row counts as an exception.

### 2. Completed-order settlement exceptions by store

Preaggregate settlement; count orders with nonzero gaps, including no settlement.

<!-- query:M-P5-settlement -->
```sql
WITH paid AS (
    SELECT order_id,SUM(amount_cents) AS amount FROM payments WHERE status='Settled' GROUP BY order_id
)
SELECT o.store_id,COUNT(*) AS orders,SUM(o.net_cents) AS revenue,
       SUM(COALESCE(p.amount,0)) AS settled,
       COUNT(CASE WHEN o.net_cents<>COALESCE(p.amount,0) THEN 1 END) AS exceptions
FROM order_values o LEFT JOIN paid p ON p.order_id=o.order_id
WHERE o.status='Completed' GROUP BY o.store_id ORDER BY o.store_id;
```

Revenue minus settled is a signed gap. Compare counts and totals against the advanced order-level report.

### 3. Supplier catalogue coverage

Match the actual purchase supplier and product to the current offer bridge, not product alone.

<!-- query:M-P5-offers -->
```sql
SELECT p.supplier_id,COUNT(*) AS purchase_lines,
       COUNT(CASE WHEN sp.supplier_id IS NULL THEN 1 END) AS missing_offers
FROM purchase_orders p JOIN purchase_lines l ON l.po_id=p.po_id
LEFT JOIN supplier_products sp ON sp.supplier_id=p.supplier_id AND sp.product_id=l.product_id
GROUP BY p.supplier_id ORDER BY p.supplier_id;
```

A missing current offer calls for investigation, not a claim of historical misconduct.

### 4. Composite campaign-contact uniqueness

Group by the complete key. Unlike concatenating keys, this has no delimiter collision.

<!-- query:M-P5-contact -->
```sql
SELECT COUNT(*) AS contacts,COUNT(*)-(SELECT COUNT(*) FROM
    (SELECT campaign_id,customer_id FROM campaign_contacts GROUP BY campaign_id,customer_id) AS keys_found) AS duplicate_rows
FROM campaign_contacts;
```

A valid constrained database has zero surplus duplicates.

### 5. Returned quantity integrity

Check returned lines against original quantities. Quote the returns table consistently with the native guide.

<!-- query:M-P5-return -->
```sql
SELECT COUNT(*) AS return_rows,
       COUNT(CASE WHEN l.line_id IS NULL OR r.quantity<=0 OR r.quantity>l.quantity THEN 1 END) AS exceptions
FROM "returns" r LEFT JOIN order_lines l ON l.line_id=r.line_id;
```

SQL Server requires QUOTED_IDENTIFIER ON, which the academy's native client sets. A positive quantity is not sufficient; it must not exceed the sold quantity.

### Reproduce and measure

Export or provision identical seed/scale datasets as described in [ENGINES.md](ENGINES.md). Run the portable audit blocks using the read-only student role on both native engines and compare the complete ordered rows to the SQLite outputs, not just row counts. The five statements constitute a portable audit, not a port of all 200 course exercises.

Run `python -m academy.performance --seed 42 --scale 5` and repeat with seed 117. The existing script measures the same indexed and unindexed customer/date lookup, asserts result equality and reports the actual plan and median duration. Record both plans, engine version, seed, scale, measured times and whether the outputs agree. Use `EXPLAIN QUERY PLAN` in SQLite, `EXPLAIN (ANALYZE, BUFFERS)` on PostgreSQL for a read-only query, and SQL Server's actual execution plan or `SET STATISTICS IO ON` in a dedicated developer instance. For native index comparisons, use isolated copies and the administrator only for index changes; restore the index afterwards. Do not disable integrity constraints or change production databases. Native engine plans and timings are learner deliverables, not precomputed results.

Demonstrate primary/foreign key and CHECK enforcement in a disposable test database and use the native transaction lab to verify rollback. Document the integer-cent rounding convention, typed dates versus ISO text dates, and why query plans or timings cannot be compared as a universal benchmark. See [ENGINEERING.md](ENGINEERING.md) for the performance procedure.
