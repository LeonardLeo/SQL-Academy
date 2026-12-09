# Native writable lab reference verification

The original 40 lab IDs, difficulty levels and SQLite learner assessments remain the denominator. The native inventory contains fixed PostgreSQL and SQL Server reference statements for each ID. This is not an arbitrary learner SQL grading service.

## Verified scope and how to run

Use only the dedicated loopback Docker instances described in [ENGINES.md](ENGINES.md), never an existing business database. Configure the local credentials, start the appropriate engine and provision the original training database first. The verifier needs the dedicated administrator for database creation and deletion; it uses the existing read-only student role to fingerprint the retail tables.

```bash
python -m academy.native_lab_verify postgres --report native-labs-postgres.json
python -m academy.native_lab_verify sqlserver --report native-labs-sqlserver.json
python -m academy.native_lab_verify sqlserver --lab L38 --report native-lab-L38.json
```

Each command executes only checked-in reference statements. No SQL file, database name, arbitrary connection string or submitted statement is accepted. Each lab receives a new uniquely named database containing only the three items and two purchases of the original SQLite fixture. The verifier confirms the active database, compares the resulting table/view inventory, columns, rows, primary/foreign keys and relevant defaults with SQLite, checks index metadata, explicit transaction behaviour and constraint/trigger rejection. It closes the database connection, drops the generated database, and checks that it no longer exists. A failed create does not authorize a drop. The retail fingerprint compares visible base-table contents and schema metadata before and after the suite; it is not a comprehensive server-state attestation.

The earlier 15-lab DML smoke runner in native_labs.py remains an additional independent transactional-schema check. Do not add its passes to the 40-lab coverage denominator.

The lab fixture is fixed, unlike the two generated retail datasets. CI runs the full writable suite once per engine (in the seed-42 matrix jobs), and the read-only curriculum on both dataset seeds. Review individual result records and the exact commit before reporting completion. Reports produced by earlier candidates may not include the later stronger key, multi-row trigger and fingerprint checks.

## Dialect-specific learning notes

| Lab | PostgreSQL | SQL Server |
| --- | --- | --- |
| L7 index plan | EXPLAIN | SHOWPLAN_TEXT; plan may use a scan for a small fixture |
| L8 stock guard | BEFORE row trigger with trigger function | AFTER statement trigger; rejection rolls back the write |
| L21 / L23 text columns | TEXT | VARCHAR(200); deprecated TEXT is unsuitable for a unique key |
| L24 snapshot | CREATE TABLE AS SELECT | SELECT INTO |
| L27 savepoint | SAVEPOINT / ROLLBACK TO / RELEASE | SAVE TRANSACTION / ROLLBACK TRANSACTION; no RELEASE |
| L28 upsert | ON CONFLICT | MERGE with HOLDLOCK on this isolated example, not a general concurrency recommendation |
| L29 session table | TEMP TABLE | #temporary table |
| L33–L35 triggers | Row-level trigger functions | Set-based inserted/deleted trigger logic |
| L36 index filter | Partial index | Filtered index |
| L38 reconciliation | Explicit item grain | GROUP BY both i.id and i.stock |

For index exercises, inspect the real plan but do not force a particular optimizer access path just to pass a lab. The fixture is intentionally small and a scan can be appropriate. Native reference correctness does not establish concurrent write behaviour or performance at production scale.

## Future learner execution boundary — not implemented

The existing browser is intentionally local and unauthenticated. The reference API is read-only and does not connect to native databases. Do not route a submitted SQL string into the fixed-reference administrator verifier.

A future writable native learner runner must use a separately provisioned ephemeral database service or container per isolated attempt/session, separate network/credentials and data volume from the retail service, no administrator credentials in the request process, restricted database identity, bounded resources and time, and independently checked cleanup even after cancellation or failure. Do not rely on keyword filtering as a security boundary. SQL statements, procedure definitions and triggers can alter persistent state; transaction rollback alone is not adequate isolation for exercises that explicitly commit.

Before implementing browser-native writable execution, define and validate:

1. A trusted local broker with a narrow execution protocol, explicit lab IDs and engine selection; no arbitrary hosts, paths, connection strings or credentials from the browser.
2. A dedicated isolated execution boundary without access to the retail database, host files, container management socket, other attempts or external network.
3. Statement and result limits, process and database timeouts, transaction handling, cleanup deadlines, storage/CPU/memory quotas, and safe handling of lost connections.
4. State, schema and behavioural grading independent of learner SQL text; positive and negative probes, preservation of unrelated records and explicit transaction evidence.
5. Adversarial tests for privilege escalation, cross-database access, persistence, oversized output, resource exhaustion and attempts to modify the grader or fixture. Verify cleanup and unchanged retail state separately.
6. Local-only access model, origin restrictions, no secrets in logs, and documentation of the remaining security limitations.

Native browser read-only practice also needs a separate threat model and validation. No learner-submitted native SQL endpoint is authorized by the existence of this reference verifier.
