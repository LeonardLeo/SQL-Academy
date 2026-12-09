"""Real Docker integration cases for the local DML pilot (CI only)."""
import argparse
import json
from pathlib import Path

from .native_learner import run
from .native_learner_contract import DML, TRANSACTIONS, ENGINES, task
from .native_lab_verify import inventory


def cases(engine):
    for lab_id in DML:
        yield ("reference-"+lab_id,lab_id,task(lab_id)["solution"],"passed")
    ports={row["id"]:row for row in inventory()}
    for lab_id in TRANSACTIONS:
        yield ("reference-"+lab_id,lab_id,";\n".join(ports[lab_id][engine])+";","passed")
    begin="BEGIN" if engine=="postgres" else "BEGIN TRANSACTION"
    commit="COMMIT" if engine=="postgres" else "COMMIT TRANSACTION"
    rollback="ROLLBACK" if engine=="postgres" else "ROLLBACK TRANSACTION"
    yield ("rollback-noop","L6","SELECT id FROM items;","review")
    yield ("rollback-wrong-intermediate","L6",f"{begin}; UPDATE items SET stock=1 WHERE id=1; {rollback};","review")
    yield ("commit-autocommit-shortcut","L26","UPDATE items SET stock=9 WHERE id=2;","review")
    yield ("savepoint-final-state-shortcut","L27",f"{begin}; UPDATE items SET stock=12 WHERE id=1; {commit};","review")
    yield ("atomic-uncommitted","L39",f"{begin}; INSERT INTO purchases VALUES(3,1,2); UPDATE items SET stock=stock-2 WHERE id=1;","review")
    yield ("alternate-L2","L2","UPDATE items SET stock=stock+3 WHERE id=2;","passed")
    yield ("wrong-state","L2","UPDATE items SET stock=8 WHERE id=1;","review")
    yield ("unrelated-change","L2","UPDATE items SET stock=8 WHERE id=2; UPDATE purchases SET qty=4 WHERE id=1;","review")
    yield ("constraint-rejection","L2","UPDATE items SET stock=-1 WHERE id=2;","review")
    yield ("schema-write-denial","L2","CREATE TABLE extra_table (id INTEGER); UPDATE items SET stock=8 WHERE id=2;","review")
    yield ("fresh-attempt","L2","SELECT id FROM items;","review")


def verify(engine,report):
    records=[]
    for case,lab,sql,want in cases(engine):
        try:
            result=run(engine,lab,sql)
            actual=result["status"]
        except Exception:
            actual="infrastructure_error"
        record={"case":case,"lab_id":lab,"expected":want,"actual":actual,"passed":actual==want}
        records.append(record)
        print("PASS" if record["passed"] else "FAIL",engine,case,actual,flush=True)
    payload={"engine":engine,"scope":"local-dml-and-transaction-pilot","planned":len(records),
             "passed":sum(r["passed"] for r in records),"records":records}
    Path(report).write_text(json.dumps(payload,indent=2)+"\n",encoding="utf-8")
    if not all(r["passed"] for r in records):
        raise AssertionError("Native learner integration failed.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("engine",choices=ENGINES)
    p.add_argument("--report",required=True)
    args=p.parse_args()
    verify(args.engine,args.report)
