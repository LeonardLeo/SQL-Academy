# PostgreSQL and SQL Server learning environments

The web academy uses SQLite. The native track runs against real PostgreSQL 16 and SQL Server 2022 Developer databases using Docker Compose, not a SQLite emulation. Both instances load the same 24-table synthetic dataset, with typed dates, bigint values, primary/foreign keys and the source constraints. All data is fictional.

## Setup

Use Docker Desktop or Docker Engine with Compose. SQL Server's Linux container requires a supported x86-64 host and sufficient memory. Review the Microsoft licence before setting ACCEPT_SQLSERVER_EULA=Y. See [Microsoft's Docker documentation](https://learn.microsoft.com/sql/linux/quickstart-install-connect-docker) and [PostgreSQL transaction documentation](https://www.postgresql.org/docs/current/sql-set-transaction.html).

Copy `.env.engines.example` to `.env` in the repository root and choose three unique passwords. Never commit the resulting file. Set ACCEPT_SQLSERVER_EULA=Y only if you accept the terms. The Docker services bind only to localhost. Do not expose these developer instances or use production credentials.

```bash
python -m pip install -r academy/requirements-engines.txt
docker compose -f compose.engines.yml --profile postgres up -d postgres
python -m academy.engines provision postgres
python -m academy.engines verify postgres
python -m academy.engines lab postgres
```

For SQL Server:
```bash
docker compose -f compose.engines.yml --profile sqlserver up -d sqlserver
python -m academy.engines provision sqlserver
python -m academy.engines verify sqlserver
python -m academy.engines lab sqlserver
```

Provisioning refuses a populated target. Choose a fresh, dedicated container. The verification command compares all 40 supplementary exercise results and all implemented original-course ports with the matching SQLite dataset, checks read-only permissions, and reports each passed exercise. It also executes the five portable audit statements in [mastery project M-P5](MASTERY-WALKTHROUGHS.md) on the same native instance and checks the complete ordered results against SQLite. The native lab verifies transactional DDL, a data update, an index and rollback on the local instance.

## Connect with an SQL client

| Engine | Host | Port | Database | Student user |
| --- | --- | ---: | --- | --- |
| PostgreSQL | 127.0.0.1 | 15432 | academy | academy_student |
| SQL Server | 127.0.0.1 | 14333 | academy | academy_student |

Use the student password from your .env file. Student accounts have SELECT access to the training tables and views. Use the administrator only for provisioning and isolated native labs. The application does not pass unrestricted remote SQL through a web server.

## Practice

Write your own query in a file, e.g. answer.sql, then run:

```bash
python -m academy.engines practice postgres --file answer.sql --exercise B-X1
python -m academy.engines practice sqlserver --file answer.sql --exercise B-X1
```

The CLI compares the supplied query with the SQLite reference on the matching seed and scale, prints feedback and displays up to 100 result rows. The 40 supplementary native exercises form a separate track. All 200 original assessed read-only exercises now have native reference implementations. The [verified native matrix](https://github.com/LeonardLeo/SQL-Academy/actions/runs/48325250901) passed all 200 original questions, 40 supplementary challenges and five mastery audit statements on each engine and dataset: 980 comparisons. Provision with --seed and --scale and pass the same values to verification and practice if you use a different dataset.

### Original assessed curriculum

The [native coverage inventory](native_curriculum.json) lists all 200 original course exercise IDs. It includes explicit PostgreSQL and SQL Server reference statements for all 200 original exercises. This is read-only exercise parity, not writable lab, Chart Studio or browser-native execution parity. The SQL engines browser screen provides the original question, coverage status, command and deliberately revealed engine reference. Execution remains in the dedicated native CLI rather than a browser-connected database service.

For example, after provisioning a matching database:

```bash
python -m academy.engines practice postgres --file answer.sql --exercise B1-5
python -m academy.engines practice sqlserver --file answer.sql --exercise I1-1
```

Native references must return the same complete bounded rows as the original assessed SQLite question. Duplicate rows and requested ordering are checked. Date formatting, typed date filters, explicit JOIN conditions, integer AVG and quoted identifiers differ across dialects. The validation workflow provisions fresh isolated databases for seed 42/scale 1 and seed 117/scale 2 on each engine. Check the exact workflow run for the current commit before reporting parity.

### Validation evidence

The standard CI matrix uses both seed 42 / scale 1 and seed 117 / scale 2 on both engines. Each job must pass the full reference inventory and read-only permission check. For a local report after provisioning the matching dataset:

```bash
python -m academy.engines verify postgres --seed 42 --scale 1 --report native-validation.json
```

The report records engine and server version, seed, scale, data version, planned and completed counts, per-exercise pass/fail, row counts and permission checks. A failed query or permission check causes a non-zero exit. It is evidence of bounded reference correctness, not a guarantee that arbitrary student queries or all production data will behave identically.

For writable native practice, run `python -m academy.engines lab postgres` or `python -m academy.engines lab sqlserver`. The guided transaction exercise creates a table, writes records, creates an index and rolls back. The function checks that the temporary exercise table is absent afterwards. Read the native_lab function in [engines.py](engines.py) to follow the steps. All 40 original writable labs now have native reference implementations. The [native writable lab guide](NATIVE-LABS.md) explains the separate developer verifier, per-lab disposable databases, dialect-specific differences, validation evidence and remaining learner execution requirements. Do not pass learner SQL to the administrator verifier.

## First twenty native cross-engine challenges

### B-X1: Top five expensive products

**Level:** Beginner

Return five product IDs and prices, descending by price and ascending ID for ties.

**What to notice:** LIMIT versus TOP.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT product_id,list_price_cents FROM products ORDER BY list_price_cents DESC,product_id LIMIT 5
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT TOP (5) product_id,list_price_cents FROM products ORDER BY list_price_cents DESC,product_id
```
</details>

### B-X2: Text length

**Level:** Beginner

Return supplier IDs and character length of supplier names.

**What to notice:** LENGTH versus LEN (trailing-space behaviour differs).

<details><summary>PostgreSQL reference</summary>

```sql
SELECT supplier_id,LENGTH(name) FROM suppliers
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT supplier_id,LEN(name) FROM suppliers
```
</details>

### B-X3: Customer labels

**Level:** Beginner

Return customer IDs 1 to 20 and name joined to segment with ' / '.

**What to notice:** Concatenation operator versus CONCAT.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT customer_id,name||' / '||segment FROM customers WHERE customer_id<=20
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT customer_id,CONCAT(name,' / ',segment) FROM customers WHERE customer_id<=20
```
</details>

### B-X4: Orders in January

**Level:** Beginner

Return number of orders in January 2025.

**What to notice:** Portable half-open date filters.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT COUNT(*) FROM orders WHERE ordered_on>='2025-01-01' AND ordered_on<'2025-02-01'
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT COUNT(*) FROM orders WHERE ordered_on>='2025-01-01' AND ordered_on<'2025-02-01'
```
</details>

### B-X5: Null-aware counts

**Level:** Beginner

Return total, region-known and region-unknown customer counts.

**What to notice:** COUNT ignores NULL only when given a column.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT COUNT(*),COUNT(region_id),COUNT(*)-COUNT(region_id) FROM customers
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT COUNT(*),COUNT(region_id),COUNT(*)-COUNT(region_id) FROM customers
```
</details>

### I-X1: Product categories

**Level:** Intermediate

Return product ID, product name and category name.

**What to notice:** Explicit ON is portable. T-SQL has no USING.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT p.product_id,p.name,c.name FROM products p JOIN categories c ON p.category_id=c.category_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT p.product_id,p.name,c.name FROM products p JOIN categories c ON p.category_id=c.category_id
```
</details>

### I-X2: Unsold products

**Level:** Intermediate

Return product IDs absent from order lines.

**What to notice:** Correlated NOT EXISTS.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT p.product_id FROM products p WHERE NOT EXISTS(SELECT 1 FROM order_lines l WHERE l.product_id=p.product_id)
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT p.product_id FROM products p WHERE NOT EXISTS(SELECT 1 FROM order_lines l WHERE l.product_id=p.product_id)
```
</details>

### I-X3: Customer order counts

**Level:** Intermediate

Return customer ID and number of orders including zero-order customers.

**What to notice:** LEFT JOIN and NULL-aware counts.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT c.customer_id,COUNT(o.order_id) FROM customers c LEFT JOIN orders o ON o.customer_id=c.customer_id GROUP BY c.customer_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT c.customer_id,COUNT(o.order_id) FROM customers c LEFT JOIN orders o ON o.customer_id=c.customer_id GROUP BY c.customer_id
```
</details>

### I-X4: Average catalogue price

**Level:** Intermediate

Return category ID and average price rounded to two decimal places.

**What to notice:** Cast before AVG in SQL Server to avoid integer averaging.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT category_id,ROUND(AVG(list_price_cents),2) FROM products GROUP BY category_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT category_id,ROUND(AVG(CAST(list_price_cents AS DECIMAL(28,6))),2) FROM products GROUP BY category_id
```
</details>

### I-X5: Order/ticket overlap

**Level:** Intermediate

Return IDs of customers appearing in both orders and support tickets.

**What to notice:** INTERSECT is portable.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT customer_id FROM orders INTERSECT SELECT customer_id FROM support_tickets
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT customer_id FROM orders INTERSECT SELECT customer_id FROM support_tickets
```
</details>

### A-X1: Top product in each category

**Level:** Advanced

Return category ID and highest-priced product ID. Tie by smallest product ID.

**What to notice:** Portable ROW_NUMBER.

<details><summary>PostgreSQL reference</summary>

```sql
WITH t AS (SELECT category_id,product_id,ROW_NUMBER() OVER(PARTITION BY category_id ORDER BY list_price_cents DESC,product_id) rn FROM products) SELECT category_id,product_id FROM t WHERE rn=1
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH t AS (SELECT category_id,product_id,ROW_NUMBER() OVER(PARTITION BY category_id ORDER BY list_price_cents DESC,product_id) rn FROM products) SELECT category_id,product_id FROM t WHERE rn=1
```
</details>

### A-X2: Next reference price date

**Level:** Advanced

Return product ID, effective date and following effective date.

**What to notice:** Portable LEAD. Typed dates normalised for comparison.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT product_id,effective_on,LEAD(effective_on) OVER(PARTITION BY product_id ORDER BY effective_on) FROM price_history
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT product_id,effective_on,LEAD(effective_on) OVER(PARTITION BY product_id ORDER BY effective_on) FROM price_history
```
</details>

### A-X3: Ticket duration

**Level:** Advanced

Return average closed-ticket duration in days rounded to two decimals.

**What to notice:** Date subtraction versus DATEDIFF.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT ROUND(AVG(closed_on-opened_on),2) FROM support_tickets WHERE closed_on IS NOT NULL
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT ROUND(AVG(CAST(DATEDIFF(day,opened_on,closed_on) AS DECIMAL(28,6))),2) FROM support_tickets WHERE closed_on IS NOT NULL
```
</details>

### A-X4: Monthly orders

**Level:** Advanced

Return order month YYYY-MM and order count.

**What to notice:** TO_CHAR versus CONVERT.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT TO_CHAR(ordered_on,'YYYY-MM'),COUNT(*) FROM orders GROUP BY TO_CHAR(ordered_on,'YYYY-MM')
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT CONVERT(char(7),ordered_on,120),COUNT(*) FROM orders GROUP BY CONVERT(char(7),ordered_on,120)
```
</details>

### A-X5: Settlement by order

**Level:** Advanced

Return completed order IDs with revenue and settled payment total.

**What to notice:** Aggregate independently before joining.

<details><summary>PostgreSQL reference</summary>

```sql
WITH p AS (SELECT order_id,SUM(amount_cents) paid FROM payments WHERE status='Settled' GROUP BY order_id) SELECT o.order_id,o.net_cents,COALESCE(p.paid,0) FROM order_values o LEFT JOIN p ON p.order_id=o.order_id WHERE o.status='Completed'
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH p AS (SELECT order_id,SUM(amount_cents) paid FROM payments WHERE status='Settled' GROUP BY order_id) SELECT o.order_id,o.net_cents,COALESCE(p.paid,0) FROM order_values o LEFT JOIN p ON p.order_id=o.order_id WHERE o.status='Completed'
```
</details>

### M-X1: Hierarchy depth

**Level:** Mastery

Return employee ID and reporting depth from director.

**What to notice:** WITH RECURSIVE versus T-SQL recursive CTE.

<details><summary>PostgreSQL reference</summary>

```sql
WITH RECURSIVE t(employee_id,depth) AS (SELECT employee_id,0 FROM employees WHERE manager_id IS NULL UNION ALL SELECT e.employee_id,t.depth+1 FROM employees e JOIN t ON e.manager_id=t.employee_id) SELECT employee_id,depth FROM t
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH t(employee_id,depth) AS (SELECT employee_id,0 FROM employees WHERE manager_id IS NULL UNION ALL SELECT e.employee_id,t.depth+1 FROM employees e JOIN t ON e.manager_id=t.employee_id) SELECT employee_id,depth FROM t
```
</details>

### M-X2: Median order value

**Level:** Mastery

Return median completed order value in cents.

**What to notice:** Exact integer middle positions, decimal average.

<details><summary>PostgreSQL reference</summary>

```sql
WITH t AS (SELECT net_cents,ROW_NUMBER() OVER(ORDER BY net_cents,order_id) rn,COUNT(*) OVER() n FROM order_values WHERE status='Completed') SELECT AVG(net_cents) FROM t WHERE rn IN ((n+1)/2,(n+2)/2)
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH t AS (SELECT net_cents,ROW_NUMBER() OVER(ORDER BY net_cents,order_id) rn,COUNT(*) OVER() n FROM order_values WHERE status='Completed') SELECT AVG(CAST(net_cents AS DECIMAL(28,6))) FROM t WHERE rn IN ((n+1)/2,(n+2)/2)
```
</details>

### M-X3: As-of reference prices

**Level:** Mastery

For lines 1 to 100 return line ID and latest reference price at or before order date.

**What to notice:** Correlated top-one temporal lookup.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT l.line_id,(SELECT h.price_cents FROM price_history h WHERE h.product_id=l.product_id AND h.effective_on<=o.ordered_on ORDER BY h.effective_on DESC LIMIT 1) FROM order_lines l JOIN orders o ON o.order_id=l.order_id WHERE l.line_id<=100
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT l.line_id,(SELECT TOP (1) h.price_cents FROM price_history h WHERE h.product_id=l.product_id AND h.effective_on<=o.ordered_on ORDER BY h.effective_on DESC) FROM order_lines l JOIN orders o ON o.order_id=l.order_id WHERE l.line_id<=100
```
</details>

### M-X4: Revenue after returns

**Level:** Mastery

Return completed revenue, returned value at original discounted price and revenue after returns.

**What to notice:** Independent facts and quoted reserved identifier.

<details><summary>PostgreSQL reference</summary>

```sql
WITH s AS (SELECT SUM(net_cents) revenue FROM order_values WHERE status='Completed'),r AS (SELECT COALESCE(SUM(r.quantity*l.unit_price_cents*(100-l.discount_pct)/100),0) returned FROM "returns" r JOIN order_lines l ON r.line_id=l.line_id) SELECT revenue,returned,revenue-returned FROM s CROSS JOIN r
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH s AS (SELECT SUM(net_cents) revenue FROM order_values WHERE status='Completed'),r AS (SELECT COALESCE(SUM(r.quantity*l.unit_price_cents*(100-l.discount_pct)/100),0) returned FROM "returns" r JOIN order_lines l ON r.line_id=l.line_id) SELECT revenue,returned,revenue-returned FROM s CROSS JOIN r
```
</details>

### M-X5: Campaign window

**Level:** Mastery

Return campaign ID and contacted customers with completed purchases between contact date and day 30 inclusive.

**What to notice:** DATEADD versus date + integer. Aggregate the flag in a separate stage.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT cc.campaign_id,SUM(CASE WHEN EXISTS(SELECT 1 FROM orders o WHERE o.customer_id=cc.customer_id AND o.status='Completed' AND o.ordered_on BETWEEN cc.contacted_on AND cc.contacted_on+30) THEN 1 ELSE 0 END) FROM campaign_contacts cc GROUP BY cc.campaign_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH t AS (SELECT cc.campaign_id,CASE WHEN EXISTS(SELECT 1 FROM orders o WHERE o.customer_id=cc.customer_id AND o.status='Completed' AND o.ordered_on BETWEEN cc.contacted_on AND DATEADD(day,30,cc.contacted_on)) THEN 1 ELSE 0 END AS bought FROM campaign_contacts cc) SELECT campaign_id,SUM(bought) FROM t GROUP BY campaign_id
```
</details>

## Twenty further cross-engine challenges

These extend the original track to 40 questions, ten per level. Work from the prompt before opening either reference. The catalogue and command-line checker use the same exercise IDs. The added SQLite reference results are also checked against independent Python calculations on two datasets.

### B-X6: Affordable active catalogue

**Level:** Beginner

Return the ten least expensive active product IDs and prices, sorted by price then product ID.

**What to notice:** LIMIT and TOP restrict the final ordered result. The secondary key makes the selection reproducible.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT product_id,list_price_cents FROM products WHERE active=1 ORDER BY list_price_cents,product_id LIMIT 10
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT TOP (10) product_id,list_price_cents FROM products WHERE active=1 ORDER BY list_price_cents,product_id
```
</details>

### B-X7: Explicit missing-region order

**Level:** Beginner

Return customer IDs 1 to 30 plus customer 37 and their region IDs. Place unknown regions last, then sort by region and customer ID.

**What to notice:** Default NULL placement differs across engines. A CASE sort key makes the requirement explicit.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT customer_id,region_id FROM customers WHERE customer_id<=30 OR customer_id=37 ORDER BY CASE WHEN region_id IS NULL THEN 1 ELSE 0 END,region_id,customer_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT customer_id,region_id FROM customers WHERE customer_id<=30 OR customer_id=37 ORDER BY CASE WHEN region_id IS NULL THEN 1 ELSE 0 END,region_id,customer_id
```
</details>

### B-X8: Registration year counts

**Level:** Beginner

Return registration year as an integer and customer count, sorted by year.

**What to notice:** SQLite stores ISO text dates; PostgreSQL EXTRACT and SQL Server YEAR work with typed dates. Cast the year to an integer for consistent results.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT CAST(EXTRACT(YEAR FROM joined_on) AS INTEGER) AS yr,COUNT(*) FROM customers GROUP BY CAST(EXTRACT(YEAR FROM joined_on) AS INTEGER) ORDER BY yr
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT YEAR(joined_on) AS yr,COUNT(*) FROM customers GROUP BY YEAR(joined_on) ORDER BY yr
```
</details>

### B-X9: Product label prefixes

**Level:** Beginner

Return product IDs 1 to 20 and the first seven characters of each product name, ordered by ID.

**What to notice:** The substring operation is portable in intent, not identical in syntax. Positions are one-based in these examples.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT product_id,substring(name from 1 for 7) FROM products WHERE product_id<=20 ORDER BY product_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT product_id,SUBSTRING(name,1,7) FROM products WHERE product_id<=20 ORDER BY product_id
```
</details>

### B-X10: Late procurement receipts

**Level:** Beginner

Return supplier ID, received order count and late receipt count for suppliers with received orders. Sort by supplier ID. Receipt on the promised date is on time.

**What to notice:** Compare typed dates or ISO date text directly; conditional COUNT ignores NULL.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT supplier_id,COUNT(*),COUNT(CASE WHEN received_on>expected_on THEN 1 END) FROM purchase_orders WHERE status='Received' GROUP BY supplier_id ORDER BY supplier_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT supplier_id,COUNT(*),COUNT(CASE WHEN received_on>expected_on THEN 1 END) FROM purchase_orders WHERE status='Received' GROUP BY supplier_id ORDER BY supplier_id
```
</details>

### I-X6: Cheapest supplier offers

**Level:** Intermediate

Return product ID, supplier ID and wholesale cents for the cheapest offer per product. Preserve ties and sort by product then supplier.

**What to notice:** A grouped minimum can be joined back on product and cost to retain ties in all three engines.

<details><summary>PostgreSQL reference</summary>

```sql
WITH best AS (SELECT product_id,MIN(wholesale_cents) AS cost FROM supplier_products GROUP BY product_id) SELECT s.product_id,s.supplier_id,s.wholesale_cents FROM supplier_products s JOIN best b ON s.product_id=b.product_id AND s.wholesale_cents=b.cost ORDER BY s.product_id,s.supplier_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH best AS (SELECT product_id,MIN(wholesale_cents) AS cost FROM supplier_products GROUP BY product_id) SELECT s.product_id,s.supplier_id,s.wholesale_cents FROM supplier_products s JOIN best b ON s.product_id=b.product_id AND s.wholesale_cents=b.cost ORDER BY s.product_id,s.supplier_id
```
</details>

### I-X7: Completed sales coverage

**Level:** Intermediate

Return category ID, all product count and products with at least one completed sale. Preserve every category; sort by category ID.

**What to notice:** Precompute distinct sold products before the left joins. Counting the joined identifier excludes missing matches.

<details><summary>PostgreSQL reference</summary>

```sql
WITH sold AS (SELECT DISTINCT l.product_id FROM order_lines l JOIN orders o ON o.order_id=l.order_id WHERE o.status='Completed') SELECT c.category_id,COUNT(p.product_id),COUNT(s.product_id) FROM categories c LEFT JOIN products p ON p.category_id=c.category_id LEFT JOIN sold s ON s.product_id=p.product_id GROUP BY c.category_id ORDER BY c.category_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH sold AS (SELECT DISTINCT l.product_id FROM order_lines l JOIN orders o ON o.order_id=l.order_id WHERE o.status='Completed') SELECT c.category_id,COUNT(p.product_id),COUNT(s.product_id) FROM categories c LEFT JOIN products p ON p.category_id=c.category_id LEFT JOIN sold s ON s.product_id=p.product_id GROUP BY c.category_id ORDER BY c.category_id
```
</details>

### I-X8: Campaign response rates

**Level:** Intermediate

Return campaign ID, contacts, responses and response percentage rounded to two decimals. Include every campaign; zero-contact rates are undefined. Sort by ID.

**What to notice:** Use a noninteger numerator and NULLIF to avoid integer division and zero denominators. Group contacts before joining campaign headers.

<details><summary>PostgreSQL reference</summary>

```sql
WITH a AS (SELECT campaign_id,COUNT(*) AS n,SUM(responded) AS r FROM campaign_contacts GROUP BY campaign_id) SELECT c.campaign_id,COALESCE(a.n,0),COALESCE(a.r,0),ROUND(100.0*a.r/NULLIF(a.n,0),2) FROM campaigns c LEFT JOIN a ON a.campaign_id=c.campaign_id ORDER BY c.campaign_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH a AS (SELECT campaign_id,COUNT(*) AS n,SUM(responded) AS r FROM campaign_contacts GROUP BY campaign_id) SELECT c.campaign_id,COALESCE(a.n,0),COALESCE(a.r,0),ROUND(100.0*a.r/NULLIF(a.n,0),2) FROM campaigns c LEFT JOIN a ON a.campaign_id=c.campaign_id ORDER BY c.campaign_id
```
</details>

### I-X9: Average completed order value

**Level:** Intermediate

Return channel, completed order count, revenue cents and mean order cents rounded to two decimals. Sort by channel.

**What to notice:** SQL Server AVG of integers truncates; cast to a suitable decimal before averaging. SQLite AVG uses real arithmetic.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT channel,COUNT(*),SUM(net_cents),ROUND(AVG(net_cents),2) FROM order_values WHERE status='Completed' GROUP BY channel ORDER BY channel
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT channel,COUNT(*),SUM(net_cents),ROUND(AVG(CAST(net_cents AS DECIMAL(28,6))),2) FROM order_values WHERE status='Completed' GROUP BY channel ORDER BY channel
```
</details>

### I-X10: Open supply for inventory

**Level:** Intermediate

Return store and product IDs, snapshot stock and open purchase units for all inventory positions. Sort by store then product.

**What to notice:** The left join uses both store and product keys. Aggregate open supply before joining; it is not confirmed stock.

<details><summary>PostgreSQL reference</summary>

```sql
WITH supply AS (SELECT p.store_id,l.product_id,SUM(l.quantity) AS units FROM purchase_orders p JOIN purchase_lines l ON l.po_id=p.po_id WHERE p.status='Open' GROUP BY p.store_id,l.product_id) SELECT i.store_id,i.product_id,i.stock,COALESCE(s.units,0) FROM inventory i LEFT JOIN supply s ON s.store_id=i.store_id AND s.product_id=i.product_id ORDER BY i.store_id,i.product_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH supply AS (SELECT p.store_id,l.product_id,SUM(l.quantity) AS units FROM purchase_orders p JOIN purchase_lines l ON l.po_id=p.po_id WHERE p.status='Open' GROUP BY p.store_id,l.product_id) SELECT i.store_id,i.product_id,i.stock,COALESCE(s.units,0) FROM inventory i LEFT JOIN supply s ON s.store_id=i.store_id AND s.product_id=i.product_id ORDER BY i.store_id,i.product_id
```
</details>

### A-X6: Three-day support SLA

**Level:** Advanced

Return priority, valid closed ticket count and count resolved within three calendar days. Sort by priority. Exclude open and negative-duration cases.

**What to notice:** SQLite julianday differences, PostgreSQL date subtraction and SQL Server DATEDIFF produce elapsed calendar days.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT priority,COUNT(*),COUNT(CASE WHEN closed_on-opened_on<=3 THEN 1 END) FROM support_tickets WHERE closed_on>=opened_on GROUP BY priority ORDER BY priority
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT priority,COUNT(*),COUNT(CASE WHEN DATEDIFF(day,opened_on,closed_on)<=3 THEN 1 END) FROM support_tickets WHERE closed_on>=opened_on GROUP BY priority ORDER BY priority
```
</details>

### A-X7: Monthly running completed revenue

**Level:** Advanced

Return each calendar month, completed revenue cents and cumulative completed revenue cents in chronological order. Keep zero-sales months.

**What to notice:** Join dates to the common calendar, then aggregate to month grain before the explicit ROWS window.

<details><summary>PostgreSQL reference</summary>

```sql
WITH totals AS (SELECT c.month,SUM(CASE WHEN o.status='Completed' THEN o.net_cents ELSE 0 END) AS revenue FROM calendar c LEFT JOIN order_values o ON o.ordered_on=c.day GROUP BY c.month) SELECT month,revenue,SUM(revenue) OVER (ORDER BY month ROWS UNBOUNDED PRECEDING) FROM totals ORDER BY month
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH totals AS (SELECT c.month,SUM(CASE WHEN o.status='Completed' THEN o.net_cents ELSE 0 END) AS revenue FROM calendar c LEFT JOIN order_values o ON o.ordered_on=c.day GROUP BY c.month) SELECT month,revenue,SUM(revenue) OVER (ORDER BY month ROWS UNBOUNDED PRECEDING) FROM totals ORDER BY month
```
</details>

### A-X8: Competition and dense supplier ranks

**Level:** Advanced

Return product ID, supplier ID, wholesale cents, competition rank and dense rank within product from cheapest to most expensive. Sort by product, cost, supplier ID.

**What to notice:** RANK leaves gaps after ties; DENSE_RANK does not. Do not include the supplier ID in the ranking expression.

<details><summary>PostgreSQL reference</summary>

```sql
SELECT product_id,supplier_id,wholesale_cents,RANK() OVER (PARTITION BY product_id ORDER BY wholesale_cents),DENSE_RANK() OVER (PARTITION BY product_id ORDER BY wholesale_cents) FROM supplier_products ORDER BY product_id,wholesale_cents,supplier_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
SELECT product_id,supplier_id,wholesale_cents,RANK() OVER (PARTITION BY product_id ORDER BY wholesale_cents),DENSE_RANK() OVER (PARTITION BY product_id ORDER BY wholesale_cents) FROM supplier_products ORDER BY product_id,wholesale_cents,supplier_id
```
</details>

### A-X9: Seven-day stock movement window

**Level:** Advanced

For store 1 and product 1, return every calendar day, signed net movement and trailing seven-day net movement. Sort by day.

**What to notice:** Use the date spine to include quiet days. A ROWS frame over daily aggregates is portable and differs from a frame over sparse events.

<details><summary>PostgreSQL reference</summary>

```sql
WITH daily AS (SELECT c.day,COALESCE(SUM(m.delta),0) AS net FROM calendar c LEFT JOIN stock_movements m ON m.moved_on=c.day AND m.store_id=1 AND m.product_id=1 GROUP BY c.day) SELECT day,net,SUM(net) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) FROM daily ORDER BY day
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH daily AS (SELECT c.day,COALESCE(SUM(m.delta),0) AS net FROM calendar c LEFT JOIN stock_movements m ON m.moved_on=c.day AND m.store_id=1 AND m.product_id=1 GROUP BY c.day) SELECT day,net,SUM(net) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) FROM daily ORDER BY day
```
</details>

### A-X10: Repeated digital views

**Level:** Advanced

Return source, total sessions and number of sessions with at least two product-view events. Preserve sessions with no events; sort by source.

**What to notice:** Preaggregate event counts per session, not per visitor. A repeated event never creates a second session.

<details><summary>PostgreSQL reference</summary>

```sql
WITH views AS (SELECT session_id,COUNT(*) AS n FROM web_events WHERE event_type='Product view' GROUP BY session_id) SELECT s.source,COUNT(*),COUNT(CASE WHEN v.n>=2 THEN 1 END) FROM web_sessions s LEFT JOIN views v ON v.session_id=s.session_id GROUP BY s.source ORDER BY s.source
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH views AS (SELECT session_id,COUNT(*) AS n FROM web_events WHERE event_type='Product view' GROUP BY session_id) SELECT s.source,COUNT(*),COUNT(CASE WHEN v.n>=2 THEN 1 END) FROM web_sessions s LEFT JOIN views v ON v.session_id=s.session_id GROUP BY s.source ORDER BY s.source
```
</details>

### M-X6: Eligible next-month purchase cohorts

**Level:** Mastery

Return first completed-purchase cohort year and month as integers, cohort members and next-month retained members. Exclude December 2025 and later cohorts; sort chronologically.

**What to notice:** Use a zero-based month index (year times 12 plus month minus one) so December rolls into January. SQLite, EXTRACT and YEAR/MONTH derive it differently.

<details><summary>PostgreSQL reference</summary>

```sql
WITH purchases AS (SELECT DISTINCT customer_id,CAST(EXTRACT(YEAR FROM ordered_on) AS INTEGER)*12+CAST(EXTRACT(MONTH FROM ordered_on) AS INTEGER)-1 AS mi FROM orders WHERE status='Completed'), firsts AS (SELECT customer_id,MIN(mi) AS cohort FROM purchases GROUP BY customer_id) SELECT f.cohort/12 AS cohort_year,f.cohort%12+1 AS cohort_month,COUNT(*) AS members,COUNT(p.customer_id) AS retained FROM firsts f LEFT JOIN purchases p ON p.customer_id=f.customer_id AND p.mi=f.cohort+1 WHERE f.cohort<2025*12+11 GROUP BY f.cohort ORDER BY f.cohort
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH purchases AS (SELECT DISTINCT customer_id,YEAR(ordered_on)*12+MONTH(ordered_on)-1 AS mi FROM orders WHERE status='Completed'), firsts AS (SELECT customer_id,MIN(mi) AS cohort FROM purchases GROUP BY customer_id) SELECT f.cohort/12 AS cohort_year,f.cohort%12+1 AS cohort_month,COUNT(*) AS members,COUNT(p.customer_id) AS retained FROM firsts f LEFT JOIN purchases p ON p.customer_id=f.customer_id AND p.mi=f.cohort+1 WHERE f.cohort<2025*12+11 GROUP BY f.cohort ORDER BY f.cohort
```
</details>

### M-X7: Ordered session conversion

**Level:** Mastery

Return source, session count and counts with a qualifying view, cart after view, checkout after cart and purchase after checkout. Sort by source.

**What to notice:** Earliest qualifying stage positions enforce sequence; a purchase before checkout does not qualify. The stages describe events, not retail orders.

<details><summary>PostgreSQL reference</summary>

```sql
WITH v AS (SELECT session_id,MIN(event_no) AS n FROM web_events WHERE event_type='Product view' GROUP BY session_id), c AS (SELECT e.session_id,MIN(e.event_no) AS n FROM web_events e JOIN v ON v.session_id=e.session_id AND e.event_no>v.n WHERE e.event_type='Add to cart' GROUP BY e.session_id), k AS (SELECT e.session_id,MIN(e.event_no) AS n FROM web_events e JOIN c ON c.session_id=e.session_id AND e.event_no>c.n WHERE e.event_type='Checkout' GROUP BY e.session_id), p AS (SELECT e.session_id,MIN(e.event_no) AS n FROM web_events e JOIN k ON k.session_id=e.session_id AND e.event_no>k.n WHERE e.event_type='Purchase' GROUP BY e.session_id) SELECT s.source,COUNT(*),COUNT(v.n),COUNT(c.n),COUNT(k.n),COUNT(p.n) FROM web_sessions s LEFT JOIN v ON v.session_id=s.session_id LEFT JOIN c ON c.session_id=s.session_id LEFT JOIN k ON k.session_id=s.session_id LEFT JOIN p ON p.session_id=s.session_id GROUP BY s.source ORDER BY s.source
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH v AS (SELECT session_id,MIN(event_no) AS n FROM web_events WHERE event_type='Product view' GROUP BY session_id), c AS (SELECT e.session_id,MIN(e.event_no) AS n FROM web_events e JOIN v ON v.session_id=e.session_id AND e.event_no>v.n WHERE e.event_type='Add to cart' GROUP BY e.session_id), k AS (SELECT e.session_id,MIN(e.event_no) AS n FROM web_events e JOIN c ON c.session_id=e.session_id AND e.event_no>c.n WHERE e.event_type='Checkout' GROUP BY e.session_id), p AS (SELECT e.session_id,MIN(e.event_no) AS n FROM web_events e JOIN k ON k.session_id=e.session_id AND e.event_no>k.n WHERE e.event_type='Purchase' GROUP BY e.session_id) SELECT s.source,COUNT(*),COUNT(v.n),COUNT(c.n),COUNT(k.n),COUNT(p.n) FROM web_sessions s LEFT JOIN v ON v.session_id=s.session_id LEFT JOIN c ON c.session_id=s.session_id LEFT JOIN k ON k.session_id=s.session_id LEFT JOIN p ON p.session_id=s.session_id GROUP BY s.source ORDER BY s.source
```
</details>

### M-X8: Month-end support backlog

**Level:** Mastery

Return every calendar month and the number of tickets open at its end. Tickets closed on the final day are excluded; sort by month.

**What to notice:** A range join to month-end dates preserves months with no backlog. The end date is inclusive for opening and exclusive for closure.

<details><summary>PostgreSQL reference</summary>

```sql
WITH ends AS (SELECT month,MAX(day) AS last_day FROM calendar GROUP BY month) SELECT e.month,COUNT(t.ticket_id) FROM ends e LEFT JOIN support_tickets t ON t.opened_on<=e.last_day AND (t.closed_on IS NULL OR t.closed_on>e.last_day) GROUP BY e.month ORDER BY e.month
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH ends AS (SELECT month,MAX(day) AS last_day FROM calendar GROUP BY month) SELECT e.month,COUNT(t.ticket_id) FROM ends e LEFT JOIN support_tickets t ON t.opened_on<=e.last_day AND (t.closed_on IS NULL OR t.closed_on>e.last_day) GROUP BY e.month ORDER BY e.month
```
</details>

### M-X9: Return-adjusted store margin

**Level:** Mastery

Return store ID, return-adjusted completed revenue cents and simplified margin cents. Preserve every store; sort by ID. Returned quantities reverse original discounted price and cost.

**What to notice:** The return key is unique per line; aggregate financial facts before the store join. Quote the returns identifier consistently.

<details><summary>PostgreSQL reference</summary>

```sql
WITH f AS (SELECT o.store_id,l.net_cents-COALESCE(r.quantity,0)*l.unit_price_cents*(100-l.discount_pct)/100 AS revenue,l.cost_total_cents-COALESCE(r.quantity,0)*l.unit_cost_cents AS cost FROM line_values l JOIN orders o ON o.order_id=l.order_id LEFT JOIN "returns" r ON r.line_id=l.line_id WHERE o.status='Completed') SELECT s.store_id,COALESCE(SUM(f.revenue),0),COALESCE(SUM(f.revenue-f.cost),0) FROM stores s LEFT JOIN f ON f.store_id=s.store_id GROUP BY s.store_id ORDER BY s.store_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH f AS (SELECT o.store_id,l.net_cents-COALESCE(r.quantity,0)*l.unit_price_cents*(100-l.discount_pct)/100 AS revenue,l.cost_total_cents-COALESCE(r.quantity,0)*l.unit_cost_cents AS cost FROM line_values l JOIN orders o ON o.order_id=l.order_id LEFT JOIN "returns" r ON r.line_id=l.line_id WHERE o.status='Completed') SELECT s.store_id,COALESCE(SUM(f.revenue),0),COALESCE(SUM(f.revenue-f.cost),0) FROM stores s LEFT JOIN f ON f.store_id=s.store_id GROUP BY s.store_id ORDER BY s.store_id
```
</details>

### M-X10: Campaign association with complete follow-up

**Level:** Mastery

Return campaign ID, eligible contact count, response count and contacts with a completed purchase from contact date through day 30 inclusive. Require complete follow-up through 2025-12-31. Keep every campaign and sort by ID.

**What to notice:** Date modifiers, typed date plus integer and DATEADD implement the same cutoff. Aggregate the EXISTS flag in a separate stage for SQL Server. Association is not causation.

<details><summary>PostgreSQL reference</summary>

```sql
WITH eligible AS (SELECT campaign_id,customer_id,contacted_on,responded FROM campaign_contacts WHERE contacted_on+30<=DATE '2025-12-31'), flags AS (SELECT e.campaign_id,e.responded,CASE WHEN EXISTS(SELECT 1 FROM orders o WHERE o.customer_id=e.customer_id AND o.status='Completed' AND o.ordered_on>=e.contacted_on AND o.ordered_on<=e.contacted_on+30) THEN 1 ELSE 0 END AS bought FROM eligible e) SELECT c.campaign_id,COUNT(f.campaign_id),COALESCE(SUM(f.responded),0),COALESCE(SUM(f.bought),0) FROM campaigns c LEFT JOIN flags f ON f.campaign_id=c.campaign_id GROUP BY c.campaign_id ORDER BY c.campaign_id
```
</details>

<details><summary>SQL Server reference</summary>

```sql
WITH eligible AS (SELECT campaign_id,customer_id,contacted_on,responded FROM campaign_contacts WHERE DATEADD(day,30,contacted_on)<=CAST('2025-12-31' AS DATE)), flags AS (SELECT e.campaign_id,e.responded,CASE WHEN EXISTS(SELECT 1 FROM orders o WHERE o.customer_id=e.customer_id AND o.status='Completed' AND o.ordered_on>=e.contacted_on AND o.ordered_on<=DATEADD(day,30,e.contacted_on)) THEN 1 ELSE 0 END AS bought FROM eligible e) SELECT c.campaign_id,COUNT(f.campaign_id),COALESCE(SUM(f.responded),0),COALESCE(SUM(f.bought),0) FROM campaigns c LEFT JOIN flags f ON f.campaign_id=c.campaign_id GROUP BY c.campaign_id ORDER BY c.campaign_id
```
</details>

## Shut down

```bash
docker compose -f compose.engines.yml --profile postgres --profile sqlserver down
```

Data volumes remain. Removing volumes with `down -v` deletes the dedicated local training databases. Only do so when you intend to discard that data.

The setup uses pinned major engine versions rather than claiming identical behaviour across every release. SQL Server Developer edition is for development and testing, not production.
