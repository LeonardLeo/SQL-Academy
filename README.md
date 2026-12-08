# SQL Fundamentals and Business Queries

Ocean Blue Sentries is a fictional retail business used to teach SQL through practical business questions. The learning environment starts with selecting and filtering data and progresses to analytical SQL, customer behaviour, financial reconciliation, database design and query performance.

![SQL Academy learning workspace](docs/academy/desktop-learn.jpg)

## Start learning

```bash
python -m pip install -r academy/requirements.txt
python -m academy.app
```

Open **http://127.0.0.1:8000** in a browser. The academy runs locally with Python 3.11+ and SQLite. No database server or account is required.

- **Learn:** read a module, review worked examples and try the lesson queries.
- **Practice SQL:** write and run your own queries, request hints, check answers and reveal solutions when needed.
- **Writable labs:** practise INSERT, UPDATE, DELETE, ALTER TABLE, views, transactions, indexes and triggers on disposable databases.
- **Database:** explore table definitions, primary and foreign keys, record counts and sample rows.
- **Projects:** complete independent assignments that combine several skills.

Progress and drafts are saved in the current browser. A solution-assisted completion is distinguished from an independent pass.

![SQL practice editor, feedback and query results](docs/academy/desktop-practice.jpg)

<details>
<summary>Writable labs and database explorer</summary>

![Writable SQL lab with executed statement and resulting inventory](docs/academy/desktop-lab.jpg)

![Training database explorer and foreign-key relationships](docs/academy/desktop-database.jpg)

</details>

## Learning pathway

| Level | Modules | Assessed queries | Writable labs | Independent project |
| --- | --- | ---: | ---: | --- |
| Beginner | Reading tables; expressions and filters; aggregation | 18 | 2 | Catalogue and inventory briefing |
| Intermediate | Relationships and joins; business metrics; subqueries and CTEs | 18 | 2 | Retail performance review |
| Advanced | Window functions; time series and missing periods; data quality and dimensional analysis | 18 | 2 | Order and payment audit |
| Mastery | Cohorts and customer behaviour; multi-grain financial analysis; complex analytical patterns | 18 | 2 | Customer lifecycle and financial exposure |

The [complete curriculum](academy/CURRICULUM.md) explains the prerequisites, concepts, worked examples and dialect notes. The [project briefs](academy/PROJECTS.md) include assessment rubrics. The [database engineering guide](academy/ENGINEERING.md) covers relational design, constraints, transactions, indexes and query plans.

## Training database

The academy uses a separate, deterministic synthetic database covering 2023–2025. It is designed to expose realistic SQL problems: customers without orders, missing regions, multi-line orders, cancelled and pending orders, split and incomplete payments, partial returns, unsold products and employee reporting relationships.

| Table | Grain |
| --- | --- |
| customers | One registered customer |
| products | One catalogue product |
| categories | One product category |
| regions | One geographical region |
| stores | One store |
| employees | One employee |
| orders | One order header |
| order_lines | One product line within an order |
| payments | One payment attempt or settlement |
| returns | One returned order line |
| inventory | One store/product stock record |
| calendar | One calendar day |

Two views, `line_values` and `order_values`, calculate line and order measures. Monetary amounts use integer cents. Completed orders are the default for sales metrics; line revenue is after discounts and before returns. Payments, returns and revenue have distinct grains and meanings.

The standard dataset has 1,200 customers, 80 products, 6,000 orders and 14,558 order lines. For independent practice in a SQLite client, export a larger database:

```bash
python -m academy.export training-large.sqlite --seed 117 --scale 5
python -m academy.performance --scale 5 --seed 42
```

The larger example (seed 117, scale 5) has 6,000 customers, 30,000 orders, 73,235 order lines, 31,691 payment records and 4,069 return records. The performance exercise compares measured plans and timings before and after creating a composite index and checks that results remain identical.

## How assessment works

The 72 query exercises compare results against reference SQL on two independently generated datasets of different sizes. Equivalent queries are accepted; duplicate counts, data values, column order and any explicit ordering requirement are checked. Hints and revealed solutions support independent practice rather than requiring an exact SQL string.

The eight writable labs check resulting database state and required behaviours. Every submission starts from a fresh fixture. The independent projects use rubrics and require self-assessment; they are not automatically graded.

This is a local learning tool rather than a formal examination or professional certification. Passing the supplied checks does not prove correctness for every possible database. The query editor is read-only and uses bounded execution; writable work is isolated in disposable in-memory databases. Do not expose the unauthenticated development server to a network.

## Original workbook and notebooks

The original 15-order SQL Server learning project is preserved alongside the expanded academy. It has a separate SQLite workbook with 26 reproducible exercises and a reconciliation audit.

[Open the original interactive workbook](docs/workbook.html) by downloading the raw HTML file and opening it in a browser. See the [original workbook documentation](docs/ORIGINAL-WORKBOOK.md), [SQL Server notebook](SQL%20Practice%20Questions%20Notebook.ipynb) and [executable SQLite notebook](SQL%20Fundamentals.ipynb).

## Verification

```bash
python -m pip install -r academy/requirements.txt
python -m pytest academy -q
python -m pytest test_workbook.py -q
```

The academy and original workbook have separate GitHub Actions workflows. The academy tests reference queries on both datasets, database integrity, grading, lab behaviour, resource limits, database export and query plans. Chromium exercises the live application at desktop and mobile widths.

[Academy validation](https://github.com/LeonardLeo/SQL-Fundamentals-and-Business-Queries/actions/runs/48048627505) · [Original workbook validation](https://github.com/LeonardLeo/SQL-Fundamentals-and-Business-Queries/actions/runs/48048627707)
