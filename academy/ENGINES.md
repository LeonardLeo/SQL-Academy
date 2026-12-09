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

Provisioning refuses a populated target. Choose a fresh, dedicated container. The verification command compares results with the original SQLite dataset, checks read-only permissions, and reports each passed exercise. It also executes the five portable audit statements in [mastery project M-P5](MASTERY-WALKTHROUGHS.md) on the same native instance and checks the complete ordered results against SQLite. The native lab verifies transactional DDL, a data update, an index and rollback on the local instance.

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

The CLI compares the supplied query with the SQLite reference on the matching seed and scale, prints feedback and displays up to 100 result rows. The native exercises form a separate track. The 200 SQLite exercises have not all been translated. Provision with --seed and --scale and pass the same values to verification and practice if you use a different dataset.

For writable native practice, run `python -m academy.engines lab postgres` or `python -m academy.engines lab sqlserver`. The guided transaction exercise creates a table, writes records, creates an index and rolls back. The function checks that the temporary exercise table is absent afterwards. Read the native_lab function in [engines.py](engines.py) to follow the steps. The 40 assessed SQLite labs have not been ported in full to either native engine.

## Twenty native cross-engine challenges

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

## Shut down

```bash
docker compose -f compose.engines.yml --profile postgres --profile sqlserver down
```

Data volumes remain. Removing volumes with `down -v` deletes the dedicated local training databases. Only do so when you intend to discard that data.

The setup uses pinned major engine versions rather than claiming identical behaviour across every release. SQL Server Developer edition is for development and testing, not production.
