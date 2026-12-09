"""Offline tests for the native learner pilot; no Docker required."""
import json
from contextlib import closing

import pytest

from academy import native_learner as broker
from academy import native_learner_contract as c
from academy import native_learner_worker as worker
from academy.labs import fixture, snapshot


def test_pilot_exact_scope():
    assert c.DML==("L1","L2","L3",*(f"L{i}" for i in range(9,21)))
    assert c.TRANSACTIONS==("L6","L26","L27","L39")
    assert len(c.SUPPORTED)==len(set(c.SUPPORTED))==19


@pytest.mark.parametrize("lab_id",c.SUPPORTED)
def test_original_expected_state_and_unrelated_records(lab_id):
    expected=c.expected(lab_id)
    assert c.verdict(lab_id,expected)
    assert not c.verdict(lab_id,{**expected,"unexpected":[]})
    assert not c.verdict(lab_id,{**expected,"purchases":[*expected["purchases"],(90,1,1)]})
    with closing(fixture()) as db:
        assert c.verdict(lab_id,snapshot(db))==(lab_id=="L6")


@pytest.mark.parametrize("engine,lab,sql",[
    ("sqlite","L1","SELECT 1"),("postgres","L4","SELECT 1"),
    ("sqlserver","L99","SELECT 1"),("postgres","L1",""),
    ("postgres","L1","SELECT \x00"),("postgres","L1","é"*6001),
    ("postgres","L1","SELECT 1;"*13)])
def test_invalid_submissions(engine,lab,sql):
    with pytest.raises(ValueError):c.submission(engine,lab,sql)


@pytest.mark.parametrize("status",["passed","review","error"])
def test_reply_roundtrip(status):
    value=c.reply("postgres","L1",status,"feedback")
    assert c.parse_reply(json.dumps(value).encode(),"postgres","L1")==value


@pytest.mark.parametrize("change",[
    {"engine":"sqlserver"},{"lab_id":"L2"},{"version":True},
    {"passed":False},{"status":"other"},{"message":"x"*501},{"extra":"unexpected"}])
def test_reply_rejects_mismatch(change):
    value={**c.reply("postgres","L1","passed","feedback"),**change}
    with pytest.raises(ValueError):c.parse_reply(json.dumps(value).encode(),"postgres","L1")


def test_cleanup_removes_only_exact_attempt_label(monkeypatch):
    calls=[];cid="a"*64
    def docker(*args,**kwargs):
        calls.append(args)
        if args[:2]==("container","ls"):
            return (cid+"\n").encode() if len(calls)==1 else b""
        return b""
    monkeypatch.setattr(broker,"docker",docker)
    broker.cleanup("test-token")
    assert calls[1]==("container","rm","-f","-v",cid)
    assert all("label=org.sqlacademy.native-attempt=test-token" in call for call in (calls[0],calls[-1]))


def fake_docker(monkeypatch,fail=False,cleanup_fail=False):
    calls=[];db="a"*64;child="b"*64;active=[]
    monkeypatch.delenv("DOCKER_HOST",raising=False);monkeypatch.delenv("DOCKER_CONTEXT",raising=False)
    def run(*args,**kwargs):
        calls.append((args,kwargs))
        if args==("context","show"):return b"default\n"
        if args[:2]==("context","inspect"):return b"unix:///var/run/docker.sock\n"
        if args[0]=="create":
            cid=child if broker.WORKER_IMAGE in args else db
            active.append(cid);return (cid+"\n").encode()
        if args[:2]==("container","ls"):
            return "\n".join(active).encode()
        if args[:2]==("container","rm"):
            if cleanup_fail:raise RuntimeError("cleanup failed")
            active.remove(args[-1]);return b""
        if args[:3]==("start","-a","-i"):
            if fail:raise RuntimeError("worker timed out")
            req=json.loads(kwargs["input"])
            assert req["sql"]=="UPDATE items SET stock=8 WHERE id=2"
            assert req["admin_secret"]!=req["student_secret"]
            assert req["admin_secret"] not in " ".join(args)
            return json.dumps(c.reply(req["engine"],req["lab_id"],"passed","ok")).encode()
        return b""
    monkeypatch.setattr(broker,"docker",run)
    return calls,active


@pytest.mark.parametrize("engine",c.ENGINES)
def test_container_arguments_and_cleanup(monkeypatch,engine):
    calls,active=fake_docker(monkeypatch)
    result=broker.run(engine,"L2","UPDATE items SET stock=8 WHERE id=2")
    assert result["passed"] and not active
    creates=[args for args,_ in calls if args[0]=="create"]
    assert len(creates)==2
    for args in creates:
        assert not any(v in args for v in ("-p","--publish","--privileged","--volume","--mount"))
        assert "--memory" in args and "--cpus" in args and "--pids-limit" in args
    assert creates[0][creates[0].index("--network")+1]=="none"
    assert creates[1][creates[1].index("--network")+1]=="container:"+"a"*64
    assert "--read-only" in creates[1] and "--cap-drop" in creates[1]


def test_failed_worker_is_cleaned_up(monkeypatch):
    _,active=fake_docker(monkeypatch,fail=True)
    with pytest.raises(RuntimeError):broker.run("postgres","L2","UPDATE items SET stock=8 WHERE id=2")
    assert not active


def test_cleanup_failure_cannot_be_reported_as_success(monkeypatch):
    fake_docker(monkeypatch,cleanup_fail=True)
    with pytest.raises(RuntimeError,match="cleanup"):
        broker.run("postgres","L2","UPDATE items SET stock=8 WHERE id=2")


def test_remote_docker_context_refused(monkeypatch):
    monkeypatch.delenv("DOCKER_HOST",raising=False);monkeypatch.delenv("DOCKER_CONTEXT",raising=False)
    monkeypatch.setattr(broker,"docker",lambda *a,**k:b"default" if a==("context","show") else b"tcp://remote:2376")
    with pytest.raises(RuntimeError,match="Only a local"):
        broker.run("postgres","L2","UPDATE items SET stock=8 WHERE id=2")


def test_worker_uses_only_learner_connection_for_submitted_sql(monkeypatch):
    marker="UPDATE items SET stock=8 WHERE id=2"
    commands=[]
    monkeypatch.setattr(worker,"initialize",lambda *a:None)
    class DB:
        def __init__(self,admin):
            self.admin=admin
            self.info=type("Info",(),{"transaction_status":0})()
        def close(self):pass
        def cursor(self):return self
        def execute(self,sql):
            commands.append((self.admin,sql))
            self.description=None
    monkeypatch.setattr(worker,"connect",lambda engine,admin,secret:DB(admin))
    monkeypatch.setattr(worker,"ensure_identity",lambda *a:None)
    monkeypatch.setattr(worker,"rows",lambda db,sql:c.expected("L2")[sql.split("FROM ")[1].split()[0]])
    result=worker.grade("postgres","L2",marker,"admin","learner")
    assert result["passed"] and (False,marker) in commands and (True,marker) not in commands


@pytest.mark.parametrize("engine",c.ENGINES)
@pytest.mark.parametrize("lab_id",c.TRANSACTIONS)
def test_transaction_reference_trace_matches_real_sqlite_state(engine,lab_id):
    from academy.native_transaction_contract import expected_trace,matches
    trace=expected_trace(lab_id,engine)
    assert trace[0]["kind"]=="begin" and trace[0]["in_transaction"]
    assert not trace[-1]["in_transaction"]
    assert trace[-1]["state"]==c.expected(lab_id)
    assert matches(lab_id,engine,trace)
    assert not matches(lab_id,engine,trace[-1:])
    assert not matches(lab_id,engine,[{**record,"in_transaction":False} for record in trace])
    assert not matches(lab_id,engine,[{**record,"state":trace[-1]["state"]} for record in trace])
    if lab_id=="L27":
        assert ("release" in [record["kind"] for record in trace])==(engine=="postgres")


@pytest.mark.parametrize("engine,sql,expected",[
    ("postgres","BEGIN;","begin"),("sqlserver","BEGIN TRANSACTION;","begin"),
    ("postgres","ROLLBACK TO SAVEPOINT step;","rollback_step"),
    ("sqlserver","ROLLBACK TRANSACTION step;","rollback_step"),
    ("postgres","RELEASE SAVEPOINT step;","release"),
    ("sqlserver","SAVE TRANSACTION step;","save"),
    ("sqlserver","ROLLBACK TRANSACTION;","rollback"),
    ("postgres","COMMIT WORK;","commit"),("postgres","UPDATE items SET stock=0;","update"),
    ("postgres","SELECT 'BEGIN';","other"),("sqlserver","SAVE TRANSACTION wrong;","other")
])
def test_dialect_transaction_step_classifier(engine,sql,expected):
    from academy.native_transaction_contract import kind
    assert kind(sql,engine)==expected
