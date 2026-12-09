"""Trusted worker for an isolated, single-attempt native DML lab container.

Only the learner connection receives submitted SQL. No HTTP or retail connection.
This module is invoked by the local Docker broker, not by the browser.
"""
import json
import sys
import time
from contextlib import closing

from .native_learner_contract import MAX_REQUEST_BYTES, submission, verdict, reply
from .labs import statements
from .native_transaction_contract import TRANSACTIONS, kind, matches

DATABASE="academy_lab"
LEARNER="academy_learner"
TABLES=("items","purchases")


def literal(value):
    return "'"+value.replace("'","''")+"'"


def connect(engine,admin,secret,database=DATABASE):
    if engine=="postgres":
        import psycopg
        return psycopg.connect(host="127.0.0.1",port=5432,dbname=database,
            user="academy_admin" if admin else LEARNER,password=secret,
            connect_timeout=3,autocommit=True,
            options="-c statement_timeout=3000 -c lock_timeout=1500")
    import pymssql
    return pymssql.connect(server="127.0.0.1",port=1433,database=database,
        user="sa" if admin else LEARNER,password=secret,
        login_timeout=3,timeout=5,autocommit=True,charset="UTF-8")


def execute(db,sql):
    with closing(db.cursor()) as cur:
        cur.execute(sql)


def rows(db,sql):
    with closing(db.cursor()) as cur:
        cur.execute(sql)
        result=cur.fetchmany(1001)
        if len(result)>1000:
            raise ValueError("Fixture row budget exceeded.")
        return [tuple(row) for row in result]


def wait_ready(engine,secret):
    for _ in range(45):
        try:
            with closing(connect(engine,True,secret,"postgres" if engine=="postgres" else "master")):
                return
        except Exception:
            time.sleep(1)
    raise RuntimeError("Isolated database did not become ready.")


def initialize(engine,admin_secret,student_secret):
    wait_ready(engine,admin_secret)
    if engine=="sqlserver":
        with closing(connect(engine,True,admin_secret,"master")) as db:
            execute(db,"CREATE DATABASE academy_lab")
            execute(db,"CREATE LOGIN academy_learner WITH PASSWORD="+literal(student_secret)+", CHECK_POLICY=ON")
    with closing(connect(engine,True,admin_secret)) as db:
        name_type="TEXT" if engine=="postgres" else "VARCHAR(200)"
        execute(db,f"CREATE TABLE items(id INTEGER NOT NULL PRIMARY KEY,name {name_type} NOT NULL,stock INTEGER NOT NULL CHECK(stock>=0),price_cents INTEGER NOT NULL CHECK(price_cents>0))")
        execute(db,"INSERT INTO items VALUES(1,'Lamp',10,3200),(2,'Keyboard',5,5900),(3,'Notebook',0,1200)")
        execute(db,"CREATE TABLE purchases(id INTEGER NOT NULL PRIMARY KEY,item_id INTEGER NOT NULL REFERENCES items(id),qty INTEGER NOT NULL CHECK(qty>0))")
        execute(db,"INSERT INTO purchases VALUES(1,1,2),(2,2,1)")
        if engine=="postgres":
            execute(db,"CREATE ROLE academy_learner LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD "+literal(student_secret))
            execute(db,"REVOKE CREATE ON SCHEMA public FROM PUBLIC")
            execute(db,"REVOKE TEMP ON DATABASE academy_lab FROM PUBLIC")
            execute(db,"REVOKE CONNECT ON DATABASE postgres FROM PUBLIC")
            execute(db,"REVOKE CONNECT ON DATABASE template1 FROM PUBLIC")
            execute(db,"GRANT USAGE ON SCHEMA public TO academy_learner")
            execute(db,"GRANT SELECT,INSERT,UPDATE,DELETE ON TABLE items,purchases TO academy_learner")
        else:
            execute(db,"CREATE USER academy_learner FOR LOGIN academy_learner")
            for table in TABLES:
                execute(db,"GRANT SELECT,INSERT,UPDATE,DELETE ON OBJECT::dbo."+table+" TO academy_learner")


def ensure_identity(db,engine):
    if engine=="postgres":
        identity=rows(db,"SELECT current_database(),current_user")[0]
    else:
        identity=rows(db,"SELECT DB_NAME(),SUSER_SNAME()")[0]
    if identity!=(DATABASE,LEARNER):
        raise RuntimeError("Unexpected learner database identity.")


def transaction_active(db,engine):
    return int(db.info.transaction_status)!=0 if engine=="postgres" else rows(db,"SELECT @@TRANCOUNT")[0][0]!=0


def fixture_state(db):
    return {table:rows(db,"SELECT * FROM "+table+" ORDER BY id") for table in TABLES}


def grade(engine,lab_id,sql,admin_secret,student_secret):
    initialize(engine,admin_secret,student_secret)
    trace=[]
    try:
        with closing(connect(engine,False,student_secret)) as learner:
            ensure_identity(learner,engine)
            if engine=="sqlserver":
                execute(learner,"SET LOCK_TIMEOUT 1500")
            # All submitted statements run under the restricted learner role.
            # Never use the admin connection, including on error or retry.
            for statement in statements(sql):
                with closing(learner.cursor()) as cursor:
                    cursor.execute(statement)
                    if cursor.description and len(cursor.fetchmany(101))>100:
                        raise ValueError("Result preview limit exceeded.")
                if lab_id in TRANSACTIONS:
                    trace.append({"kind":kind(statement,engine),"in_transaction":transaction_active(learner,engine),
                                  "state":fixture_state(learner)})
            ensure_identity(learner,engine)
            if transaction_active(learner,engine):
                return reply(engine,lab_id,"review","Finish the transaction before submitting the lab.")
    except Exception:
        return reply(engine,lab_id,"review","The script could not complete within the pilot's SQL, permission or result limits.")
    if lab_id in TRANSACTIONS and not matches(lab_id,engine,trace):
        return reply(engine,lab_id,"review","The observed transaction sequence or intermediate state differs. Check each write, savepoint and transaction boundary.")
    # The learner connection is closed; read only the two original fixture tables
    # using fixed queries. Never evaluate learner expressions as administrator.
    with closing(connect(engine,True,admin_secret)) as admin:
        actual=fixture_state(admin)
    passed=verdict(lab_id,actual)
    return reply(engine,lab_id,"passed" if passed else "review",
        "Both fixture tables match the required final state." if passed else
        "The resulting rows differ from the required state. Check the target rows and preserve unrelated records.")


def main():
    # Request is transmitted over stdin, not command-line arguments or logs.
    raw=sys.stdin.buffer.readline(MAX_REQUEST_BYTES+1)
    try:
        if len(raw)>MAX_REQUEST_BYTES:
            raise ValueError("Oversized request.")
        payload=json.loads(raw)
        if set(payload)!={"version","engine","lab_id","sql","admin_secret","student_secret"}:
            raise ValueError("Invalid protocol.")
        request=submission(payload["engine"],payload["lab_id"],payload["sql"])
        if type(payload["version"]) is not int or payload["version"]!=request["version"]:
            raise ValueError("Version mismatch.")
        for name in ("admin_secret","student_secret"):
            if not isinstance(payload[name],str) or len(payload[name])<24 or len(payload[name])>100:
                raise ValueError("Invalid credentials.")
        if payload["admin_secret"]==payload["student_secret"]:
            raise ValueError("Credentials must be distinct.")
    except Exception:
        return 2
    try:
        result=grade(request["engine"],request["lab_id"],request["sql"],payload["admin_secret"],payload["student_secret"])
    except Exception:
        result=reply(request["engine"],request["lab_id"],"error","The isolated assessment environment could not complete.")
    print(json.dumps(result,separators=(",",":")),flush=True)
    return 0


if __name__=="__main__":
    sys.exit(main())
