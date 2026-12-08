"""Run the audited exercises with rollback isolation."""
import json
import sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def connect():
    db=sqlite3.connect(":memory:")
    db.row_factory=sqlite3.Row
    for name in ("schema","illustrative_extension"):
        db.executescript((ROOT/"sql"/(name+".sql")).read_text(encoding="utf-8"))
    return db

def exercises():
    return json.loads((ROOT/"sql/exercises.json").read_text(encoding="utf-8"))

def execute(db, exercise):
    db.execute("SAVEPOINT exercise")
    try:
        statements=exercise["sql"].split(";")
        for statement in statements[:-1]:
            if statement.strip():
                db.execute(statement)
        return [dict(row) for row in db.execute(statements[-1])]
    finally:
        db.execute("ROLLBACK TO exercise")
        db.execute("RELEASE exercise")

def run():
    with connect() as db:
        results=[{**q,"rows":execute(db,q)} for q in exercises()]
        summary=dict(db.execute("SELECT COUNT(*) AS orders,SUM(units) AS units,SUM(header_cents) AS header_cents,SUM(line_cents) AS line_cents,SUM(header_cents<>line_cents) AS mismatches FROM order_totals").fetchone())
    return {"summary":summary,"exercises":results}

if __name__=="__main__":
    data=run()
    output=ROOT/"results"
    output.mkdir(exist_ok=True)
    (output/"queries.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    template=(ROOT/"web/workbook.html").read_text(encoding="utf-8")
    (output/"workbook.html").write_text(template.replace("__DATA__",json.dumps(data).replace("<","\\u003c")),encoding="utf-8")
    print("RESULT",json.dumps(data))
