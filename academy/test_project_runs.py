"""Project runs use the bounded read-only SQL service; they never grade submissions."""
import json
from pathlib import Path

import pytest

from academy.app import app
from academy.data import DATA_VERSION


PROJECTS=json.loads(Path(__file__).with_name("projects.json").read_text(encoding="utf-8"))
TASKS=[(p["id"],i) for p in PROJECTS for i in range(1,len(p["tasks"])+1)]


def run(client,**kwargs):
    return client.post("/api/practice",json={
        "action":"project_run","id":"B-P1","task":1,
        "dataset":"standard","sql":"SELECT COUNT(*) AS n FROM orders",**kwargs
    })


@pytest.mark.parametrize("dataset,seed,scale,count",[
    ("standard",42,1,6000),("alternate",117,2,12000)
])
def test_dataset_metadata_and_results(dataset,seed,scale,count):
    with app.test_client() as client:
        r=run(client,dataset=dataset)
        assert r.status_code==200
        assert r.get_json()=={
            "id":"B-P1","task":1,"dataset":dataset,"seed":seed,"scale":scale,
            "data_version":DATA_VERSION,"columns":["n"],"rows":[[count]],
            "row_count":1,"truncated":False
        }


@pytest.mark.parametrize("kwargs",[
    {"id":None},{"id":[]},{"id":"M-P6"},{"id":"../README.md"},
    {"task":True},{"task":1.0},{"task":"1"},{"task":0},{"task":4},
    {"id":"M-P1","task":5},{"dataset":None},{"dataset":[]},{"dataset":"custom"},
    {"sql":None},{"sql":" "},{"sql":"SELECT "+"1"*12000},
    {"sql":"DELETE FROM orders"},{"sql":"SELECT 1; SELECT 2"},
    {"sql":"PRAGMA table_info(orders)"},{"sql":"ATTACH DATABASE ':memory:' AS other"},
])
def test_invalid_or_non_readonly_project_run(kwargs):
    with app.test_client() as client:
        r=run(client,**kwargs)
        assert r.status_code==400
        assert "error" in r.get_json()
        assert "passed" not in r.get_json()


def test_preview_is_bounded_and_complete_count_retained():
    with app.test_client() as client:
        r=run(client,sql="SELECT order_id FROM orders ORDER BY order_id")
        data=r.get_json()
        assert r.status_code==200
        assert data["row_count"]==6000 and data["truncated"] is True
        assert data["rows"]==[[i] for i in range(1,101)]
        large=run(client,dataset="alternate",sql="SELECT order_id FROM orders")
        assert large.status_code==400
        assert "10,000" in large.get_json()["error"]


def test_rejected_write_does_not_change_training_data():
    with app.test_client() as client:
        assert run(client,sql="UPDATE orders SET status='Cancelled'").status_code==400
        assert run(client).get_json()["rows"]==[[6000]]


def test_empty_result_is_valid_evidence():
    with app.test_client() as client:
        result=run(client,sql="SELECT order_id FROM orders WHERE order_id<0")
        assert result.status_code==200
        assert result.get_json()["rows"]==[] and result.get_json()["row_count"]==0


def test_cross_origin_project_run_is_rejected():
    with app.test_client() as client:
        r=client.post("/api/practice",json={
            "action":"project_run","id":"B-P1","task":1,"dataset":"standard","sql":"SELECT 1"
        },headers={"Origin":"https://example.com"})
        assert r.status_code==403


@pytest.mark.parametrize("project",PROJECTS,ids=[p["id"] for p in PROJECTS])
def test_last_task_can_run_for_every_project(project):
    with app.test_client() as client:
        r=run(client,id=project["id"],task=len(project["tasks"]),sql="SELECT 1 AS result")
        assert r.status_code==200
        assert r.get_json()["task"]==len(project["tasks"])
        assert r.get_json()["rows"]==[[1]]
