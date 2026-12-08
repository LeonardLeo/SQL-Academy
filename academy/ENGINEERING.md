# Database engineering and query performance

This companion guide connects the writable labs to the larger retail database. Use the practice application for the assessed labs and a disposable exported database for experiments. The course uses SQLite; other database engines have different locking, typing and optimiser behaviour.

## Relational design and data types

A table has a defined grain. A primary key identifies a row; a foreign key relates it to another table. Do not put repeating order products into a comma-separated customer field. Split customers, orders and order lines so a customer can have many orders and each order can have multiple products. A separate line ID permits multiple lines. The inventory table uses a composite key because stock is specific to both a store and a product.

SQLite has type affinities, not the same strict type system as SQL Server or PostgreSQL. INTEGER cents avoid floating-point money calculations in this database. TEXT ISO dates sort in date order. A CHECK constraint rejects negative stock, while NOT NULL distinguishes a required value from missing data. A foreign key does not automatically imply a non-null value or create an index on the child table. Foreign-key enforcement must be enabled on each new SQLite connection.

Explore the schema in the Database tab or the SQL in [schema.sql](schema.sql). Identify the primary keys and relationships before joining tables.

## Writable labs

| Lab | Concepts | Test yourself |
| --- | --- | --- |
| L1 | INSERT, explicit column lists, unique keys | What happens if an ID is already present? |
| L2 | UPDATE, WHERE, constraint checks | Why inspect the affected rows before committing? |
| L3 | DELETE and foreign keys | Why can an unreferenced item be deleted but a referenced item cannot? |
| L4 | ALTER TABLE, defaults and NOT NULL | What happens to pre-existing rows when a column is added? |
| L5 | Views and derived values | Does a view store a second copy of the rows? |
| L6 | BEGIN and ROLLBACK | Which changes survive a rollback? |
| L7 | Indexes and EXPLAIN QUERY PLAN | Compare scan and search operations. |
| L8 | Triggers and integrity | Why must both a valid and invalid insertion be tested? |

Every submission starts from the same two-table fixture. It is evaluated against the expected resulting state and specific behaviour checks. The labs are deliberately disposable, not a production migration system.

### Transactions

Atomicity means changes in a transaction succeed or are undone together. Consistency means enforced constraints are respected. Isolation concerns visibility between concurrent transactions. Durability concerns committed changes surviving failures. The in-memory academy demonstrates atomic rollback and constraints, not durability or production concurrency.

On a disposable database, practise `BEGIN;`, a carefully filtered UPDATE, a SELECT to inspect the change, then `ROLLBACK;`. A successful COMMIT is different from rollback; do not perform this exercise against valuable data. SQLite serialises writers. Row-level locking examples for PostgreSQL need a different engine.

### Views and triggers

A normal view is a named query and is evaluated when read. A trigger reacts to a database event. The stock-guard exercise aborts invalid inserts; it does not reserve stock, deduct stock or implement a complete ordering system. Real systems also need transaction boundaries and concurrency tests.

## Larger database performance exercise

From the repository root, generate a disposable database or run the measured experiment:

```bash
python -m academy.export training-large.sqlite --seed 117 --scale 5
python -m academy.performance --scale 5 --seed 42
```

The benchmark uses the expanded order and line tables. It removes the customer/date and date-only indexes in memory, runs the same parameterised customer/date lookup seven times after warming the query, creates a composite index on customer_id and ordered_on, then repeats. It verifies identical rows and prints both plans and observed timings.

1. Identify the scan or search operation and the index name.
2. Explain why the leading equality column precedes the date range in the composite index.
3. Repeat with scale 1 and scale 5. Compare plans and measured medians, not just one execution.
4. Change the filter in a copy of the script and test whether the index still helps.
5. Explain the trade-off: indexes use storage and require maintenance during writes. A plan is chosen by the optimiser, not guaranteed by syntax. Measurements depend on hardware, workload and engine version.

The experiment is not an industry benchmark. It measures repeated execution on deterministic synthetic data. It never modifies an exported database.

## Transfer to other SQL dialects

SQLite uses LIMIT, ISO text date functions, INTEGER affinity and EXPLAIN QUERY PLAN. SQL Server uses TOP or OFFSET/FETCH, DATEADD/DATEDIFF and different execution-plan tools; PostgreSQL uses typed dates, INTERVAL and EXPLAIN ANALYZE. All three share the central principles of filtering, grouping, keys, joins, window functions and transactions, but check engine-specific behaviour before transferring code.

For more practice, implement an equivalent version of one capstone in another engine and document the syntax, plans and differences. The academy does not certify mastery of every database engine.
