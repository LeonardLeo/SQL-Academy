from contextlib import closing
import sqlite3
import pytest
from .data import build
from .engine import curriculum,exercises,execute,grade,compare,public_curriculum,GRADE_ROWS
from .labs import LABS,grade_lab

def test_database_integrity():
    with closing(build()) as db:
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        assert db.execute("SELECT COUNT(*) FROM customers").fetchone()[0]==1200
        assert db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]==6000
        assert db.execute("SELECT COUNT(*) FROM products").fetchone()[0]==80
        assert db.execute("SELECT COUNT(*) FROM order_lines").fetchone()[0]>12000
        assert db.execute("SELECT COUNT(*) FROM returns r JOIN order_lines l USING(line_id) WHERE r.quantity>l.quantity").fetchone()[0]==0
        assert db.execute("SELECT COUNT(*) FROM orders o JOIN customers c USING(customer_id) WHERE o.ordered_on<c.joined_on").fetchone()[0]==0
        assert db.execute("SELECT COUNT(*) FROM order_values WHERE status='Completed'").fetchone()[0]>5000

def test_curriculum_structure():
    assert len(curriculum())==28
    assert len(exercises())==200
    assert {m["level"] for m in curriculum()}=={"Beginner","Intermediate","Advanced","Mastery"}
    assert all("solution" not in e for m in public_curriculum() for e in m["exercises"])
    for level in ("Beginner","Intermediate","Advanced","Mastery"):
        assert sum(len(m["exercises"]) for m in curriculum() if m["level"]==level)==50
        assert sum(lab["level"]==level for lab in LABS)==10
    assert len({e["solution"] for e in exercises().values()})>=190

@pytest.mark.parametrize("seed",[42,117])
def test_all_reference_queries(seed):
    with closing(build(seed,1 if seed==42 else 2)) as db:
        for e in exercises().values():
            result=execute(db,e["solution"],GRADE_ROWS)
            assert result["rows"],e["id"]
            assert result["columns"]

def test_equivalent_query_and_hardcoded_answer():
    assert grade("B3-1","SELECT COUNT(customer_id) FROM customers")["passed"]
    assert not grade("B3-1","SELECT 1200")["passed"]
    assert grade("B1-6","SELECT DISTINCT channel FROM orders ORDER BY channel")["passed"]
    assert not grade("B1-1","SELECT product_id,name,list_price_cents FROM products WHERE product_id=1")["passed"]
    with closing(build(42)) as db:
        value=execute(db,"SELECT SUM(stock) FROM inventory")["rows"][0][0]
    assert not grade("B3-2",f"SELECT {value}")["passed"]

def test_readonly_and_limits():
    with closing(build()) as db:
        for sql in ["DELETE FROM products","ATTACH DATABASE ':memory:' AS x","PRAGMA writable_schema=ON","SELECT load_extension('x')","SELECT * FROM sqlite_schema","SELECT 1; SELECT 2","SELECT randomblob(1000000)"]:
            with pytest.raises(ValueError):execute(db,sql)
        with pytest.raises(ValueError,match="10,000"):execute(db,"SELECT * FROM order_lines")
        assert execute(db,"SELECT COUNT(*) FROM products")["rows"]==[[80]]

def test_multiset_and_order():
    a={"columns":["a"],"rows":[[1],[1],[2]]}
    b={"columns":["b"],"rows":[[2],[1],[1]]}
    assert compare(a,b)[0]
    assert not compare(a,b,True)[0]
    assert not compare(a,{"columns":["x"],"rows":[[1],[2],[2]]})[0]

@pytest.mark.parametrize("lab",LABS,ids=[l["id"] for l in LABS])
def test_labs(lab):
    assert grade_lab(lab["id"],lab["solution"])["passed"]
    assert not grade_lab(lab["id"],"SELECT 1")["passed"] if lab["id"] in ("L1","L2","L3","L4","L6","L7","L8") else True

def test_lab_security():
    with pytest.raises(ValueError):grade_lab("L1","ATTACH DATABASE ':memory:' AS x")
    assert grade_lab("L1",LABS[0]["solution"])["passed"]

def test_api():
    from .app import app
    client=app.test_client()
    assert client.get("/api/course").status_code==200
    assert client.post("/api/practice",json={"action":"run","sql":"SELECT 1"},headers={"Origin":"https://other.example"}).status_code==403
    assert client.post("/api/practice",json={"action":"run","sql":"SELECT 1"}).get_json()["rows"]==[[1]]
    assert client.post("/api/practice",json={"action":"run","sql":"DROP TABLE products"}).status_code==400

def test_export_large_and_preserve_existing(tmp_path):
    from .export import export
    file=tmp_path/"large.sqlite"
    rows=export(file,117,2)
    assert next(t for t in rows if t["name"]=="orders")["rows"]==12000
    with closing(sqlite3.connect(file)) as db:
        assert db.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
    with pytest.raises(ValueError):export(file)

def test_schema_references_are_explicit():
    from .engine import schema_info
    assert all(f["target"] for t in schema_info() for f in t["foreign_keys"])

def test_index_experiment():
    from .performance import measure
    result=measure(2,117)
    assert result["equal_results"]
    assert result["orders"]==12000
    assert result["before"]["rows"]==result["after"]["rows"]>0
    assert any("idx_orders_customer_date" in p for p in result["after"]["plan"])

def test_grading_cap_accepts_valid_large_reconciliation():
    with closing(build(117,2)) as db:
        assert 10000 < len(execute(db,"SELECT order_id FROM orders WHERE status='Completed'",GRADE_ROWS)["rows"]) <= GRADE_ROWS
    with closing(build()) as db:
        with pytest.raises(ValueError,match="memory budget"):
            execute(db,"SELECT replace(hex('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'),'61','abcdefghijklmnop') FROM order_lines LIMIT 10000")

def test_expanded_database_and_projects():
    import json
    from pathlib import Path
    with closing(build()) as db:
        assert db.execute("SELECT count(*) FROM sqlite_schema WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchone()[0]==24
        assert db.execute("SELECT count(*) FROM web_sessions").fetchone()[0]==12000
        assert db.execute("SELECT count(*) FROM web_events").fetchone()[0]>24000
        assert db.execute("SELECT count(*) FROM supplier_products").fetchone()[0]==240
        assert db.execute("SELECT count(*) FROM campaign_contacts").fetchone()[0]>5000
    projects=json.loads((Path(__file__).parent/"projects.json").read_text())
    assert len(projects)==20
    for level in ("Beginner","Intermediate","Advanced","Mastery"):
        assert sum(p["level"]==level for p in projects)==5
    assert all(p["tasks"] and p["checks"] and p["rubric"] and p["deliverables"] for p in projects)

def test_native_track_sqlite_references():
    from .engines import track,ddl
    assert len(track())==40
    assert len({item['id'] for item in track()})==40
    with closing(build()) as db:
        for item in track():
            assert execute(db,item["sqlite"],GRADE_ROWS)["rows"],item["id"]
    assert "ordered_on DATE" in ddl("CREATE TABLE x(ordered_on TEXT NOT NULL)","postgres")
    assert "BIGINT" in ddl("CREATE TABLE x(id INTEGER PRIMARY KEY)","sqlserver")

def test_all_miniature_examples():
    with closing(build()) as db:
        for module in curriculum():
            mini=module["mini_example"]
            assert module["plain"] and module["connection"] and module["pitfalls"]
            actual=execute(db,mini["sql"])
            assert actual["rows"]==mini["rows"],module["id"]
