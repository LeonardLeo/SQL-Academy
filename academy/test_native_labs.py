"""Offline contract tests for the native writable reference runner."""
import json
import sqlite3
from contextlib import closing

import pytest

from academy import native_labs as n
from academy.labs import fixture, snapshot

def test_inventory_exact_and_honest():
    rows = n.inventory()
    assert [r["id"] for r in rows] == [f"L{i}" for i in range(1,41)]
    assert sum(r["status"] == "reference_implemented" for r in rows) == 15
    assert len(n.SUPPORTED) == 15

@pytest.mark.parametrize("lab_id", sorted(n.SUPPORTED))
def test_qualified_references_match_original_state(lab_id):
    with closing(fixture()) as db:
        db.execute("ATTACH DATABASE ':memory:' AS academy_lab_reference")
        for table in ("items","purchases"):
            db.execute(f"CREATE TABLE academy_lab_reference.{table} AS SELECT * FROM main.{table}")
        before = snapshot(db)
        for query in n.reference_statements(lab_id):
            db.execute(query)
        actual = {table: db.execute(f"SELECT * FROM academy_lab_reference.{table} ORDER BY id").fetchall()
                  for table in ("items","purchases")}
        assert actual == n.expected(lab_id)
        assert snapshot(db) == before

@pytest.mark.parametrize("lab_id", ["L4","L8","L28","L40","unknown"])
def test_unimplemented_references_rejected(lab_id):
    with pytest.raises(ValueError):
        n.reference_statements(lab_id)

class FakeDB:
    def close(self):
        pass

def test_failure_ledger_continues_and_fails_closed(monkeypatch,tmp_path):
    monkeypatch.setattr(n,"connect",lambda *a,**k:FakeDB())
    def run(db,engine,lab_id):
        if lab_id == "L2":
            raise RuntimeError("internal details")
    monkeypatch.setattr(n,"run_case",run)
    path = tmp_path/"lab.json"
    with pytest.raises(AssertionError):
        n.verify("postgres",path)
    report = json.loads(path.read_text())
    assert report["planned"] == report["completed"] == 15
    assert report["passed"] == 14
    assert report["records"][1] == {"id":"L2","passed":False,"message":"RuntimeError"}
    assert report["scope"] == "fixed-reference-only"

def test_success_ledger(monkeypatch,tmp_path):
    monkeypatch.setattr(n,"connect",lambda *a,**k:FakeDB())
    monkeypatch.setattr(n,"run_case",lambda *a:None)
    path = tmp_path/"lab.json"
    n.verify("sqlserver",path)
    report = json.loads(path.read_text())
    assert report["passed"] == report["planned"] == report["completed"] == 15
