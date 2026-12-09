"""Native writable reference checks, not a learner SQL execution endpoint.

Only checked-in DML references run as admin in a dedicated transactional schema.
The retail schema and the read-only learner role are never modified.
"""
import argparse
import json
import re
from contextlib import closing
from pathlib import Path

from .labs import LABS, fixture, snapshot, statements
from .engines import connect

SCHEMA = "academy_lab_reference"
GROUPS = {
    "dml": (1,2,3,*range(9,21)),
    "schema": (4,21,22,23,24,37,38,40),
    "views": (5,25,32),
    "transactions": (6,26,27,39),
    "indexes": (7,30,31,36),
    "triggers": (8,33,34,35),
    "dialect": (28,29),
}
SUPPORTED = frozenset(f"L{i}" for i in GROUPS["dml"])

def inventory():
    labs = {lab["id"]: lab for lab in LABS}
    entries = [{"id": f"L{i}", "group": group,
                "status": "reference_implemented" if f"L{i}" in SUPPORTED else "pending",
                "title": labs[f"L{i}"]["title"]}
               for group, numbers in GROUPS.items() for i in numbers]
    if len(entries) != len(labs) or {x["id"] for x in entries} != set(labs):
        raise ValueError("Native lab inventory does not match the original labs")
    return sorted(entries, key=lambda x: int(x["id"][1:]))

def reference_statements(lab_id):
    if lab_id not in SUPPORTED:
        raise ValueError("Native reference not implemented")
    lab = next(lab for lab in LABS if lab["id"] == lab_id)
    output = []
    for statement in statements(lab["solution"]):
        # Deliberately restricted to the reviewed DML group; no user input.
        if not re.match(r"^\s*(INSERT INTO|UPDATE|DELETE FROM)\s", statement, re.I):
            raise ValueError("Unexpected reference statement")
        # Qualify target and FROM/JOIN relations, not correlated column references.
        statement = re.sub(r"\b(INTO|UPDATE|FROM|JOIN)\s+(items|purchases)\b",
                           lambda m: m[1]+" "+SCHEMA+"."+m[2], statement, flags=re.I)
        output.append(statement.rstrip().rstrip(";"))
    return output

def expected(lab_id):
    lab = next(lab for lab in LABS if lab["id"] == lab_id)
    with closing(fixture()) as db:
        db.executescript(lab["solution"])
        return snapshot(db)

def exists(cur, engine):
    if engine == "postgres":
        cur.execute("SELECT COUNT(*) FROM information_schema.schemata WHERE schema_name='academy_lab_reference'")
    else:
        cur.execute("SELECT COUNT(*) FROM sys.schemas WHERE name='academy_lab_reference'")
    return bool(cur.fetchone()[0])

def native_snapshot(cur):
    result = {}
    for table, columns in (("items","id,name,stock,price_cents"),("purchases","id,item_id,qty")):
        cur.execute(f"SELECT {columns} FROM {SCHEMA}.{table} ORDER BY id")
        result[table] = [tuple(row) for row in cur.fetchall()]
    return result

def run_case(db, engine, lab_id):
    queries = reference_statements(lab_id)
    target = expected(lab_id)
    cur = db.cursor()
    if exists(cur, engine):
        raise RuntimeError("Refusing to use an existing lab schema")
    cur.execute("BEGIN" if engine == "postgres" else "BEGIN TRANSACTION")
    try:
        cur.execute(f"CREATE SCHEMA {SCHEMA}")
        cur.execute(f"CREATE TABLE {SCHEMA}.items(id INTEGER PRIMARY KEY,name VARCHAR(200) NOT NULL,stock INTEGER NOT NULL CHECK(stock>=0),price_cents INTEGER NOT NULL CHECK(price_cents>0))")
        cur.execute(f"CREATE TABLE {SCHEMA}.purchases(id INTEGER PRIMARY KEY,item_id INTEGER NOT NULL REFERENCES {SCHEMA}.items(id),qty INTEGER NOT NULL CHECK(qty>0))")
        cur.execute(f"INSERT INTO {SCHEMA}.items VALUES(1,'Lamp',10,3200),(2,'Keyboard',5,5900),(3,'Notebook',0,1200)")
        cur.execute(f"INSERT INTO {SCHEMA}.purchases VALUES(1,1,2),(2,2,1)")
        with closing(fixture()) as source:
            if native_snapshot(cur) != snapshot(source):
                raise AssertionError("Native fixture differs from original fixture")
        for query in queries:
            cur.execute(query)
        if native_snapshot(cur) != target:
            raise AssertionError("Final state differs from original lab")
    finally:
        cur.execute("ROLLBACK")
        if exists(cur, engine):
            raise AssertionError("Disposable schema survived rollback")

def verify(engine, report):
    records = []
    planned = sorted(SUPPORTED, key=lambda x: int(x[1:]))
    try:
        for lab_id in planned:
            entry = {"id": lab_id, "passed": False, "message": None}
            try:
                with closing(connect(engine, admin=True)) as db:
                    run_case(db, engine, lab_id)
                entry["passed"] = True
            except Exception as exc:
                entry["message"] = type(exc).__name__
            records.append(entry)
            print("PASS" if entry["passed"] else "FAIL", engine, lab_id, entry["message"], flush=True)
    finally:
        Path(report).write_text(json.dumps({"format_version": 1, "engine": engine,
            "scope": "fixed-reference-only", "planned": len(planned),
            "completed": len(records), "passed": sum(r["passed"] for r in records),
            "records": records}, indent=2)+"\n", encoding="utf-8")
    if len(records) != len(planned) or not all(r["passed"] for r in records):
        raise AssertionError("Native writable reference checks failed")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=["postgres","sqlserver"])
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    verify(args.engine, args.report)
