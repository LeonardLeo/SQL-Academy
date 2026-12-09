"""The original assessed course is the denominator for native parity."""
from collections import Counter
from contextlib import closing

import pytest

from academy.data import build
from academy.engine import curriculum, exercises, execute, GRADE_ROWS
from academy.engines import course_coverage, course_track, track

PORTS = course_track()


def test_exact_course_inventory():
    inventory = course_coverage()
    assert len(inventory) == len({r["id"] for r in inventory}) == 200
    assert Counter(r["level"] for r in inventory) == {
        level: 50 for level in ("Beginner", "Intermediate", "Advanced", "Mastery")
    }
    for module in curriculum():
        for exercise in module["exercises"]:
            item = next(r for r in inventory if r["id"] == exercise["id"])
            assert item["module"] == module["id"]
            assert item["level"] == module["level"]
    assert {r["id"] for r in inventory if r["status"] == "implemented"} == {
        e["id"] for m in curriculum() if m["level"] in ("Beginner", "Intermediate", "Advanced", "Mastery")
        for e in m["exercises"]
    }
    assert all(r["status"] in ("implemented", "not_ported") for r in inventory)
    assert all(set(r) == {"id","module","level","status"} for r in inventory if r["status"] == "not_ported")
    assert not ({r["id"] for r in inventory} & {r["id"] for r in track()})


@pytest.fixture(scope="module", params=[(42,1), (117,2)], ids=["standard","alternate"])
def source(request):
    with closing(build(*request.param)) as db:
        yield db


@pytest.mark.parametrize("port", PORTS, ids=[r["id"] for r in PORTS])
def test_reference_and_port_contract(source, port):
    original = exercises()[port["id"]]
    assert port["sqlite"] == original["solution"]
    assert port["ordered"] == original["ordered"]
    assert all(isinstance(port[k], str) and port[k].strip() for k in ("postgres","sqlserver","note"))
    reference = execute(source, port["sqlite"], GRADE_ROWS)
    assert reference["columns"]
    assert len(reference["rows"]) <= GRADE_ROWS
    # Identical statements must be executable in SQLite as well.
    # Actual native dialect-specific execution belongs to the native workflow.
    for dialect in ("postgres","sqlserver"):
        if port[dialect] == port["sqlite"]:
            assert execute(source, port[dialect], GRADE_ROWS) == reference


def test_native_reference_api():
    from academy.app import app
    with app.test_client() as client:
        coverage=client.get("/api/course").get_json()["native_coverage"]
        assert len(coverage)==200
        assert sum(r["status"]=="implemented" for r in coverage)==200
        assert all(set(r)=={"id","module","level","status"} for r in coverage)
        for port in PORTS:
            for dialect in ("postgres","sqlserver"):
                response=client.get(f"/api/native/course/{port['id']}/{dialect}")
                assert response.status_code==200
                assert response.headers["Cache-Control"]=="no-store"
                assert response.get_json()=={"id":port["id"],"dialect":dialect,"sql":port[dialect],"note":port["note"]}
        for url in ("/api/native/course/A1-99/postgres","/api/native/course/B1-1/sqlite",
                    "/api/native/course/B-X1/postgres","/api/native/course/unknown/sqlserver"):
            assert client.get(url).status_code==404


def test_full_native_catalogue_is_distinct_from_supplemental():
    assert len(PORTS)==200
    assert all(r["status"]=="implemented" for r in course_coverage())
    assert len({p["id"] for p in PORTS})==200
    assert not ({p["id"] for p in PORTS} & {p["id"] for p in track()})
    for port in PORTS:
        assert "USING(" not in port["sqlserver"].upper()
        assert "WITH RECURSIVE" not in port["sqlserver"].upper()
        assert "JULIANDAY(" not in port["postgres"].upper()
        assert "JULIANDAY(" not in port["sqlserver"].upper()
