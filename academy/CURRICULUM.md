# SQL Academy curriculum

Start with the beginner lessons if you are new to SQL. Each lesson explains a concept, shows how it relates to earlier work and gives you examples to run. Work through the small example by hand, then try the questions using the training database.

## B1: Reading tables

**Level:** Beginner

**Before you begin:** No prior SQL experience

### In the simplest terms

Imagine a spreadsheet of products. If you want just the names and prices of the expensive ones, you don't need to copy the whole sheet.

### How this connects

This is the starting point for filters, summaries and joins. Every query depends on knowing what a row in the source table represents.

### What does one row represent?

In products, one row represents a product in the catalogue. It does not represent a sale. Look at product_id, which identifies a product even when names or prices change. A primary key lets you distinguish records that otherwise look similar.

### Read, filter and sort

FROM tells the database where to look. WHERE keeps the records that meet your conditions. SELECT chooses the columns you want to see. ORDER BY sorts the result. Try selecting two columns from products before adding a price filter.

### Choosing a fixed number of rows

LIMIT 5 gives you five rows, but not necessarily the five most expensive products. Sort by list_price_cents DESC first. If two prices are equal, add product_id as a second sort key so the same data gives a consistent result.

### Worked database example

```sql
SELECT product_id, name FROM products ORDER BY product_id LIMIT 3;
```

### Trace a small example

```sql
WITH t(id,price) AS (VALUES(1,10),(2,30),(3,20)) SELECT id,price FROM t WHERE price>10 ORDER BY price DESC
```

Expected rows: `[[2,30],[3,20]]`.

Only IDs 2 and 3 survive the filter. The ORDER BY places ID 2 first even though ID 3 follows it in the input.

**Common pitfalls:** Without ORDER BY, a query has no guaranteed presentation order. NULL is a missing value, not a zero. Use IS NULL to find it.

**Other SQL engines:** SQLite and PostgreSQL use LIMIT. SQL Server uses TOP or OFFSET/FETCH.

### Practice questions

- **B1-1: List products.** Return product_id, name and list_price_cents for all products.
- **B1-2: Active catalogue.** Return product_id and name for active products.
- **B1-3: Price range.** Return product_id and list_price_cents for products priced from 10,000 to 20,000 cents inclusive.
- **B1-4: Missing region.** Return customer_id and name of customers without a region.
- **B1-5: Top ten prices.** Return product_id and list_price_cents for the ten highest-priced products. Break ties by ascending product_id.
- **B1-6: Unique channels.** Return the distinct order channels, alphabetically.

## B2: Expressions and filters

**Level:** Beginner

**Before you begin:** Earlier beginner lessons

### In the simplest terms

A filter asks a question about each row. Is the price above 1000 cents? Is the product active? Keep the rows that satisfy the question.

### How this connects

B1 showed how to read rows. Conditions now decide which rows qualify. Later we will use CASE inside totals and other business calculations.

### Combine conditions

AND requires both conditions to be true. OR requires at least one. SQL evaluates AND before OR. For active products in either category 1 or 2, write active = 1 AND (category_id = 1 OR category_id = 2). Without the brackets, inactive products in category 2 could qualify.

### Calculate a value

An expression in SELECT can multiply quantity by unit_price_cents to calculate gross sales value. It does not update the table. Use parentheses when discounts are involved. SQLite divides integers as integers, so 5 / 2 gives 2 but 5 / 2.0 gives 2.5.

### Classify with CASE

CASE checks WHEN conditions in order and stops at the first true condition. For example, label stock of zero as Out of stock before checking stock <= reorder_point. ELSE gives a fallback if no earlier condition matches.

### Worked database example

```sql
SELECT name, CASE WHEN active=1 THEN 'Live' ELSE 'Retired' END AS state FROM products LIMIT 3;
```

### Trace a small example

```sql
WITH t(stock,reorder_point) AS (VALUES(0,5),(5,5),(12,5)) SELECT stock,CASE WHEN stock<=reorder_point THEN 'Low' ELSE 'OK' END FROM t ORDER BY stock
```

Expected rows: `[[0,"Low"],[5,"Low"],[12,"OK"]]`.

Both zero and exactly five are low because the condition includes equality. Twelve falls into ELSE.

**Common pitfalls:** BETWEEN includes both ends. When mixing AND and OR, put brackets around the alternatives you want considered together.

**Other SQL engines:** CASE and basic Boolean conditions work in all three engines. SQL Server uses different date functions.

### Practice questions

- **B2-1: Customer segments.** Return customer_id and segment for Business or Education customers.
- **B2-2: January orders.** Return order_id and ordered_on for orders in January 2025.
- **B2-3: Discounted lines.** Return line_id and discount_pct for lines with at least 10 percent discount and quantity greater than 1.
- **B2-4: Gross line amount.** For line IDs 1 to 50 return line_id and gross amount in cents (quantity times unit price).
- **B2-5: Inventory flags.** Return store_id, product_id and 'Low' when stock <= reorder_point, otherwise 'OK'.
- **B2-6: Missing shipment labels.** For orders 1 to 100 return order_id and shipping_method, replacing NULL with 'Not applicable'.

## B3: Aggregation

**Level:** Beginner

**Before you begin:** Earlier beginner lessons

### In the simplest terms

Put receipts from each shop into separate piles. Count the receipts or add their amounts to get one answer for each shop.

### How this connects

The key distinction from B1 is that grouping changes what one output row means. That matters when we join tables in I1 and calculate sales figures in I2.

### One row per group

GROUP BY store_id puts all rows with the same store ID into one group. SELECT store_id, COUNT(*) FROM orders GROUP BY store_id gives one count per store. A selected column that isn't aggregated must identify the group. SQLite permits some ambiguous expressions that other engines reject.

### Choose the right count

COUNT(*) counts rows. COUNT(region_id) skips rows where the region is unknown. COUNT(DISTINCT customer_id) counts different customers once each. SUM adds quantities or amounts, while AVG divides the sum of non-null values by their count.

### Filter before or after grouping

WHERE status = 'Completed' removes unfinished orders before counting. HAVING COUNT(*) >= 300 removes stores with fewer than 300 completed orders after grouping. The two filters answer different questions.

### Worked database example

```sql
SELECT channel, COUNT(*) AS orders FROM orders GROUP BY channel;
```

### Trace a small example

```sql
WITH t(region,amount) AS (VALUES('A',10),('A',20),('B',5)) SELECT region,COUNT(*),SUM(amount) FROM t GROUP BY region HAVING COUNT(*)>=2 ORDER BY region
```

Expected rows: `[["A",2,30]]`.

Region A has two records and a total of 30. Region B has only one and is removed after aggregation.

**Common pitfalls:** SUM can return NULL when no rows qualify. Do not count order lines and call the result a count of orders.

**Other SQL engines:** Use explicit GROUP BY columns in all three engines. PostgreSQL and SQL Server reject many bare columns that SQLite accepts.

### Practice questions

- **B3-1: Customer count.** Return the number of customers.
- **B3-2: Product stock total.** Return total stock across all stores and products.
- **B3-3: Customers by segment.** Return segment and customer count.
- **B3-4: Average catalogue price.** Return category_id and average list price in cents rounded to two decimal places.
- **B3-5: Busy stores.** Return store_id and number of completed orders for stores with at least 300 completed orders.
- **B3-6: Null-aware count.** Return total customer count, count with a region and count without a region, in that order.

## B4: Text, aliases and readable results

**Level:** Beginner

**Before you begin:** Earlier beginner lessons

### In the simplest terms

If a product name ends in 01, you can pull out that suffix without changing the original name.

### How this connects

Text expressions build on B2. They also help prepare labels for grouping in B7 and inspect inconsistent text in I7.

### Case and length

UPPER and LOWER change the case of text in the result. LENGTH tells you how many characters SQLite sees. SUBSTR extracts a section, and a negative starting position counts from the end. Check the original and transformed value side by side.

### Search for a pattern

LIKE 'Cable%' finds text beginning with Cable. LIKE '%Cable%' also finds it in the middle. An underscore matches exactly one character. Pattern matching and ordinary equality are different tools.

### Give results readable names

AS gives a column a useful label. Combine names and segments with || in SQLite when you want one display label. Avoid changing a key merely to make a join succeed, because two different values can become the same after transformation.

### Worked database example

```sql
SELECT product_id, UPPER(name) AS product_label FROM products ORDER BY product_id LIMIT 5
```

### Trace a small example

```sql
WITH t(name) AS (VALUES('Cable 01'),('Lamp 02')) SELECT UPPER(name),SUBSTR(name,-2),LENGTH(name) FROM t WHERE name LIKE 'Cable%'
```

Expected rows: `[["CABLE 01","01",8]]`.

The prefix filter retains Cable 01. The suffix has two characters. The length includes the separating space.

**Common pitfalls:** A pattern with % at the start may be expensive on large tables. LEN in SQL Server can ignore trailing spaces.

**Other SQL engines:** SQLite and PostgreSQL use || for concatenation. SQL Server commonly uses CONCAT. SQL Server uses LEN instead of LENGTH.

### Practice questions

- **B4-1: Uppercase suppliers.** Return supplier_id and uppercase supplier name for all suppliers.
- **B4-2: Supplier name length.** Return supplier_id and name length.
- **B4-3: Product code suffix.** Return product_id and last three characters of product name.
- **B4-4: Delivery ticket labels.** Return ticket_id and topic for tickets 1 to 100 whose topic begins with D.
- **B4-5: Customer display labels.** Return customer_id and name joined with segment using the separator ' / ' for customer IDs 1 to 50.
- **B4-6: Campaign channels.** Return distinct campaign channels in lowercase, sorted alphabetically.
- **B4-7: First word in product name.** Return product_id and the text before the first space in name.
- **B4-8: Explicit result labels.** For products 1 to 10 return product_id and list price as decimal currency units rounded to two decimals.

## B5: Dates and calendar boundaries

**Level:** Beginner

**Before you begin:** Earlier beginner lessons

### In the simplest terms

To find February's orders, start on 1 February and stop just before 1 March. You do not need to remember whether February has 28 or 29 days.

### How this connects

Date filters use the comparisons from B2. The calendar becomes particularly useful for the moving averages in A2 and retention analysis in M1.

### Read date values

The SQLite training tables use ISO dates such as 2025-02-01. In this format, text sorting also sorts by date. STRFTIME('%Y-%m', ordered_on) gives a month label. Use the calendar table when a report needs dates even if no sale took place.

### Set boundaries

A filter of ordered_on >= '2025-01-01' AND ordered_on < '2025-02-01' includes every January date and excludes February. This convention also works for timestamps. BETWEEN includes both endpoints and can accidentally include the beginning of the next period.

### Measure elapsed time

JULIANDAY(received_on) - JULIANDAY(ordered_on) calculates elapsed days in SQLite. A missing receipt date means the duration is not yet known. Decide whether the report is about order date, shipment date or delivery date before using a time filter.

### Worked database example

```sql
SELECT ordered_on, STRFTIME('%Y-%m',ordered_on) AS month FROM orders ORDER BY order_id LIMIT 5
```

### Trace a small example

```sql
WITH t(day) AS (VALUES('2024-02-28'),('2024-02-29'),('2024-03-01')) SELECT day FROM t WHERE day>='2024-02-01' AND day<'2024-03-01' ORDER BY day
```

Expected rows: `[["2024-02-28"],["2024-02-29"]]`.

The leap day belongs to February. March 1 is outside the half-open interval.

**Common pitfalls:** A calendar month is not a fixed 30 days. Do not substitute today's date for an unknown event date without stating the reason.

**Other SQL engines:** PostgreSQL supports date subtraction and date_trunc. SQL Server uses DATEDIFF and DATEADD. See the native engine exercises.

### Practice questions

- **B5-1: 2024 campaigns.** Return campaign_id and start_on for campaigns starting in 2024.
- **B5-2: Expected purchase month.** For purchase orders 1 to 100 return po_id and expected month YYYY-MM.
- **B5-3: Campaign duration.** Return campaign_id and inclusive campaign duration in days.
- **B5-4: Tickets opened on weekends.** Return ticket_id and opened_on for tickets opened on Saturday or Sunday.
- **B5-5: Calendar quarters.** Return year, quarter and number of calendar days.
- **B5-6: February 2024 calendar.** Return every day in February 2024, ordered chronologically.
- **B5-7: Purchase orders late on arrival.** Return po_id and received_on for received orders arriving after expected_on.
- **B5-8: Resolved ticket days.** For closed tickets 1 to 100 return ticket_id and elapsed whole days to closure.

## B6: Boolean logic and missing values

**Level:** Beginner

**Before you begin:** Earlier beginner lessons

### In the simplest terms

An unrated support ticket is not a ticket rated zero. There simply is no rating to average.

### How this connects

This builds on filtering in B2 and counting in B3. Missing rows and unknown values become important when working with LEFT JOIN in I1.

### SQL has an unknown result

A comparison with NULL does not give true or false in the usual way. It gives unknown. WHERE keeps only true conditions, which is why rating <> 5 excludes missing ratings as well as fives. Use IS NULL when you want the missing records.

### Use a fallback carefully

COALESCE returns the first non-null argument. It can display 'Unknown region' without changing stored data. Replacing a missing score with zero changes the meaning of the result, so do that only when zero is the correct business value.

### Protect calculations

NULLIF(reorder_point, 0) turns a zero denominator into NULL. Divide using a decimal operand when fractions matter. COUNT(*) and COUNT(satisfaction) tell you the total number of tickets and the number with a known rating.

### Worked database example

```sql
SELECT ticket_id, COALESCE(satisfaction,-1) AS rating_or_unknown FROM support_tickets ORDER BY ticket_id LIMIT 5
```

### Trace a small example

```sql
WITH t(rating) AS (VALUES(5),(NULL),(3)) SELECT COUNT(*),COUNT(rating),AVG(rating) FROM t
```

Expected rows: `[[3,2,4]]`.

There are three records but two known ratings. The average is (5 + 3) / 2 = 4.

**Common pitfalls:** Do not write = NULL or <> NULL. Both comparisons fail to express whether a value is missing.

**Other SQL engines:** IS NULL, COALESCE and NULLIF work across SQLite, PostgreSQL and SQL Server.

### Practice questions

- **B6-1: Unrated closed tickets.** Return ticket_id for closed tickets without satisfaction ratings.
- **B6-2: Open high-priority tickets.** Return ticket_id and topic for open High-priority tickets.
- **B6-3: Ticket status labels.** Return ticket_id and 'Open' or 'Closed' for tickets 1 to 100.
- **B6-4: Anonymous sessions.** Return count of web sessions with no customer ID.
- **B6-5: Known and unknown sessions.** Return total sessions, identified sessions and anonymous sessions, in that order.
- **B6-6: Response flags.** Return campaign_id and customer_id for contacts who responded in campaigns 1 or 2.
- **B6-7: Ticket topic and priority.** Return ticket_id for High priority tickets about Delivery or Payment.
- **B6-8: Safe stock ratio.** For store 1, return product_id and stock divided by reorder point, rounded to two decimals. Return NULL when the reorder point is zero.

## B7: Summary tables and conditional totals

**Level:** Beginner

**Before you begin:** Earlier beginner lessons

### In the simplest terms

Instead of making a separate pile for open and closed tickets, keep each topic together and count both statuses within it.

### How this connects

This lesson combines GROUP BY, CASE and NULL handling. It prepares you for reports on sales, procurement and website conversion.

### Count a subset of each group

SUM(CASE WHEN closed_on IS NULL THEN 1 ELSE 0 END) counts open tickets. Add another expression for closed tickets in the same SELECT. Each output row still represents the topic or priority in GROUP BY.

### Use a consistent population

If you calculate the closure rate, the denominator should include all tickets in the chosen population. If you calculate the average rating, only known ratings should enter the denominator. The two percentages answer different questions.

### Check your report

Open and closed counts should sum to the total. SUM(delta) for stock movements includes both positive and negative changes. HAVING can remove groups below a threshold once their measures have been calculated.

### Worked database example

```sql
SELECT priority,COUNT(*) AS tickets,SUM(CASE WHEN closed_on IS NULL THEN 1 ELSE 0 END) AS open_tickets FROM support_tickets GROUP BY priority
```

### Trace a small example

```sql
WITH t(status) AS (VALUES('Open'),('Closed'),('Open')) SELECT COUNT(*),SUM(CASE WHEN status='Open' THEN 1 ELSE 0 END),SUM(CASE WHEN status='Closed' THEN 1 ELSE 0 END) FROM t
```

Expected rows: `[[3,2,1]]`.

The two conditional counts add back to three, a useful reconciliation check.

**Common pitfalls:** COUNT(condition) can count false values because false is still non-null. Use SUM(CASE WHEN condition THEN 1 ELSE 0 END) instead.

**Other SQL engines:** Conditional SUM with CASE is portable. SQLite also permits summing Boolean expressions, which is not portable to every engine.

### Practice questions

- **B7-1: Supplier regional counts.** Return region_id and number of suppliers.
- **B7-2: Campaign budgets by channel.** Return channel and total budget cents.
- **B7-3: Tickets by topic.** Return topic and number of tickets, ordered by count descending then topic ascending.
- **B7-4: Ratings by priority.** Return priority, number of non-null ratings and average rating rounded to two decimals.
- **B7-5: Purchase status counts.** Return status and number of purchase orders.
- **B7-6: Movement units by reason.** Return reason and sum of signed movement quantities.
- **B7-7: Responses by campaign.** Return campaign_id, contacts and respondents.
- **B7-8: Frequently reported topics.** Return topic and ticket count where count is at least 200.

## I1: Relationships and joins

**Level:** Intermediate

**Before you begin:** Beginner lessons and safe data-change labs

### In the simplest terms

A customer can place three orders. When you join customers to orders, that customer's name appears three times. Nothing has gone wrong, but the result is now a list of orders.

### How this connects

B1 introduced keys and B3 introduced grouping. A3 will show why joining two sets of detail records can inflate totals.

### Understand the relationship

customers.customer_id identifies a customer. orders.customer_id refers to that customer. A customer can have no orders or many orders. INNER JOIN keeps matching records, whereas LEFT JOIN also keeps the customer without an order and supplies NULL for order fields.

### Keep unmatched records

For a report of all customers with their completed-order counts, put status = 'Completed' in the ON condition. If you put it in WHERE, customers with no matching completed order disappear. COUNT(o.order_id) then gives zero for the remaining unmatched customer.

### Check for absence and self-joins

NOT EXISTS asks whether no matching record exists. It is useful for finding products never sold. Use two aliases for an employee self-join so employee and manager roles are clear. Check the result count before adding a further join.

### Worked database example

```sql
SELECT p.name,c.name AS category FROM products p JOIN categories c USING(category_id) LIMIT 3;
```

### Trace a small example

```sql
WITH c(id) AS (VALUES(1),(2)),o(id,cid) AS (VALUES(10,1),(11,1)) SELECT c.id,COUNT(o.id) FROM c LEFT JOIN o ON o.cid=c.id GROUP BY c.id ORDER BY c.id
```

Expected rows: `[[1,2],[2,0]]`.

Customer 1 has two matches. Customer 2 remains visible with zero matched order IDs.

**Common pitfalls:** A left join can return more rows than the left table. COUNT(*) counts the NULL-extended row even when there is no matching order.

**Other SQL engines:** Explicit JOIN ... ON works in all three engines. SQL Server does not support the USING shorthand.

### Practice questions

- **I1-1: Product categories.** Return product_id, product name and category name for every product.
- **I1-2: All customer regions.** Return customer_id and region name, including customers without a region.
- **I1-3: Orders and employees.** Return order_id and employee name for orders 1 to 100, including online orders without an employee.
- **I1-4: Unpurchased products.** Return product_id and name of products never present in any order line.
- **I1-5: Customers without orders.** Return customer_id for customers who never placed an order.
- **I1-6: Manager relationships.** Return employee_id, employee name and manager name, including the director.

## I2: Business metrics

**Level:** Intermediate

**Before you begin:** Beginner lessons and safe data-change labs

### In the simplest terms

One basket with five items is still one order. Count baskets for orders, add quantities for units and add discounted line values for revenue.

### How this connects

Use aggregation from B3 and relationships from I1. A3 and M2 extend these rules to settlement and returns.

### Define the measure

A completed-order revenue figure uses line_values.net_cents after discounts and before returns. Unless the exercise says otherwise, exclude cancelled and pending orders from sales measures. Count DISTINCT order_id when your source is order lines.

### Use the price at purchase

products.list_price_cents is the current catalogue price. order_lines.unit_price_cents and unit_cost_cents record values at the transaction. Historical revenue should use the line price, not a current catalogue value.

### Average order value

First calculate one total per order. Then average those totals. An order with five lines must not carry five times the weight of a single-line order. Use a LEFT JOIN for customers without completed orders when the question calls for them.

### Worked database example

```sql
SELECT SUM(net_cents) FROM order_values WHERE status='Completed';
```

### Trace a small example

```sql
WITH l(oid,amount) AS (VALUES(1,20),(1,30),(2,100)),o AS (SELECT oid,SUM(amount) total FROM l GROUP BY oid) SELECT AVG(total) FROM o
```

Expected rows: `[[75]]`.

Order 1 totals 50 and order 2 totals 100. Their average is 75, not the line average of 50.

**Common pitfalls:** Do not mix revenue with payment amounts. Split payments and failed attempts are separate from the value of a completed sale.

**Other SQL engines:** Integer cents avoid floating-point currency errors here. DECIMAL is useful in PostgreSQL and SQL Server.

### Practice questions

- **I2-1: Completed revenue.** Return total net cents from completed orders.
- **I2-2: Revenue per customer.** Return customer_id and completed revenue, including zero for customers with none.
- **I2-3: Average order value.** Return the completed-order average net cents rounded to two decimals.
- **I2-4: Category gross margin.** Return category_id and completed net revenue minus line cost, in cents.
- **I2-5: Monthly completed orders.** Return month YYYY-MM, completed order count and distinct customer count.
- **I2-6: Return units.** Return product_id and total returned units for products with returns.

## I3: Subqueries and CTEs

**Level:** Intermediate

**Before you begin:** Beginner lessons and safe data-change labs

### In the simplest terms

Suppose you need orders worth more than the average order. First work out the order totals, then the average, then filter the totals.

### How this connects

CTEs build on aggregation and joins. We use them to prepare ranked results in A1, and to find first purchases in M1.

### A query inside a query

A scalar subquery should return one value, such as AVG(total). A subquery used with EXISTS only asks whether a row exists. A correlated subquery refers to the current outer row, which can be useful for checking whether a specific customer ordered.

### Name a step with WITH

A common table expression is available to the statement that follows it. Give the expression a descriptive name such as order_totals. Run its SELECT separately before combining it with a second expression. CTEs do not necessarily create stored tables.

### Choose a set operator

UNION removes duplicate output rows. UNION ALL keeps them. INTERSECT gives shared rows and EXCEPT gives rows found only in the first input. I6 explores what each means for customer sets.

### Worked database example

```sql
WITH totals AS (SELECT customer_id,SUM(net_cents) AS revenue FROM order_values WHERE status='Completed' GROUP BY customer_id) SELECT COUNT(*) FROM totals;
```

### Trace a small example

```sql
WITH l(oid,amount) AS (VALUES(1,20),(1,30),(2,100)),totals AS (SELECT oid,SUM(amount) total FROM l GROUP BY oid) SELECT oid,total FROM totals WHERE total>(SELECT AVG(total) FROM totals)
```

Expected rows: `[[2,100]]`.

The CTE creates two totals, 50 and 100. The scalar subquery calculates 75, so only order 2 qualifies.

**Common pitfalls:** A scalar subquery with multiple rows is ambiguous. NOT IN can produce unexpected results if the subquery contains NULL.

**Other SQL engines:** All three engines support nonrecursive CTEs. In SQL Server, a preceding statement must be terminated before WITH.

### Practice questions

- **I3-1: Above-average price.** Return product_id and list_price_cents above the catalogue average.
- **I3-2: Repeat completed buyers.** Return customer_id and count for customers with at least three completed orders.
- **I3-3: Customers with completed orders in both years.** Return customer_id for customers with completed orders in both 2024 and 2025.
- **I3-4: 2024 but not 2025 buyers.** Return customer_id for completed buyers in 2024 with no completed order in 2025.
- **I3-5: High value orders.** Return order_id and net_cents for completed orders above the average completed order value.
- **I3-6: Regional sales.** Return store region_id and total completed order revenue.

## I4: Procurement and many-to-many joins

**Level:** Intermediate

**Before you begin:** Beginner modules and earlier intermediate joins

### In the simplest terms

One product can come from several suppliers, and each supplier can offer several products. A supplier catalogue lists the valid pairs.

### How this connects

The join rules from I1 apply here to two keys. M4 uses these same relationships to calculate procurement costs and stock coverage.

### Read the bridge table

supplier_products has one record for each supplier_id and product_id pair. The two columns together identify an offer. A purchase line should match the supplier attached to its purchase order as well as the product on the line.

### Purchase headers and lines

purchase_orders records one purchase order and its status. purchase_lines records the items and quantities bought. Multiply quantity by unit_cost_cents for the line cost. Count purchase orders from the header, not the lines.

### Combine supply with inventory

Inventory is recorded by store and product. Open supply must first be totalled using both store_id and product_id. Join those totals to inventory using both keys. Matching on product_id alone can mix stock from different stores.

### Worked database example

```sql
SELECT sp.product_id,s.name,sp.wholesale_cents FROM supplier_products sp JOIN suppliers s USING(supplier_id) WHERE sp.product_id=1
```

### Trace a small example

```sql
WITH b(supplier,product) AS (VALUES(1,10),(2,10),(1,11)) SELECT product,COUNT(supplier) FROM b GROUP BY product ORDER BY product
```

Expected rows: `[[10,2],[11,1]]`.

Product 10 has two suppliers, but remains one product. Product 11 has one. The bridge's grain is supplier/product.

**Common pitfalls:** Joining an offer only on product_id can duplicate a purchase line for every possible supplier. Match both relevant keys.

**Other SQL engines:** Composite primary and foreign keys work across the three databases. SQL Server requires explicit ON clauses.

### Practice questions

- **I4-1: Supplier catalogue.** Return supplier_id, product_id and product name for supplier 1.
- **I4-2: Suppliers per product.** Return product_id and count of supplier links for all products.
- **I4-3: Supplier region labels.** Return supplier_id, supplier name and region name.
- **I4-4: Purchase order units.** Return po_id and total units per purchase order for IDs 1 to 100.
- **I4-5: Received procurement cost.** Return supplier_id and received line cost cents.
- **I4-6: Open purchase quantities.** Return store_id, product_id and open purchase units.
- **I4-7: Cheapest supplier offers.** Return product_id and lowest wholesale_cents.
- **I4-8: Regional procurement volume.** Return supplier region_id and count of received purchase orders.

## I5: Web sessions and event data

**Level:** Intermediate

**Before you begin:** Beginner modules and earlier intermediate joins

### In the simplest terms

A shopper opens a product page twice in one visit. That is two views, one session and possibly one known customer.

### How this connects

The header and detail distinction from I2 applies to sessions and events. A7 and M5 use that distinction to calculate conversion without counting people twice.

### The session and the event

web_sessions has one row per visit. web_events has a sequence of actions for each session_id. The event_no records their order. A session may have multiple Product view events, so a direct join repeats the session details.

### Choose a denominator

To count views, count event records. To count sessions that viewed a product, count DISTINCT session_id after filtering. To count identified customers, count distinct non-null customer_id. Anonymous visitors have no customer ID and should not be grouped into one person.

### Trace an individual visit

Filter web_events to one session_id and order by event_no. Follow the landing, view, cart, checkout and purchase steps. Later we will group these events into flags and compare the order of the stages.

### Worked database example

```sql
SELECT s.session_id,s.device,e.event_type FROM web_sessions s JOIN web_events e USING(session_id) WHERE s.session_id=1 ORDER BY e.event_no
```

### Trace a small example

```sql
WITH e(sid,kind) AS (VALUES(1,'View'),(1,'View'),(1,'Cart'),(2,'View')) SELECT COUNT(*),COUNT(DISTINCT sid) FROM e WHERE kind='View'
```

Expected rows: `[[3,2]]`.

There are three view events but only two sessions containing a view.

**Common pitfalls:** A synthetic Purchase event represents web behaviour in this dataset. It is not a matched retail order or a proof of payment.

**Other SQL engines:** COUNT(DISTINCT column) and sequence ordering are portable. The date functions used in time-based visitor reports differ.

### Practice questions

- **I5-1: Sessions by device.** Return device and number of sessions.
- **I5-2: Event types.** Return event_type and event count.
- **I5-3: Session event count.** Return session_id and number of events for sessions 1 to 100.
- **I5-4: Viewed products.** Return product_id and distinct sessions containing a Product view.
- **I5-5: Identified visitors by source.** Return source and distinct identified customers.
- **I5-6: Purchasing sessions.** Return device and count of distinct sessions containing a Purchase event.
- **I5-7: Sessions without cart.** Return number of sessions containing no Add to cart event.
- **I5-8: Event sequence.** Return event_no and event_type for session 1 in event order.

## I6: Set operations and reusable query stages

**Level:** Intermediate

**Before you begin:** Beginner modules and earlier intermediate joins

### In the simplest terms

If one list contains buyers and another contains support customers, you can find who is in both, who is only in one or everyone in either.

### How this connects

I3 introduced set operators. Here we work at customer ID level. The same thinking supports cohort analysis and quality checks later.

### Choose the correct set

UNION combines distinct members from both inputs. INTERSECT returns members present in both. EXCEPT returns the members of the first input absent from the second. UNION ALL concatenates rows and deliberately retains duplicates.

### Make the columns compatible

Each branch needs the same number of columns in the same positions with comparable types. When combining ticket IDs and purchase order IDs, they refer to different entities. Include a source label if you need to preserve that distinction.

### Use sets in a report

Put a distinct customer set into a CTE. Join it to customers when you need segment information. Check that an intersection cannot contain more distinct customers than either input set. Exclude NULL customer IDs from sets of identified visitors.

### Worked database example

```sql
SELECT customer_id FROM orders WHERE status='Completed' INTERSECT SELECT customer_id FROM support_tickets
```

### Trace a small example

```sql
WITH a(id) AS (VALUES(1),(2),(2)),b(id) AS (VALUES(2),(3)) SELECT id FROM a INTERSECT SELECT id FROM b ORDER BY id
```

Expected rows: `[[2]]`.

ID 2 is the only shared member. The duplicate in set A is not returned twice.

**Common pitfalls:** UNION can remove legitimate repeated observations. Use UNION ALL for an event log unless duplicates are explicitly unwanted.

**Other SQL engines:** UNION, UNION ALL, INTERSECT and EXCEPT are supported by all three engines.

### Practice questions

- **I6-1: Customers with orders and tickets.** Return customer_id present in both orders and support tickets.
- **I6-2: Order customers without tickets.** Return customer_id present in orders but absent from support tickets.
- **I6-3: Customer engagement union.** Return distinct identified customer IDs present in orders or web sessions.
- **I6-4: Combined operational dates.** Return distinct dates on which a purchase order was placed or a ticket opened.
- **I6-5: Total operational records.** Return number of rows from combining all purchase order IDs and all ticket IDs, preserving duplicates.
- **I6-6: Customers with responses and purchases.** Return customer_id for campaign respondents who placed completed orders.
- **I6-7: Customers active across channels.** Return customer_id with at least one Online order and at least one Store order.
- **I6-8: Products stocked but never sold.** Return product_id with positive inventory anywhere and no completed sale.

## I7: Data profiling and business rules

**Level:** Intermediate

**Before you begin:** Beginner modules and earlier intermediate joins

### In the simplest terms

If a list has duplicate IDs, missing ratings or dates in the wrong order, you want to find those issues before producing a report.

### How this connects

Use keys, counts, joins and missing-value checks from earlier lessons. M7 combines these into an audit with separate totals and exception rules.

### Check key uniqueness

Compare COUNT(*) with COUNT(DISTINCT customer_id) for the customers table. For composite keys, group by all key columns and check HAVING COUNT(*) > 1. A repeated product ID in purchase lines is normal, but a repeated line ID is not.

### Test a business rule

Find tickets where closed_on < opened_on. Count received orders without received dates. These are different rules and should each have their own result. A zero exception count is useful information.

### Inspect relationships and missing fields

LEFT JOIN a child to its parent and look for missing matches. A constraint definition is not always proof that all imported data was checked. In SQLite, foreign key enforcement must be enabled per connection. Record which population and rule you tested.

### Worked database example

```sql
SELECT COUNT(*) AS rows,COUNT(DISTINCT customer_id) AS distinct_keys,COUNT(region_id) AS known_regions FROM customers
```

### Trace a small example

```sql
WITH t(id,rating) AS (VALUES(1,5),(1,NULL),(2,3)) SELECT COUNT(*),COUNT(DISTINCT id),COUNT(*)-COUNT(rating) FROM t
```

Expected rows: `[[3,2,1]]`.

There are three rows, only two distinct keys and one missing rating. These checks describe different problems.

**Common pitfalls:** A missing rating may be normal. A missing required parent record is a different problem. Do not label every missing value as a data defect.

**Other SQL engines:** Constraint enforcement and catalog inspection differ among engines. The basic count and anti-join checks are portable.

### Practice questions

- **I7-1: Customer key profile.** Return customer row count and distinct customer_id count.
- **I7-2: Ticket date exceptions.** Return count of tickets closed before they opened.
- **I7-3: Purchase status consistency.** Return count of received purchase orders without a received date.
- **I7-4: Orphan event count.** Return count of events without a matching session.
- **I7-5: Return quantity exceptions.** Return count of returned lines where returned quantity exceeds sold quantity.
- **I7-6: Duplicate session positions.** Return count of duplicated (session_id,event_no) groups.
- **I7-7: Product price range.** Return minimum and maximum current list price in cents.
- **I7-8: Order date validity.** Return count of orders dated before customer registration.

## A1: Window functions

**Level:** Advanced

**Before you begin:** Intermediate joins and aggregation

### In the simplest terms

A shop has sales of 10 and 20. GROUP BY gives you one total of 30. A window function can put 30 beside both sales while keeping the two original rows.

### How this connects

You already know grouped totals from B3. Windows preserve those rows or add calculations to grouped output. A2 uses windows across dates and A4 examines ranks and frames.

### Partition and order

PARTITION BY tells the function where to start a new group. ORDER BY inside OVER tells it how to sequence that group. SUM(amount) OVER(PARTITION BY region) displays the regional total beside every row. It does not sort the final result.

### Rank the right input

To rank store revenue, first calculate one revenue value per store. Then apply RANK or ROW_NUMBER to those totals. Ranking order lines instead would answer a different question. Use a CTE to separate the two stages.

### Use neighbouring rows

LAG returns an earlier row's value and LEAD returns a later value. They are useful for comparing months once the input contains one row per month. A missing previous row produces NULL, which is often preferable to an invented zero.

### Worked database example

```sql
SELECT order_id,ROW_NUMBER() OVER(PARTITION BY customer_id ORDER BY ordered_on,order_id) FROM orders LIMIT 5;
```

### Trace a small example

```sql
WITH t(id,region,amount) AS (VALUES(1,'A',10),(2,'A',20),(3,'B',5)) SELECT id,SUM(amount) OVER(PARTITION BY region) FROM t ORDER BY id
```

Expected rows: `[[1,30],[2,30],[3,5]]`.

Both A rows remain, with the group total 30 attached. The B row has 5. GROUP BY alone would return only two rows.

**Common pitfalls:** ORDER BY inside OVER does not guarantee final display order. Put an ORDER BY at the end if presentation order matters.

**Other SQL engines:** SQLite, PostgreSQL and SQL Server support common window functions. Their default frame and null-handling details need attention.

### Practice questions

- **A1-1: First completed order.** Return customer_id, order_id and ordered_on for each customer's first completed order. For orders on the same day, choose the lowest order_id.
- **A1-2: Price ranking.** Return product_id, category_id and RANK within category by descending list price.
- **A1-3: Three leading products per category.** Return category_id,product_id and revenue for the top three completed-revenue products per category, ties broken by product_id.
- **A1-4: Previous completed purchase.** For customer 1 return order_id, ordered_on and previous completed order date, including NULL for the first.
- **A1-5: Running monthly revenue.** Return month, completed revenue and cumulative completed revenue across months, in chronological order.
- **A1-6: Revenue quartiles.** Return customer_id and NTILE(4) by descending completed revenue. Break ties by customer_id and exclude customers without completed orders.

## A2: Time series and missing periods

**Level:** Advanced

**Before you begin:** Intermediate joins and aggregation

### In the simplest terms

If sales happened on Monday and Wednesday but not Tuesday, a report of three calendar days must still show Tuesday.

### How this connects

B5 established date boundaries. A1 introduced LAG and running calculations. The complete calendar makes those tools reliable for fixed-day windows.

### Build a calendar first

Select the days or months you need from calendar. Aggregate completed orders to the same period and left join the result. Use COALESCE to fill a genuine no-sales period with zero. Do not turn an unknown or incomplete source period into zero without evidence.

### Use a frame

ROWS BETWEEN 6 PRECEDING AND CURRENT ROW includes seven records. It represents seven calendar days only when each day appears exactly once. Aggregate to day level before calculating the window.

### Keep the earlier days needed by the window

For a March seven-day moving average, include the final six February days in the input to the window calculation. Filter to March in a later query. Filtering first would shorten the early March windows and change their values.

### Worked database example

```sql
SELECT day FROM calendar WHERE day BETWEEN '2025-01-01' AND '2025-01-07';
```

### Trace a small example

```sql
WITH c(day) AS (VALUES(1),(2),(3),(4)),s(day,n) AS (VALUES(1,2),(3,4)),d AS (SELECT c.day,COALESCE(s.n,0) n FROM c LEFT JOIN s USING(day)) SELECT day,n,SUM(n) OVER(ORDER BY day ROWS BETWEEN 1 PRECEDING AND CURRENT ROW) FROM d ORDER BY day
```

Expected rows: `[[1,2,2],[2,0,2],[3,4,4],[4,0,4]]`.

Day 2 is present as zero. On day 3 the two-day sum is 0 + 4, not 2 + 4 from the last two observed sales rows.

**Common pitfalls:** LAG on observed sales days skips empty dates. A complete time series avoids that problem.

**Other SQL engines:** SQLite uses date and strftime. PostgreSQL has generate_series and date_trunc. SQL Server can use a calendar table with DATEADD.

### Practice questions

- **A2-1: Daily revenue with zero days.** Return every January 2025 calendar day and completed revenue, including zeros.
- **A2-2: Monthly change.** Return month, completed revenue and the difference from the previous month's revenue. The first difference should be NULL.
- **A2-3: Seven-day moving order count.** Return January 2025 day, completed orders and sum of the current and preceding six calendar days within January.
- **A2-4: Shipping delays.** Return shipping_method and average days from order to shipment, rounded to two decimals, for completed shipped orders.
- **A2-5: First purchase cohorts.** Return first completed purchase month and customer count.
- **A2-6: Customers active in final 90 days.** Return customer_id and completed order count from 2025-10-03 through 2025-12-31 inclusive.

## A3: Data quality and dimensional analysis

**Level:** Advanced

**Before you begin:** Intermediate joins and aggregation

### In the simplest terms

Two order lines and two payments make four combinations when joined directly. Adding those rows counts each original amount twice.

### How this connects

I1 introduced one-to-many relationships. I2 explained what a business measure counts. M2 applies the same repair to revenue, payments and returns.

### Spot the fan-out

An order can have several lines and several payment records. Joining them both to orders at once creates one row for every matching line and payment pair. Inspect the joined row count and compare it with the distinct line and payment IDs.

### Aggregate separately

Sum line_values by order_id in one CTE. Sum settled payments by order_id in another. Join those two results at order level. Keep the sale when a payment is missing, and decide how to display the settlement amount.

### Check the totals

Compare total revenue from the independent line aggregation with the sum from order_values. Report payment differences separately. A partial payment can produce a genuine difference rather than an error.

### Worked database example

```sql
SELECT order_id,SUM(amount_cents) FROM payments WHERE status='Settled' GROUP BY order_id LIMIT 5;
```

### Trace a small example

```sql
WITH l(oid,v) AS (VALUES(1,20),(1,30)),p(oid,v) AS (VALUES(1,25),(1,25)),a AS (SELECT oid,SUM(v) revenue FROM l GROUP BY oid),b AS (SELECT oid,SUM(v) paid FROM p GROUP BY oid) SELECT a.oid,revenue,paid,revenue-paid FROM a JOIN b USING(oid)
```

Expected rows: `[[1,50,50,0]]`.

There are two lines and two payments. Their true totals are both 50. A raw join would produce four rows and inflated sums.

**Common pitfalls:** SUM(DISTINCT amount) is not a repair. Two separate payments can have identical amounts and both need to be counted.

**Other SQL engines:** CTEs and preaggregation work in all three engines. Use equivalent conditional CASE expressions for portability.

### Practice questions

- **A3-1: Settlement by order.** Return order_id, completed net revenue and settled payment cents for completed orders, including zero settlements.
- **A3-2: Settlement discrepancies.** Return completed order_id and revenue minus settled payments where the difference is nonzero.
- **A3-3: Return rate by product.** Return product_id, completed units, returned units and the returned percentage rounded to two decimals. Include only products with completed sales.
- **A3-4: Inventory shortfalls.** Return store_id and sum of positive reorder shortfalls (reorder_point minus stock, floored at zero). Include all stores.
- **A3-5: Customer region and store region.** Return customer region_id and store region_id plus completed order count, including unknown customer regions.
- **A3-6: Employee hierarchy.** Return employee_id and depth from director (director depth 0).

## A4: Window frames, ranks and distributions

**Level:** Advanced

**Before you begin:** Previous levels and earlier advanced modules

### In the simplest terms

Two runners finishing at the same time share a rank. A moving average instead looks at a defined number of neighbouring records.

### How this connects

A1 introduced partitions. This lesson adds explicit frames and tie handling, which are important for distributions, supplier rankings and later temporal queries.

### Three ways to rank

ROW_NUMBER gives each row a unique position. RANK assigns tied rows the same rank and skips the positions they occupy. DENSE_RANK also shares ranks but leaves no gaps. Add a unique tie-break for ROW_NUMBER when you need one reproducible winner.

### Rows and peers

ROWS specifies a frame by record position. RANGE can include peers with the same ordering value. When you use an ordered SUM, an explicit ROWS frame avoids surprising jumps caused by ties. Choose a unique ordering key for a row-by-row calculation.

### First and last values

FIRST_VALUE and LAST_VALUE return values from the current frame. LAST_VALUE does not automatically mean the final record of the partition. Use ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING when the whole group should be visible.

### Worked database example

```sql
SELECT product_id,category_id,list_price_cents,DENSE_RANK() OVER(PARTITION BY category_id ORDER BY list_price_cents DESC) FROM products
```

### Trace a small example

```sql
WITH t(id,v) AS (VALUES(1,100),(2,100),(3,50)) SELECT id,RANK() OVER(ORDER BY v DESC),DENSE_RANK() OVER(ORDER BY v DESC),ROW_NUMBER() OVER(ORDER BY v DESC,id) FROM t ORDER BY id
```

Expected rows: `[[1,1,1,1],[2,1,1,2],[3,3,2,3]]`.

The tied 100s both rank first. The next RANK is 3. DENSE_RANK is 2. ROW_NUMBER uses the ID to choose a distinct position.

**Common pitfalls:** Adding a unique ID to RANK's ordering removes ties. Keep the value-only order when tied values should share the rank.

**Other SQL engines:** Window functions are available in all three engines. Explicit frames help avoid relying on engine defaults.

### Practice questions

- **A4-1: Dense price ranks.** Return product_id,category_id and dense rank by price descending within category.
- **A4-2: Category price difference.** Return product_id and list price minus category average, rounded to two decimals.
- **A4-3: Next price effective date.** Return product_id,effective_on and next effective_on or NULL.
- **A4-4: First price for each row.** Return product_id,effective_on and first recorded price for that product.
- **A4-5: Last price for each row.** Return product_id,effective_on and last recorded price for that product.
- **A4-6: Supplier cost percentile rank.** Return supplier_id,product_id and PERCENT_RANK of wholesale price ascending within product, rounded to four decimals.
- **A4-7: Largest stock per store.** Return store_id,product_id and stock of highest-stock product per store, tie broken by lowest product_id.
- **A4-8: Rolling supplier lead average.** Return supplier_id, po_id and average receipt days for the current and previous two received purchase orders per supplier. Use ordered_on and po_id to order each window. Round the average to two decimals.

## A5: Inventory movements and time-series analysis

**Level:** Advanced

**Before you begin:** Previous levels and earlier advanced modules

### In the simplest terms

If five units arrive and two are sold, stock has changed by three. You still need the starting quantity to know the ending stock.

### How this connects

B7 showed signed totals. A2 showed calendar windows. M4 combines inventory snapshots and open procurement at the correct level.

### Stock and movement are different

inventory stores a snapshot for each store and product. stock_movements records changes such as receipts, sales and adjustments. Sum delta to calculate net change. For a report of units sold, use -delta for rows whose reason is Sale.

### Summarise movements by day

Several changes can happen on the same date. Group by store, product and moved_on before taking a running total. Use a calendar left join if you need days with no movement.

### Interpret the result

A cumulative sum of movements gives the change since the start of the selected period. Add a documented opening balance to get an ending quantity. The training inventory snapshot was generated independently, so it is not a balance reconciled from these movements.

### Worked database example

```sql
SELECT moved_on,SUM(delta) FROM stock_movements WHERE store_id=1 AND product_id=1 GROUP BY moved_on ORDER BY moved_on
```

### Trace a small example

```sql
WITH t(day,delta) AS (VALUES(1,10),(2,-3),(2,-2),(3,4)),d AS (SELECT day,SUM(delta) net FROM t GROUP BY day) SELECT day,net,SUM(net) OVER(ORDER BY day ROWS UNBOUNDED PRECEDING) FROM d ORDER BY day
```

Expected rows: `[[1,10,10],[2,-5,5],[3,4,9]]`.

Net movements are +10, -5 and +4, so cumulative net change is +9. Actual ending stock would require an opening quantity.

**Common pitfalls:** Do not sum stock snapshots across time as if they were sales or receipts. Keep unit measures and monetary measures separate.

**Other SQL engines:** Use date functions appropriate to the engine and explicit window frames for cumulative movement.

### Practice questions

- **A5-1: Movement by store and month.** Return store_id,month YYYY-MM and net signed movements.
- **A5-2: Stock movement components.** Return store_id, received units, sold units as positive values, and signed adjustments.
- **A5-3: Daily movement spine.** Return every day in January 2025 and net movements for store 1, including zeros.
- **A5-4: Running net movements.** Return movement day and cumulative signed movements for store 1, product 1 over observed days.
- **A5-5: Peak sale movement month.** Return the month with the highest number of units sold and the positive number of units sold. If months tie, choose the earliest.
- **A5-6: Months above preceding month.** Return month and sold units where sold units exceed the preceding observed month's.
- **A5-7: Reorder exposure by category.** Return category_id, number of stock combinations at or below reorder point, and total stock across all combinations.
- **A5-8: Movement volatility.** Return store_id and maximum absolute daily net movement over observed days.

## A6: Service and fulfilment metrics

**Level:** Advanced

**Before you begin:** Previous levels and earlier advanced modules

### In the simplest terms

A ticket has a clock that starts when it is opened. Until it is closed, you know how long it has been open but not its final resolution time.

### How this connects

B5 dealt with elapsed days. A3 dealt with separate sources. M6 will use opening and closing events to reconstruct historical backlogs.

### Define a service population

COUNT(*) gives the number of tickets and COUNT(closed_on) gives the number closed. A closure rate uses all tickets as the denominator. A three-day target among closed tickets uses only closed tickets. These are different measures.

### Calculate duration

Subtract opened_on from closed_on for closed tickets. Average these durations and report how many tickets were included. For the median, rank the durations and select the middle record or middle two records. Open tickets should be counted separately.

### Match dispatch to delivery

shipment_events records dispatch and delivery by order. Join the two event types on the same order_id to calculate transit days. Use NOT EXISTS to find dispatched orders without a delivery event.

### Worked database example

```sql
SELECT topic,COUNT(*) AS tickets,COUNT(closed_on) AS closed FROM support_tickets GROUP BY topic
```

### Trace a small example

```sql
WITH t(id,days) AS (VALUES(1,2),(2,5),(3,NULL)) SELECT COUNT(*),COUNT(days),AVG(days),SUM(CASE WHEN days<=3 THEN 1 ELSE 0 END) FROM t
```

Expected rows: `[[3,2,3.5,1]]`.

Three tickets exist. Two are closed with mean duration 3.5 days. One of the two closed tickets meets a three-day target.

**Common pitfalls:** A missing delivery event is not a zero-day transit. A ticket still open cannot be assigned a final resolution time.

**Other SQL engines:** SQLite uses JULIANDAY for elapsed days. PostgreSQL can subtract dates and SQL Server uses DATEDIFF.

### Practice questions

- **A6-1: Closure rate.** Return topic,total tickets,closed tickets and closed percentage rounded to two decimals.
- **A6-2: Three-day SLA.** Return priority,closed tickets and closed within three days, inclusive.
- **A6-3: Median service duration.** Return median elapsed days for closed tickets.
- **A6-4: Last ticket per customer.** Return customer_id, ticket_id,opened_on for most recent ticket, tie broken by largest ticket_id.
- **A6-5: Dispatched but not delivered.** Return count of orders with Dispatch event but no Delivery event.
- **A6-6: Transit days.** Return order_id and days from dispatch to delivery for delivered orders.
- **A6-7: Store fulfilment averages.** Return store_id and average transit days rounded to two decimals for delivered orders.
- **A6-8: Open-ticket ageing.** Return priority and number of tickets opened by 2025-12-31 and not closed by that date.

## A7: Marketing and funnel measurement

**Level:** Advanced

**Before you begin:** Previous levels and earlier advanced modules

### In the simplest terms

A visitor who presses Add to cart three times has reached that stage once. Count the visit, not the button presses.

### How this connects

I5 separated sessions from events. A3 showed why you should aggregate first. M5 will require events to occur in a particular order.

### Convert events to flags

Group web_events by session_id. MAX(CASE WHEN event_type = 'Add to cart' THEN 1 ELSE 0 END) tells you whether a session reached the cart. Build a flag for each stage. The resulting table has one row per session.

### Count stages and calculate rates

Join the session flags to web_sessions for device or source. Add the flags to count sessions reaching a stage. Divide purchasing sessions by all eligible sessions to calculate session conversion. Checkout-to-purchase loss has checkout sessions as its relevant starting population.

### Be clear about what you measured

Presence flags tell you that an event occurred. They do not prove which event came first. The training web Purchase event is not a matched order. Campaign responses are also separate from retail purchases.

### Worked database example

```sql
WITH f AS (SELECT session_id,MAX(event_type='Purchase') bought FROM web_events GROUP BY session_id) SELECT SUM(bought),COUNT(*) FROM f
```

### Trace a small example

```sql
WITH e(sid,kind) AS (VALUES(1,'Cart'),(1,'Cart'),(1,'Purchase'),(2,'Cart'),(3,'View')),f AS (SELECT sid,MAX(kind='Cart') cart,MAX(kind='Purchase') buy FROM e GROUP BY sid) SELECT COUNT(*),SUM(cart),SUM(buy) FROM f
```

Expected rows: `[[3,2,1]]`.

Three sessions, two cart sessions and one purchase session. Repeated cart events in session 1 count only once.

**Common pitfalls:** Counting raw clicks inflates conversion when a visitor repeats the same action. Use session flags or distinct session IDs.

**Other SQL engines:** MAX(CASE...) works across engines. SQLite's shorter MAX(event_type='Purchase') expression is not portable to SQL Server.

### Practice questions

- **A7-1: Session conversion.** Return number of sessions and sessions with a Purchase event.
- **A7-2: Device funnel.** Return device, sessions,cart sessions and purchase sessions.
- **A7-3: Source conversion rate.** Return source and percent of sessions purchasing, rounded to two decimals.
- **A7-4: Checkout abandonment.** Return count of sessions reaching Checkout but not Purchase.
- **A7-5: Campaign response percentages.** Return campaign_id, contacts,respondents and response percentage rounded to two decimals.
- **A7-6: Cost per response.** Return campaign_id and budget cents per response rounded to two decimals (NULL if no responses).
- **A7-7: Best response campaign per channel.** Return channel, campaign_id and the response rate as a fraction rounded to four decimals. Break ties by campaign_id.
- **A7-8: Multiple product-view sessions.** Return count of sessions with more than one Product view event.

## M1: Cohorts and customer behaviour

**Level:** Mastery

**Before you begin:** Advanced windows, CTEs and reconciliation

### In the simplest terms

Imagine ten customers first buy in January. If four of those ten buy again in February, January's next-month retention is 40%.

### How this connects

The calendar rules from A2, first-record logic from A1 and CTEs from I3 all come together here.

### Find the first purchase

Select completed orders and group by customer_id. MIN(ordered_on) identifies the first completed purchase. Convert that date to its calendar month. That is the cohort assigned to the customer, not the date of the customer's registration.

### Find later activity

For each cohort member, check whether another completed order falls in the next calendar month. EXISTS or distinct customer IDs keep several orders from counting the same person several times. Divide returning members by the original cohort size.

### Compare groups fairly

A cohort at the end of the available data may not have a full month in which to return. Exclude it from a fixed next-month comparison or label it as not yet observable. Distinguish no return from insufficient follow-up.

### Worked database example

```sql
WITH firsts AS (SELECT customer_id,MIN(ordered_on) first_day FROM orders WHERE status='Completed' GROUP BY customer_id) SELECT * FROM firsts LIMIT 5;
```

### Trace a small example

```sql
WITH o(cid,m) AS (VALUES(1,'2025-01'),(1,'2025-02'),(1,'2025-02'),(2,'2025-01'),(3,'2025-02')),f AS (SELECT cid,MIN(m) first_m FROM o GROUP BY cid) SELECT first_m,COUNT(DISTINCT cid),COUNT(DISTINCT CASE WHEN first_m='2025-01' AND m='2025-02' THEN cid END) FROM o JOIN f USING(cid) WHERE first_m='2025-01' GROUP BY first_m
```

Expected rows: `[["2025-01",2,1]]`.

The January cohort contains two customers. One returns in February despite making two purchases. Next-month retention is 1 / 2 = 50%.

**Common pitfalls:** Counting orders instead of people can push a retention percentage above 100. Check the numerator against the original cohort size.

**Other SQL engines:** Use the engine's calendar-month addition and truncation functions. Do not approximate next month with 30 days.

### Practice questions

- **M1-1: Cohort activity matrix.** Return first completed purchase month, activity month and distinct active customers for every observed cohort/month pair.
- **M1-2: Next-month retention.** For cohorts before December 2025 return cohort month, cohort size and number of customers with a completed order in the immediately following calendar month.
- **M1-3: Repeat rate by segment.** Return segment, completed buyers, repeat buyers (two or more completed orders) and repeat percentage rounded to two decimals.
- **M1-4: Median completed order value.** Return median completed order net cents, including the mean of the middle two when count is even.
- **M1-5: Purchase gaps.** Return customer_id and maximum gap in days between consecutive completed orders for customers with at least two completed orders.
- **M1-6: Reactivation.** Return customer_id and the number of completed purchases preceded by a gap of at least 90 days. Exclude customers without such a purchase.

## M2: Multi-grain financial analysis

**Level:** Mastery

**Before you begin:** Advanced windows, CTEs and reconciliation

### In the simplest terms

A customer may buy three units, pay in two instalments and return one unit. These are separate events. Add each type of record at the right level before bringing the results together.

### How this connects

I2 established historical sales values. A3 repaired fan-out between lines and payments. This lesson adds returns and margin.

### Work at the line level first

The discounted sale value comes from quantity, unit price and discount. The recorded cost belongs to the same sale. When a return covers part of a line, reverse only the returned quantity. A simplified return-adjusted margin also reverses the corresponding unit cost.

### Bring totals to order level

Aggregate lines, return values and settled payments independently. Link the resulting totals by order_id. Failed attempts are not settlement. A completed order without settlement must remain visible when assessing outstanding exposure.

### Check scope and timing

Decide whether a return is attributed to its original sale period or the return date. These approaches can give different monthly totals. For each report, state the rule and compare independently calculated order and line totals before reporting differences.

### Worked database example

```sql
SELECT SUM(net_cents),SUM(cost_total_cents) FROM line_values;
```

### Trace a small example

```sql
WITH l(qty,price,cost,returned) AS (VALUES(3,100,60,1),(2,200,100,0)) SELECT SUM(qty*price),SUM(returned*price),SUM((qty-returned)*(price-cost)) FROM l
```

Expected rows: `[[700,100,280]]`.

Gross revenue is 700, returned value is 100, and remaining simplified gross margin is 2×40 + 2×100 = 280.

**Common pitfalls:** Do not join raw payment and return records to raw lines. Revenue and settlement may legitimately differ.

**Other SQL engines:** Keep exact cents or a fixed decimal type. SQL Server and PostgreSQL offer decimal types with explicit precision.

### Practice questions

- **M2-1: Net revenue after returns.** Return completed revenue, returned value at original discounted price and revenue after returns, in cents.
- **M2-2: Store settlement reconciliation.** Return store_id, completed revenue, settled payments on completed orders and revenue minus payments.
- **M2-3: Monthly return-adjusted revenue by sale month.** Return sale month, completed revenue and revenue minus returns attributed to original sale month (not return date).
- **M2-4: Concentration by customer.** Return customer_id, completed revenue and cumulative percentage of total completed revenue in descending revenue order with customer_id tie-break, rounded to two decimals.
- **M2-5: Category share within store.** Return store_id, category_id, completed revenue and percentage of that store's revenue rounded to two decimals.
- **M2-6: Gross margin after returns.** Return category_id and completed gross margin after reversing both returned revenue and returned unit cost.

## M3: Complex analytical patterns

**Level:** Mastery

**Before you begin:** Advanced windows, CTEs and reconciliation

### In the simplest terms

To find a run of consecutive shopping days, sort the dates, give each one a position and look for where the sequence breaks.

### How this connects

This lesson uses CTEs, windows, self-joins and grouped counts from earlier modules. M7 adds independent checks to these multi-stage queries.

### Find consecutive sequences

Take distinct dates for the entity you are analysing. Convert them to a numerical day value and subtract ROW_NUMBER ordered by date. Consecutive dates share the same difference. Group by that difference to measure each run.

### Find pairs without repeats

To count unordered product pairs from order lines, join the lines on order_id and require the first product ID to be smaller than the second. Count distinct orders. The inequality prevents a pair being counted as both A/B and B/A.

### Walk a hierarchy

A recursive CTE starts with an anchor, such as employees without managers. Its recursive part finds employees whose manager was found in the previous step. Include a stopping condition or cycle handling when working with data that may contain broken hierarchies.

### Worked database example

```sql
SELECT COUNT(*) FROM orders WHERE status='Completed';
```

### Trace a small example

```sql
WITH d(day) AS (VALUES(1),(2),(4),(5),(6)),g AS (SELECT day,day-ROW_NUMBER() OVER(ORDER BY day) grp FROM d),runs AS (SELECT grp,COUNT(*) n FROM g GROUP BY grp) SELECT MAX(n) FROM runs
```

Expected rows: `[[3]]`.

Days 1 to 2 form a two-day island, days 4 to 6 a three-day island. The longest streak is three.

**Common pitfalls:** Deduplicate dates before analysing streaks. Use partitions so one customer's dates cannot affect another customer's run.

**Other SQL engines:** SQLite and PostgreSQL use WITH RECURSIVE. SQL Server uses WITH for recursive CTEs and has its own recursion limits.

### Practice questions

- **M3-1: Year-over-year category revenue.** Return category_id, completed revenue in 2024 and 2025, and percentage change rounded to two decimals (NULL if 2024 revenue is zero). Include all categories.
- **M3-2: Product pairs.** Return the ten most frequent unordered product pairs in completed orders: smaller product_id, larger product_id and distinct order count. Sort count descending then IDs ascending.
- **M3-3: Manager descendants.** Return manager employee_id and total descendants (direct plus indirect) for employees who have descendants.
- **M3-4: Top store per month.** Return month, store_id and completed revenue for the leading store each month. Break ties by the lowest store_id.
- **M3-5: Consecutive active days.** For each store return store_id and longest run of consecutive calendar days with completed orders.
- **M3-6: Capstone: customer value and payment exposure.** Return customer_id, completed order count, completed revenue, settled payments on those orders and revenue minus settled payments for the 20 highest-revenue completed buyers. Break ties by customer_id. Order by revenue descending then customer_id.

## M4: Supplier reliability and stock planning

**Level:** Mastery

**Before you begin:** Previous levels and earlier mastery modules

### In the simplest terms

Before buying more stock, ask what is on the shelf, what is already on order and how reliably the supplier delivers.

### How this connects

I4 explained supplier and product keys. A5 and A6 explained stock and time measures. Here we combine those results without losing their meaning.

### Measure the supplier correctly

Count received purchase orders at header level. Compare received_on with expected_on to find on-time deliveries. Calculate actual lead time from ordered_on to received_on. Do not multiply the order count by the number of purchase lines.

### Calculate weighted cost

A purchase of nine units at 200 cents should contribute nine times the weight of one unit at 100 cents. Divide total line cost by total units for the weighted cost. The unweighted average of the two prices would be misleading.

### Look at stock coverage

Aggregate open purchase quantities by store and product. Join the result to inventory using both IDs. Compare stock plus open supply with reorder_point. This gives a planning shortfall, not a demand forecast. A lower supplier offer is a possible saving, not a realised one.

### Worked database example

```sql
WITH p AS (SELECT po_id,SUM(quantity) units FROM purchase_lines GROUP BY po_id) SELECT COUNT(*),SUM(units) FROM p
```

### Trace a small example

```sql
WITH l(qty,cost) AS (VALUES(1,100),(9,200)) SELECT SUM(qty),SUM(qty*cost),1.0*SUM(qty*cost)/SUM(qty) FROM l
```

Expected rows: `[[10,1900,190]]`.

Ten units cost 1,900 cents, so weighted unit cost is 190, not the unweighted mean of 150.

**Common pitfalls:** Use historical purchase-line costs for spend. The independent stock snapshot is not a calculated balance from the movement ledger.

**Other SQL engines:** Conditional aggregation, weighted averages and joins work across engines. Date differences require engine-specific syntax.

### Practice questions

- **M4-1: Supplier on-time delivery.** Return supplier_id,received order count,on-time received count and on-time percentage rounded to two decimals.
- **M4-2: Weighted procurement cost.** Return product_id,received units and quantity-weighted received unit cost rounded to two decimals.
- **M4-3: Inventory and open supply.** Return store_id, product_id, stock,open units (zero if none) and stock plus open units.
- **M4-4: Uncovered reorder shortfall.** Return store_id, product_id and the remaining positive shortfall after including open units. Exclude records where the shortfall is fully covered.
- **M4-5: Supplier lead-time deviation.** Return supplier_id and average actual minus planned receipt days, rounded to two decimals, for received POs.
- **M4-6: Supplier spend concentration.** Return supplier_id,received procurement cents and cumulative share percentage in descending spend order, supplier_id tie-break, rounded to two decimals.
- **M4-7: Most reliable supplier in each region.** Return region_id, supplier_id and the on-time rate as a fraction rounded to four decimals. Consider received purchase orders only. Break ties by supplier_id.
- **M4-8: Current supplier savings scenario.** Return product_id,current cost cents,minimum wholesale cents and current cost minus minimum wholesale cents.

## M5: Behavioural funnels and attribution boundaries

**Level:** Mastery

**Before you begin:** Previous levels and earlier mastery modules

### In the simplest terms

A person who purchases and then adds another item to a cart has done both things, but not in the order a cart-to-purchase funnel asks for.

### How this connects

A7 counted session flags. I5 introduced event positions. M1 supplied the cohort method. Now we use those ideas to check order and later behaviour.

### Find the first stage position

Use MIN(CASE WHEN event_type = 'Add to cart' THEN event_no END) to find the first cart event. Do the same for Purchase. A session qualifies for the ordered measure when the purchase position is greater than the cart position.

### Group known visitors

First-session cohorts use the earliest known session per customer. Exclude anonymous sessions before assigning customer cohorts. Count sessions when the measure concerns visits and distinct customers when it concerns people.

### Check a contact window

A campaign contact can be followed by a completed order within 30 days. Use EXISTS to count each contact only once, even when the customer buys several times. This is an observed association. It cannot establish what would have happened without the contact.

### Worked database example

```sql
WITH f AS (SELECT session_id,MIN(CASE WHEN event_type='Add to cart' THEN event_no END) cart FROM web_events GROUP BY session_id) SELECT COUNT(cart) FROM f
```

### Trace a small example

```sql
WITH e(sid,pos,kind) AS (VALUES(1,1,'Cart'),(1,2,'Purchase'),(2,1,'Purchase'),(2,2,'Cart')),f AS (SELECT sid,MIN(CASE WHEN kind='Cart' THEN pos END) cart,MIN(CASE WHEN kind='Purchase' THEN pos END) buy FROM e GROUP BY sid) SELECT COUNT(*),SUM(buy>cart) FROM f
```

Expected rows: `[[2,1]]`.

Both sessions contain both events, but only session 1 reached cart before purchase.

**Common pitfalls:** Stage presence is not proof of sequence. A purchase after a campaign is not proof that the campaign caused it.

**Other SQL engines:** MIN with CASE is portable. Date addition differs: use DATE in SQLite, date arithmetic in PostgreSQL or DATEADD in SQL Server.

### Practice questions

- **M5-1: Ordered cart-to-purchase.** Return count of sessions whose first Purchase event occurs after their first Add to cart event.
- **M5-2: Monthly device conversion.** Return month, device, sessions,purchasing sessions and purchase percentage rounded to two decimals.
- **M5-3: First identified session.** Return customer_id,session_id and started_on for first known session, tie by session_id.
- **M5-4: Repeat web visitors.** Return first session month,number of identified visitors and number with at least two sessions.
- **M5-5: First product views.** Return product_id and number of sessions whose first Product view is that product.
- **M5-6: Campaign contact repeat response.** Return customer_id,contacts and responses for customers contacted at least three times.
- **M5-7: Contacted customers with later completed orders.** Return campaign_id,distinct contacted customers and distinct contacted customers with a completed order within 30 calendar days after contact, inclusive of contact day and day 30.
- **M5-8: Channel funnel loss.** Return source, sessions,cart sessions,checkout sessions,purchase sessions and checkout-to-purchase loss count.

## M6: Temporal joins and service lifecycle

**Level:** Mastery

**Before you begin:** Previous levels and earlier mastery modules

### In the simplest terms

If a price changed on 1 February, a sale on 31 January must be compared with January's reference price, not February's.

### How this connects

This combines date boundaries from B5, LEAD from A4 and historical facts from M2. A6's service timestamps also help reconstruct a backlog.

### Build validity intervals

Order price_history by effective_on within product_id. LEAD(effective_on) supplies the next change date. The current record is valid from its start until, but not including, the next start. The final record has no known end.

### Match facts to their date

A correlated subquery can select the latest price effective at or before a sale date. Alternatively join using interval boundaries. Joining prices only by product_id creates several matches per order line. Compare the reference price to the actual transaction price without changing it.

### Reconstruct a historical backlog

Select a month-end date from calendar. A ticket was open at that date if opened_on <= month end and closed_on was NULL or greater than month end. Calculate this condition for each month. A ticket closed today may still have been open last month.

### Worked database example

```sql
SELECT product_id,effective_on,LEAD(effective_on) OVER(PARTITION BY product_id ORDER BY effective_on) next_on FROM price_history WHERE product_id=1
```

### Trace a small example

```sql
WITH h(effective,price) AS (VALUES('2025-01-01',100),('2025-02-01',120)),s(day) AS (VALUES('2025-01-31'),('2025-02-01')) SELECT day,(SELECT price FROM h WHERE effective<=day ORDER BY effective DESC LIMIT 1) FROM s ORDER BY day
```

Expected rows: `[["2025-01-31",100],["2025-02-01",120]]`.

January 31 uses the January reference. February 1 is exactly the new interval start, so it uses 120.

**Common pitfalls:** MAX(price_cents) finds the highest price, not the latest price. Test a date exactly on a boundary and a date before the first record.

**Other SQL engines:** PostgreSQL and SQL Server use typed dates. SQL Server can use TOP (1) in a correlated lookup where SQLite uses LIMIT 1.

### Practice questions

- **M6-1: Price validity intervals.** Return product_id, effective_on,next effective_on (NULL for latest) and price_cents.
- **M6-2: As-of price on sample lines.** For order lines 1 to 100 return line_id and latest recorded reference price effective at or before the order date.
- **M6-3: Reference versus sold price.** Return count of lines and count of lines whose unit price differs from the as-of reference price, across all orders.
- **M6-4: Price change percentage.** Return product_id, effective_on and percentage change from the previous recorded price, rounded to two decimals. The first change should be NULL.
- **M6-5: Order-to-delivery duration.** Return order_id and days from ordered_on to Delivered event for delivered orders.
- **M6-6: Service demand after delivery.** Return number of distinct delivered orders and number with a linked ticket opened from delivery day through 14 days later inclusive.
- **M6-7: Monthly open ticket backlog.** For every 2025 month-end return month and count of tickets open at that date.
- **M6-8: Price key uniqueness audit.** Return count of duplicated product_id/effective_on groups in price history.

## M7: Integrity, reconciliation and robust analytical design

**Level:** Mastery

**Before you begin:** Previous levels and earlier mastery modules

### In the simplest terms

If a sales ledger and a summary disagree, show both figures and their difference. Do not change one simply to make them match.

### How this connects

Use I7's data checks, A3's reconciliation method, M2's financial definitions and M6's time rules to write an audit that someone else can repeat.

### State a rule and its scope

Choose a test such as every received purchase line belongs to a product offered by its supplier. Identify the population, write a query for exceptions and count them. A deliberate partial payment is different from a missing mandatory relationship.

### Compare independent calculations

Sum discounted completed lines and separately sum completed order_values. Return both amounts and their difference. Compare settled payment totals at order level without forcing them to equal revenue. Check whether a discrepancy is due to scope, missing data, duplication or a genuine difference.

### Check another dataset

Use the second seed and a different scale to see whether your results still obey the same rules. Include boundary cases and explain what the test does not cover. Use an execution plan when performance matters, rather than assuming a query is fast because it is short.

### Worked database example

```sql
SELECT COUNT(*) FROM orders o WHERE NOT EXISTS(SELECT 1 FROM order_lines l WHERE l.order_id=o.order_id)
```

### Trace a small example

```sql
WITH a(id,v) AS (VALUES(1,100),(2,50)),b(id,v) AS (VALUES(1,100),(2,40)),t AS (SELECT a.id,a.v-b.v diff FROM a JOIN b USING(id)) SELECT COUNT(*),SUM(diff<>0),SUM(diff) FROM t
```

Expected rows: `[[2,1,10]]`.

Two records are compared. One differs and the net difference is 10. The query reports the discrepancy without inventing its cause.

**Common pitfalls:** Never hide exceptions or correct source records just to make a report look clean. Record the rule, the result and the remaining uncertainty.

**Other SQL engines:** All three engines can run result-based integrity checks. Their execution plans, constraints and system catalogs differ.

### Practice questions

- **M7-1: Order grain reconciliation.** Return completed revenue independently summed from line_values and from order_values, and line total minus order total.
- **M7-2: Settlement exception summary.** Return completed order count, underpaid count, overpaid count and net payment difference (revenue minus settlement).
- **M7-3: Duplicate financial join diagnostic.** Return number of rows in the completed order-line-to-settled-payment join and number of distinct lines in that same join.
- **M7-4: Shipment chronology exceptions.** Return count of delivered events dated earlier than their linked dispatch.
- **M7-5: Supplier catalogue integrity.** Return count of purchase lines whose product is not offered by that purchase order's supplier.
- **M7-6: Campaign chronology exceptions.** Return count of campaign contacts outside the campaign's inclusive start/end dates.
- **M7-7: Negative movement verification.** Return completed sold units, positive absolute Sale movement units and difference.
- **M7-8: Session sequence integrity.** Return count of sessions whose event positions do not start at 1 or are not contiguous.
