"""Verify checked-in native writable references in fresh, disposable databases.

This is a developer/CI reference verifier, NOT an arbitrary learner SQL runner.
It never accepts a SQL file, connection string, database name or user statement.
Run only on the dedicated loopback academy containers. The existing retail
database and student role are not modified.
"""
import argparse
import hashlib
import json
import re
import uuid
from collections import Counter
from contextlib import closing, contextmanager
from pathlib import Path

from . import engines
from .engine import key
from .labs import LABS, fixture, run_script

ROOT=Path(__file__).resolve().parent
TRANSACTION_IDS={"L6","L26","L27","L39"}
INDEXES={"L7":("idx_purchase_item","purchases",["item_id"],False,None),
         "L30":("idx_item_stock","items",["stock","price_cents"],False,None),
         "L31":("idx_unique_name","items",["name"],True,None),
         "L36":("idx_available","items",["price_cents"],False,"stock>0")}
TRIGGERS={"L8":"stock_guard","L33":"audit_stock","L34":"prevent_large_stock","L35":"deduct_stock"}
EXTRA_TABLES={"L21","L22","L24","L33","L38","L40"}


def inventory():
    rows=json.loads((ROOT/"native_labs.json").read_text(encoding="utf-8"))
    original={lab["id"]:lab for lab in LABS}
    if len(rows)!=40 or len({r["id"] for r in rows})!=40 or {r["id"] for r in rows}!=set(original):
        raise ValueError("Native lab inventory must match the 40 original IDs.")
    for row in rows:
        lab=original[row["id"]]
        if row["level"]!=lab["level"] or row["title"]!=lab["title"]:
            raise ValueError("Native lab metadata mismatch: "+row["id"])
        for dialect in ("postgres","sqlserver"):
            if not isinstance(row[dialect],list) or not row[dialect] or not all(isinstance(s,str) and s.strip() for s in row[dialect]):
                raise ValueError("Invalid fixed reference: "+row["id"])
    return rows


def ident(name):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",name):
        raise ValueError("Invalid fixture identifier.")
    return name


def connect_database(engine,name):
    if not re.fullmatch(r"academy_lab_[0-9a-f]{24}",name):
        raise ValueError("Refusing a non-disposable database name.")
    if engine=="postgres":
        import psycopg
        return psycopg.connect(host="127.0.0.1",port=engines.PORTS[engine],dbname=name,
            user="academy_admin",password=engines.password("ACADEMY_POSTGRES_PASSWORD"),
            connect_timeout=5,autocommit=True,options="-c statement_timeout=30000 -c lock_timeout=5000")
    if engine=="sqlserver":
        import pymssql
        return pymssql.connect(server="127.0.0.1",port=engines.PORTS[engine],database=name,
            user="sa",password=engines.password("ACADEMY_SQLSERVER_PASSWORD"),
            login_timeout=5,timeout=30,autocommit=True,charset="UTF-8")
    raise ValueError("Unknown native engine.")


def query(db,sql):
    with closing(db.cursor()) as cur:
        cur.execute(sql)
        return [tuple(engines.scalar(v) for v in row) for row in cur.fetchall()]


def execute(db,sql):
    with closing(db.cursor()) as cur:
        cur.execute(sql)
        return cur.rowcount,([tuple(engines.scalar(v) for v in row) for row in cur.fetchmany(101)] if cur.description else [])


@contextmanager
def disposable(engine):
    name="academy_lab_"+uuid.uuid4().hex[:24]
    with closing(engines.connect(engine,True,engine=="sqlserver")) as control:
        execute(control,"CREATE DATABASE "+name)
        try:
            with closing(connect_database(engine,name)) as db:
                actual=query(db,"SELECT current_database()" if engine=="postgres" else "SELECT DB_NAME()")[0][0]
                if actual!=name:
                    raise RuntimeError("Database isolation check failed.")
                if engine=="sqlserver":
                    execute(db,"SET QUOTED_IDENTIFIER ON")
                    execute(db,"SET LOCK_TIMEOUT 5000")
                yield db
        finally:
            # The name is generated in this function and CREATE succeeded. Never
            # drop a caller-supplied database or the provisioned academy database.
            execute(control,"DROP DATABASE "+name)
            if engine=="postgres":
                remaining=query(control,"SELECT COUNT(*) FROM pg_database WHERE datname='"+name+"'")[0][0]
            else:
                remaining=query(control,"SELECT CASE WHEN DB_ID('"+name+"') IS NULL THEN 0 ELSE 1 END")[0][0]
            if remaining:
                raise RuntimeError("Disposable database cleanup failed.")


def setup(db,engine):
    text="TEXT" if engine=="postgres" else "VARCHAR(200)"
    execute(db,f"CREATE TABLE items(id INTEGER NOT NULL PRIMARY KEY,name {text} NOT NULL,stock INTEGER NOT NULL CHECK(stock>=0),price_cents INTEGER NOT NULL CHECK(price_cents>0))")
    execute(db,"INSERT INTO items VALUES(1,'Lamp',10,3200),(2,'Keyboard',5,5900),(3,'Notebook',0,1200)")
    execute(db,"CREATE TABLE purchases(id INTEGER NOT NULL PRIMARY KEY,item_id INTEGER NOT NULL REFERENCES items(id),qty INTEGER NOT NULL CHECK(qty>0))")
    execute(db,"INSERT INTO purchases VALUES(1,1,2),(2,2,1)")


def in_transaction(db,engine):
    if engine=="postgres":
        return int(db.info.transaction_status)!=0
    return query(db,"SELECT @@TRANCOUNT")[0][0]>0


def native_script(db,engine,lab_id,statements):
    trace=[]
    for sql in statements:
        count,rows=execute(db,sql)
        trace.append({"statement":sql,"changed":count,"rows":rows,
                      "transaction":in_transaction(db,engine) if lab_id in TRANSACTION_IDS else None})
    return trace


def native_objects(db,engine):
    if engine=="postgres":
        rows=query(db,"SELECT table_name,table_type FROM information_schema.tables WHERE table_schema='public'")
    else:
        rows=query(db,"SELECT TABLE_NAME,TABLE_TYPE FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA='dbo'")
    return {(name,"view" if kind=="VIEW" else "table") for name,kind in rows}


def sqlite_objects(db):
    return {(name,kind) for kind,name in db.execute("SELECT type,name FROM sqlite_schema WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%'")}


def sqlite_columns(db,name,namespace="main"):
    return db.execute(f"PRAGMA {namespace}.table_info({ident(name)})").fetchall()


def native_columns(db,engine,name):
    schema="public" if engine=="postgres" else "dbo"
    return query(db,f"SELECT column_name,data_type,is_nullable,column_default FROM information_schema.columns WHERE table_schema='{schema}' AND table_name='{ident(name)}' ORDER BY ordinal_position")


def native_keys(db,engine,name):
    schema="public" if engine=="postgres" else "dbo"
    pk=query(db,"SELECT k.column_name FROM information_schema.table_constraints c "
        "JOIN information_schema.key_column_usage k ON c.constraint_name=k.constraint_name "
        "AND c.constraint_schema=k.constraint_schema AND c.table_name=k.table_name "
        f"WHERE c.table_schema='{schema}' AND c.table_name='{ident(name)}' AND c.constraint_type='PRIMARY KEY' "
        "ORDER BY k.ordinal_position")
    if engine=="postgres":
        fk=query(db,"SELECT a.attname,rt.relname,ra.attname FROM pg_constraint c "
            "JOIN pg_class t ON t.oid=c.conrelid JOIN pg_namespace n ON n.oid=t.relnamespace "
            "JOIN pg_class rt ON rt.oid=c.confrelid CROSS JOIN LATERAL unnest(c.conkey,c.confkey) k(aid,rid) "
            "JOIN pg_attribute a ON a.attrelid=t.oid AND a.attnum=k.aid "
            "JOIN pg_attribute ra ON ra.attrelid=rt.oid AND ra.attnum=k.rid "
            f"WHERE n.nspname='public' AND t.relname='{ident(name)}' AND c.contype='f'")
    else:
        fk=query(db,"SELECT c.name,rt.name,rc.name FROM sys.foreign_key_columns f "
            "JOIN sys.tables t ON t.object_id=f.parent_object_id "
            "JOIN sys.columns c ON c.object_id=t.object_id AND c.column_id=f.parent_column_id "
            "JOIN sys.tables rt ON rt.object_id=f.referenced_object_id "
            "JOIN sys.columns rc ON rc.object_id=rt.object_id AND rc.column_id=f.referenced_column_id "
            f"WHERE SCHEMA_NAME(t.schema_id)='dbo' AND t.name='{ident(name)}'")
    return [r[0] for r in pk],sorted(fk)


def same_rows(actual,expected):
    return Counter(key(row) for row in actual)==Counter(key(row) for row in expected)


def compare_state(native,reference,engine,lab_id):
    expected=sqlite_objects(reference)
    if native_objects(native,engine)!=expected:
        raise AssertionError("Table/view inventory differs.")
    for name,kind in sorted(expected):
        columns=sqlite_columns(reference,name)
        native_meta=native_columns(native,engine,name)
        if [r[1] for r in columns]!=[r[0] for r in native_meta]:
            raise AssertionError("Column order differs: "+name)
        # CTAS/SELECT INTO may infer different nullability; the snapshot and
        # views are assessed by columns and rows, not inferred constraints.
        if kind=="table" and name!="stock_snapshot":
            for col,ncol in zip(columns,native_meta):
                _,colname,ctype,notnull,default,pk=col
                expected_int="INT" in ctype.upper()
                if expected_int and ncol[1].lower() not in ("integer","int","bigint","smallint"):
                    raise AssertionError("Integer type required: "+name+"."+colname)
                if "TEXT" in ctype.upper() and ncol[1].lower() not in ("text","character varying","varchar","nvarchar"):
                    raise AssertionError("Text type required: "+name+"."+colname)
                if (notnull or pk) and ncol[2]!="NO":
                    raise AssertionError("NOT NULL required: "+name+"."+colname)
                if default is not None:
                    # All explicit fixture defaults are integer 5. Do not let 15
                    # pass a substring check; unwrap the native parentheses/cast.
                    normalized=re.sub(r"::[a-z ]+$","",str(ncol[3])).strip("() '")
                    if normalized!=str(default).strip("() '"):
                        raise AssertionError("Default differs: "+name+"."+colname)
                elif ncol[3] is not None:
                    raise AssertionError("Unexpected default: "+name+"."+colname)
                if not (notnull or pk) and ncol[2]!="YES":
                    raise AssertionError("Nullable column required: "+name+"."+colname)
            expected_pk=[c[1] for c in sorted((c for c in columns if c[5]),key=lambda c:c[5])]
            expected_fk=[]
            for f in reference.execute(f"PRAGMA foreign_key_list({ident(name)})"):
                target=f[4] or next(c[1] for c in sqlite_columns(reference,f[2]) if c[5]==f[1]+1)
                expected_fk.append((f[3],f[2],target))
            actual_pk,actual_fk=native_keys(native,engine,name)
            if actual_pk!=expected_pk or actual_fk!=sorted(expected_fk):
                raise AssertionError("Primary/foreign keys differ: "+name)
        if not same_rows(query(native,"SELECT * FROM "+ident(name)),reference.execute("SELECT * FROM "+ident(name)).fetchall()):
            raise AssertionError("Rows differ: "+name)
    if lab_id=="L29":
        temp="#work_items" if engine=="sqlserver" else "work_items"
        if not same_rows(query(native,"SELECT * FROM "+temp),reference.execute("SELECT * FROM temp.work_items").fetchall()):
            raise AssertionError("Temporary work-table rows differ.")
        if native_objects(native,engine)!=expected:
            raise AssertionError("Temporary work table leaked into permanent schema.")


def verify_index(db,engine,lab_id):
    if lab_id not in INDEXES:return
    name,table,columns,unique,predicate=INDEXES[lab_id]
    if engine=="postgres":
        rows=query(db,"SELECT a.attname,ix.indisunique,pg_get_expr(ix.indpred,ix.indrelid) "
            "FROM pg_index ix JOIN pg_class t ON t.oid=ix.indrelid JOIN pg_class idx ON idx.oid=ix.indexrelid "
            "JOIN pg_namespace ns ON ns.oid=t.relnamespace CROSS JOIN LATERAL unnest(ix.indkey) WITH ORDINALITY k(attnum,ord) "
            "JOIN pg_attribute a ON a.attrelid=t.oid AND a.attnum=k.attnum "
            f"WHERE ns.nspname='public' AND t.relname='{table}' AND idx.relname='{name}' ORDER BY k.ord")
    else:
        rows=query(db,"SELECT c.name,i.is_unique,i.filter_definition FROM sys.indexes i "
            "JOIN sys.tables t ON t.object_id=i.object_id JOIN sys.index_columns ic ON ic.object_id=i.object_id AND ic.index_id=i.index_id "
            "JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id "
            f"WHERE t.name='{table}' AND i.name='{name}' AND ic.key_ordinal>0 ORDER BY ic.key_ordinal")
    if [r[0] for r in rows]!=columns or any(bool(r[1])!=unique for r in rows):
        raise AssertionError("Index columns/uniqueness differ.")
    normalize=lambda value:re.sub(r"[\s()\[\]\"]","",str(value)).lower()
    if any((r[2] is not None)!=(predicate is not None) or (predicate and normalize(r[2])!=predicate) for r in rows):
        raise AssertionError("Index filter differs.")


def verify_trigger(db,engine,lab_id):
    if engine=="postgres":
        actual={r[0] for r in query(db,"SELECT tgname FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='public' AND NOT t.tgisinternal")}
    else:
        actual={r[0] for r in query(db,"SELECT name FROM sys.triggers WHERE parent_class=1 AND is_ms_shipped=0")}
    expected={TRIGGERS[lab_id]} if lab_id in TRIGGERS else set()
    if actual!=expected:raise AssertionError("Trigger inventory differs.")


def verify_trace(db,engine,lab_id,trace):
    if lab_id not in TRANSACTION_IDS:return
    if in_transaction(db,engine):raise AssertionError("Transaction left open.")
    words=[t["statement"].upper() for t in trace]
    if not words[0].startswith("BEGIN") or not trace[0]["transaction"]:
        raise AssertionError("Explicit transaction missing.")
    if any(not t["transaction"] or t["changed"]<=0 for t in trace if t["statement"].upper().startswith(("UPDATE","INSERT"))):
        raise AssertionError("Required write did not occur inside the transaction.")
    if lab_id=="L6":
        if not words[-1].startswith("ROLLBACK") or trace[-1]["transaction"]:raise AssertionError("Rollback missing.")
    else:
        if not words[-1].startswith("COMMIT") or trace[-1]["transaction"]:raise AssertionError("Commit missing.")
    if lab_id=="L27" and not any(w.startswith(("SAVEPOINT","SAVE TRANSACTION")) for w in words):
        raise AssertionError("Savepoint missing.")


def constraint_error(exc,engine,expected_message=None):
    if engine=="postgres":
        recognized=getattr(exc,"sqlstate","") in ("23502","23503","23505","23514")
    else:
        recognized=bool(exc.args and exc.args[0] in (515,547,2601,2627,50001,50002))
    return recognized and (expected_message is None or expected_message in str(exc))


def reject(db,engine,sql,message=None):
    execute(db,"BEGIN" if engine=="postgres" else "BEGIN TRANSACTION")
    try:
        try:execute(db,sql)
        except Exception as exc:
            if not constraint_error(exc,engine,message):raise
        else:raise AssertionError("Invalid write was accepted: "+sql)
    finally:
        if in_transaction(db,engine):execute(db,"ROLLBACK")


def base_probes(db,engine):
    # Independent constraints, not just matching a few original rows.
    existing=query(db,"SELECT MIN(id) FROM items")[0][0]
    for sql in (
        "INSERT INTO items(id,name,stock,price_cents) VALUES(9001,'Negative',-1,100)",
        "INSERT INTO items(id,name,stock,price_cents) VALUES(9001,'Zero price',1,0)",
        "INSERT INTO items(id,name,stock,price_cents) VALUES(9001,NULL,1,100)",
        f"INSERT INTO items(id,name,stock,price_cents) VALUES({existing},'Duplicate',1,100)",
        "INSERT INTO purchases VALUES(9001,9999,1)",
        f"INSERT INTO purchases VALUES(9001,{existing},0)"):
        reject(db,engine,sql)


def verify_one(engine,row):
    lab=next(l for l in LABS if l["id"]==row["id"])
    lab_id=lab["id"]
    with closing(fixture()) as reference,disposable(engine) as db:
        setup(db,engine)
        run_script(reference,lab["solution"])
        trace=native_script(db,engine,lab_id,row[engine])
        verify_trace(db,engine,lab_id,trace)
        compare_state(db,reference,engine,lab_id)
        verify_index(db,engine,lab_id)
        verify_trigger(db,engine,lab_id)
        if lab_id=="L7" and not any(t["rows"] for t in trace if t["statement"].upper().startswith(("EXPLAIN","SELECT"))):
            raise AssertionError("Execution plan missing.")
        base_probes(db,engine)
        for sql in lab.get("probes",[]):
            execute(db,sql);reference.execute(sql)
        if lab_id=="L8":
            reject(db,engine,"INSERT INTO purchases VALUES(99,2,99)","insufficient stock")
            execute(db,"INSERT INTO purchases VALUES(98,2,1)")
            reference.execute("INSERT INTO purchases VALUES(98,2,1)")
        # Trigger tests also exercise multi-row statements, not only the
        # singleton examples in the original labs. A rejected statement must
        # leave all rows unchanged, including valid rows earlier in its batch.
        if lab_id=="L8":
            reject(db,engine,"INSERT INTO purchases VALUES(91,1,1),(92,2,99)","insufficient stock")
        elif lab_id=="L33":
            sql="UPDATE items SET stock=stock+1 WHERE id IN (1,2)"
            execute(db,sql);reference.execute(sql)
        elif lab_id=="L34":
            reject(db,engine,"UPDATE items SET stock=CASE WHEN id=1 THEN 99 ELSE 101 END WHERE id IN (1,2)","stock exceeds capacity")
        elif lab_id=="L35":
            sql="INSERT INTO purchases VALUES(91,1,1),(92,1,2),(93,2,1)"
            execute(db,sql);reference.execute(sql)
            reject(db,engine,"INSERT INTO purchases VALUES(94,1,1),(95,2,99)")
        for sql in lab.get("invalid",[]):
            message="stock exceeds capacity" if lab_id=="L34" else None
            reject(db,engine,sql,message)
        compare_state(db,reference,engine,lab_id)
    return {"id":lab_id,"passed":True,"fresh_database":True,"cleanup":True,
            "state":True,"constraints":True,"behaviour":True}


def retail_fingerprint(engine):
    """Hash all visible retail table rows through the existing student account."""
    digest=hashlib.sha256()
    with closing(engines.connect(engine)) as db:
        if engine=="sqlserver":execute(db,"SET QUOTED_IDENTIFIER ON")
        objects=sorted(native_objects(db,engine))
        digest.update(json.dumps(objects,separators=(",",":")).encode("utf-8"))
        for name,kind in objects:
            if kind!="table":continue
            metadata=native_columns(db,engine,name)
            columns=[r[0] for r in metadata]
            digest.update(json.dumps([name,metadata],separators=(",",":")).encode("utf-8"))
            order=",".join(str(i+1) for i in range(len(columns)))
            with closing(db.cursor()) as cur:
                cur.execute("SELECT * FROM "+engines.identifier(name)+" ORDER BY "+order)
                while True:
                    rows=cur.fetchmany(500)
                    if not rows:break
                    for row in rows:
                        digest.update(json.dumps([engines.scalar(v) for v in row],separators=(",",":")).encode("utf-8"))
                        digest.update(b"\\n")
    return {"objects":len(objects),"sha256":digest.hexdigest()}


def verify_all(engine,report=None,only=None):
    entries=inventory()
    if only:
        entries=[r for r in entries if r["id"]==only]
        if not entries:raise ValueError("Unknown native lab.")
    records=[]
    before=retail_fingerprint(engine)
    for row in entries:
        try:record=verify_one(engine,row)
        except Exception as exc:
            record={"id":row["id"],"passed":False,"error":type(exc).__name__,"message":str(exc)[:500]}
        records.append(record)
        print("PASS" if record["passed"] else "FAIL","native writable",engine,row["id"],record.get("message",""),flush=True)
    after=retail_fingerprint(engine)
    unchanged=before==after
    if report:
        path=Path(report);path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps({"format_version":1,"engine":engine,"mode":"fixed_reference_only","planned":len(entries),
            "passed":sum(r["passed"] for r in records),"records":records,"retail_before":before,"retail_after":after,"retail_unchanged":unchanged},indent=2)+"\n",encoding="utf-8")
    if not unchanged or not all(r["passed"] for r in records):
        raise AssertionError("Native writable reference verification failed.")
    return records


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine",choices=engines.PORTS)
    parser.add_argument("--report",type=Path)
    parser.add_argument("--lab",choices=[f"L{i}" for i in range(1,41)])
    args=parser.parse_args()
    verify_all(args.engine,args.report,args.lab)
