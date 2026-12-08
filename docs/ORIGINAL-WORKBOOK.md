# SQL Fundamentals and Business Queries

Ocean Blue Sentries is a small retail database for practising SQL. The exercises cover everyday questions about customers, orders, products and sales, including filtering, joins, aggregation and safe updates. A separate SQLite workbook makes the queries reproducible without a SQL Server installation.

![SQL workbook showing orders per customer](screenshots/desktop-base.jpg)

[Open the workbook file](workbook.html) and use GitHub's download raw file option, then open it locally in a browser. The workbook is read-only and displays results from executed SQL. It does not run arbitrary queries.

## The database

The learning data contains 10 customers, 15 products, 15 orders and 15 order lines. The numeric values, transaction dates and product names come from the original notebook; unnecessary contact fields are omitted and customer names are replaced by generic labels. Prices and amounts are stored as integer cents.

| Table | Purpose |
| --- | --- |
| customers | Customer identifiers and state codes |
| products | Product names, prices and stock |
| sales | Order headers, customer references and dates |
| order_items | Product, quantity and line price for each order |
| order_totals | Calculated order-level units and revenue |

The category and shipping tables in [the illustrative extension](../sql/illustrative_extension.sql) supply example values for questions that could not be answered using the original schema. These assignments are not observations of actual customer behaviour.

## Exercises

| Group | Exercises | Concepts |
| --- | --- | --- |
| Selection and filtering | 1–3, 11–12 | WHERE, comparisons, date ranges |
| Safe data changes | 4–5 | UPDATE, INSERT, DELETE, rollback |
| Aggregation and joins | 6–10, 13–18, 21, 24–25 | GROUP BY, LEFT JOIN, COUNT, SUM, AVG, ranking and ties |
| Illustrative extensions | 19–20, 22–23 | Category and shipping analysis |
| Reconciliation | 26 | Header amounts versus calculated order lines |

The [exercise definitions](../sql/exercises.json) contain all 26 SQL statements and their descriptions. Queries that modify data use a savepoint and roll back before the next exercise. Foreign keys remain enabled.

![Illustrative category exercise](screenshots/desktop-extension.jpg)

## Order-level calculations

Order counts are based on sale IDs, not quantities. Average order value and average units are calculated after grouping order lines by sale ID. Customers with no orders remain visible in the customer order-count query, and highest or lowest value queries retain tied results.

Revenue is calculated as quantity multiplied by the recorded line price. Updating the current product price does not change historical line prices.

## Reconciliation findings

![Reconciliation audit with all 12 discrepancies](screenshots/desktop-audit.jpg)

The original order header amounts do not always match the sum of their associated order lines.

| Metric | Result |
| --- | ---: |
| Orders | 15 |
| Units sold | 18 |
| Recorded header total (cents) | 1,176,299 |
| Calculated line revenue (cents) | 1,116,596 |
| Net difference (cents) | 59,703 |
| Orders with a discrepancy | 12 |

The recorded values have been retained rather than silently adjusted. The difference is a reconciliation finding in this learning dataset, not proof of a particular cause. Revenue exercises consistently use line-derived amounts.

## Run locally

Requires Python 3.11 or later.

```bash
python -m pip install -r requirements.txt
python -m pytest test_workbook.py -q
python workbook.py
```

Open `results/workbook.html` to inspect the SQL statements and results. The complete [query results JSON](queries.json) is also available.

To run the executable notebook:

```bash
python -m pip install -r requirements-notebook.txt
jupyter notebook "SQL Fundamentals.ipynb"
```

The [original SQL Server notebook](../SQL%20Practice%20Questions%20Notebook.ipynb) is preserved unchanged. The [SQLite notebook](../SQL%20Fundamentals.ipynb) contains the corrected, executable exercises and provides an executable version of the original exercises.

## Validation

Seven automated tests check exercise execution, order and unit counts, revenue reconciliation, multi-line orders, customers without orders, foreign-key enforcement, rollback isolation, tied results, date filtering and notebook consistency. The Jupyter notebook is executed in CI, and Chromium checks exercise selection, navigation, results and layouts at desktop and mobile widths.

[Validation workflow and execution evidence](https://github.com/LeonardLeo/SQL-Fundamentals-and-Business-Queries/actions/runs/48042765571).

This is a deliberately small SQL learning project. The dataset does not support broad commercial conclusions, and the browser workbook presents precomputed results rather than a live database.
