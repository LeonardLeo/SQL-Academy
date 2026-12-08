# Database engineering and query performance

The writable labs teach you to change data and database structures without touching the retail training database. Use an exported copy when you want to experiment with larger tables.

## How tables fit together

A primary key identifies a row. A foreign key refers to a key in another table. Rather than storing several products in a single customer field, store customers, orders and order lines in separate tables. One customer can place several orders and each order can have several lines. The inventory table uses two columns as its primary key because stock belongs to both a store and a product.

SQLite uses type affinities rather than the same strict types as PostgreSQL and SQL Server. This database uses integer cents for money and ISO text dates. CHECK rejects values outside a stated rule, such as negative stock. NOT NULL makes a value mandatory. A foreign key does not automatically require a value or create an index on the referencing column. Enable foreign key enforcement on every new SQLite connection.

Open the Database tab or read [schema.sql](schema.sql) and [expansion.sql](expansion.sql) to see the relationships.

## Writable labs

The 40 labs are organised by level. Every submission starts with a fresh, two-table database, and the checker examines both data and behaviour.

| Level | What to practise |
| --- | --- |
| Beginner | INSERT, UPDATE, explicit columns, filters and arithmetic |
| Intermediate | DELETE, related records, lookup tables, constraints and schema changes |
| Advanced | Views, transactions, savepoints, temporary tables and indexes |
| Mastery | Triggers, composite staging keys, partial indexes and safe schema migration |

For the first eight labs, try answering these questions as you work.

| Lab | Question |
| --- | --- |
| L1 | What happens if the ID you insert already exists? |
| L2 | How do you verify which rows an update changed? |
| L3 | Why can one item be deleted while another is referenced by a purchase? |
| L4 | What happens to existing rows when a column receives a default? |
| L5 | Does the view store a copy of the underlying rows? |
| L6 | Which changes survive a rollback? |
| L7 | What is the difference between a scan and an indexed search? |
| L8 | How would you test both a valid and an invalid insertion? |

### Transactions

A transaction lets you treat several changes as one unit. Atomicity means the changes succeed or are undone together. Consistency means the database continues to satisfy its enforced constraints. Isolation deals with what concurrent transactions can see. Durability deals with committed changes surviving a failure.

Try BEGIN, an UPDATE with a careful WHERE condition, a SELECT to inspect the change and ROLLBACK. The academy uses a disposable in-memory database. It demonstrates rollback and constraints, not durable storage or concurrent production workloads. SQLite serialises writers. PostgreSQL and SQL Server have different locking rules.

### Views and triggers

A view is a named query. A trigger runs when a particular database event occurs. In L8 the trigger rejects an invalid purchase, but it does not reserve or deduct stock. A complete ordering system needs additional logic, transaction boundaries and tests of concurrent activity.

## Query performance on a larger database

From the repository root, run:

```bash
python -m academy.export training-large.sqlite --seed 117 --scale 5
python -m academy.performance --scale 5 --seed 42
```

The performance script removes the two relevant order indexes in memory, warms the query and measures seven runs of the same customer and date lookup. It then creates an index on customer_id and ordered_on and repeats the measurements. It checks that the rows remain identical.

1. Read both execution plans. Find the scan or indexed search and the index name.
2. Explain why the equality filter on customer_id comes before the date range in this index.
3. Run the experiment at scale 1 and scale 5. Compare median timings and plans rather than one execution.
4. Change the filter in a copy of the script and see whether the index is still useful.
5. Consider how additional indexes use storage and require maintenance when records change.

The script measures this particular query on synthetic data. Hardware, data distribution and engine version can change the result. It does not modify the exported database.

## Other database engines

SQLite uses LIMIT, ISO text date functions and EXPLAIN QUERY PLAN. SQL Server uses TOP or OFFSET/FETCH, DATEADD, DATEDIFF and its own plan tools. PostgreSQL supports typed dates, INTERVAL and EXPLAIN ANALYZE. The underlying ideas about joins, keys, aggregation and transactions remain the same.

Try the [native engine exercises](ENGINES.md) to see where the syntax and behaviour differ.
