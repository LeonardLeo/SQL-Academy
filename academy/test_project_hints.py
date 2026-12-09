"""Verify task-specific progressive guidance and non-spoiler API contracts."""
import json
from pathlib import Path

import pytest

from academy.app import app
from academy.project_answers import project_hint


ROOT = Path(__file__).resolve().parent
PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
HINTS = json.loads((ROOT / "project_hints.json").read_text(encoding="utf-8"))
TASKS = [(p["id"], i) for p in PROJECTS for i in range(1, len(p["tasks"]) + 1)]


def test_hint_inventory_matches_original_tasks():
    assert set(HINTS) == {p["id"] for p in PROJECTS}
    assert len(TASKS) == 66
    all_hints = []
    for p in PROJECTS:
        assert len(HINTS[p["id"]]) == len(p["tasks"])
        for pair in HINTS[p["id"]]:
            assert len(pair) == 2 and pair[0] != pair[1]
            assert pair[0].endswith("?")
            assert all(isinstance(h, str) and 30 <= len(h) <= 400 for h in pair)
            assert all("\x60\x60\x60" not in h for h in pair)
            all_hints.extend(pair)
    assert len(all_hints) == len(set(all_hints)) == 132


@pytest.mark.parametrize("pid,task", TASKS, ids=[f"{p}-task-{n}" for p,n in TASKS])
def test_progressive_hint_responses(pid, task):
    with app.test_client() as client:
        for step in (1, 2):
            r = client.get(f"/api/projects/{pid}/hints/{task}/{step}")
            assert r.status_code == 200
            assert r.headers["Cache-Control"] == "no-store"
            assert r.get_json() == {
                "id": pid, "task": task, "step": step,
                "text": HINTS[pid][task-1][step-1]
            }
            assert HINTS[pid][task-1][1 if step == 1 else 0] not in r.get_data(as_text=True)


@pytest.mark.parametrize("path", [
    "Z-P1/hints/1/1", "B-P0/hints/1/1", "B-P1/hints/0/1",
    "B-P1/hints/4/1", "M-P1/hints/5/1", "B-P1/hints/1/0",
    "B-P1/hints/1/3", "B-P1/hints/1/-1", "B-P1/hints/x/1",
    "B-P1-extra/hints/1/1", "README.md/hints/1/1",
])
def test_invalid_hint_route(path):
    with app.test_client() as client:
        assert client.get("/api/projects/" + path).status_code == 404


@pytest.mark.parametrize("args", [
    (None,1,1), ("B-P1",True,1), ("B-P1",1,True), ("B-P1",1.0,1),
    ("B-P1",1,"1"), ("B-P1",-1,1)
])
def test_loader_rejects_invalid_types(args):
    with pytest.raises(KeyError):
        project_hint(*args)


def test_catalogue_excludes_hints_and_worked_sql():
    with app.test_client() as client:
        catalogue = client.get("/api/course").get_json()
    assert catalogue["projects"] == PROJECTS
    assert all("hints" not in p and "blocks" not in p for p in catalogue["projects"])
