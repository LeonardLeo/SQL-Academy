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


## Experimental native learner CLI: DML pilot

The new local pilot covers exactly L1–L3 and L9–L20 (15 original assignments). It is a candidate, not a released or independently audited sandbox. The original fixed-reference verifier remains separate and must never accept learner SQL. The browser continues to retrieve native references only.

### Development setup

Use a trusted, local Docker daemon on a dedicated development machine. Do not use a remote context, shared CI host with sensitive workloads, or a production database. Review SQL Server Developer licensing before accepting local container execution. Pull the relevant database image and build the trusted worker from the checked-out repository:

```bash
docker pull postgres:16
docker pull mcr.microsoft.com/mssql/server:2022-latest
docker build -f academy/Dockerfile.native-learner -t academy-native-learner:local .
```

After actual integration validation, the intended local practice command is:

```bash
python -m academy.native_learner postgres --lab L2 --file answer.sql --accept-local-container-execution
```

Use only one engine image if the other is not needed. This is a separate experimental CLI, not the retail query checker or a web service. It uses a fresh database container and a trusted helper container per attempt. The database has network mode none; the helper shares that network namespace to reach loopback only. Neither publishes a port, mounts the host filesystem, receives the Docker socket or joins the retail service network. The helper is non-root, read-only, capability-dropped and resource-limited. The host CLI controls Docker and requires explicit local execution consent. Random administrator and learner credentials are different for each attempt; submitted SQL is sent in a bounded stdin JSON frame and executed only via the restricted learner database connection. The administrator performs fixed fixture setup and fixed final-state reads, never student expressions. The helper is trusted local code, not a network request service.

The first 15 assignments require DML only. The learner receives SELECT/INSERT/UPDATE/DELETE on the two fixture tables, not database ownership or schema creation permission. An independent SQLite reference supplies the expected complete rows of both tables. Correct alternative DML formulations can pass; unrelated changes, unfinished transactions, constraint errors and incorrect outcomes do not pass. The pilot limits submitted SQL to 12,000 UTF-8 bytes and 12 statements, bounds worker replies, sets database/driver timeouts, and limits container CPU, memory and process count. Statement splitting is a pedagogical limit, not an isolation boundary. Exit codes: 0 pass, 1 review, 2 infrastructure or input error. No automatic browser progress is written.

The integration workflow exercises all 15 correct reference scripts, an alternate correct answer, wrong/unrelated changes, constraint and schema-write rejection, and a fresh attempt for both engines. It must pass before claiming any native learner grading coverage. Actual cleanup is checked by an attempt-specific Docker label; normal failure and interruption use a finally block. Forced process termination, host crash, or daemon unavailability can leave labelled containers or anonymous volumes; inspect the generated attempt names before any manual removal. Never use global Docker prune as a recovery procedure.

### Remaining security and functional gates

The current candidate is not suitable for hostile users or browser submission. It lacks independently verified hard disk quotas, comprehensive adversarial assessment, forced-termination recovery, image digest pinning, server-level privilege audit and protection against all possible engine/container vulnerabilities. Docker access is privileged; keep it with the trusted local operator. The helper handles both random secrets in a trusted process; a future network service must split privileged provisioning/assessment from untrusted execution more strongly. No browser endpoint, credential reuse, admin execution of learner SQL or retail service access is authorized.

The remaining 25 original labs need dedicated schema, view, transaction, index, trigger and dialect-specific assessment contracts. Native read-only browser execution, Chart Studio and project parity remain separate. No full native learner parity claim is permitted based on the 80 successful fixed-reference checks.
