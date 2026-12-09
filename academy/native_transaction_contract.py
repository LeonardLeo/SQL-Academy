"""Step-based assessment of the original four transaction assignments.

The trace captures the database's actual state and transaction status after
each completed statement. SQL control words identify the pedagogical steps;
they do not confer permission or replace the database isolation boundary.
"""
import re
from contextlib import closing

from .labs import fixture, snapshot

TRANSACTIONS=("L6","L26","L27","L39")


def kind(statement,engine):
    text=re.sub(r"\s+"," ",statement.strip().rstrip(";").strip()).upper()
    if re.fullmatch(r"BEGIN(?: TRANSACTION| WORK| TRAN)?",text):return "begin"
    if re.fullmatch(r"COMMIT(?: TRANSACTION| WORK| TRAN)?",text):return "commit"
    if re.fullmatch(r"ROLLBACK(?: TRANSACTION| WORK| TRAN)?",text):return "rollback"
    if engine=="postgres":
        if re.fullmatch(r"SAVEPOINT STEP",text):return "save"
        if re.fullmatch(r"ROLLBACK TO(?: SAVEPOINT)? STEP",text):return "rollback_step"
        if re.fullmatch(r"RELEASE(?: SAVEPOINT)? STEP",text):return "release"
    elif engine=="sqlserver":
        if re.fullmatch(r"SAVE (?:TRANSACTION|TRAN) STEP",text):return "save"
        if re.fullmatch(r"ROLLBACK (?:TRANSACTION|TRAN) STEP",text):return "rollback_step"
    if re.match(r"UPDATE\b",text):return "update"
    if re.match(r"INSERT\b",text):return "insert"
    return "other"


def expected_trace(lab_id,engine):
    sequences={
        "L6":[("begin","BEGIN"),("update","UPDATE items SET stock=0 WHERE id=1"),("rollback","ROLLBACK")],
        "L26":[("begin","BEGIN"),("update","UPDATE items SET stock=9 WHERE id=2"),("commit","COMMIT")],
        "L27":[("begin","BEGIN"),("update","UPDATE items SET stock=12 WHERE id=1"),
               ("save","SAVEPOINT step"),("update","UPDATE items SET stock=0 WHERE id=2"),
               ("rollback_step","ROLLBACK TO step"),("release","RELEASE step"),("commit","COMMIT")],
        "L39":[("begin","BEGIN"),("insert","INSERT INTO purchases VALUES(3,1,2)"),
               ("update","UPDATE items SET stock=stock-2 WHERE id=1"),("commit","COMMIT")],
    }
    if lab_id not in TRANSACTIONS or engine not in ("postgres","sqlserver"):
        raise ValueError("Unknown transaction contract.")
    records=[]
    with closing(fixture()) as db:
        for step,sql in sequences[lab_id]:
            db.execute(sql)
            # SQL Server savepoints have no explicit RELEASE operation.
            if engine=="sqlserver" and step=="release":
                continue
            records.append({"kind":step,"in_transaction":db.in_transaction,"state":snapshot(db)})
    return records


def matches(lab_id,engine,trace):
    return trace==expected_trace(lab_id,engine)
