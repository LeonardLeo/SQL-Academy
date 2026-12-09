"""Native lab catalogue, API and disposable database verification boundaries."""
import json
from collections import Counter
from contextlib import closing

import pytest

from academy import native_lab_verify as native
from academy.app import app
from academy.labs import LABS, fixture, run_script

PORTS=native.inventory()
ORIGINALS={lab["id"]:lab for lab in LABS}


def test_inventory_exactly_matches_original():
    assert len(PORTS)==40
    assert {lab["id"] for lab in PORTS}==set(ORIGINALS)
    assert Counter(lab["level"] for lab in PORTS)=={
        level:10 for level in ("Beginner","Intermediate","Advanced","Mastery")
    }
    assert all(lab["status"]=="reference_implemented" for lab in PORTS)


@pytest.mark.parametrize("port",PORTS,ids=[p["id"] for p in PORTS])
def test_reference_api_returns_only_requested_dialect(port,monkeypatch):
    def forbidden(*args,**kwargs):
        pytest.fail("Browser reference request attempted database execution.")
    monkeypatch.setattr(native,"connect_database",forbidden)
    monkeypatch.setattr(native.engines,"connect",forbidden)
    with app.test_client() as client:
        for dialect in ("postgres","sqlserver"):
            response=client.get(f"/api/native/labs/{port['id']}/{dialect}")
            assert response.status_code==200
            assert response.headers["Cache-Control"]=="no-store"
            assert response.get_json()=={
                "id":port["id"],"dialect":dialect,"statements":port[dialect],
                "note":port["note"],"mode":"fixed_reference_only"
            }


def test_catalogue_does_not_include_sql_and_cannot_run_native_writes():
    with app.test_client() as client:
        response=client.get("/api/course").get_json()
        assert len(response["native_labs"])==40
        assert all(set(r)=={"id","level","title","status"} for r in response["native_labs"])
        for path in ("/api/native/labs/L41/postgres","/api/native/labs/L1/sqlite",
                     "/api/native/labs/B1-1/sqlserver"):
            assert client.get(path).status_code==404
        assert client.post("/api/native/labs/L1/postgres",json={"sql":"DELETE FROM items"}).status_code==405
        assert client.post("/api/practice",json={"action":"native_lab","id":"L1","sql":"DELETE FROM items"}).status_code==400


@pytest.mark.parametrize("name",["academy","master","postgres","academy_lab_bad","academy_lab_123; DROP TABLE items"])
def test_database_connector_refuses_non_disposable_names(name):
    with pytest.raises(ValueError,match="non-disposable"):
        native.connect_database("postgres",name)


def test_row_comparison_preserves_duplicate_counts_and_types():
    assert native.same_rows([(1,"x"),(1,"x"),(2,None)],[(2,None),(1,"x"),(1,"x")])
    assert not native.same_rows([(1,"x"),(2,None)],[(1,"x"),(1,"x"),(2,None)])
    assert not native.same_rows([("1",)],[(1,)])


class FakeDB:
    def __init__(self,name):
        self.name=name
        self.closed=False
    def close(self):
        self.closed=True


@pytest.mark.parametrize("fail", [False,True])
def test_disposable_cleanup_only_targets_generated_name(monkeypatch,fail):
    control=FakeDB("academy")
    calls=[]
    child=[]
    monkeypatch.setattr(native.engines,"connect",lambda *a:control)
    def connect(engine,name):
        db=FakeDB(name);child.append(db);return db
    monkeypatch.setattr(native,"connect_database",connect)
    monkeypatch.setattr(native,"execute",lambda db,sql:calls.append((db.name,sql)))
    monkeypatch.setattr(native,"query",lambda db,sql:[(db.name,)] if sql=="SELECT current_database()" else [(0,)])
    def scenario():
        with native.disposable("postgres") as db:
            assert db.name.startswith("academy_lab_")
            if fail:raise RuntimeError("simulated lab failure")
    if fail:
        with pytest.raises(RuntimeError,match="simulated"):
            scenario()
    else:scenario()
    assert len(child)==1 and child[0].closed and control.closed
    assert calls==[("academy","CREATE DATABASE "+child[0].name),("academy","DROP DATABASE "+child[0].name)]


def test_failed_database_creation_does_not_drop_existing_database(monkeypatch):
    control=FakeDB("academy")
    monkeypatch.setattr(native.engines,"connect",lambda *a:control)
    calls=[]
    def execute(db,sql):
        calls.append(sql)
        raise RuntimeError("create failed")
    monkeypatch.setattr(native,"execute",execute)
    with pytest.raises(RuntimeError,match="create failed"):
        with native.disposable("postgres"):pass
    assert len(calls)==1 and calls[0].startswith("CREATE DATABASE academy_lab_")


def test_failed_reference_report_is_not_success(monkeypatch,tmp_path):
    def verify(engine,row):
        if row["id"]=="L2":raise AssertionError("state mismatch")
        return {"id":row["id"],"passed":True}
    monkeypatch.setattr(native,"verify_one",verify)
    monkeypatch.setattr(native,"retail_fingerprint",lambda engine:{"objects":26,"sha256":"same"})
    report=tmp_path/"lab-report.json"
    with pytest.raises(AssertionError,match="verification failed"):
        native.verify_all("postgres",report)
    data=json.loads(report.read_text())
    assert data["mode"]=="fixed_reference_only"
    assert data["planned"]==len(data["records"])==40
    assert data["passed"]==39
    assert data["records"][1]["id"]=="L2" and data["records"][1]["passed"] is False


@pytest.mark.parametrize("id",["L1","L2","L3","L9","L10","L11","L12","L13","L14","L15","L16","L17","L18","L19","L20","L25","L30","L31","L32","L36","L38","L40"])
def test_portable_native_scripts_match_sqlite_fixture(id):
    port=next(p for p in PORTS if p["id"]==id)
    with closing(fixture()) as expected:
        run_script(expected,ORIGINALS[id]["solution"])
        for engine in ("postgres","sqlserver"):
            with closing(fixture()) as actual:
                for sql in port[engine]:actual.execute(sql)
                assert native.sqlite_objects(actual)==native.sqlite_objects(expected)
                for name,_ in native.sqlite_objects(expected):
                    assert native.same_rows(actual.execute("SELECT * FROM "+name),expected.execute("SELECT * FROM "+name))


def test_retail_change_fails_the_suite_even_if_all_lab_references_pass(monkeypatch,tmp_path):
    monkeypatch.setattr(native,"verify_one",lambda engine,row:{"id":row["id"],"passed":True})
    fingerprints=iter([{"objects":26,"sha256":"before"},{"objects":26,"sha256":"after"}])
    monkeypatch.setattr(native,"retail_fingerprint",lambda engine:next(fingerprints))
    report=tmp_path/"lab-report.json"
    with pytest.raises(AssertionError,match="verification failed"):
        native.verify_all("postgres",report)
    result=json.loads(report.read_text())
    assert result["passed"]==40
    assert result["retail_unchanged"] is False
