"""State and behaviour assessment for the additional writable labs."""
import json
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from .engine import MAX_SECONDS

EXTRA_LABS=json.loads((Path(__file__).resolve().parent/"extra_labs.json").read_text())

def identifier(name):
    return '"'+name.replace('"','""')+'"'

def snapshot_all(db):
    result={}
    for namespace in ("main","temp"):
        records=db.execute(f"SELECT type,name,tbl_name,sql FROM {namespace}.sqlite_schema WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name").fetchall()
        objects=[]
        for kind,name,table,sql in records:
            item=[kind,name,table]
            ident=identifier(name)
            if kind in ("table","view"):
                item.append(db.execute(f"PRAGMA {namespace}.table_info({ident})").fetchall())
                if kind=="table":
                    item.append(db.execute(f"PRAGMA {namespace}.foreign_key_list({ident})").fetchall())
                    indexes=[]
                    for index in db.execute(f"PRAGMA {namespace}.index_list({ident})"):
                        indexes.append((index[1],index[2],index[3],index[4]))
                    item.append(sorted(indexes))
                rows=db.execute(f"SELECT * FROM {namespace}.{ident} LIMIT 5001").fetchall()
                if len(rows)>5000:raise ValueError("Lab result is too large.")
                item.append(sorted(rows,key=repr))
            elif kind=="index":
                item.append(db.execute(f"PRAGMA {namespace}.index_info({ident})").fetchall())
                # The partial predicate is checked textually for this targeted lab.
                if sql and " WHERE " in sql.upper():item.append("".join(sql.upper().split()).split("WHERE",1)[1])
            objects.append(item)
        result[namespace]=objects
    return result

def trace_ok(kind,trace):
    words=[x["statement"].strip().upper() for x in trace]
    if kind=="commit":
        return any(w.startswith("BEGIN") for w in words) and any(w.startswith("UPDATE") and t["in_transaction"] and t["changed_rows"]>0 for w,t in zip(words,trace)) and any(w.startswith("COMMIT") for w in words)
    if kind=="savepoint":
        return all(any(w.startswith(prefix) for w in words) for prefix in ("BEGIN","SAVEPOINT","ROLLBACK TO","RELEASE","COMMIT")) and sum(w.startswith("UPDATE") and t["in_transaction"] and t["changed_rows"]>0 for w,t in zip(words,trace))>=2
    if kind=="atomic":
        return words[0].startswith("BEGIN") and words[-1].startswith("COMMIT") and all(any(w.startswith(prefix) and t["in_transaction"] and t["changed_rows"]>0 for w,t in zip(words,trace)) for prefix in ("INSERT","UPDATE"))
    return True

def grade_extra(lab,script,fixture,run_script):
    try:
        with closing(fixture()) as student,closing(fixture()) as reference:
            trace=run_script(student,script)
            run_script(reference,lab["solution"])
            deadline=time.monotonic()+MAX_SECONDS
            student.set_progress_handler(lambda:int(time.monotonic()>deadline),1000)
            good=not student.in_transaction and snapshot_all(student)==snapshot_all(reference)
            good=good and trace_ok(lab["trace"],trace)
            original=[list(x) for x in student.execute("SELECT id,name,stock,price_cents FROM items ORDER BY id LIMIT 100")]
            for probe in lab["probes"]:
                student.execute(probe);reference.execute(probe)
            if lab["probes"]:good=good and snapshot_all(student)==snapshot_all(reference)
            for probe in lab["invalid"]:
                student.execute("SAVEPOINT probe")
                try:
                    student.execute(probe)
                    good=False
                except sqlite3.IntegrityError:
                    pass
                finally:
                    student.execute("ROLLBACK TO probe")
                    student.execute("RELEASE probe")
            good=good and not student.execute("PRAGMA foreign_key_check").fetchall()
            return {"passed":bool(good),"message":"Lab passed: the required state and behaviour checks match." if good else "State, schema or required behaviour differs from the task. Check constraints and unrelated records.","trace":trace,"inventory":original}
    except (sqlite3.Error,MemoryError) as exc:
        raise ValueError(str(exc)) from exc
