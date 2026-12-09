"""Check the project reference API, inventory and separation of briefs from answers."""
import json
from pathlib import Path

import pytest

from academy.app import app
from academy.project_answers import project_walkthrough, native_queries, QUERY, source


PROJECTS=json.loads(Path(__file__).with_name("projects.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("project",PROJECTS,ids=[p["id"] for p in PROJECTS])
def test_reference_matches_source_and_project(project):
    pid=project["id"]
    expected=[(k,s) for k,s in QUERY.findall(source(pid[0])) if k.startswith(pid+"-")]
    with app.test_client() as client:
        r=client.get(f"/api/projects/{pid}/walkthrough")
    assert r.status_code==200
    assert r.headers["Cache-Control"]=="no-store"
    body=r.get_json()
    assert body["id"]==pid and body["title"]==project["title"]
    assert [(b["id"],b["text"]) for b in body["blocks"] if b["kind"]=="sql"]==expected
    assert expected
    assert all(b["kind"] in ("heading","text","sql") for b in body["blocks"])
    assert all("<!-- query:" not in b["text"] for b in body["blocks"])
    assert not any(b["kind"]=="text" and b["text"].startswith("## ") for b in body["blocks"])


def test_catalogue_does_not_embed_project_reference():
    with app.test_client() as client:
        r=client.get("/api/course")
    assert r.status_code==200
    assert r.get_json()["projects"]==PROJECTS
    assert all("blocks" not in p and "solution" not in p for p in r.get_json()["projects"])


@pytest.mark.parametrize("pid",["Z-P1","B-P0","M-P6","B-P1-extra","README.md","B-P01"])
def test_unknown_project_is_not_a_file_lookup(pid):
    with app.test_client() as client:
        r=client.get(f"/api/projects/{pid}/walkthrough")
    assert r.status_code==404
    assert r.get_json()=={"error":"Unknown project."}


def test_complete_inventory_and_native_portable_subset():
    refs=[project_walkthrough(p["id"]) for p in PROJECTS]
    keys=[b["id"] for r in refs for b in r["blocks"] if b["kind"]=="sql"]
    assert len(refs)==20
    assert len(keys)==len(set(keys))==78
    assert [k for k,_ in native_queries()]==[
        "M-P5-lines","M-P5-settlement","M-P5-offers","M-P5-contact","M-P5-return"
    ]
