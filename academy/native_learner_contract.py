"""Shared contract for the first native learner assessment pilot (15 DML labs).

No Docker or database connection is made by importing this module.
"""
import json
from contextlib import closing

from .labs import LABS, fixture, snapshot, statements

from .native_transaction_contract import TRANSACTIONS

DML=tuple(f"L{i}" for i in (1,2,3,*range(9,21)))
SUPPORTED=DML+TRANSACTIONS
ENGINES=("postgres","sqlserver")
MAX_SQL_BYTES=12000
MAX_REQUEST_BYTES=16384
MAX_REPLY_BYTES=8192
VERSION=1


def task(lab_id):
    if lab_id not in SUPPORTED:
        raise ValueError("This lab is not in the native learner pilot.")
    return next(l for l in LABS if l["id"]==lab_id)


def submission(engine,lab_id,sql):
    if engine not in ENGINES:
        raise ValueError("Choose postgres or sqlserver.")
    task(lab_id)
    if not isinstance(sql,str) or not sql.strip() or "\x00" in sql:
        raise ValueError("A non-empty SQL script without NUL characters is required.")
    if len(sql.encode("utf-8"))>MAX_SQL_BYTES:
        raise ValueError("SQL exceeds the 12,000-byte pilot limit.")
    # Statement splitting is a usability bound, not a security boundary.
    parts=statements(sql)
    if not parts:
        raise ValueError("Enter a SQL statement.")
    return {"version":VERSION,"engine":engine,"lab_id":lab_id,"sql":sql}


def expected(lab_id):
    with closing(fixture()) as db:
        db.executescript(task(lab_id)["solution"])
        return snapshot(db)


def verdict(lab_id,actual):
    reference=expected(lab_id)
    return all(actual.get(table)==rows for table,rows in reference.items()) and set(actual)==set(reference)


def reply(engine,lab_id,status,message):
    if status not in ("passed","review","error"):
        raise ValueError("Unknown assessment outcome.")
    return {"version":VERSION,"engine":engine,"lab_id":lab_id,"status":status,
            "passed":status=="passed","message":message}


def parse_reply(raw,engine,lab_id):
    if not isinstance(raw,bytes) or len(raw)>MAX_REPLY_BYTES:
        raise ValueError("Invalid or oversized worker response.")
    value=json.loads(raw)
    if not isinstance(value,dict) or set(value)!={"version","engine","lab_id","status","passed","message"}:
        raise ValueError("Unexpected worker response.")
    if type(value["version"]) is not int or value["version"]!=VERSION or value["engine"]!=engine or value["lab_id"]!=lab_id:
        raise ValueError("Worker response does not match the attempt.")
    if value["status"] not in ("passed","review","error") or type(value["passed"]) is not bool or value["passed"]!=(value["status"]=="passed"):
        raise ValueError("Inconsistent worker outcome.")
    if not isinstance(value["message"],str) or len(value["message"])>500:
        raise ValueError("Invalid worker message.")
    return value
