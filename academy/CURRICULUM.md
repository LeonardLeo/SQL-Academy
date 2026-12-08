# SQL Academy curriculum

Start at Beginner and move through the four levels. Each lesson introduces a concept, shows how it connects to earlier and later work, gives an example, and provides assessed practice. Use the application for feedback.

## B1 · Beginner: Reading tables

**Prerequisite:** No prior SQL experience

### In the simplest terms

A table is like a spreadsheet with rules. Each row is a thing and each column is one fact about it.

### How it connects

This is the foundation for every later lesson. Selecting columns is different from filtering rows; joins later add columns from related tables.

Rows represent records; columns describe their attributes. SELECT projects columns, WHERE filters rows, and ORDER BY makes output deterministic. NULL is missing, not zero.

### What a table represents

Start by identifying the key and what one row means. products has one row per product, not one row per sale. SELECT * is useful for inspection, but named columns make the result easier to understand and protect it from unexpected schema changes.

### Filter, project, sort

WHERE decides which rows survive. SELECT decides which columns appear. ORDER BY controls presentation; without it the database may return rows in any order. LIMIT without a deterministic sort is not a reliable top-N calculation.

### Missing values

NULL is an unknown value. Both NULL = NULL and NULL <> NULL evaluate to unknown; use IS NULL and IS NOT NULL. A zero stock level is a known quantity and has different meaning from missing stock.

### Worked example

```sql
SELECT product_id, name FROM products ORDER BY product_id LIMIT 3;
```

**Start with the grain:** Identify the table and one output row before writing the query. Inspect the example's FROM and any JOIN clauses.

**Build the example in stages:** Run the example unchanged, then remove the final filter, aggregation or ranking where applicable. Compare the row counts and explain what changed.

**Check the result:** Explain which rows should be included, how missing values behave, and whether order matters. Use the hints only after an independent attempt.

**Dialect note:** SQL Server uses TOP or OFFSET/FETCH instead of SQLite LIMIT.

- **B1-1: List products.** Return product_id, name and list_price_cents for all products.
- **B1-2: Active catalogue.** Return product_id and name for active products.
- **B1-3: Price range.** Return product_id and list_price_cents for products priced from 10,000 to 20,000 cents inclusive.
- **B1-4: Missing region.** Return customer_id and name of customers without a region.
- **B1-5: Top ten prices.** Return product_id and list_price_cents for the ten highest-priced products. Break ties by ascending product_id.
- **B1-6: Unique channels.** Return the distinct order channels, alphabetically.

## B2 · Beginner: Expressions and filters

**Prerequisite:** Earlier beginner lessons

### In the simplest terms

A filter asks yes-or-no questions of each row. A calculated column writes a new answer beside each row.

### How it connects

Combines B1 selection with conditions. CASE and arithmetic later appear inside aggregates and financial metrics.

Boolean conditions combine with AND and OR; parentheses matter. CASE creates derived categories. Integer cents avoid currency rounding in this dataset.

### Logical expressions

AND binds more tightly than OR. Put parentheses around a group of alternatives. BETWEEN is inclusive on both sides, while a half-open date range (>= start and < next period) works reliably for dates and timestamps.

### Calculated columns

Arithmetic acts on each selected row. Multiplication precedes addition; use parentheses where the calculation is not obvious. Integer division in SQLite truncates, so use 100.0 instead of 100 for fractional ratios.

### Conditional expressions

CASE evaluates conditions in order and returns the first matching branch. COALESCE supplies a fallback but does not change the underlying stored data. Avoid replacing missing values with zero unless the business definition warrants it.

### Worked example

```sql
SELECT name, CASE WHEN active=1 THEN 'Live' ELSE 'Retired' END AS state FROM products LIMIT 3;
```

**Start with the grain:** Identify the table and one output row before writing the query. Inspect the example's FROM and any JOIN clauses.

**Build the example in stages:** Run the example unchanged, then remove the final filter, aggregation or ranking where applicable. Compare the row counts and explain what changed.

**Check the result:** Explain which rows should be included, how missing values behave, and whether order matters. Use the hints only after an independent attempt.

**Dialect note:** SQL Server has different date functions and does not accept SQLite's date() modifiers.

- **B2-1: Customer segments.** Return customer_id and segment for Business or Education customers.
- **B2-2: January orders.** Return order_id and ordered_on for orders in January 2025.
- **B2-3: Discounted lines.** Return line_id and discount_pct for lines with at least 10 percent discount and quantity greater than 1.
- **B2-4: Gross line amount.** For line IDs 1–50 return line_id and gross amount in cents (quantity times unit price).
- **B2-5: Inventory flags.** Return store_id, product_id and 'Low' when stock <= reorder_point, otherwise 'OK'.
- **B2-6: Missing shipment labels.** For orders 1–100 return order_id and shipping_method, replacing NULL with 'Not applicable'.

## B3 · Beginner: Aggregation

**Prerequisite:** Earlier beginner lessons

### In the simplest terms

Put similar records in piles, then count or total each pile.

### How it connects

B1 reads individual rows; B3 changes the grain to groups. I2 business measures rely on choosing the right pile.

COUNT(*) counts rows, COUNT(column) ignores NULL, and SUM adds values. GROUP BY changes the grain. HAVING filters grouped results.

### The grain of an aggregation

One output row per group is a new grain. A category total has one row per category, not per product. Include every nonaggregated selected column in the grouping; SQLite sometimes accepts ambiguous bare columns that stricter engines reject.

### Counting correctly

COUNT(*) counts result rows; COUNT(region_id) ignores NULL; COUNT(DISTINCT customer_id) counts distinct non-null IDs. SUM on an empty set returns NULL. Decide whether zero is the correct representation for a missing group.

### WHERE versus HAVING

WHERE filters input records before grouping. HAVING filters the result of GROUP BY. To find stores with at least 300 completed orders, restrict completed orders first and filter COUNT(*) afterward.

### Worked example

```sql
SELECT channel, COUNT(*) AS orders FROM orders GROUP BY channel;
```

**Start with the grain:** Identify the table and one output row before writing the query. Inspect the example's FROM and any JOIN clauses.

**Build the example in stages:** Run the example unchanged, then remove the final filter, aggregation or ranking where applicable. Compare the row counts and explain what changed.

**Check the result:** Explain which rows should be included, how missing values behave, and whether order matters. Use the hints only after an independent attempt.

**Dialect note:** Do not rely on SQLite's permissive treatment of nonaggregated columns; PostgreSQL and SQL Server are stricter.

- **B3-1: Customer count.** Return the number of customers.
- **B3-2: Product stock total.** Return total stock across all stores and products.
- **B3-3: Customers by segment.** Return segment and customer count.
- **B3-4: Average catalogue price.** Return category_id and average list price in cents rounded to two decimal places.
- **B3-5: Busy stores.** Return store_id and number of completed orders for stores with at least 300 completed orders.
- **B3-6: Null-aware count.** Return total customer count, count with a region and count without a region, in that order.

## B4 · Beginner: Text, aliases and readable results

**Prerequisite:** Earlier beginner lessons

### In the simplest terms

Think of text functions as stationery tools: a ruler to measure, scissors to cut, and a label maker to rename. They change what you see, not the stored record.

### How it connects

After selecting columns in B1, learn to shape those columns. The derived labels here become grouping keys in B7 and join keys in I7. Never transform a key casually: two different source strings can become the same transformed value.

UPPER and LOWER change case; LENGTH counts characters; SUBSTR extracts a portion. LIKE matches a pattern, where % means zero or more characters and _ means one character. Use aliases to communicate what a calculation means. SQLite concatenates with ||; SQL Server typically uses CONCAT or +.

### Concept and mechanics

UPPER and LOWER change case; LENGTH counts characters; SUBSTR extracts a portion. LIKE matches a pattern, where % means zero or more characters and _ means one character. Use aliases to communicate what a calculation means. SQLite concatenates with ||; SQL Server typically uses CONCAT or +.

### How this connects

After selecting columns in B1, learn to shape those columns. The derived labels here become grouping keys in B7 and join keys in I7. Never transform a key casually: two different source strings can become the same transformed value.

### Practical interpretation

Think of text functions as stationery tools: a ruler to measure, scissors to cut, and a label maker to rename. They change what you see, not the stored record. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT product_id, UPPER(name) AS product_label FROM products ORDER BY product_id LIMIT 5
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** SQLite uses LIMIT, strftime, julianday and ||. PostgreSQL and SQL Server have different date/text functions. See the engine comparison workbook.

- **B4-1: Uppercase suppliers.** Return supplier_id and uppercase supplier name for all suppliers.
- **B4-2: Supplier name length.** Return supplier_id and name length.
- **B4-3: Product code suffix.** Return product_id and last three characters of product name.
- **B4-4: Delivery ticket labels.** Return ticket_id and topic for tickets 1–100 whose topic begins with D.
- **B4-5: Customer display labels.** Return customer_id and name joined with segment using the separator ' / ' for customer IDs 1–50.
- **B4-6: Campaign channels.** Return distinct campaign channels in lowercase, sorted alphabetically.
- **B4-7: First word in product name.** Return product_id and the text before the first space in name.
- **B4-8: Explicit result labels.** For products 1–10 return product_id and list price as decimal currency units rounded to two decimals.

## B5 · Beginner: Dates and calendar boundaries

**Prerequisite:** Earlier beginner lessons

### In the simplest terms

A date filter is like a doorway: start at the beginning of the first day and stop before the first day of the next period.

### How it connects

B2 introduced comparisons. Dates apply the same idea to time. B5 supplies the date keys used by A2 calendar spines and M1 cohort calculations. A month is not always 30 days.

Dates are ISO strings in this dataset. Extract year or month with strftime, calculate elapsed days with julianday, and use date modifiers for relative calendar boundaries. Always distinguish order, shipment, delivery and return dates.

### Concept and mechanics

Dates are ISO strings in this dataset. Extract year or month with strftime, calculate elapsed days with julianday, and use date modifiers for relative calendar boundaries. Always distinguish order, shipment, delivery and return dates.

### How this connects

B2 introduced comparisons. Dates apply the same idea to time. B5 supplies the date keys used by A2 calendar spines and M1 cohort calculations. A month is not always 30 days.

### Practical interpretation

A date filter is like a doorway: start at the beginning of the first day and stop before the first day of the next period. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT ordered_on, STRFTIME('%Y-%m',ordered_on) AS month FROM orders ORDER BY order_id LIMIT 5
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** SQLite uses LIMIT, strftime, julianday and ||. PostgreSQL and SQL Server have different date/text functions. See the engine comparison workbook.

- **B5-1: 2024 campaigns.** Return campaign_id and start_on for campaigns starting in 2024.
- **B5-2: Expected purchase month.** For purchase orders 1–100 return po_id and expected month YYYY-MM.
- **B5-3: Campaign duration.** Return campaign_id and inclusive campaign duration in days.
- **B5-4: Tickets opened on weekends.** Return ticket_id and opened_on for tickets opened on Saturday or Sunday.
- **B5-5: Calendar quarters.** Return year, quarter and number of calendar days.
- **B5-6: February 2024 calendar.** Return every day in February 2024, ordered chronologically.
- **B5-7: Purchase orders late on arrival.** Return po_id and received_on for received orders arriving after expected_on.
- **B5-8: Resolved ticket days.** For closed tickets 1–100 return ticket_id and elapsed whole days to closure.

## B6 · Beginner: Boolean logic and missing values

**Prerequisite:** Earlier beginner lessons

### In the simplest terms

A missing rating is an unanswered question, not a bad rating. Ask whether a value exists before comparing it.

### How it connects

Build on B2 expressions and B3 counting. This prepares left joins and denominator calculations: missing records, unknown values and zero totals require different decisions.

Use IS NULL, IS NOT NULL, CASE, COALESCE and NULLIF. AND is evaluated before OR; parentheses express intent. COUNT ignores NULL only when given a column.

### Concept and mechanics

Use IS NULL, IS NOT NULL, CASE, COALESCE and NULLIF. AND is evaluated before OR; parentheses express intent. COUNT ignores NULL only when given a column.

### How this connects

Build on B2 expressions and B3 counting. This prepares left joins and denominator calculations: missing records, unknown values and zero totals require different decisions.

### Practical interpretation

A missing rating is an unanswered question, not a bad rating. Ask whether a value exists before comparing it. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT ticket_id, COALESCE(satisfaction,-1) AS rating_or_unknown FROM support_tickets ORDER BY ticket_id LIMIT 5
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** SQLite uses LIMIT, strftime, julianday and ||. PostgreSQL and SQL Server have different date/text functions. See the engine comparison workbook.

- **B6-1: Unrated closed tickets.** Return ticket_id for closed tickets without satisfaction ratings.
- **B6-2: Open high-priority tickets.** Return ticket_id and topic for open High-priority tickets.
- **B6-3: Ticket status labels.** Return ticket_id and 'Open' or 'Closed' for tickets 1–100.
- **B6-4: Anonymous sessions.** Return count of web sessions with no customer ID.
- **B6-5: Known and unknown sessions.** Return total sessions, identified sessions and anonymous sessions, in that order.
- **B6-6: Response flags.** Return campaign_id and customer_id for contacts who responded in campaigns 1 or 2.
- **B6-7: Ticket topic and priority.** Return ticket_id for High priority tickets about Delivery or Payment.
- **B6-8: Safe stock ratio.** For store 1 return product_id and stock divided by reorder point, rounded to two decimals; use NULL if reorder point is zero.

## B7 · Beginner: Summary tables and conditional totals

**Prerequisite:** Earlier beginner lessons

### In the simplest terms

Sorting receipts into piles and counting each pile is GROUP BY. Counting only red receipts within every pile is conditional aggregation.

### How it connects

Combine B3 grouping, B5 dates and B6 conditions. This leads directly to multi-measure business reports in I2 and M2; remember that counting records is different from summing quantities.

One row per group. Use CASE within SUM for conditional counts and quantities; AVG ignores missing values. HAVING applies after aggregation.

### Concept and mechanics

One row per group. Use CASE within SUM for conditional counts and quantities; AVG ignores missing values. HAVING applies after aggregation.

### How this connects

Combine B3 grouping, B5 dates and B6 conditions. This leads directly to multi-measure business reports in I2 and M2; remember that counting records is different from summing quantities.

### Practical interpretation

Sorting receipts into piles and counting each pile is GROUP BY. Counting only red receipts within every pile is conditional aggregation. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT priority,COUNT(*) AS tickets,SUM(CASE WHEN closed_on IS NULL THEN 1 ELSE 0 END) AS open_tickets FROM support_tickets GROUP BY priority
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** SQLite uses LIMIT, strftime, julianday and ||. PostgreSQL and SQL Server have different date/text functions. See the engine comparison workbook.

- **B7-1: Supplier regional counts.** Return region_id and number of suppliers.
- **B7-2: Campaign budgets by channel.** Return channel and total budget cents.
- **B7-3: Tickets by topic.** Return topic and number of tickets, ordered by count descending then topic ascending.
- **B7-4: Ratings by priority.** Return priority, number of non-null ratings and average rating rounded to two decimals.
- **B7-5: Purchase status counts.** Return status and number of purchase orders.
- **B7-6: Movement units by reason.** Return reason and sum of signed movement quantities.
- **B7-7: Responses by campaign.** Return campaign_id, contacts and respondents.
- **B7-8: Frequently reported topics.** Return topic and ticket count where count is at least 200.

## I1 · Intermediate: Relationships and joins

**Prerequisite:** Beginner lessons and safe data-change labs

### In the simplest terms

A join looks up matching information in another table. One customer can match many orders, so one original row may become several.

### How it connects

Uses B1 keys and B3 grain. A3 explains what happens when two independent one-to-many joins multiply records.

Identify the grain before joining. An inner join retains matches; LEFT JOIN keeps unmatched left rows. Joining two one-to-many tables without preaggregation can multiply rows.

### Keys and cardinality

A foreign key points to another table's key. orders has many rows for one customer. order_lines has many rows for one order. Joining a customer to orders changes the grain to orders, potentially dropping customers or multiplying their attributes.

### Preserving unmatched records

LEFT JOIN keeps the left record when no match exists, setting right columns to NULL. A filter on the right table in WHERE can accidentally turn a left join into an inner join. Move such a restriction into ON when retaining unmatched rows matters.

### Anti-joins and self-joins

NOT EXISTS checks for absence without the NULL complications of NOT IN. Self-joins use two aliases of the same table, for example employee and manager. Name aliases so each role is clear.

### Worked example

```sql
SELECT p.name,c.name AS category FROM products p JOIN categories c USING(category_id) LIMIT 3;
```

**Start with the grain:** Identify the table and one output row before writing the query. Inspect the example's FROM and any JOIN clauses.

**Build the example in stages:** Run the example unchanged, then remove the final filter, aggregation or ranking where applicable. Compare the row counts and explain what changed.

**Check the result:** Explain which rows should be included, how missing values behave, and whether order matters. Use the hints only after an independent attempt.

**Dialect note:** RIGHT and FULL OUTER JOIN require SQLite 3.39+; this course uses portable LEFT JOIN patterns.

- **I1-1: Product categories.** Return product_id, product name and category name for every product.
- **I1-2: All customer regions.** Return customer_id and region name, including customers without a region.
- **I1-3: Orders and employees.** Return order_id and employee name for orders 1–100, including online orders without an employee.
- **I1-4: Unpurchased products.** Return product_id and name of products never present in any order line.
- **I1-5: Customers without orders.** Return customer_id for customers who never placed an order.
- **I1-6: Manager relationships.** Return employee_id, employee name and manager name, including the director.

## I2 · Intermediate: Business metrics

**Prerequisite:** Beginner lessons and safe data-change labs

### In the simplest terms

Count baskets for orders, count items for units, and add prices times quantities for revenue.

### How it connects

B3 aggregates and I1 joins combine here. A3 and M2 separate orders, payments and returns before calculation.

Revenue here means completed-order line value after discounts, before returns. Costs are captured at purchase. Always distinguish orders, lines, units and customers.

### Define a metric before writing SQL

Use completed orders unless told otherwise. net_cents is discounted line revenue before returns. Units, line count, order count and distinct customers are different denominators. A line with three units still belongs to one order.

### Historical values

The line price and cost describe the transaction at purchase, while the product price is a current catalogue value. Calculate historical revenue and margin from line values, not the current catalogue.

### Zero groups and averages

To retain a customer with no completed order, use a left join and put the status condition in ON. COALESCE the aggregate to zero. Average order value is SUM(order revenue) / number of orders; do not average raw lines.

### Worked example

```sql
SELECT SUM(net_cents) FROM order_values WHERE status='Completed';
```

**Start with the grain:** Identify the table and one output row before writing the query. Inspect the example's FROM and any JOIN clauses.

**Build the example in stages:** Run the example unchanged, then remove the final filter, aggregation or ranking where applicable. Compare the row counts and explain what changed.

**Check the result:** Explain which rows should be included, how missing values behave, and whether order matters. Use the hints only after an independent attempt.

**Dialect note:** Integer cents are exact here. In other engines, DECIMAL is also appropriate for monetary calculations.

- **I2-1: Completed revenue.** Return total net cents from completed orders.
- **I2-2: Revenue per customer.** Return customer_id and completed revenue, including zero for customers with none.
- **I2-3: Average order value.** Return the completed-order average net cents rounded to two decimals.
- **I2-4: Category gross margin.** Return category_id and completed net revenue minus line cost, in cents.
- **I2-5: Monthly completed orders.** Return month YYYY-MM, completed order count and distinct customer count.
- **I2-6: Return units.** Return product_id and total returned units for products with returns.

## I3 · Intermediate: Subqueries and CTEs

**Prerequisite:** Beginner lessons and safe data-change labs

### In the simplest terms

A CTE gives a temporary name to a question so you can use its answer in the next question.

### How it connects

Builds on subqueries and grouped results. A1 uses CTEs to rank already aggregated rows; M1 uses them to isolate first purchases.

A common table expression names an intermediate relation. Scalar subqueries return a single value; correlated EXISTS tests whether a matching row exists. UNION combines compatible result sets.

### Subquery shapes

A scalar subquery returns a single value, such as an average. A multirow subquery can be used with EXISTS or IN. Correlated subqueries refer to outer rows; a join or aggregation can often express the same logic.

### CTEs and set operators

A CTE is a named query scoped to a statement. It helps separate business logic into readable steps; it is not necessarily materialised. UNION removes duplicates, UNION ALL preserves them, INTERSECT returns shared rows, EXCEPT left-only rows.

### Check intermediate results

Run the CTE body independently to inspect its grain and row counts. Only then join or filter. Compare equivalent queries on a second dataset, especially where NULL or duplicate values affect set operations.

### Worked example

```sql
WITH totals AS (SELECT customer_id,SUM(net_cents) AS revenue FROM order_values WHERE status='Completed' GROUP BY customer_id) SELECT COUNT(*) FROM totals;
```

**Start with the grain:** Identify the table and one output row before writing the query. Inspect the example's FROM and any JOIN clauses.

**Build the example in stages:** Run the example unchanged, then remove the final filter, aggregation or ranking where applicable. Compare the row counts and explain what changed.

**Check the result:** Explain which rows should be included, how missing values behave, and whether order matters. Use the hints only after an independent attempt.

**Dialect note:** SQL Server requires a preceding statement to be terminated before WITH; SQLite accepts a standalone WITH query.

- **I3-1: Above-average price.** Return product_id and list_price_cents above the catalogue average.
- **I3-2: Repeat completed buyers.** Return customer_id and count for customers with at least three completed orders.
- **I3-3: Customers with completed orders in both years.** Return customer_id for customers with completed orders in both 2024 and 2025.
- **I3-4: 2024 but not 2025 buyers.** Return customer_id for completed buyers in 2024 with no completed order in 2025.
- **I3-5: High value orders.** Return order_id and net_cents for completed orders above the average completed order value.
- **I3-6: Regional sales.** Return store region_id and total completed order revenue.

## I4 · Intermediate: Procurement and many-to-many joins

**Prerequisite:** Beginner modules and earlier intermediate joins

### In the simplest terms

A supplier can sell many products, and a product can have many suppliers. The linking table is the address book that connects them.

### How it connects

Build on I1 cardinality. Procurement introduces bridge tables and order headers/lines. In M4 you will measure supplier performance without counting the same order repeatedly.

A bridge has one row per valid pair. Join on both columns where the relationship has a composite key. Aggregate line costs before combining them with order-level measures.

### Concept and mechanics

A bridge has one row per valid pair. Join on both columns where the relationship has a composite key. Aggregate line costs before combining them with order-level measures.

### How this connects

Build on I1 cardinality. Procurement introduces bridge tables and order headers/lines. In M4 you will measure supplier performance without counting the same order repeatedly.

### Practical interpretation

A supplier can sell many products, and a product can have many suppliers. The linking table is the address book that connects them. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT sp.product_id,s.name,sp.wholesale_cents FROM supplier_products sp JOIN suppliers s USING(supplier_id) WHERE sp.product_id=1
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** The SQLite lesson uses SQLite date functions and Boolean arithmetic. PostgreSQL and SQL Server require explicit CASE for portable conditional counts and their own date functions. See the engine comparison workbook.

- **I4-1: Supplier catalogue.** Return supplier_id, product_id and product name for supplier 1.
- **I4-2: Suppliers per product.** Return product_id and count of supplier links for all products.
- **I4-3: Supplier region labels.** Return supplier_id, supplier name and region name.
- **I4-4: Purchase order units.** Return po_id and total units per purchase order for IDs 1–100.
- **I4-5: Received procurement cost.** Return supplier_id and received line cost cents.
- **I4-6: Open purchase quantities.** Return store_id, product_id and open purchase units.
- **I4-7: Cheapest supplier offers.** Return product_id and lowest wholesale_cents.
- **I4-8: Regional procurement volume.** Return supplier region_id and count of received purchase orders.

## I5 · Intermediate: Web sessions and event data

**Prerequisite:** Beginner modules and earlier intermediate joins

### In the simplest terms

A session is a visit; events are the steps taken during that visit. Counting clicks does not tell you how many people visited.

### How it connects

The order/line distinction in I2 becomes session/event here. A7 and M5 use this grain distinction to calculate conversion and funnels without inflating counts.

One visit may contain repeat views and several events. Count distinct session IDs to describe sessions, count events for activity, and count distinct customers only for identified users.

### Concept and mechanics

One visit may contain repeat views and several events. Count distinct session IDs to describe sessions, count events for activity, and count distinct customers only for identified users.

### How this connects

The order/line distinction in I2 becomes session/event here. A7 and M5 use this grain distinction to calculate conversion and funnels without inflating counts.

### Practical interpretation

A session is a visit; events are the steps taken during that visit. Counting clicks does not tell you how many people visited. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT s.session_id,s.device,e.event_type FROM web_sessions s JOIN web_events e USING(session_id) WHERE s.session_id=1 ORDER BY e.event_no
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** The SQLite lesson uses SQLite date functions and Boolean arithmetic. PostgreSQL and SQL Server require explicit CASE for portable conditional counts and their own date functions. See the engine comparison workbook.

- **I5-1: Sessions by device.** Return device and number of sessions.
- **I5-2: Event types.** Return event_type and event count.
- **I5-3: Session event count.** Return session_id and number of events for sessions 1–100.
- **I5-4: Viewed products.** Return product_id and distinct sessions containing a Product view.
- **I5-5: Identified visitors by source.** Return source and distinct identified customers.
- **I5-6: Purchasing sessions.** Return device and count of distinct sessions containing a Purchase event.
- **I5-7: Sessions without cart.** Return number of sessions containing no Add to cart event.
- **I5-8: Event sequence.** Return event_no and event_type for session 1 in event order.

## I6 · Intermediate: Set operations and reusable query stages

**Prerequisite:** Beginner modules and earlier intermediate joins

### In the simplest terms

Imagine comparing two membership lists: UNION combines them, INTERSECT keeps shared members, and EXCEPT keeps only members of the first list.

### How it connects

I3 introduced CTEs; here set operations combine equivalent grains. M1 uses the same concepts for retention, and A3 uses them for exception checks.

Each branch of a set operation must have compatible columns. UNION removes duplicates; UNION ALL preserves them. Use a CTE to name a set before counting it.

### Concept and mechanics

Each branch of a set operation must have compatible columns. UNION removes duplicates; UNION ALL preserves them. Use a CTE to name a set before counting it.

### How this connects

I3 introduced CTEs; here set operations combine equivalent grains. M1 uses the same concepts for retention, and A3 uses them for exception checks.

### Practical interpretation

Imagine comparing two membership lists: UNION combines them, INTERSECT keeps shared members, and EXCEPT keeps only members of the first list. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT customer_id FROM orders WHERE status='Completed' INTERSECT SELECT customer_id FROM support_tickets
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** The SQLite lesson uses SQLite date functions and Boolean arithmetic. PostgreSQL and SQL Server require explicit CASE for portable conditional counts and their own date functions. See the engine comparison workbook.

- **I6-1: Customers with orders and tickets.** Return customer_id present in both orders and support tickets.
- **I6-2: Order customers without tickets.** Return customer_id present in orders but absent from support tickets.
- **I6-3: Customer engagement union.** Return distinct identified customer IDs present in orders or web sessions.
- **I6-4: Combined operational dates.** Return distinct dates on which a purchase order was placed or a ticket opened.
- **I6-5: Total operational records.** Return number of rows from combining all purchase order IDs and all ticket IDs, preserving duplicates.
- **I6-6: Customers with responses and purchases.** Return customer_id for campaign respondents who placed completed orders.
- **I6-7: Customers active across channels.** Return customer_id with at least one Online order and at least one Store order.
- **I6-8: Products stocked but never sold.** Return product_id with positive inventory anywhere and no completed sale.

## I7 · Intermediate: Data profiling and business rules

**Prerequisite:** Beginner modules and earlier intermediate joins

### In the simplest terms

Before calculating a metric, inspect the ingredients. A missing field, duplicate key or impossible date can change the answer.

### How it connects

Use keys from I1, NULL handling from B6 and grouped metrics from I2. Profiling is the foundation for A3 and the mastery quality audit.

Compare row count with distinct key count, inspect nulls, check expected domains and chronological order. A count of zero exceptions is a result, not a missing answer.

### Concept and mechanics

Compare row count with distinct key count, inspect nulls, check expected domains and chronological order. A count of zero exceptions is a result, not a missing answer.

### How this connects

Use keys from I1, NULL handling from B6 and grouped metrics from I2. Profiling is the foundation for A3 and the mastery quality audit.

### Practical interpretation

Before calculating a metric, inspect the ingredients. A missing field, duplicate key or impossible date can change the answer. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT COUNT(*) AS rows,COUNT(DISTINCT customer_id) AS distinct_keys,COUNT(region_id) AS known_regions FROM customers
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** The SQLite lesson uses SQLite date functions and Boolean arithmetic. PostgreSQL and SQL Server require explicit CASE for portable conditional counts and their own date functions. See the engine comparison workbook.

- **I7-1: Customer key profile.** Return customer row count and distinct customer_id count.
- **I7-2: Ticket date exceptions.** Return count of tickets closed before they opened.
- **I7-3: Purchase status consistency.** Return count of received purchase orders without a received date.
- **I7-4: Orphan event count.** Return count of events without a matching session.
- **I7-5: Return quantity exceptions.** Return count of returned lines where returned quantity exceeds sold quantity.
- **I7-6: Duplicate session positions.** Return count of duplicated (session_id,event_no) groups.
- **I7-7: Product price range.** Return minimum and maximum current list price in cents.
- **I7-8: Order date validity.** Return count of orders dated before customer registration.

## A1 · Advanced: Window functions

**Prerequisite:** Intermediate joins and aggregation

### In the simplest terms

Instead of reducing each pile to one number, write the pile's number beside every record. That is a window function.

### How it connects

B3 GROUP BY collapses rows. Windows preserve rows and add information; A2 uses frames across dates and M3 uses ranks after aggregation.

Windows calculate over related rows without collapsing them. PARTITION BY restarts a calculation; ORDER BY defines sequence. ROW_NUMBER selects one deterministic row; RANK retains ties. ROWS frames explicitly define running totals.

### Aggregate versus window

GROUP BY collapses rows, while window functions attach calculations to existing rows. First aggregate to the business grain (monthly totals or product revenue), then use a window on that relation.

### Ranks, ties and deterministic selection

ROW_NUMBER gives each row a distinct position, RANK leaves gaps after ties, and DENSE_RANK does not. For top three products per category use ROW_NUMBER with a stable tie-break. Do not add a tie-break to RANK if ties should share ranks.

### Frames and ordering

PARTITION BY restarts a window. ORDER BY within OVER controls its calculation, not final presentation. Specify ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW for a running row-based total, avoiding default peer-group behaviour.

### Worked example

```sql
SELECT order_id,ROW_NUMBER() OVER(PARTITION BY customer_id ORDER BY ordered_on,order_id) FROM orders LIMIT 5;
```

**Start with the grain:** Identify the table and one output row before writing the query. Inspect the example's FROM and any JOIN clauses.

**Build the example in stages:** Run the example unchanged, then remove the final filter, aggregation or ranking where applicable. Compare the row counts and explain what changed.

**Check the result:** Explain which rows should be included, how missing values behave, and whether order matters. Use the hints only after an independent attempt.

**Dialect note:** Window functions require SQLite 3.25+. QUALIFY is not supported; filter in an outer SELECT.

- **A1-1: First completed order.** Return customer_id, order_id and ordered_on for each customer's first completed order; break same-day ties by order_id.
- **A1-2: Price ranking.** Return product_id, category_id and RANK within category by descending list price.
- **A1-3: Three leading products per category.** Return category_id,product_id and revenue for the top three completed-revenue products per category, ties broken by product_id.
- **A1-4: Previous completed purchase.** For customer 1 return order_id, ordered_on and previous completed order date, including NULL for the first.
- **A1-5: Running monthly revenue.** Return month, completed revenue and cumulative completed revenue across months, in chronological order.
- **A1-6: Revenue quartiles.** Return customer_id and NTILE(4) by descending completed revenue, breaking ties by customer_id; exclude customers without completed orders.

## A2 · Advanced: Time series and missing periods

**Prerequisite:** Intermediate joins and aggregation

### In the simplest terms

Make a calendar with every day written down, even days when nobody bought anything. Then the previous six rows really are six previous days.

### How it connects

B5 date boundaries and A1 windows connect here. M1 cohorts depend on the same calendar definitions.

Calendar tables preserve dates without activity. LAG compares periods, and explicit windows define moving statistics. Date arithmetic in SQLite uses date(), strftime() and julianday().

### Calendar spine

Observed order dates omit days without activity. Build a complete set of dates from calendar and left join the daily totals. A seven-row window means seven calendar days only when every calendar day is represented.

### Period arithmetic

ISO date strings sort chronologically. strftime groups by month; julianday supports elapsed days. A monthly change is current revenue minus previous period revenue. The first period has no predecessor, so leave its change NULL.

### Observation windows

A cohort is defined by its first qualifying event. Restrict completed purchases when identifying first purchase. A cohort near the end of the dataset has less follow-up time; avoid comparing incomplete periods as if exposure were equal.

### Worked example

```sql
SELECT day FROM calendar WHERE day BETWEEN '2025-01-01' AND '2025-01-07';
```

**Start with the grain:** Identify the table and one output row before writing the query. Inspect the example's FROM and any JOIN clauses.

**Build the example in stages:** Run the example unchanged, then remove the final filter, aggregation or ranking where applicable. Compare the row counts and explain what changed.

**Check the result:** Explain which rows should be included, how missing values behave, and whether order matters. Use the hints only after an independent attempt.

**Dialect note:** SQLite date modifiers differ from SQL Server DATEADD/DATEDIFF and PostgreSQL interval expressions.

- **A2-1: Daily revenue with zero days.** Return every January 2025 calendar day and completed revenue, including zeros.
- **A2-2: Monthly change.** Return month, completed revenue and difference from preceding month's revenue; first difference NULL.
- **A2-3: Seven-day moving order count.** Return January 2025 day, completed orders and sum of the current and preceding six calendar days within January.
- **A2-4: Shipping delays.** Return shipping_method and average days from order to shipment, rounded to two decimals, for completed shipped orders.
- **A2-5: First purchase cohorts.** Return first completed purchase month and customer count.
- **A2-6: Customers active in final 90 days.** Return customer_id and completed order count from 2025-10-03 through 2025-12-31 inclusive.

## A3 · Advanced: Data quality and dimensional analysis

**Prerequisite:** Intermediate joins and aggregation

### In the simplest terms

If one order has three lines and two payments, pairing every line with every payment creates six rows. Total each side first to avoid counting money twice.

### How it connects

I1 explains join cardinality and I2 defines order revenue. M2 applies the same repair to returns, settlement and margin.

Separate measures with different grains before joining. A failed payment is not settlement; a returned unit is not necessarily an entire line. Reconciliation exposes differences rather than hiding them.

### Fan-out traps

An order with three lines and two settled payments yields six rows when the tables are joined directly. Adding line revenue on that join doubles it; adding payments triples them. Aggregate each side to order grain first.

### Denominator and numerator

Return rate is returned units divided by completed units, not count of return records divided by orders. Retain sold products with no returns. Use 100.0 for percentages and guard zero denominators.

### Reconciliation

Compare expected revenue and settlement without assuming equality. Failed payments are not settled payments; deliberately underpaid orders are present. Report the difference and investigate, rather than interpreting it as fraud or profit.

### Worked example

```sql
SELECT order_id,SUM(amount_cents) FROM payments WHERE status='Settled' GROUP BY order_id LIMIT 5;
```

**Start with the grain:** Identify the table and one output row before writing the query. Inspect the example's FROM and any JOIN clauses.

**Build the example in stages:** Run the example unchanged, then remove the final filter, aggregation or ranking where applicable. Compare the row counts and explain what changed.

**Check the result:** Explain which rows should be included, how missing values behave, and whether order matters. Use the hints only after an independent attempt.

**Dialect note:** GROUPING SETS, ROLLUP and CUBE are not native SQLite features. Use separate grouped queries with UNION ALL, or see the companion DuckDB OLAP repository.

- **A3-1: Settlement by order.** Return order_id, completed net revenue and settled payment cents for completed orders, including zero settlements.
- **A3-2: Settlement discrepancies.** Return completed order_id and revenue minus settled payments where the difference is nonzero.
- **A3-3: Return rate by product.** Return product_id, completed units, returned units and returned percentage rounded to two decimals; only products with completed sales.
- **A3-4: Inventory shortfalls.** Return store_id and sum of positive reorder shortfalls (reorder_point minus stock, floored at zero). Include all stores.
- **A3-5: Customer region and store region.** Return customer region_id and store region_id plus completed order count, including unknown customer regions.
- **A3-6: Employee hierarchy.** Return employee_id and depth from director (director depth 0).

## A4 · Advanced: Window frames, ranks and distributions

**Prerequisite:** Previous levels and earlier advanced modules

### In the simplest terms

Imagine looking at a row through a moving window. The row stays on the page, but its calculation can see neighbouring rows or the whole group.

### How it connects

A1 introduced windows. Here explicitly choose frames, rank methods and partitions. M1 uses distributions and M7 uses windows to diagnose temporal patterns.

ROW_NUMBER, RANK and DENSE_RANK differ on ties. ROWS counts positions; RANGE groups peers. FIRST_VALUE and LAST_VALUE depend on frame boundaries. LEAD and LAG retrieve neighbouring values.

### Concept and mechanics

ROW_NUMBER, RANK and DENSE_RANK differ on ties. ROWS counts positions; RANGE groups peers. FIRST_VALUE and LAST_VALUE depend on frame boundaries. LEAD and LAG retrieve neighbouring values.

### How this connects

A1 introduced windows. Here explicitly choose frames, rank methods and partitions. M1 uses distributions and M7 uses windows to diagnose temporal patterns.

### Practical interpretation

Imagine looking at a row through a moving window. The row stays on the page, but its calculation can see neighbouring rows or the whole group. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT product_id,category_id,list_price_cents,DENSE_RANK() OVER(PARTITION BY category_id ORDER BY list_price_cents DESC) FROM products
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** The SQLite lesson uses SQLite date functions and Boolean arithmetic. PostgreSQL and SQL Server require explicit CASE for portable conditional counts and their own date functions. See the engine comparison workbook.

- **A4-1: Dense price ranks.** Return product_id,category_id and dense rank by price descending within category.
- **A4-2: Category price difference.** Return product_id and list price minus category average, rounded to two decimals.
- **A4-3: Next price effective date.** Return product_id,effective_on and next effective_on or NULL.
- **A4-4: First price for each row.** Return product_id,effective_on and first recorded price for that product.
- **A4-5: Last price for each row.** Return product_id,effective_on and last recorded price for that product.
- **A4-6: Supplier cost percentile rank.** Return supplier_id,product_id and PERCENT_RANK of wholesale price ascending within product, rounded to four decimals.
- **A4-7: Largest stock per store.** Return store_id,product_id and stock of highest-stock product per store, tie broken by lowest product_id.
- **A4-8: Rolling supplier lead average.** Return supplier_id,po_id and average actual receipt days over current and previous two received POs per supplier, ordered internally by ordered_on,po_id; round to two decimals.

## A5 · Advanced: Inventory movements and time-series analysis

**Prerequisite:** Previous levels and earlier advanced modules

### In the simplest terms

A stock movement is money in or out of a wallet, except the units are products. A running balance adds signed movements in order.

### How it connects

B7 covers signed totals and A2 calendar windows. Inventory is a snapshot, not the same measure as movement history; later M4 combines procurement and demand without pretending that the snapshot reconciles to an unspecified opening balance.

Aggregate daily movements before running totals. Use a calendar spine when missing days must appear. The snapshot is independently generated; cumulative movements alone are not actual stock.

### Concept and mechanics

Aggregate daily movements before running totals. Use a calendar spine when missing days must appear. The snapshot is independently generated; cumulative movements alone are not actual stock.

### How this connects

B7 covers signed totals and A2 calendar windows. Inventory is a snapshot, not the same measure as movement history; later M4 combines procurement and demand without pretending that the snapshot reconciles to an unspecified opening balance.

### Practical interpretation

A stock movement is money in or out of a wallet, except the units are products. A running balance adds signed movements in order. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT moved_on,SUM(delta) FROM stock_movements WHERE store_id=1 AND product_id=1 GROUP BY moved_on ORDER BY moved_on
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** The SQLite lesson uses SQLite date functions and Boolean arithmetic. PostgreSQL and SQL Server require explicit CASE for portable conditional counts and their own date functions. See the engine comparison workbook.

- **A5-1: Movement by store and month.** Return store_id,month YYYY-MM and net signed movements.
- **A5-2: Stock movement components.** Return store_id, received units, sold units as positive values, and signed adjustments.
- **A5-3: Daily movement spine.** Return every day in January 2025 and net movements for store 1, including zeros.
- **A5-4: Running net movements.** Return movement day and cumulative signed movements for store 1, product 1 over observed days.
- **A5-5: Peak sale movement month.** Return month and positive sold units for the highest sold-unit month; earliest month breaks ties.
- **A5-6: Months above preceding month.** Return month and sold units where sold units exceed the preceding observed month's.
- **A5-7: Reorder exposure by category.** Return category_id, number of stock combinations at or below reorder point, and total stock across all combinations.
- **A5-8: Movement volatility.** Return store_id and maximum absolute daily net movement over observed days.

## A6 · Advanced: Service and fulfilment metrics

**Prerequisite:** Previous levels and earlier advanced modules

### In the simplest terms

A clock starts when a ticket opens and stops when it closes. Open tickets have no end yet; averaging them as zero would make service look better than it is.

### How it connects

B5 dates and I1 left joins support service analysis. A3 denominator discipline applies to SLA rates; M6 later links event timestamps and exceptions across operational facts.

Closed-ticket duration excludes open tickets. Rates specify the eligible population. Shipment events are separate from order status; delivered orders are not assumed to include all dispatched orders.

### Concept and mechanics

Closed-ticket duration excludes open tickets. Rates specify the eligible population. Shipment events are separate from order status; delivered orders are not assumed to include all dispatched orders.

### How this connects

B5 dates and I1 left joins support service analysis. A3 denominator discipline applies to SLA rates; M6 later links event timestamps and exceptions across operational facts.

### Practical interpretation

A clock starts when a ticket opens and stops when it closes. Open tickets have no end yet; averaging them as zero would make service look better than it is. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT topic,COUNT(*) AS tickets,COUNT(closed_on) AS closed FROM support_tickets GROUP BY topic
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** The SQLite lesson uses SQLite date functions and Boolean arithmetic. PostgreSQL and SQL Server require explicit CASE for portable conditional counts and their own date functions. See the engine comparison workbook.

- **A6-1: Closure rate.** Return topic,total tickets,closed tickets and closed percentage rounded to two decimals.
- **A6-2: Three-day SLA.** Return priority,closed tickets and closed within three days, inclusive.
- **A6-3: Median service duration.** Return median elapsed days for closed tickets.
- **A6-4: Last ticket per customer.** Return customer_id,ticket_id,opened_on for most recent ticket, tie broken by largest ticket_id.
- **A6-5: Dispatched but not delivered.** Return count of orders with Dispatch event but no Delivery event.
- **A6-6: Transit days.** Return order_id and days from dispatch to delivery for delivered orders.
- **A6-7: Store fulfilment averages.** Return store_id and average transit days rounded to two decimals for delivered orders.
- **A6-8: Open-ticket ageing.** Return priority and number of tickets opened by 2025-12-31 and not closed by that date.

## A7 · Advanced: Marketing and funnel measurement

**Prerequisite:** Previous levels and earlier advanced modules

### In the simplest terms

A funnel counts visits that reach each stage, not every repeated click. Each stage should have the same population definition.

### How it connects

I5 event grain and A3 independent aggregation become session flags. A7 prepares M5 multi-stage analysis; campaign response is separate from actual purchase attribution.

Build one row per session using conditional MAX. Use real-valued division and explicit denominator. A Purchase event is a synthetic web event, not a joined retail transaction.

### Concept and mechanics

Build one row per session using conditional MAX. Use real-valued division and explicit denominator. A Purchase event is a synthetic web event, not a joined retail transaction.

### How this connects

I5 event grain and A3 independent aggregation become session flags. A7 prepares M5 multi-stage analysis; campaign response is separate from actual purchase attribution.

### Practical interpretation

A funnel counts visits that reach each stage, not every repeated click. Each stage should have the same population definition. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
WITH f AS (SELECT session_id,MAX(event_type='Purchase') bought FROM web_events GROUP BY session_id) SELECT SUM(bought),COUNT(*) FROM f
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** The SQLite lesson uses SQLite date functions and Boolean arithmetic. PostgreSQL and SQL Server require explicit CASE for portable conditional counts and their own date functions. See the engine comparison workbook.

- **A7-1: Session conversion.** Return number of sessions and sessions with a Purchase event.
- **A7-2: Device funnel.** Return device,sessions,cart sessions and purchase sessions.
- **A7-3: Source conversion rate.** Return source and percent of sessions purchasing, rounded to two decimals.
- **A7-4: Checkout abandonment.** Return count of sessions reaching Checkout but not Purchase.
- **A7-5: Campaign response percentages.** Return campaign_id,contacts,respondents and response percentage rounded to two decimals.
- **A7-6: Cost per response.** Return campaign_id and budget cents per response rounded to two decimals (NULL if no responses).
- **A7-7: Best response campaign per channel.** Return channel,campaign_id and response rate as a fraction rounded to four decimals; tie break by campaign_id.
- **A7-8: Multiple product-view sessions.** Return count of sessions with more than one Product view event.

## M1 · Mastery: Cohorts and customer behaviour

**Prerequisite:** Advanced windows, CTEs and reconciliation

### In the simplest terms

Group customers by the month they first bought something, then see who comes back. Compare people who had the same opportunity to return.

### How it connects

A2 covers dates and A1 covers first/previous rows. Use I3 CTEs to identify first purchase and group repeated activity.

Mastery exercises combine several grains and time definitions. Explicitly define eligibility, denominators and observation windows. Censored cohorts need care; the examples describe observed activity only.

### Cohort eligibility

Find the first completed purchase per customer. A monthly cohort activity matrix counts unique customers per cohort and activity month. Use a cohort size as denominator and exclude the final month when measuring next-month retention.

### Distribution rather than average alone

Median uses the middle ordered row or the two middle rows. With ties, use a stable order. Percentiles and quartiles describe distribution, not necessarily business segments with equal revenue.

### Behaviour over time

LAG within customer gives the preceding purchase; differences between dates give gaps. A 90-day reactivation rule is an illustrative definition. It excludes first purchases and does not identify intent or causal drivers.

### Worked example

```sql
WITH firsts AS (SELECT customer_id,MIN(ordered_on) first_day FROM orders WHERE status='Completed' GROUP BY customer_id) SELECT * FROM firsts LIMIT 5;
```

**Start with the grain:** Identify the table and one output row before writing the query. Inspect the example's FROM and any JOIN clauses.

**Build the example in stages:** Run the example unchanged, then remove the final filter, aggregation or ranking where applicable. Compare the row counts and explain what changed.

**Check the result:** Explain which rows should be included, how missing values behave, and whether order matters. Use the hints only after an independent attempt.

**Dialect note:** SQLite has no built-in PERCENTILE_CONT in standard builds; the median exercise uses portable window positions.

- **M1-1: Cohort activity matrix.** Return first completed purchase month, activity month and distinct active customers for every observed cohort/month pair.
- **M1-2: Next-month retention.** For cohorts before December 2025 return cohort month, cohort size and number of customers with a completed order in the immediately following calendar month.
- **M1-3: Repeat rate by segment.** Return segment, completed buyers, repeat buyers (two or more completed orders) and repeat percentage rounded to two decimals.
- **M1-4: Median completed order value.** Return median completed order net cents, including the mean of the middle two when count is even.
- **M1-5: Purchase gaps.** Return customer_id and maximum gap in days between consecutive completed orders for customers with at least two completed orders.
- **M1-6: Reactivation.** Return customer_id and count of completed purchases preceded by a gap of at least 90 days; exclude customers with no such purchase.

## M2 · Mastery: Multi-grain financial analysis

**Prerequisite:** Advanced windows, CTEs and reconciliation

### In the simplest terms

A sale, a payment and a return are three different records of events. Reconcile their totals; don't pretend they are the same amount.

### How it connects

A3 fan-out and I2 metric definitions are prerequisites. M4 applies this same grain discipline to procurement.

Revenue, settlement, returns and margin are distinct measures. Returns use the original discounted unit price; this generated dataset has exact whole-cent discounted unit prices. Avoid fan-out and state what the metric excludes.

### Separate financial facts

An order may have several lines, several payments and some returned units. Line revenue is before returns and excludes tax and shipping. Payments measure settlement, not recognised revenue. Always write down which dates and status filters apply.

### Return attribution

Returned value uses original discounted unit price. Assigning returns to original sale month differs from a return-date cash or accounting report. The exercises explicitly use sale-month attribution.

### Shares, cumulative sums and margin

A store share uses store revenue as denominator; concentration uses total completed revenue. Gross margin after returns reverses the returned revenue and cost under the exercise's simplified inventory assumptions. It is not an accounting standard.

### Worked example

```sql
SELECT SUM(net_cents),SUM(cost_total_cents) FROM line_values;
```

**Start with the grain:** Identify the table and one output row before writing the query. Inspect the example's FROM and any JOIN clauses.

**Build the example in stages:** Run the example unchanged, then remove the final filter, aggregation or ranking where applicable. Compare the row counts and explain what changed.

**Check the result:** Explain which rows should be included, how missing values behave, and whether order matters. Use the hints only after an independent attempt.

**Dialect note:** SQL Server and PostgreSQL support DECIMAL types; this SQLite dataset uses whole cents with exact discount arithmetic.

- **M2-1: Net revenue after returns.** Return completed revenue, returned value at original discounted price and revenue after returns, in cents.
- **M2-2: Store settlement reconciliation.** Return store_id, completed revenue, settled payments on completed orders and revenue minus payments.
- **M2-3: Monthly return-adjusted revenue by sale month.** Return sale month, completed revenue and revenue minus returns attributed to original sale month (not return date).
- **M2-4: Concentration by customer.** Return customer_id, completed revenue and cumulative percentage of total completed revenue in descending revenue order with customer_id tie-break, rounded to two decimals.
- **M2-5: Category share within store.** Return store_id,category_id, completed revenue and percentage of that store's revenue rounded to two decimals.
- **M2-6: Gross margin after returns.** Return category_id and completed gross margin after reversing both returned revenue and returned unit cost.

## M3 · Mastery: Complex analytical patterns

**Prerequisite:** Advanced windows, CTEs and reconciliation

### In the simplest terms

Break a hard question into smaller questions. Write each answer down, check it, then use it in the next step.

### How it connects

Combines CTEs, windows, self-joins and date arithmetic. M7 turns those tools into independent validation and quality checks.

Use a calendar spine and correct partition keys. Conditional aggregation builds comparable measures; recursive CTEs traverse hierarchies. Use explicit tie rules and test alternative datasets rather than hard-coding known answers.

### Build reliable query stages

Break a capstone into eligibility, grain, metric calculations and final ordering. Check totals at each step. For conditional aggregation, include zero-valued groups and use NULLIF for zero denominators.

### Advanced patterns

Self-join line pairs using a strict product-ID inequality to avoid mirrored pairs. Recursive CTEs traverse a hierarchy from a defined anchor; real hierarchies may contain cycles and require cycle protection.

### Gaps and islands

Deduplicate dates, number rows within each group and subtract the row number from the date ordinal. Consecutive dates share the same offset; aggregate each island, then select its largest run.

### Validate and explain

A correct result is only the beginning. Explain query grain, cardinality, tie rules, NULL treatment and assumptions. Use EXPLAIN QUERY PLAN to inspect access paths, then measure on representative data. Indexes have storage and write costs; one small benchmark cannot prove universal performance.

### Worked example

```sql
SELECT COUNT(*) FROM orders WHERE status='Completed';
```

**Start with the grain:** Identify the table and one output row before writing the query. Inspect the example's FROM and any JOIN clauses.

**Build the example in stages:** Run the example unchanged, then remove the final filter, aggregation or ranking where applicable. Compare the row counts and explain what changed.

**Check the result:** Explain which rows should be included, how missing values behave, and whether order matters. Use the hints only after an independent attempt.

**Dialect note:** SQLite query plans and concurrency differ from PostgreSQL and SQL Server. Practice the principles here, then transfer them using the target engine's documentation.

- **M3-1: Year-over-year category revenue.** Return category_id, completed revenue in 2024 and 2025, and percentage change rounded to two decimals (NULL if 2024 revenue is zero). Include all categories.
- **M3-2: Product pairs.** Return the ten most frequent unordered product pairs in completed orders: smaller product_id, larger product_id and distinct order count. Sort count descending then IDs ascending.
- **M3-3: Manager descendants.** Return manager employee_id and total descendants (direct plus indirect) for employees who have descendants.
- **M3-4: Top store per month.** Return month, store_id and completed revenue for the leading store each month; break ties by ascending store_id.
- **M3-5: Consecutive active days.** For each store return store_id and longest run of consecutive calendar days with completed orders.
- **M3-6: Capstone: customer value and payment exposure.** Return customer_id, completed order count, completed revenue, settled payments on those orders and revenue minus settled payments for the 20 highest-revenue completed buyers. Break ties by customer_id; order by revenue descending then customer_id.

## M4 · Mastery: Supplier reliability and stock planning

**Prerequisite:** Previous levels and earlier mastery modules

### In the simplest terms

Before buying more stock, ask three separate questions: what is on the shelf, what is already on order, and how quickly do suppliers deliver?

### How it connects

Connect I4 procurement, A5 inventory and A6 delivery timing. Separate each grain before combining indicators. This is a simplified planning model, not actual replenishment advice.

Build order-level delivery KPIs, calculate weighted line costs and join open quantities to stock at the composite store/product grain. Do not infer demand forecasts from generated snapshots.

### Concept and mechanics

Build order-level delivery KPIs, calculate weighted line costs and join open quantities to stock at the composite store/product grain. Do not infer demand forecasts from generated snapshots.

### How this connects

Connect I4 procurement, A5 inventory and A6 delivery timing. Separate each grain before combining indicators. This is a simplified planning model, not actual replenishment advice.

### Practical interpretation

Before buying more stock, ask three separate questions: what is on the shelf, what is already on order, and how quickly do suppliers deliver? Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
WITH p AS (SELECT po_id,SUM(quantity) units FROM purchase_lines GROUP BY po_id) SELECT COUNT(*),SUM(units) FROM p
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** The SQLite lesson uses SQLite date functions and Boolean arithmetic. PostgreSQL and SQL Server require explicit CASE for portable conditional counts and their own date functions. See the engine comparison workbook.

- **M4-1: Supplier on-time delivery.** Return supplier_id,received order count,on-time received count and on-time percentage rounded to two decimals.
- **M4-2: Weighted procurement cost.** Return product_id,received units and quantity-weighted received unit cost rounded to two decimals.
- **M4-3: Inventory and open supply.** Return store_id,product_id,stock,open units (zero if none) and stock plus open units.
- **M4-4: Uncovered reorder shortfall.** Return store_id,product_id and remaining positive shortfall after including open units; exclude fully covered records.
- **M4-5: Supplier lead-time deviation.** Return supplier_id and average actual minus planned receipt days, rounded to two decimals, for received POs.
- **M4-6: Supplier spend concentration.** Return supplier_id,received procurement cents and cumulative share percentage in descending spend order, supplier_id tie-break, rounded to two decimals.
- **M4-7: Most reliable supplier in each region.** Return region_id,supplier_id,on-time rate as fraction rounded to four decimals; consider received POs only, tie by supplier_id.
- **M4-8: Current supplier savings scenario.** Return product_id,current cost cents,minimum wholesale cents and current cost minus minimum wholesale cents.

## M5 · Mastery: Behavioural funnels and attribution boundaries

**Prerequisite:** Previous levels and earlier mastery modules

### In the simplest terms

Following a visit through a shop is different from proving why a person bought something. Keep observed events and causal claims separate.

### How it connects

Connect I5 session/event grain, A7 session flags and M1 first-event cohorts. A funnel requires ordered stages; a campaign-contact match is not evidence that marketing caused a purchase.

Use first event positions, check sequential order, distinguish identified visitors from anonymous visits, and state the cohort window. Compare contact response rather than inventing attribution.

### Concept and mechanics

Use first event positions, check sequential order, distinguish identified visitors from anonymous visits, and state the cohort window. Compare contact response rather than inventing attribution.

### How this connects

Connect I5 session/event grain, A7 session flags and M1 first-event cohorts. A funnel requires ordered stages; a campaign-contact match is not evidence that marketing caused a purchase.

### Practical interpretation

Following a visit through a shop is different from proving why a person bought something. Keep observed events and causal claims separate. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
WITH f AS (SELECT session_id,MIN(CASE WHEN event_type='Add to cart' THEN event_no END) cart FROM web_events GROUP BY session_id) SELECT COUNT(cart) FROM f
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** The SQLite lesson uses SQLite date functions and Boolean arithmetic. PostgreSQL and SQL Server require explicit CASE for portable conditional counts and their own date functions. See the engine comparison workbook.

- **M5-1: Ordered cart-to-purchase.** Return count of sessions whose first Purchase event occurs after their first Add to cart event.
- **M5-2: Monthly device conversion.** Return month,device,sessions,purchasing sessions and purchase percentage rounded to two decimals.
- **M5-3: First identified session.** Return customer_id,session_id and started_on for first known session, tie by session_id.
- **M5-4: Repeat web visitors.** Return first session month,number of identified visitors and number with at least two sessions.
- **M5-5: First product views.** Return product_id and number of sessions whose first Product view is that product.
- **M5-6: Campaign contact repeat response.** Return customer_id,contacts and responses for customers contacted at least three times.
- **M5-7: Contacted customers with later completed orders.** Return campaign_id,distinct contacted customers and distinct contacted customers with a completed order within 30 calendar days after contact, inclusive of contact day and day 30.
- **M5-8: Channel funnel loss.** Return source,sessions,cart sessions,checkout sessions,purchase sessions and checkout-to-purchase loss count.

## M6 · Mastery: Temporal joins and service lifecycle

**Prerequisite:** Previous levels and earlier mastery modules

### In the simplest terms

A time machine for prices asks what price was recorded on the date of a sale, not what is listed today. An as-of join finds the latest valid record before that date.

### How it connects

B5 date boundaries, A4 LEAD and M2 historical facts all meet here. A temporal reference series is not the recorded transaction price; differences are informative, not necessarily errors.

Define half-open validity intervals. Prevent overlapping intervals, retain missing matches, and explain which date applies. Use separate service and fulfilment event streams when reconstructing state.

### Concept and mechanics

Define half-open validity intervals. Prevent overlapping intervals, retain missing matches, and explain which date applies. Use separate service and fulfilment event streams when reconstructing state.

### How this connects

B5 date boundaries, A4 LEAD and M2 historical facts all meet here. A temporal reference series is not the recorded transaction price; differences are informative, not necessarily errors.

### Practical interpretation

A time machine for prices asks what price was recorded on the date of a sale, not what is listed today. An as-of join finds the latest valid record before that date. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT product_id,effective_on,LEAD(effective_on) OVER(PARTITION BY product_id ORDER BY effective_on) next_on FROM price_history WHERE product_id=1
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** The SQLite lesson uses SQLite date functions and Boolean arithmetic. PostgreSQL and SQL Server require explicit CASE for portable conditional counts and their own date functions. See the engine comparison workbook.

- **M6-1: Price validity intervals.** Return product_id,effective_on,next effective_on (NULL for latest) and price_cents.
- **M6-2: As-of price on sample lines.** For order lines 1–100 return line_id and latest recorded reference price effective at or before the order date.
- **M6-3: Reference versus sold price.** Return count of lines and count of lines whose unit price differs from the as-of reference price, across all orders.
- **M6-4: Price change percentage.** Return product_id,effective_on and percentage change from previous recorded price, rounded to two decimals; first change NULL.
- **M6-5: Order-to-delivery duration.** Return order_id and days from ordered_on to Delivered event for delivered orders.
- **M6-6: Service demand after delivery.** Return number of distinct delivered orders and number with a linked ticket opened from delivery day through 14 days later inclusive.
- **M6-7: Monthly open ticket backlog.** For every 2025 month-end return month and count of tickets open at that date.
- **M6-8: Price key uniqueness audit.** Return count of duplicated product_id/effective_on groups in price history.

## M7 · Mastery: Integrity, reconciliation and robust analytical design

**Prerequisite:** Previous levels and earlier mastery modules

### In the simplest terms

Think of an audit as checking that separate ledgers tell a consistent story. Do not force them to agree; identify which rules pass and which need investigation.

### How it connects

Use I7 profiling, A3 reconciliation, M2 money measures and M6 time boundaries. Independent checks and explicit grain are the foundations of reliable production analysis.

Write exception queries and reconcile independently calculated totals. Distinguish a data-quality exception from an intentional scenario. Validate against a second seed and document assumptions.

### Concept and mechanics

Write exception queries and reconcile independently calculated totals. Distinguish a data-quality exception from an intentional scenario. Validate against a second seed and document assumptions.

### How this connects

Use I7 profiling, A3 reconciliation, M2 money measures and M6 time boundaries. Independent checks and explicit grain are the foundations of reliable production analysis.

### Practical interpretation

Think of an audit as checking that separate ledgers tell a consistent story. Do not force them to agree; identify which rules pass and which need investigation. Check the unit of analysis and use the exact definitions in each exercise.

### Worked example

```sql
SELECT COUNT(*) FROM orders o WHERE NOT EXISTS(SELECT 1 FROM order_lines l WHERE l.order_id=o.order_id)
```

**Inspect:** Read the example's FROM clause and identify the record grain. Run it to inspect the output.

**Change one operation:** Alter one filter, grouping, join or window at a time and predict the result before running it.

**Validate:** Compare the result to the underlying counts or records and test a different input seed.

**Dialect note:** The SQLite lesson uses SQLite date functions and Boolean arithmetic. PostgreSQL and SQL Server require explicit CASE for portable conditional counts and their own date functions. See the engine comparison workbook.

- **M7-1: Order grain reconciliation.** Return completed revenue independently summed from line_values and from order_values, and line total minus order total.
- **M7-2: Settlement exception summary.** Return completed order count, underpaid count, overpaid count and net payment difference (revenue minus settlement).
- **M7-3: Duplicate financial join diagnostic.** Return number of rows in the completed order-line-to-settled-payment join and number of distinct lines in that same join.
- **M7-4: Shipment chronology exceptions.** Return count of delivered events dated earlier than their linked dispatch.
- **M7-5: Supplier catalogue integrity.** Return count of purchase lines whose product is not offered by that purchase order's supplier.
- **M7-6: Campaign chronology exceptions.** Return count of campaign contacts outside the campaign's inclusive start/end dates.
- **M7-7: Negative movement verification.** Return completed sold units, positive absolute Sale movement units and difference.
- **M7-8: Session sequence integrity.** Return count of sessions whose event positions do not start at 1 or are not contiguous.
