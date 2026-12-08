# SQL Academy

Ocean Blue Sentries is a fictional retail business with sales, inventory, payments, suppliers, support tickets and website activity. The academy uses its database to teach SQL from basic queries to more demanding analytical and database engineering problems.

![Course overview](docs/academy/desktop-overview.jpg)

## Get started

Install Python 3.11 or later, then run these commands from the repository folder.

```bash
python -m pip install -r academy/requirements.txt
python -m academy.app
```

Open http://127.0.0.1:8000 in your browser. You do not need a database server for the SQLite lessons.

## What you can learn

| Level | Lessons | Query exercises | Writable labs | Projects | Chart challenges |
| --- | ---: | ---: | ---: | ---: | ---: |
| Beginner | 7 | 50 | 10 | 5 | 5 |
| Intermediate | 7 | 50 | 10 | 5 | 5 |
| Advanced | 7 | 50 | 10 | 5 | 5 |
| Mastery | 7 | 50 | 10 | 5 | 5 |
| **Total** | **28** | **200** | **40** | **20** | **20** |

The Course screen shows all four levels and your progress. Continue with the next unfinished lesson or choose a level directly. The [curriculum](academy/CURRICULUM.md) is also available in the repository. Each lesson explains the idea in plain language, shows how it connects to previous lessons and includes examples with expected results. You can run your own queries, inspect the database and ask for hints.

The editor highlights SQL and suggests keywords, table names and columns as you type. Press Ctrl+Space for suggestions or Tab to accept one. The practice workspace also lists the columns, types and keys of each table without leaving the editor. Your drafts and completed exercises are stored in your browser.

![SQL practice and database reference](docs/academy/desktop-practice.jpg)

## Chart Studio

![Chart Studio assessment](docs/academy/desktop-studio.jpg)

Given a business question and a chart description, write the SQL that should produce its data. Run your query to draw your own chart and compare it with the target. The target can be hidden if you prefer to work from the brief alone.

Submit your query for a mark out of 100. The assessment checks the requested columns, categories, numeric values and display order using two databases generated with different seeds and sizes. Correct values receive partial credit even when the full answer is wrong. A new attempt does not erase your previous marks. Opening the reference answer marks subsequent attempts as assisted.

There are 20 chart challenges, five at each level. They cover bars, grouped and stacked columns, line charts, scatter plots and funnels. Chart Studio has its own scores and attempt history, separate from ordinary course progress.

[Read the Chart Studio guide](academy/CHART-STUDIO.md) for the marking rules and task list.

## The training database

![Interactive database relationship explorer](docs/academy/desktop-database.jpg)

The standard dataset has 117,854 records in 24 tables, plus two views. It covers a fictional retail business during 2023 to 2025.

| Domain | Tables |
| --- | --- |
| Customers and organisation | customers, regions, stores, employees |
| Retail and finance | products, categories, orders, order_lines, payments, returns, price_history |
| Procurement and stock | suppliers, supplier_products, purchase_orders, purchase_lines, inventory, stock_movements |
| Service and fulfilment | support_tickets, shipment_events |
| Digital activity and marketing | campaigns, campaign_contacts, web_sessions, web_events |
| Dates | calendar |

The data includes customers without orders, unknown regions, repeated website events, partial returns, split payments and deliveries with no recorded arrival. Completed orders are the usual basis for sales measures. Monetary values are stored as integer cents. The inventory snapshot is generated separately from stock movements, so it cannot be treated as a reconciled closing balance.

Inspect the [core schema](academy/schema.sql) and [operational schema](academy/expansion.sql), or use the database explorer to follow declared foreign keys between connected tables.

### Work with a larger database

```bash
python -m academy.export training-large.sqlite --seed 117 --scale 20
python -m academy.performance --scale 5 --seed 42
```

The scale 20 export has 2,310,232 physical records, including 120,000 orders and 689,558 web events. The scale 5 performance exercise compares an indexed and unindexed query, verifies that the results match and reports the measured timings. Read the [database engineering guide](academy/ENGINEERING.md) for more detail.

## Labs and projects

The writable labs let you practise inserts, updates, schema changes, transactions, indexes and triggers. Each submission starts with a disposable database. The 20 [projects](academy/PROJECTS.md) give you longer business assignments with deliverables, checks and marks for self-assessment.

## PostgreSQL and SQL Server

The [native engine guide](academy/ENGINES.md) explains how to start PostgreSQL 16 and SQL Server 2022 Developer with Docker. Both load the same training tables with typed dates and constraints. There are 20 additional cross-engine questions with a command-line answer checker and a native transaction exercise.

The browser editor, Chart Studio and the 40 assessed labs run on SQLite. The native track is separate. The full course has not been ported to PostgreSQL and SQL Server.

<details>
<summary>Explore the other workspaces</summary>

![Learning workspace](docs/academy/desktop-learn.jpg)
![Writable labs](docs/academy/desktop-lab.jpg)
![Independent projects](docs/academy/desktop-projects.jpg)
![Native database engines](docs/academy/desktop-engines.jpg)

[Mobile course](docs/academy/mobile-overview.jpg) | [Mobile learning](docs/academy/mobile-learn.jpg) | [Mobile practice](docs/academy/mobile-practice.jpg) | [Mobile Chart Studio](docs/academy/mobile-studio.jpg)

[Funnel](docs/academy/desktop-funnel.jpg) | [Trend](docs/academy/desktop-trend.jpg) | [Scatter](docs/academy/desktop-scatter.jpg)

</details>

## Original notebooks and workbook

The original SQL Server notebook and offline SQLite workbook remain available.

- [Original SQL Server notebook](SQL%20Practice%20Questions%20Notebook.ipynb)
- [Executable SQLite notebook](SQL%20Fundamentals.ipynb)
- [Original workbook documentation](docs/ORIGINAL-WORKBOOK.md)
- [Offline workbook](docs/workbook.html)

## Test the academy

```bash
python -m pip install -r academy/requirements.txt
python -m pytest academy -q
python -m pytest test_workbook.py -q
```

GitHub Actions runs the query and lab tests, verifies the larger exports, checks both native databases and exercises the live interface on desktop and mobile. Passing the supplied examples does not prove a query works for all possible data. The [redesign validation](https://github.com/LeonardLeo/SQL-Academy/actions/runs/48083672322) includes 81 automated tests and browser checks at desktop and mobile sizes. The [native engine checks](https://github.com/LeonardLeo/SQL-Academy/actions/runs/48083672332) and [original workbook checks](https://github.com/LeonardLeo/SQL-Academy/actions/runs/48083672272) also passed. The academy is designed for local study. Do not expose the unauthenticated development server to a network.
