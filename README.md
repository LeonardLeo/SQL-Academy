# SQL Academy

Learn SQL through the operations of Ocean Blue Sentries, a fictional retail business. Start with reading tables and filtering records, then work towards multi-table analytics, database engineering, window functions, temporal queries, cohorts, financial reconciliation and query optimisation.

![SQL Academy learning workspace](docs/academy/desktop-learn.jpg)

## Start learning

```bash
python -m pip install -r academy/requirements.txt
python -m academy.app
```

Open **http://127.0.0.1:8000**. The browser academy runs locally with Python 3.11+ and SQLite. No external database server or account is needed for the main learning path.

| Level | Modules | Assessed queries | Writable labs | Projects |
| --- | ---: | ---: | ---: | ---: |
| Beginner | 7 | 50 | 10 | 5 |
| Intermediate | 7 | 50 | 10 | 5 |
| Advanced | 7 | 50 | 10 | 5 |
| Mastery | 7 | 50 | 10 | 5 |
| **Total** | **28** | **200** | **40** | **20** |

Every module explains the concept in simple language, connects it to earlier and later techniques, and provides prerequisites, detailed teaching notes, a worked database example, a miniature example with expected results, common pitfalls, dialect notes, exercises, hints and solutions.

The [complete curriculum](academy/CURRICULUM.md), [project briefs and assessment rubrics](academy/PROJECTS.md) and [database engineering guide](academy/ENGINEERING.md) are also available as text.

## Practise interactively

![SQL editor, feedback and query results](docs/academy/desktop-practice.jpg)

Write queries in the local SQL editor, run them and check your answer. Syntax highlighting distinguishes keywords, functions, relations, numbers, comments and strings. Autocomplete suggests keywords, tables and columns; it also recognises simple table aliases. Use Ctrl+Space for suggestions and Tab to accept them. Progress, drafts and solution-assisted completions are saved in the current browser.

The assessed query exercises compare values, duplicates, column order and explicit sorting requirements on two independently generated datasets of different sizes. Equivalent SQL is accepted. Results are bounded; up to 100 rows are shown in the preview. Passing the supplied cases is not proof that a query is correct for every possible input.

<details>
<summary>Writable labs, database explorer, projects and native engines</summary>

![Writable SQL lab](docs/academy/desktop-lab.jpg)

![Database explorer](docs/academy/desktop-database.jpg)

![Independent project workspace](docs/academy/desktop-projects.jpg)

![Native SQL engine workspace](docs/academy/desktop-engines.jpg)

</details>

## Training database

The 24-table database represents a fictional retail business across 2023–2025. The standard dataset contains 1,200 customers, 6,000 orders, 14,558 order lines, 12,000 web sessions, 34,373 web events and **117,854 physical records**. The generator supports scales 1–20; the largest configured scale is 120,000 orders and 240,000 web sessions.

| Domain | Tables |
| --- | --- |
| Customers and organisation | customers, regions, stores, employees |
| Retail and finance | products, categories, orders, order_lines, payments, returns, price_history |
| Procurement and stock | suppliers, supplier_products, purchase_orders, purchase_lines, inventory, stock_movements |
| Service and fulfilment | support_tickets, shipment_events |
| Digital activity and marketing | campaigns, campaign_contacts, web_sessions, web_events |
| Dates | calendar |

The `line_values` and `order_values` views provide line-level and order-level measures. Monetary amounts are integer cents. Completed orders are the default for sales metrics. Revenue is net of discounts and before returns unless otherwise specified. Payments, returns, stock snapshots and stock movements have distinct meanings and grains. The independently generated stock snapshot is not a closing balance derived from the movement ledger.

Use the data explorer or inspect [the core schema](academy/schema.sql) and [expanded operational schema](academy/expansion.sql). The data intentionally contains missing region values, unsold products, unpurchased customers, anonymous sessions, repeated events, split and incomplete payments, partial returns and undelivered dispatches.

### Larger databases and query performance

```bash
python -m academy.export training-large.sqlite --seed 117 --scale 5
python -m academy.performance --scale 5 --seed 42
```

The scale-5 database contains 6,000 customers, 30,000 orders, 73,235 order lines, 60,000 sessions, 172,099 web events and 89,211 stock movements. The index experiment compares measured execution plans and timings, checks result equality, and discusses the cost of maintaining indexes. The scale-20 export was also successfully exercised in CI, including 120,000 orders, 240,000 web sessions and 689,558 web events. Increase scale for independent practice in a SQLite client. The browser academy uses the standard dataset.

## Writable database labs and independent projects

The 40 labs progress from basic record changes to composite keys, constraints, views, transactions, savepoints, temporary tables, indexes, triggers and schema migrations. Each submission uses a disposable database and checks the expected state or behaviour.

The 20 projects cover retail performance, supplier reliability, digital behaviour, support and fulfilment, financial exposure, temporal analysis and data quality. Each brief includes prerequisites, a business scenario, tasks, deliverables, verification checks and a rubric. Projects are self-assessed rather than automatically graded.

## PostgreSQL and SQL Server

The [native engine guide](academy/ENGINES.md) provides real PostgreSQL 16 and SQL Server 2022 Developer training environments with Docker Compose. Each loads the same 24-table dataset, with typed dates and database constraints. The separate native track includes 20 cross-engine challenges, five per level, with equivalent SQLite results, engine-specific examples and a command-line answer checker.

Follow the guide to configure unique local passwords and, for SQL Server, review and accept its licence terms. The native engines use local database connections, not SQLite emulation. Both support a read-only student account and a native transactional DDL exercise. The browser editor and 40 assessed labs remain SQLite-based; the complete 200-query bank has not been ported to both native engines.

## Original notebooks and workbook

The original SQL Server practice notebook and its 26-query SQLite workbook remain available as separate introductory resources.

[Original workbook documentation](docs/ORIGINAL-WORKBOOK.md) · [Downloadable offline workbook](docs/workbook.html) · [Original notebook](SQL%20Practice%20Questions%20Notebook.ipynb) · [Executable notebook](SQL%20Fundamentals.ipynb)

## Verification

```bash
python -m pip install -r academy/requirements.txt
python -m pytest academy -q
python -m pytest test_workbook.py -q
```

The automated workflows validate SQL exercises on two datasets, miniature examples, lab behaviour, database integrity, export, query plans, resource limits, the browser interface at desktop and mobile sizes, and equivalent queries on native PostgreSQL and SQL Server containers. The original workbook has a separate regression workflow.

[Academy validation](https://github.com/LeonardLeo/SQL-Academy/actions/runs/48059458114) · [Native engine validation](https://github.com/LeonardLeo/SQL-Academy/actions/runs/48059458035) · [Original workbook validation](https://github.com/LeonardLeo/SQL-Academy/actions/runs/48059458017)

This is a local educational application, not a hosted multi-user platform or a professional certification. Do not expose the development server to a network.
