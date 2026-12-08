# SQL Academy curriculum

The twelve lessons below progress from basic query reading to complex multi-grain analysis. Use the local practice application for feedback and the isolated labs for writing data. Each lesson includes six assessed exercises. The reference solutions are in curriculum.json; avoid reading them before attempting the exercises.

## B1 · Beginner: Reading tables

Prerequisite: No prior SQL experience.

Rows represent records; columns describe their attributes. SELECT projects columns, WHERE filters rows, and ORDER BY makes output deterministic. NULL is missing, not zero.

### What a table represents

Start by identifying the key and what one row means. products has one row per product, not one row per sale. SELECT * is useful for inspection, but named columns make the result easier to understand and protect it from unexpected schema changes.

### Filter, project, sort

WHERE decides which rows survive. SELECT decides which columns appear. ORDER BY controls presentation; without it the database may return rows in any order. LIMIT without a deterministic sort is not a reliable top-N calculation.

### Missing values

NULL is an unknown value. Both NULL = NULL and NULL <> NULL evaluate to unknown; use IS NULL and IS NOT NULL. A zero stock level is a known quantity and has different meaning from missing stock.

Example:
```sql
SELECT product_id, name FROM products ORDER BY product_id LIMIT 3;
```

Dialect note: SQL Server uses TOP or OFFSET/FETCH instead of SQLite LIMIT.

- **B1-1: List products.** Return product_id, name and list_price_cents for all products.
- **B1-2: Active catalogue.** Return product_id and name for active products.
- **B1-3: Price range.** Return product_id and list_price_cents for products priced from 10,000 to 20,000 cents inclusive.
- **B1-4: Missing region.** Return customer_id and name of customers without a region.
- **B1-5: Top ten prices.** Return product_id and list_price_cents for the ten highest-priced products. Break ties by ascending product_id.
- **B1-6: Unique channels.** Return the distinct order channels, alphabetically.

## B2 · Beginner: Expressions and filters

Prerequisite: Earlier beginner lessons.

Boolean conditions combine with AND and OR; parentheses matter. CASE creates derived categories. Integer cents avoid currency rounding in this dataset.

### Logical expressions

AND binds more tightly than OR. Put parentheses around a group of alternatives. BETWEEN is inclusive on both sides, while a half-open date range (>= start and < next period) works reliably for dates and timestamps.

### Calculated columns

Arithmetic acts on each selected row. Multiplication precedes addition; use parentheses where the calculation is not obvious. Integer division in SQLite truncates, so use 100.0 instead of 100 for fractional ratios.

### Conditional expressions

CASE evaluates conditions in order and returns the first matching branch. COALESCE supplies a fallback but does not change the underlying stored data. Avoid replacing missing values with zero unless the business definition warrants it.

Example:
```sql
SELECT name, CASE WHEN active=1 THEN 'Live' ELSE 'Retired' END AS state FROM products LIMIT 3;
```

Dialect note: SQL Server has different date functions and does not accept SQLite's date() modifiers.

- **B2-1: Customer segments.** Return customer_id and segment for Business or Education customers.
- **B2-2: January orders.** Return order_id and ordered_on for orders in January 2025.
- **B2-3: Discounted lines.** Return line_id and discount_pct for lines with at least 10 percent discount and quantity greater than 1.
- **B2-4: Gross line amount.** For line IDs 1–50 return line_id and gross amount in cents (quantity times unit price).
- **B2-5: Inventory flags.** Return store_id, product_id and 'Low' when stock <= reorder_point, otherwise 'OK'.
- **B2-6: Missing shipment labels.** For orders 1–100 return order_id and shipping_method, replacing NULL with 'Not applicable'.

## B3 · Beginner: Aggregation

Prerequisite: Earlier beginner lessons.

COUNT(*) counts rows, COUNT(column) ignores NULL, and SUM adds values. GROUP BY changes the grain. HAVING filters grouped results.

### The grain of an aggregation

One output row per group is a new grain. A category total has one row per category, not per product. Include every nonaggregated selected column in the grouping; SQLite sometimes accepts ambiguous bare columns that stricter engines reject.

### Counting correctly

COUNT(*) counts result rows; COUNT(region_id) ignores NULL; COUNT(DISTINCT customer_id) counts distinct non-null IDs. SUM on an empty set returns NULL. Decide whether zero is the correct representation for a missing group.

### WHERE versus HAVING

WHERE filters input records before grouping. HAVING filters the result of GROUP BY. To find stores with at least 300 completed orders, restrict completed orders first and filter COUNT(*) afterward.

Example:
```sql
SELECT channel, COUNT(*) AS orders FROM orders GROUP BY channel;
```

Dialect note: Do not rely on SQLite's permissive treatment of nonaggregated columns; PostgreSQL and SQL Server are stricter.

- **B3-1: Customer count.** Return the number of customers.
- **B3-2: Product stock total.** Return total stock across all stores and products.
- **B3-3: Customers by segment.** Return segment and customer count.
- **B3-4: Average catalogue price.** Return category_id and average list price in cents rounded to two decimal places.
- **B3-5: Busy stores.** Return store_id and number of completed orders for stores with at least 300 completed orders.
- **B3-6: Null-aware count.** Return total customer count, count with a region and count without a region, in that order.

## I1 · Intermediate: Relationships and joins

Prerequisite: Beginner lessons and safe data-change labs.

Identify the grain before joining. An inner join retains matches; LEFT JOIN keeps unmatched left rows. Joining two one-to-many tables without preaggregation can multiply rows.

### Keys and cardinality

A foreign key points to another table's key. orders has many rows for one customer. order_lines has many rows for one order. Joining a customer to orders changes the grain to orders, potentially dropping customers or multiplying their attributes.

### Preserving unmatched records

LEFT JOIN keeps the left record when no match exists, setting right columns to NULL. A filter on the right table in WHERE can accidentally turn a left join into an inner join. Move such a restriction into ON when retaining unmatched rows matters.

### Anti-joins and self-joins

NOT EXISTS checks for absence without the NULL complications of NOT IN. Self-joins use two aliases of the same table, for example employee and manager. Name aliases so each role is clear.

Example:
```sql
SELECT p.name,c.name AS category FROM products p JOIN categories c USING(category_id) LIMIT 3;
```

Dialect note: RIGHT and FULL OUTER JOIN require SQLite 3.39+; this course uses portable LEFT JOIN patterns.

- **I1-1: Product categories.** Return product_id, product name and category name for every product.
- **I1-2: All customer regions.** Return customer_id and region name, including customers without a region.
- **I1-3: Orders and employees.** Return order_id and employee name for orders 1–100, including online orders without an employee.
- **I1-4: Unpurchased products.** Return product_id and name of products never present in any order line.
- **I1-5: Customers without orders.** Return customer_id for customers who never placed an order.
- **I1-6: Manager relationships.** Return employee_id, employee name and manager name, including the director.

## I2 · Intermediate: Business metrics

Prerequisite: Beginner lessons and safe data-change labs.

Revenue here means completed-order line value after discounts, before returns. Costs are captured at purchase. Always distinguish orders, lines, units and customers.

### Define a metric before writing SQL

Use completed orders unless told otherwise. net_cents is discounted line revenue before returns. Units, line count, order count and distinct customers are different denominators. A line with three units still belongs to one order.

### Historical values

The line price and cost describe the transaction at purchase, while the product price is a current catalogue value. Calculate historical revenue and margin from line values, not the current catalogue.

### Zero groups and averages

To retain a customer with no completed order, use a left join and put the status condition in ON. COALESCE the aggregate to zero. Average order value is SUM(order revenue) / number of orders; do not average raw lines.

Example:
```sql
SELECT SUM(net_cents) FROM order_values WHERE status='Completed';
```

Dialect note: Integer cents are exact here. In other engines, DECIMAL is also appropriate for monetary calculations.

- **I2-1: Completed revenue.** Return total net cents from completed orders.
- **I2-2: Revenue per customer.** Return customer_id and completed revenue, including zero for customers with none.
- **I2-3: Average order value.** Return the completed-order average net cents rounded to two decimals.
- **I2-4: Category gross margin.** Return category_id and completed net revenue minus line cost, in cents.
- **I2-5: Monthly completed orders.** Return month YYYY-MM, completed order count and distinct customer count.
- **I2-6: Return units.** Return product_id and total returned units for products with returns.

## I3 · Intermediate: Subqueries and CTEs

Prerequisite: Beginner lessons and safe data-change labs.

A common table expression names an intermediate relation. Scalar subqueries return a single value; correlated EXISTS tests whether a matching row exists. UNION combines compatible result sets.

### Subquery shapes

A scalar subquery returns a single value, such as an average. A multirow subquery can be used with EXISTS or IN. Correlated subqueries refer to outer rows; a join or aggregation can often express the same logic.

### CTEs and set operators

A CTE is a named query scoped to a statement. It helps separate business logic into readable steps; it is not necessarily materialised. UNION removes duplicates, UNION ALL preserves them, INTERSECT returns shared rows, EXCEPT left-only rows.

### Check intermediate results

Run the CTE body independently to inspect its grain and row counts. Only then join or filter. Compare equivalent queries on a second dataset, especially where NULL or duplicate values affect set operations.

Example:
```sql
WITH totals AS (SELECT customer_id,SUM(net_cents) AS revenue FROM order_values WHERE status='Completed' GROUP BY customer_id) SELECT COUNT(*) FROM totals;
```

Dialect note: SQL Server requires a preceding statement to be terminated before WITH; SQLite accepts a standalone WITH query.

- **I3-1: Above-average price.** Return product_id and list_price_cents above the catalogue average.
- **I3-2: Repeat completed buyers.** Return customer_id and count for customers with at least three completed orders.
- **I3-3: Customers with completed orders in both years.** Return customer_id for customers with completed orders in both 2024 and 2025.
- **I3-4: 2024 but not 2025 buyers.** Return customer_id for completed buyers in 2024 with no completed order in 2025.
- **I3-5: High value orders.** Return order_id and net_cents for completed orders above the average completed order value.
- **I3-6: Regional sales.** Return store region_id and total completed order revenue.

## A1 · Advanced: Window functions

Prerequisite: Intermediate joins and aggregation.

Windows calculate over related rows without collapsing them. PARTITION BY restarts a calculation; ORDER BY defines sequence. ROW_NUMBER selects one deterministic row; RANK retains ties. ROWS frames explicitly define running totals.

### Aggregate versus window

GROUP BY collapses rows, while window functions attach calculations to existing rows. First aggregate to the business grain (monthly totals or product revenue), then use a window on that relation.

### Ranks, ties and deterministic selection

ROW_NUMBER gives each row a distinct position, RANK leaves gaps after ties, and DENSE_RANK does not. For top three products per category use ROW_NUMBER with a stable tie-break. Do not add a tie-break to RANK if ties should share ranks.

### Frames and ordering

PARTITION BY restarts a window. ORDER BY within OVER controls its calculation, not final presentation. Specify ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW for a running row-based total, avoiding default peer-group behaviour.

Example:
```sql
SELECT order_id,ROW_NUMBER() OVER(PARTITION BY customer_id ORDER BY ordered_on,order_id) FROM orders LIMIT 5;
```

Dialect note: Window functions require SQLite 3.25+. QUALIFY is not supported; filter in an outer SELECT.

- **A1-1: First completed order.** Return customer_id, order_id and ordered_on for each customer's first completed order; break same-day ties by order_id.
- **A1-2: Price ranking.** Return product_id, category_id and RANK within category by descending list price.
- **A1-3: Three leading products per category.** Return category_id,product_id and revenue for the top three completed-revenue products per category, ties broken by product_id.
- **A1-4: Previous completed purchase.** For customer 1 return order_id, ordered_on and previous completed order date, including NULL for the first.
- **A1-5: Running monthly revenue.** Return month, completed revenue and cumulative completed revenue across months, in chronological order.
- **A1-6: Revenue quartiles.** Return customer_id and NTILE(4) by descending completed revenue, breaking ties by customer_id; exclude customers without completed orders.

## A2 · Advanced: Time series and missing periods

Prerequisite: Intermediate joins and aggregation.

Calendar tables preserve dates without activity. LAG compares periods, and explicit windows define moving statistics. Date arithmetic in SQLite uses date(), strftime() and julianday().

### Calendar spine

Observed order dates omit days without activity. Build a complete set of dates from calendar and left join the daily totals. A seven-row window means seven calendar days only when every calendar day is represented.

### Period arithmetic

ISO date strings sort chronologically. strftime groups by month; julianday supports elapsed days. A monthly change is current revenue minus previous period revenue. The first period has no predecessor, so leave its change NULL.

### Observation windows

A cohort is defined by its first qualifying event. Restrict completed purchases when identifying first purchase. A cohort near the end of the dataset has less follow-up time; avoid comparing incomplete periods as if exposure were equal.

Example:
```sql
SELECT day FROM calendar WHERE day BETWEEN '2025-01-01' AND '2025-01-07';
```

Dialect note: SQLite date modifiers differ from SQL Server DATEADD/DATEDIFF and PostgreSQL interval expressions.

- **A2-1: Daily revenue with zero days.** Return every January 2025 calendar day and completed revenue, including zeros.
- **A2-2: Monthly change.** Return month, completed revenue and difference from preceding month's revenue; first difference NULL.
- **A2-3: Seven-day moving order count.** Return January 2025 day, completed orders and sum of the current and preceding six calendar days within January.
- **A2-4: Shipping delays.** Return shipping_method and average days from order to shipment, rounded to two decimals, for completed shipped orders.
- **A2-5: First purchase cohorts.** Return first completed purchase month and customer count.
- **A2-6: Customers active in final 90 days.** Return customer_id and completed order count from 2025-10-03 through 2025-12-31 inclusive.

## A3 · Advanced: Data quality and dimensional analysis

Prerequisite: Intermediate joins and aggregation.

Separate measures with different grains before joining. A failed payment is not settlement; a returned unit is not necessarily an entire line. Reconciliation exposes differences rather than hiding them.

### Fan-out traps

An order with three lines and two settled payments yields six rows when the tables are joined directly. Adding line revenue on that join doubles it; adding payments triples them. Aggregate each side to order grain first.

### Denominator and numerator

Return rate is returned units divided by completed units, not count of return records divided by orders. Retain sold products with no returns. Use 100.0 for percentages and guard zero denominators.

### Reconciliation

Compare expected revenue and settlement without assuming equality. Failed payments are not settled payments; deliberately underpaid orders are present. Report the difference and investigate, rather than interpreting it as fraud or profit.

Example:
```sql
SELECT order_id,SUM(amount_cents) FROM payments WHERE status='Settled' GROUP BY order_id LIMIT 5;
```

Dialect note: GROUPING SETS, ROLLUP and CUBE are not native SQLite features. Use separate grouped queries with UNION ALL, or see the companion DuckDB OLAP repository.

- **A3-1: Settlement by order.** Return order_id, completed net revenue and settled payment cents for completed orders, including zero settlements.
- **A3-2: Settlement discrepancies.** Return completed order_id and revenue minus settled payments where the difference is nonzero.
- **A3-3: Return rate by product.** Return product_id, completed units, returned units and returned percentage rounded to two decimals; only products with completed sales.
- **A3-4: Inventory shortfalls.** Return store_id and sum of positive reorder shortfalls (reorder_point minus stock, floored at zero). Include all stores.
- **A3-5: Customer region and store region.** Return customer region_id and store region_id plus completed order count, including unknown customer regions.
- **A3-6: Employee hierarchy.** Return employee_id and depth from director (director depth 0).

## M1 · Mastery: Cohorts and customer behaviour

Prerequisite: Advanced windows, CTEs and reconciliation.

Mastery exercises combine several grains and time definitions. Explicitly define eligibility, denominators and observation windows. Censored cohorts need care; the examples describe observed activity only.

### Cohort eligibility

Find the first completed purchase per customer. A monthly cohort activity matrix counts unique customers per cohort and activity month. Use a cohort size as denominator and exclude the final month when measuring next-month retention.

### Distribution rather than average alone

Median uses the middle ordered row or the two middle rows. With ties, use a stable order. Percentiles and quartiles describe distribution, not necessarily business segments with equal revenue.

### Behaviour over time

LAG within customer gives the preceding purchase; differences between dates give gaps. A 90-day reactivation rule is an illustrative definition. It excludes first purchases and does not identify intent or causal drivers.

Example:
```sql
WITH firsts AS (SELECT customer_id,MIN(ordered_on) first_day FROM orders WHERE status='Completed' GROUP BY customer_id) SELECT * FROM firsts LIMIT 5;
```

Dialect note: SQLite has no built-in PERCENTILE_CONT in standard builds; the median exercise uses portable window positions.

- **M1-1: Cohort activity matrix.** Return first completed purchase month, activity month and distinct active customers for every observed cohort/month pair.
- **M1-2: Next-month retention.** For cohorts before December 2025 return cohort month, cohort size and number of customers with a completed order in the immediately following calendar month.
- **M1-3: Repeat rate by segment.** Return segment, completed buyers, repeat buyers (two or more completed orders) and repeat percentage rounded to two decimals.
- **M1-4: Median completed order value.** Return median completed order net cents, including the mean of the middle two when count is even.
- **M1-5: Purchase gaps.** Return customer_id and maximum gap in days between consecutive completed orders for customers with at least two completed orders.
- **M1-6: Reactivation.** Return customer_id and count of completed purchases preceded by a gap of at least 90 days; exclude customers with no such purchase.

## M2 · Mastery: Multi-grain financial analysis

Prerequisite: Advanced windows, CTEs and reconciliation.

Revenue, settlement, returns and margin are distinct measures. Returns use the original discounted unit price; this generated dataset has exact whole-cent discounted unit prices. Avoid fan-out and state what the metric excludes.

### Separate financial facts

An order may have several lines, several payments and some returned units. Line revenue is before returns and excludes tax and shipping. Payments measure settlement, not recognised revenue. Always write down which dates and status filters apply.

### Return attribution

Returned value uses original discounted unit price. Assigning returns to original sale month differs from a return-date cash or accounting report. The exercises explicitly use sale-month attribution.

### Shares, cumulative sums and margin

A store share uses store revenue as denominator; concentration uses total completed revenue. Gross margin after returns reverses the returned revenue and cost under the exercise's simplified inventory assumptions. It is not an accounting standard.

Example:
```sql
SELECT SUM(net_cents),SUM(cost_total_cents) FROM line_values;
```

Dialect note: SQL Server and PostgreSQL support DECIMAL types; this SQLite dataset uses whole cents with exact discount arithmetic.

- **M2-1: Net revenue after returns.** Return completed revenue, returned value at original discounted price and revenue after returns, in cents.
- **M2-2: Store settlement reconciliation.** Return store_id, completed revenue, settled payments on completed orders and revenue minus payments.
- **M2-3: Monthly return-adjusted revenue by sale month.** Return sale month, completed revenue and revenue minus returns attributed to original sale month (not return date).
- **M2-4: Concentration by customer.** Return customer_id, completed revenue and cumulative percentage of total completed revenue in descending revenue order with customer_id tie-break, rounded to two decimals.
- **M2-5: Category share within store.** Return store_id,category_id, completed revenue and percentage of that store's revenue rounded to two decimals.
- **M2-6: Gross margin after returns.** Return category_id and completed gross margin after reversing both returned revenue and returned unit cost.

## M3 · Mastery: Complex analytical patterns

Prerequisite: Advanced windows, CTEs and reconciliation.

Use a calendar spine and correct partition keys. Conditional aggregation builds comparable measures; recursive CTEs traverse hierarchies. Use explicit tie rules and test alternative datasets rather than hard-coding known answers.

### Build reliable query stages

Break a capstone into eligibility, grain, metric calculations and final ordering. Check totals at each step. For conditional aggregation, include zero-valued groups and use NULLIF for zero denominators.

### Advanced patterns

Self-join line pairs using a strict product-ID inequality to avoid mirrored pairs. Recursive CTEs traverse a hierarchy from a defined anchor; real hierarchies may contain cycles and require cycle protection.

### Gaps and islands

Deduplicate dates, number rows within each group and subtract the row number from the date ordinal. Consecutive dates share the same offset; aggregate each island, then select its largest run.

### Validate and explain

A correct result is only the beginning. Explain query grain, cardinality, tie rules, NULL treatment and assumptions. Use EXPLAIN QUERY PLAN to inspect access paths, then measure on representative data. Indexes have storage and write costs; one small benchmark cannot prove universal performance.

Example:
```sql
SELECT COUNT(*) FROM orders WHERE status='Completed';
```

Dialect note: SQLite query plans and concurrency differ from PostgreSQL and SQL Server. Practice the principles here, then transfer them using the target engine's documentation.

- **M3-1: Year-over-year category revenue.** Return category_id, completed revenue in 2024 and 2025, and percentage change rounded to two decimals (NULL if 2024 revenue is zero). Include all categories.
- **M3-2: Product pairs.** Return the ten most frequent unordered product pairs in completed orders: smaller product_id, larger product_id and distinct order count. Sort count descending then IDs ascending.
- **M3-3: Manager descendants.** Return manager employee_id and total descendants (direct plus indirect) for employees who have descendants.
- **M3-4: Top store per month.** Return month, store_id and completed revenue for the leading store each month; break ties by ascending store_id.
- **M3-5: Consecutive active days.** For each store return store_id and longest run of consecutive calendar days with completed orders.
- **M3-6: Capstone: customer value and payment exposure.** Return customer_id, completed order count, completed revenue, settled payments on those orders and revenue minus settled payments for the 20 highest-revenue completed buyers. Break ties by customer_id; order by revenue descending then customer_id.
