"""Resource-bounded, local SQL practice. Student SQL never touches a persistent database."""
import json
import sqlite3
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path
from contextlib import closing

from .data import build, describe, DATA_VERSION

ROOT=Path(__file__).resolve().parent
MAX_ROWS=10000
GRADE_ROWS=15000
MAX_RESULT_BYTES=8_000_000
MAX_SQL=12000
MAX_SECONDS=2.5
SEEDS=(42,117)
SCALES={42:1,117:2}

@lru_cache(maxsize=1)
def curriculum():
    return json.loads((ROOT/"curriculum.json").read_text(encoding="utf-8"))

def exercises():
    return {e["id"]:e for m in curriculum() for e in m["exercises"]}

def public_curriculum():
    return [{**m,"exercises":[{k:v for k,v in e.items() if k!="solution"} for e in m["exercises"]]} for m in curriculum()]

# Allow only reads, SELECT, recursive CTEs, and ordinary built-in SQL functions.
READ_ACTIONS={sqlite3.SQLITE_SELECT,sqlite3.SQLITE_READ,sqlite3.SQLITE_FUNCTION,sqlite3.SQLITE_RECURSIVE}
BLOCKED_FUNCTIONS={"load_extension","readfile","writefile","edit","fts3_tokenizer","randomblob","zeroblob","printf","format"}

def read_authorizer(action,a,b,db,trigger):
    if action not in READ_ACTIONS:
        return sqlite3.SQLITE_DENY
    if action==sqlite3.SQLITE_FUNCTION and (b or a or "").lower() in BLOCKED_FUNCTIONS:
        return sqlite3.SQLITE_DENY
    if action==sqlite3.SQLITE_READ and (a or "").startswith(("sqlite_","pragma_")):
        return sqlite3.SQLITE_DENY
    return sqlite3.SQLITE_OK

def limits(db):
    db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,1_000_000)
    db.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH,MAX_SQL)
    db.setlimit(sqlite3.SQLITE_LIMIT_COLUMN,100)
    db.setlimit(sqlite3.SQLITE_LIMIT_COMPOUND_SELECT,50)
    db.setlimit(sqlite3.SQLITE_LIMIT_EXPR_DEPTH,100)
    db.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED,0)
    db.setlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER,100)
    db.setlimit(sqlite3.SQLITE_LIMIT_LIKE_PATTERN_LENGTH,1000)
    db.setlimit(sqlite3.SQLITE_LIMIT_VDBE_OP,100000)

def validate_sql(sql):
    if not isinstance(sql,str) or not sql.strip():
        raise ValueError("Enter a SQL statement first.")
    if len(sql)>MAX_SQL:
        raise ValueError("SQL exceeds the practice editor limit.")
    return sql.strip()

def execute(db,sql,max_rows=MAX_ROWS):
    sql=validate_sql(sql)
    limits(db)
    deadline=time.monotonic()+MAX_SECONDS
    db.set_authorizer(read_authorizer)
    db.set_progress_handler(lambda: int(time.monotonic()>deadline),1000)
    try:
        cursor=db.execute(sql)
        if cursor.description is None:
            raise ValueError("Return a SELECT result.")
        columns=[c[0] for c in cursor.description]
        rows=[]
        result_bytes=0
        for row in cursor:
            if len(rows)>=max_rows:
                raise ValueError(f"Result exceeds {max_rows:,} rows; narrow the query.")
            result_bytes+=sum(len(v.encode("utf-8")) if isinstance(v,str) else len(v) if isinstance(v,bytes) else 16 for v in row)
            if result_bytes>MAX_RESULT_BYTES:
                raise ValueError("Result exceeds the memory budget; select fewer columns or rows.")
            if any(isinstance(v,bytes) for v in row):
                raise ValueError("Binary results are not supported by the practice editor.")
            rows.append(list(row))
        return {"columns":columns,"rows":rows}
    except sqlite3.Error as exc:
        msg=str(exc)
        if "interrupted" in msg:
            msg="Query exceeded the time limit. Narrow the result or revise the joins."
        elif "authorized" in msg or "prohibited" in msg:
            msg="This editor accepts read-only SQL. Use the isolated labs for schema and data changes."
        raise ValueError(msg) from exc
    except MemoryError as exc:
        raise ValueError("Query exceeded the execution resource limit.") from exc
    finally:
        db.set_authorizer(None)
        db.set_progress_handler(None,0)

def normal(value):
    if isinstance(value,float):
        return round(value,6)
    return value

def key(row):
    # Type tags keep SQL text '1' distinct from the number 1. Int and real compare numerically.
    return tuple(("number",normal(v)) if isinstance(v,(int,float)) else ("null",None) if v is None else ("text",v) for v in row)

def compare(actual,expected,ordered=False):
    if len(actual["columns"])!=len(expected["columns"]):
        return False,"Return the requested number of columns, in the stated order."
    a=[key(r) for r in actual["rows"]]
    e=[key(r) for r in expected["rows"]]
    if len(a)!=len(e):
        return False,f"Expected {len(e):,} rows, received {len(a):,}. Check filters, joins and grouping."
    if ordered and a!=e:
        if Counter(a)==Counter(e):
            return False,"The values match, but the order does not. Check sorting and tie-breaks."
        return False,"Some values differ. Check the metric definition and column order."
    if not ordered and Counter(a)!=Counter(e):
        return False,"Some values or duplicate counts differ. Check the metric definition, grain and column order."
    return True,"Result matches."

@lru_cache(maxsize=400)
def expected_result(exercise_id,seed):
    with closing(build(seed,SCALES[seed])) as db:
        return execute(db,exercises()[exercise_id]["solution"],GRADE_ROWS)

def grade(exercise_id,sql):
    if exercise_id not in exercises():
        raise ValueError("Unknown exercise.")
    e=exercises()[exercise_id]
    # First use the visible training dataset, then an independent deterministic dataset.
    first=None
    for i,seed in enumerate(SEEDS):
        with closing(build(seed,SCALES[seed])) as db:
            actual=execute(db,sql,GRADE_ROWS)
        if i==0:first=preview(actual)
        passed,message=compare(actual,expected_result(exercise_id,seed),e["ordered"])
        if not passed:
            return {"passed":False,"message":message if i==0 else "The visible dataset matched, but a second dataset did not. Avoid hard-coded answers and check edge cases.","checked":i+1,"preview":first}
    return {"passed":True,"message":"Correct on both training datasets. Equivalent SQL is accepted; column aliases need not match.","checked":len(SEEDS),"preview":first}

@lru_cache(maxsize=1)
def schema_info():
    with closing(build()) as db:
        return describe(db)

def preview(result):
    return {"columns":result["columns"],"rows":result["rows"][:100],"row_count":len(result["rows"]),"truncated":len(result["rows"])>100}
