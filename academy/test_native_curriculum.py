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
        e["id"] for m in curriculum() if m["level"] == "Beginner"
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
