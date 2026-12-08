"""Isolated writable SQLite labs. No file-backed connections or external attachments."""
import sqlite3
import time
from contextlib import closing
from .engine import validate_sql, limits, MAX_SECONDS

FIXTURE="""PRAGMA foreign_keys=ON;
CREATE TABLE items(id INTEGER PRIMARY KEY,name TEXT NOT NULL,stock INTEGER NOT NULL CHECK(stock>=0),price_cents INTEGER NOT NULL CHECK(price_cents>0));
INSERT INTO items VALUES(1,'Lamp',10,3200),(2,'Keyboard',5,5900),(3,'Notebook',0,1200);
CREATE TABLE purchases(id INTEGER PRIMARY KEY,item_id INTEGER NOT NULL REFERENCES items,qty INTEGER NOT NULL CHECK(qty>0));
INSERT INTO purchases VALUES(1,1,2),(2,2,1);
"""
LABS=[
{"id":"L1","level":"Beginner","title":"Insert a record","prompt":"Insert item 4, name Cable, stock 20, price 900 cents. Leave the existing records unchanged.","hint":"INSERT INTO items (id,name,stock,price_cents) VALUES (...).","solution":"INSERT INTO items VALUES(4,'Cable',20,900);","check":"items"},
{"id":"L2","level":"Beginner","title":"Update one record","prompt":"Set stock for item 2 to 8. Change no other values.","hint":"Use WHERE id=2 in UPDATE.","solution":"UPDATE items SET stock=8 WHERE id=2;","check":"items"},
{"id":"L3","level":"Intermediate","title":"Delete safely","prompt":"Delete item 3, which has no purchases. Preserve referenced items and all purchases.","hint":"DELETE FROM items WHERE id=3.","solution":"DELETE FROM items WHERE id=3;","check":"items"},
{"id":"L4","level":"Intermediate","title":"Add a constrained column","prompt":"Add reorder_point INTEGER NOT NULL DEFAULT 5 to items. Keep all existing rows and constraints.","hint":"ALTER TABLE items ADD COLUMN ...","solution":"ALTER TABLE items ADD COLUMN reorder_point INTEGER NOT NULL DEFAULT 5;","check":"column"},
{"id":"L5","level":"Advanced","title":"Create a reporting view","prompt":"Create view stock_value with columns id and value_cents, the product of stock and price_cents. Do not modify base rows.","hint":"CREATE VIEW stock_value AS SELECT ...","solution":"CREATE VIEW stock_value AS SELECT id,stock*price_cents AS value_cents FROM items;","check":"view"},
{"id":"L6","level":"Advanced","title":"Undo a transaction","prompt":"Start a transaction, update item 1 stock to 0, then roll it back. Leave data unchanged. Use BEGIN, UPDATE and ROLLBACK.","hint":"A rollback reverts uncommitted writes.","solution":"BEGIN; UPDATE items SET stock=0 WHERE id=1; ROLLBACK;","check":"rollback"},
{"id":"L7","level":"Mastery","title":"Index an order lookup","prompt":"Create index idx_purchase_item on purchases(item_id). Then use EXPLAIN QUERY PLAN SELECT * FROM purchases WHERE item_id=1. Keep all rows unchanged.","hint":"Create the index first, then run EXPLAIN QUERY PLAN on the lookup.","solution":"CREATE INDEX idx_purchase_item ON purchases(item_id); EXPLAIN QUERY PLAN SELECT * FROM purchases WHERE item_id=1;","check":"index"},
{"id":"L8","level":"Mastery","title":"Create an integrity trigger","prompt":"Create trigger stock_guard BEFORE INSERT ON purchases. Abort with message 'insufficient stock' if NEW.qty exceeds the stock of the referenced item. Preserve existing data.","hint":"Use a WHEN clause, scalar subquery and SELECT RAISE(ABORT,'insufficient stock').","solution":"CREATE TRIGGER stock_guard BEFORE INSERT ON purchases WHEN NEW.qty>(SELECT stock FROM items WHERE id=NEW.item_id) BEGIN SELECT RAISE(ABORT,'insufficient stock'); END;","check":"trigger"}
]

from .extended_labs import EXTRA_LABS, grade_extra
LABS.extend(EXTRA_LABS)

def lab_list():
    return [{k:v for k,v in lab.items() if k not in ("solution","invalid","probes","trace","check")} for lab in LABS]

def statements(script):
    # SQLite's parser recognises trigger bodies and quoted semicolons.
    pending=""; out=[]
    for ch in script:
        pending+=ch
        if ch==";" and sqlite3.complete_statement(pending):
            if pending.strip(): out.append(pending)
            pending=""
    if pending.strip(): out.append(pending)
    if len(out)>12: raise ValueError("Use at most 12 statements in a lab.")
    return out

DENY={sqlite3.SQLITE_ATTACH,sqlite3.SQLITE_DETACH,sqlite3.SQLITE_PRAGMA,sqlite3.SQLITE_CREATE_VTABLE,sqlite3.SQLITE_DROP_VTABLE}
BAD_FUNCTIONS={"load_extension","readfile","writefile","edit","fts3_tokenizer","randomblob","zeroblob"}

def auth(action,a,b,db,trigger):
    if action==sqlite3.SQLITE_PRAGMA and (a or '').lower()=='quick_check':
        return sqlite3.SQLITE_OK
    if action in DENY or (action==sqlite3.SQLITE_FUNCTION and (b or a or "").lower() in BAD_FUNCTIONS):
        return sqlite3.SQLITE_DENY
    return sqlite3.SQLITE_OK

def snapshot(db):
    return {t:db.execute(f"SELECT id,"+("name,stock,price_cents" if t=="items" else "item_id,qty")+f" FROM {t} ORDER BY id").fetchall() for t in ("items","purchases")}

def run_script(db,script):
    sql=validate_sql(script)
    limits(db)
    deadline=time.monotonic()+MAX_SECONDS
    db.set_authorizer(auth)
    db.set_progress_handler(lambda:int(time.monotonic()>deadline),1000)
    trace=[]
    try:
        for stmt in statements(sql):
            cur=db.execute(stmt)
            rows=cur.fetchmany(101) if cur.description else []
            if any(isinstance(v,bytes) for row in rows for v in row): raise ValueError('Binary lab outputs are not supported.')
            if sum(len(str(v)) for row in rows for v in row)>500000: raise ValueError('Lab output exceeds preview budget.')
            trace.append({"changed_rows":cur.rowcount,"in_transaction":db.in_transaction,"statement":stmt,"columns":[c[0] for c in cur.description] if cur.description else [],"rows":[list(r) for r in rows[:100]]})
    finally:
        db.set_authorizer(None)
        db.set_progress_handler(None,0)
    return trace

def fixture():
    db=sqlite3.connect(":memory:",isolation_level=None)
    db.executescript(FIXTURE)
    return db

def grade_lab(lab_id,script):
    lab=next((l for l in LABS if l["id"]==lab_id),None)
    if not lab: raise ValueError("Unknown lab.")
    if lab in EXTRA_LABS:
        return grade_extra(lab,script,fixture,run_script)
    try:
        with closing(fixture()) as student,closing(fixture()) as reference:
            trace=run_script(student,script)
            deadline=time.monotonic()+MAX_SECONDS
            run_script(reference,lab["solution"])
            student.set_progress_handler(lambda: int(time.monotonic()>deadline),1000)
            good=snapshot(student)==snapshot(reference) and not student.in_transaction
            def objects(db):
                return db.execute("SELECT type,name,tbl_name FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name").fetchall()
            good=good and objects(student)==objects(reference)
            for table in ("items","purchases"):
                good=good and student.execute(f"PRAGMA table_info({table})").fetchall()==reference.execute(f"PRAGMA table_info({table})").fetchall()
                good=good and student.execute(f"PRAGMA foreign_key_list({table})").fetchall()==reference.execute(f"PRAGMA foreign_key_list({table})").fetchall()
            kind=lab["check"]
            if kind=="column":
                good=good and student.execute("PRAGMA table_info(items)").fetchall()==reference.execute("PRAGMA table_info(items)").fetchall()
                good=good and student.execute("SELECT reorder_point FROM items ORDER BY id").fetchall()==[(5,)]*3
            elif kind=="view":
                good=good and student.execute("SELECT id,value_cents FROM stock_value ORDER BY id").fetchall()==reference.execute("SELECT id,value_cents FROM stock_value ORDER BY id").fetchall()
                good=good and bool(student.execute("SELECT 1 FROM sqlite_schema WHERE type='view' AND name='stock_value'").fetchone())
            elif kind=="rollback":
                tokens=[t["statement"].lstrip().upper() for t in trace]
                good=good and any(s.startswith("BEGIN") for s in tokens) and any(s.startswith("UPDATE") and t["changed_rows"]>0 and t["in_transaction"] for s,t in zip(tokens,trace)) and any(s.startswith("ROLLBACK") for s in tokens)
            elif kind=="index":
                good=good and [r[2] for r in student.execute("PRAGMA index_info(idx_purchase_item)")]==["item_id"] and any(t["statement"].lstrip().upper().startswith("EXPLAIN QUERY PLAN") and any("idx_purchase_item" in str(row) for row in t["rows"]) for t in trace)
            elif kind=="trigger":
                good=good and bool(student.execute("SELECT 1 FROM sqlite_schema WHERE type='trigger' AND name='stock_guard'").fetchone())
                # Check both rejection and acceptance on fresh rows.
                try:
                    student.execute("INSERT INTO purchases VALUES(99,2,99)")
                    good=False
                except sqlite3.IntegrityError as exc:
                    good=good and "insufficient stock" in str(exc)
                student.execute("INSERT INTO purchases VALUES(98,2,1)")
            good=good and not student.execute("PRAGMA foreign_key_check").fetchall()
            return {"passed":bool(good),"message":"Lab passed: the required state and behaviour checks match." if good else "The resulting state or required behaviour differs. Review the task and preserve unrelated records.","trace":trace,"inventory":[list(r) for r in student.execute("SELECT * FROM items ORDER BY id")]}
    except (sqlite3.Error,MemoryError) as exc:
        raise ValueError(str(exc)) from exc
