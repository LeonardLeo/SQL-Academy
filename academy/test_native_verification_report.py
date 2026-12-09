"""Verify that the native result ledger cannot report a failed run as a success."""
import json
from types import SimpleNamespace

import pytest

from academy import engine, engines


class FakePermissionError(Exception):
    sqlstate="42501"


class FakeDB:
    def __init__(self, denied=True, code=None):
        self.denied=denied
        self.code=code
    def cursor(self):
        return self
    def execute(self,sql):
        if sql.startswith("UPDATE"):
            if self.denied:
                raise FakePermissionError("denied")
            if self.code:
                raise RuntimeError(self.code)
    def fetchone(self):
        return ("Test database driver",)
    def close(self):
        pass


def configure(monkeypatch, *, failing=False, denied=True, code=None):
    sample={"id":"B1-1","postgres":"native_course","sqlite":"reference",
            "ordered":False}
    monkeypatch.setattr(engines,"track",lambda:[])
    monkeypatch.setattr(engines,"course_track",lambda:[sample])
    monkeypatch.setattr(engines,"native_queries",lambda:[(f"M-P5-{n}",f"audit_{n}") for n in range(5)])
    monkeypatch.setattr(engines,"build",lambda *a:FakeDB())
    monkeypatch.setattr(engines,"connect",lambda *a:FakeDB(denied=denied,code=code))
    monkeypatch.setattr(engine,"execute",lambda *a:{"columns":["value"],"rows":[[1]]})
    def result(db,sql,dialect):
        if failing and sql=="native_course":
            raise ValueError("invalid native query")
        return {"columns":["value"],"rows":[[1]]}
    monkeypatch.setattr(engines,"result",result)


def test_success_report_has_exact_counts_and_provenance(monkeypatch,tmp_path):
    configure(monkeypatch)
    path=tmp_path/"report.json"
    records=engines.verify("postgres",117,2,path)
    report=json.loads(path.read_text())
    assert report["engine"]=="postgres" and report["seed"]==117 and report["scale"]==2
    assert report["server_version"]=="Test database driver"
    assert report["planned"]==report["completed"]==report["passed"]==len(records)==6
    assert report["records"][0]["group"]=="course"
    assert sum(r["group"]=="audit" for r in report["records"])==5
    assert report["checks"][0]["passed"] is True


def test_query_failure_reports_id_and_still_checks_remaining_references(monkeypatch,tmp_path):
    configure(monkeypatch,failing=True)
    path=tmp_path/"report.json"
    with pytest.raises(AssertionError,match="B1-1"):
        engines.verify("postgres",42,1,path)
    report=json.loads(path.read_text())
    assert report["completed"]==6 and report["passed"]==5
    assert report["records"][0]["passed"] is False
    assert report["records"][0]["message"]=="ValueError"
    assert report["records"][0]["expected_rows"]==1
    assert all(r["passed"] for r in report["records"][1:])


@pytest.mark.parametrize("error",[None,999])
def test_permission_check_cannot_pass_on_allowed_or_unrelated_failure(monkeypatch,tmp_path,error):
    configure(monkeypatch,denied=False,code=error)
    path=tmp_path/"report.json"
    with pytest.raises(AssertionError):
        engines.verify("postgres",42,1,path)
    report=json.loads(path.read_text())
    assert report["passed"]==6
    assert report["checks"][0]["passed"] is False
