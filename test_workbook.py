import sqlite3
import pytest
from workbook import connect,execute,exercises,run

def q(db,n):
    return execute(db,exercises()[n-1])

def test_all_exercises():
    result=run()
    assert len(result["exercises"])==26
    assert all(x["rows"] for x in result["exercises"])

def test_order_counts_and_revenue():
    with connect() as db:
        assert sum(r["orders"] for r in q(db,7))==15
        assert sum(r["units"] for r in q(db,8))==db.execute("SELECT SUM(quantity) FROM order_items").fetchone()[0]
        assert sum(r["revenue_cents"] for r in q(db,6))==db.execute("SELECT SUM(quantity*price_cents) FROM order_items").fetchone()[0]
        assert sum(r["revenue_cents"] for r in q(db,20))==sum(r["revenue_cents"] for r in q(db,6))
        assert sum(r["orders"] for r in q(db,23))==15

def test_multiline_and_no_orders():
    with connect() as db:
        db.execute("INSERT INTO customers VALUES(99,'No orders','CA')")
        db.execute("INSERT INTO order_items VALUES(99,1,2,3,100)")
        assert next(r for r in q(db,7) if r["customer_id"]==99)["orders"]==0
        assert sum(r["orders"] for r in q(db,7))==15
        expected=db.execute("SELECT SUM(quantity*price_cents)/15.0,SUM(quantity)/15.0 FROM order_items").fetchone()
        assert q(db,14)[0]["average_order_cents"]==pytest.approx(round(expected[0],2))
        assert q(db,24)[0]["average_units"]==pytest.approx(round(expected[1],2))

def test_mutations_and_integrity():
    with connect() as db:
        original=db.execute("SELECT price_cents FROM products WHERE product_id=3").fetchone()[0]
        assert q(db,4)[0]["price_cents"]==70000
        assert db.execute("SELECT price_cents FROM products WHERE product_id=3").fetchone()[0]==original
        assert q(db,5)[0]["restored"]==1
        assert db.execute("SELECT COUNT(*) FROM customers").fetchone()[0]==10
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("DELETE FROM customers WHERE customer_id=1")

def test_ties_dates_and_reconciliation():
    with connect() as db:
        assert len(q(db,18))==2
        assert len(q(db,22))==3
        assert {r["order_date"] for r in q(db,11)}=={"2022-02-16","2022-02-17","2022-02-18","2022-02-19","2022-02-20"}
        actual=q(db,26)
        assert len(actual)>0
        assert sum(r["difference_cents"] for r in actual)==db.execute("SELECT SUM(header_cents-line_cents) FROM order_totals").fetchone()[0]

def test_exact_source_reconciliation():
    s=run()["summary"]
    assert s==dict(orders=15,units=18,header_cents=1176299,line_cents=1116596,mismatches=12)
    with connect() as db:
        assert db.execute("PRAGMA foreign_key_check").fetchall()==[]

def test_notebook_sql_matches_exercises():
    import json
    from workbook import ROOT
    notebook=json.loads((ROOT/"SQL Fundamentals.ipynb").read_text(encoding="utf-8"))
    sql_cells=[c["source"][0] for c in notebook["cells"] if c["cell_type"]=="markdown" and c["source"][0].startswith("## ")]
    assert len(sql_cells)==26
    for cell,exercise in zip(sql_cells,exercises()):
        assert "```sql\n"+exercise["sql"]+"\n```" in cell
