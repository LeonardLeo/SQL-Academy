"""Provision and practise against real, local PostgreSQL or SQL Server containers.

Use only the dedicated disposable academy instances. The browser academy remains
SQLite-based; this CLI uses native database connections and a read-only student role.
"""
import argparse
import datetime
import decimal
import json
import os
import re
import sqlite3
import time
from contextlib import closing
from pathlib import Path

from .data import build, describe
from .engine import compare
from .project_answers import native_queries

ROOT=Path(__file__).resolve().parent
PORTS={"postgres":15432,"sqlserver":14333}

def config():
    from dotenv import load_dotenv
    load_dotenv()
    return os.environ

def password(key):
    value=config().get(key,"")
    if len(value)<12 or value.startswith("replace_"):
        raise ValueError(f"Set a unique password of at least 12 characters: {key}")
    return value

def quote_literal(s):
    return "'"+s.replace("'","''")+"'"

def connect(engine,admin=False,master=False):
    if engine=="postgres":
        import psycopg
        return psycopg.connect(host="127.0.0.1",port=PORTS[engine],dbname="academy",user="academy_admin" if admin else "academy_student",password=password("ACADEMY_POSTGRES_PASSWORD" if admin else "ACADEMY_STUDENT_PASSWORD"),connect_timeout=5,autocommit=True,options="-c statement_timeout=30000")
    if engine=="sqlserver":
        import pymssql
        return pymssql.connect(server="127.0.0.1",port=PORTS[engine],database="master" if master else "academy",user="sa" if admin else "academy_student",password=password("ACADEMY_SQLSERVER_PASSWORD" if admin else "ACADEMY_STUDENT_PASSWORD"),login_timeout=5,timeout=30,autocommit=True,charset="UTF-8")
    raise ValueError("Choose postgres or sqlserver")

def identifier(s):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",s):
        raise ValueError("Unexpected schema identifier")
    return '"'+s+'"'

DATE_COLUMNS={"day","joined_on","hired_on","ordered_on","shipped_on","paid_on","returned_on","expected_on","received_on","moved_on","opened_on","closed_on","start_on","end_on","contacted_on","started_on","effective_on","event_on"}

def ddl(sql,engine):
    # Only translates the fixed, checked-in training schema, never student input.
    sql=re.sub(r"\breturns\b",'"returns"',sql,flags=re.I)
    sql=re.sub(r"\bINTEGER\b","BIGINT",sql)
    sql=re.sub(r"\b([A-Za-z_][A-Za-z0-9_]*) TEXT\b",lambda m:m[1]+(" DATE" if m[1] in DATE_COLUMNS else " VARCHAR(200)"),sql)
    if sql.startswith("CREATE VIEW order_values"):
        sql=sql.replace("GROUP BY o.order_id","GROUP BY o.order_id,o.customer_id,o.ordered_on,o.status,o.store_id,o.channel")
    return sql

def wait(engine):
    error=None
    for _ in range(40):
        try:
            with closing(connect(engine,True,engine=="sqlserver")) as db:
                return
        except Exception as exc:
            error=exc
            time.sleep(3)
    raise RuntimeError(f"{engine} container not ready: {type(error).__name__}")

def provision(engine,seed=42,scale=1):
    wait(engine)
    student=password("ACADEMY_STUDENT_PASSWORD")
    if engine=="sqlserver":
        with closing(connect(engine,True,True)) as master:
            cur=master.cursor()
            cur.execute("SELECT DB_ID('academy')")
            if cur.fetchone()[0] is not None:
                raise ValueError("Academy database already exists; use a fresh disposable container, never overwrite a database.")
            cur.execute("CREATE DATABASE academy")
            cur.execute("SELECT COUNT(*) FROM sys.server_principals WHERE name='academy_student'")
            if not cur.fetchone()[0]:
                cur.execute("CREATE LOGIN academy_student WITH PASSWORD = "+quote_literal(student)+", CHECK_POLICY=ON")
            else:
                raise ValueError("Student login already exists. Use a fresh dedicated container.")
    with closing(build(seed,scale)) as source,closing(connect(engine,True)) as db:
        cur=db.cursor()
        if engine=="postgres":
            cur.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public'")
            if cur.fetchone()[0]:
                raise ValueError("Training database already contains tables. Use a fresh dedicated instance.")
        else:
            cur.execute("SET QUOTED_IDENTIFIER ON")
        schemas=list(source.execute("SELECT type,name,sql FROM sqlite_schema WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' ORDER BY rowid"))
        # Create tables in the original dependency order, then load each in that order.
        for kind,name,sql in schemas:
            if kind=="table":
                cur.execute(ddl(sql,engine))
        for kind,name,sql in schemas:
            if kind!="table":continue
            table=identifier(name)
            src=source.execute("SELECT * FROM "+table)
            width=len(src.description)
            columns=",".join(identifier(c[0]) for c in src.description)
            inserted=0
            while True:
                batch=src.fetchmany(150)
                if not batch:break
                placeholders=",".join("("+",".join(["%s"]*width)+")" for _ in batch)
                params=tuple(v for row in batch for v in row)
                cur.execute(f"INSERT INTO {table} ({columns}) VALUES {placeholders}",params)
                inserted+=len(batch)
            cur.execute("SELECT COUNT(*) FROM "+table)
            if cur.fetchone()[0]!=inserted:raise RuntimeError("Row count mismatch: "+name)
            print(name,inserted,flush=True)
        for kind,name,sql in schemas:
            if kind in ("index","view"):cur.execute(ddl(sql,engine))
        if engine=="postgres":
            cur.execute("CREATE ROLE academy_student LOGIN PASSWORD "+quote_literal(student))
            cur.execute("REVOKE CREATE ON SCHEMA public FROM PUBLIC")
            cur.execute("GRANT USAGE ON SCHEMA public TO academy_student")
            cur.execute("GRANT SELECT ON ALL TABLES IN SCHEMA public TO academy_student")
            cur.execute("ALTER ROLE academy_student SET default_transaction_read_only TO on")
        else:
            cur.execute("CREATE USER academy_student FOR LOGIN academy_student")
            cur.execute("GRANT SELECT ON SCHEMA::dbo TO academy_student")
        print("PROVISIONED",engine,seed,scale,flush=True)

def track():
    return json.loads((ROOT/"engine_track.json").read_text(encoding="utf-8"))

def course_coverage():
    """Inventory the original course, independent of supplementary native exercises."""
    from .engine import exercises
    entries=json.loads((ROOT/"native_curriculum.json").read_text(encoding="utf-8"))
    originals=exercises()
    if len(entries)!=len(originals) or {e["id"] for e in entries}!=set(originals):
        raise ValueError("Native coverage inventory does not match the original curriculum.")
    return entries

def course_track():
    from .engine import exercises
    originals=exercises()
    return [{**item,"sqlite":originals[item["id"]]["solution"],"ordered":originals[item["id"]]["ordered"]}
            for item in course_coverage() if item["status"]=="implemented"]

def scalar(v):
    if isinstance(v,(datetime.date,datetime.datetime)):return v.isoformat()
    if isinstance(v,decimal.Decimal):return float(v)
    return v

def result(db,sql,engine):
    cur=db.cursor()
    if engine=="sqlserver":
        cur.execute("SET QUOTED_IDENTIFIER ON")
    cur.execute(sql)
    if cur.description is None:
        raise ValueError("A result-returning query is required.")
    cols=[c[0] or "result" for c in cur.description]
    rows=cur.fetchmany(15001)
    if len(rows)>15000:raise ValueError("Result too large; narrow the query.")
    return {"columns":cols,"rows":[[scalar(v) for v in row] for row in rows]}

def verify(engine,seed=42,scale=1,report=None):
    """Compare every reference independently; retain a machine-readable result ledger."""
    from .engine import execute,GRADE_ROWS
    from .data import DATA_VERSION
    records=[]
    checks=[]
    original=course_track()
    supplemental=track()
    audits=native_queries()
    if len(audits)!=5:
        raise AssertionError("Expected five portable mastery audit queries.")
    items=[("supplemental",item["id"],item[engine],item["sqlite"],item["ordered"]) for item in supplemental]
    items.extend(("course",item["id"],item[engine],item["sqlite"],item["ordered"]) for item in original)
    items.extend(("audit",query_id,sql,sql,True) for query_id,sql in audits)
    if len({item[1] for item in items})!=len(items):
        raise ValueError("Duplicate native verification IDs.")
    server_version=None
    try:
        with closing(build(seed,scale)) as source,closing(connect(engine)) as db:
            cur=db.cursor()
            cur.execute("SELECT version()" if engine=="postgres" else "SELECT @@VERSION")
            server_version=str(cur.fetchone()[0])
            for group,query_id,sql,reference_sql,ordered in items:
                entry={"id":query_id,"group":group,"ordered":ordered,"passed":False,
                       "rows":None,"expected_rows":None,"message":None}
                try:
                    reference=execute(source,reference_sql,GRADE_ROWS)
                    entry["expected_rows"]=len(reference["rows"])
                    actual=result(db,sql,engine)
                    entry["rows"]=len(actual["rows"])
                    entry["passed"],entry["message"]=compare(actual,reference,ordered)
                except Exception as exc:
                    # The references are checked-in SQL against synthetic training data.
                    # Include the offending ID/type; do not log credentials or connection strings.
                    entry["message"]=type(exc).__name__
                records.append(entry)
                if entry["passed"]:
                    print("PASS",engine,query_id,entry["rows"],flush=True)
                else:
                    print("FAIL",engine,query_id,entry["message"],flush=True)
            # DML permission must be denied specifically, not merely fail for any reason.
            try:
                db.cursor().execute("UPDATE products SET active=0 WHERE 1=0")
            except Exception as exc:
                denied=(getattr(exc,"sqlstate",None)=="42501" or getattr(exc,"sqlstate",None)=="25006"
                        if engine=="postgres" else bool(exc.args and exc.args[0]==229))
                checks.append({"id":"read_only_update","passed":denied,"message":type(exc).__name__})
                print("PASS read-only permission" if denied else "FAIL read-only permission",flush=True)
            else:
                checks.append({"id":"read_only_update","passed":False,"message":"UPDATE was allowed"})
    finally:
        if report is not None:
            payload={"format_version":1,"engine":engine,"server_version":server_version,
                     "seed":seed,"scale":scale,"data_version":DATA_VERSION,
                     "planned":len(items),"completed":len(records),
                     "passed":sum(r["passed"] for r in records),
                     "records":records,"checks":checks}
            path=Path(report)
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(json.dumps(payload,indent=2)+"\n",encoding="utf-8")
    if len(records)!=len(items) or any(not r["passed"] for r in records) or not checks or any(not c["passed"] for c in checks):
        raise AssertionError("Native verification failed: "+", ".join(r["id"] for r in records if not r["passed"]))
    return records

def practice(engine,file,exercise=None,seed=42,scale=1):
    sql=Path(file).read_text(encoding="utf-8").strip()
    if len(sql)>12000:raise ValueError("SQL exceeds the local practice limit.")
    with closing(connect(engine)) as db:
        actual=result(db,sql,engine)
    if exercise:
        item=next((x for x in track()+course_track() if x["id"]==exercise),None)
        if not item:raise ValueError("Unknown or not-yet-ported native exercise.")
        from .engine import execute,GRADE_ROWS
        with closing(build(seed,scale)) as source:
            expected=execute(source,item["sqlite"],GRADE_ROWS)
        passed,message=compare(actual,expected,item["ordered"])
        print(("PASS: " if passed else "REVIEW: ")+message)
    print(json.dumps({"columns":actual["columns"],"row_count":len(actual["rows"]),"rows":actual["rows"][:100]},indent=2))

def native_lab(engine):
    # A transaction creates and modifies its own disposable table, then rolls back.
    # Run only on the locally provisioned developer instances as the training admin.
    with closing(connect(engine,True)) as db:
        cur=db.cursor()
        if engine=="sqlserver":cur.execute("SET QUOTED_IDENTIFIER ON")
        cur.execute("BEGIN" if engine=="postgres" else "BEGIN TRANSACTION")
        try:
            cur.execute("CREATE TABLE academy_transaction_demo(id BIGINT PRIMARY KEY,stock BIGINT NOT NULL CHECK(stock>=0))")
            cur.execute("INSERT INTO academy_transaction_demo VALUES(1,10),(2,5)")
            cur.execute("UPDATE academy_transaction_demo SET stock=stock-2 WHERE id=1")
            cur.execute("SELECT stock FROM academy_transaction_demo WHERE id=1")
            assert cur.fetchone()[0]==8
            cur.execute("CREATE INDEX idx_demo_stock ON academy_transaction_demo(stock)")
        finally:
            cur.execute("ROLLBACK")
        if engine=="postgres":cur.execute("SELECT to_regclass('public.academy_transaction_demo')")
        else:cur.execute("SELECT OBJECT_ID('dbo.academy_transaction_demo')")
        assert cur.fetchone()[0] is None
        print("PASS native transactional DDL and rollback",engine,flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["provision","verify","practice","lab"])
    parser.add_argument("engine",choices=PORTS)
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--scale",type=int,choices=range(1,21),default=1)
    parser.add_argument("--file",type=Path)
    parser.add_argument("--report",type=Path,help="Write a JSON ledger for native verification")
    parser.add_argument("--exercise")
    args=parser.parse_args()
    if args.action=="provision":provision(args.engine,args.seed,args.scale)
    elif args.action=="verify":verify(args.engine,args.seed,args.scale,args.report)
    elif args.action=="lab":native_lab(args.engine)
    elif args.file:practice(args.engine,args.file,args.exercise,args.seed,args.scale)
    else:parser.error("--file is required for practice")
