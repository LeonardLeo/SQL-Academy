from contextlib import closing
import pytest
from .visual import challenges,catalogue,expected,chart_data,grade,run,target
from .engine import SEEDS

def test_visual_catalogue():
    tasks=challenges()
    assert len(tasks)==20
    for level in ("Beginner","Intermediate","Advanced","Mastery"):
        assert sum(t["level"]==level for t in tasks.values())==5
    assert all("solution" not in t and "hint" not in t for t in catalogue())
    assert len({t["solution"] for t in tasks.values()})==20

@pytest.mark.parametrize("task_id",list(challenges()))
def test_visual_references(task_id):
    spec=challenges()[task_id]
    for seed in SEEDS:
        r=expected(task_id,seed)
        assert chart_data(r,spec)
        assert len({row[0] for row in r["rows"]})==len(r["rows"])
    assert grade(task_id,spec["solution"])["score"]==100
    assert expected(task_id,SEEDS[0])["rows"]!=expected(task_id,SEEDS[1])["rows"],task_id

def test_partial_credit_and_second_dataset():
    ref=target("V-B1")
    hardcode=" UNION ALL ".join("SELECT '"+row[0].replace("'","''")+"',"+str(row[1]) for row in ref["rows"])
    hardcode+=" ORDER BY 1"
    outcome=grade("V-B1",hardcode)
    assert 0<outcome["score"]<100 and not outcome["passed"]
    assert sum(d["points"] for d in outcome["breakdown"])==outcome["score"]
    wrong=grade("V-B1","SELECT channel,COUNT(*)+1 FROM orders GROUP BY channel ORDER BY channel")
    assert 0<wrong["score"]<100
    assert grade("V-B1","SELECT channel,COUNT(*) FROM orders GROUP BY channel ORDER BY channel DESC")["score"]<100
    assert grade("V-B1","SELECT channel,COUNT(*) FROM orders GROUP BY channel ORDER BY channel")["passed"]
    assert grade("V-B1","SELECT 1")["score"]==0

def test_read_only_and_chart_contract():
    with pytest.raises(ValueError):run("V-B1","DELETE FROM orders")
    assert run("V-B1","SELECT 'x','not a number'")["chart"] is None
    assert run("V-B1","SELECT 'x',12")["chart"]["rows"]==[["x",12]]

def test_api():
    from .app import app
    c=app.test_client()
    assert len(c.get("/api/course").get_json()["visual"])==20
    assert c.post("/api/practice",json={"action":"visual_target","id":"V-B1"}).status_code==200
    assert c.post("/api/practice",json={"action":"visual_grade","id":"V-B1","sql":"SELECT 1"}).get_json()["score"]==0
    assert c.post("/api/practice",json={"action":"visual_hint","id":"V-B1"}).get_json()["hint"]
    assert c.post("/api/practice",json={"action":"visual_solution","id":"V-B1"}).get_json()["solution"]
    assert c.post("/api/practice",json={"action":"visual_grade","id":"V-B1","sql":"SELECT 1"},headers={"Origin":"https://other.example"}).status_code==403

def test_visual_invalid_attempt_and_duplicate_penalty():
    invalid=grade("V-B1","SELECT no_such_column FROM orders")
    assert invalid["score"]==0 and not invalid["passed"]
    assert len(invalid["breakdown"])==7 and invalid["actual"] is None
    assert not grade("V-B1","DELETE FROM orders")["passed"]
    duplicate=grade("V-B1","WITH a AS (SELECT channel,COUNT(*) n FROM orders GROUP BY channel) SELECT * FROM a UNION ALL SELECT * FROM a ORDER BY 1")
    assert 0<duplicate["score"]<100
    assert run("V-A2","SELECT 'Invalid',-5")["chart"] is None
