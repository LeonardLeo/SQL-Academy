"""Explicit local CLI broker. Requires a trusted local Docker daemon.

The learner never supplies Docker arguments, connection settings or credentials.
No Flask endpoint, host mount, published port or Docker socket in the containers.
"""
import argparse
import json
import os
import re
import secrets
import subprocess
import sys
from pathlib import Path

from .native_learner_contract import (
    ENGINES, SUPPORTED, MAX_SQL_BYTES, MAX_REQUEST_BYTES, submission, parse_reply
)

IMAGES={"postgres":"postgres:16","sqlserver":"mcr.microsoft.com/mssql/server:2022-latest"}
WORKER_IMAGE="academy-native-learner:local"
LABEL="org.sqlacademy.native-attempt"


def docker(*args,env=None,input=None,timeout=30):
    try:
        result=subprocess.run(["docker",*args],input=input,env=env,capture_output=True,
                              timeout=timeout,check=False)
    except (OSError,subprocess.TimeoutExpired) as exc:
        raise RuntimeError("Local Docker operation failed or timed out.") from exc
    if result.returncode:
        raise RuntimeError("Local Docker operation did not complete.")
    return result.stdout


def container_id(raw):
    value=raw.decode("ascii").strip()
    if not re.fullmatch(r"[0-9a-f]{64}",value):
        raise RuntimeError("Unexpected Docker container identifier.")
    return value


def attempt_containers(token):
    raw=docker("container","ls","-a","--no-trunc","--filter",f"label={LABEL}={token}",
               "--format","{{.ID}}")
    return [container_id(line) for line in raw.splitlines() if line]


def cleanup(token):
    # An attempt-specific random label enables cleanup even if a create call
    # timed out before returning the ID. Never prune unrelated containers.
    for cid in attempt_containers(token):
        docker("container","rm","-f","-v",cid,timeout=45)
    if attempt_containers(token):
        raise RuntimeError("Attempt cleanup could not be confirmed.")


def password():
    return "Aa9!"+secrets.token_hex(24)


def run(engine,lab_id,sql):
    request=submission(engine,lab_id,sql)
    if os.environ.get("DOCKER_HOST") or os.environ.get("DOCKER_CONTEXT"):
        raise RuntimeError("Use the local Docker context, not an environment-selected remote daemon.")
    # Docker context configuration can also select a remote endpoint.
    context=docker("context","show").decode("utf-8").strip()
    host=docker("context","inspect",context,"--format","{{.Endpoints.docker.Host}}").decode("utf-8").strip()
    if not (host.startswith("unix://") or host.startswith("npipe://")):
        raise RuntimeError("Only a local Unix socket or Windows named pipe is supported.")
    token=secrets.token_hex(16)
    admin_secret,student_secret=password(),password()
    payload=json.dumps({**request,"admin_secret":admin_secret,"student_secret":student_secret},
                       ensure_ascii=False,separators=(",",":")).encode("utf-8")+b"\n"
    if len(payload)>MAX_REQUEST_BYTES:
        raise ValueError("Encoded submission exceeds the pilot request budget.")
    label=f"{LABEL}={token}"
    env=os.environ.copy()
    # No caller-supplied environment is forwarded to the database container
    # except these named variables. Password values are not Docker arguments.
    if engine=="postgres":
        env["POSTGRES_PASSWORD"]=admin_secret
        db_args=["--env","POSTGRES_PASSWORD","--env","POSTGRES_USER=academy_admin",
                 "--env","POSTGRES_DB=academy_lab","--memory","768m","--memory-swap","768m"]
    else:
        env["MSSQL_SA_PASSWORD"]=admin_secret
        db_args=["--env","MSSQL_SA_PASSWORD","--env","ACCEPT_EULA=Y","--env","MSSQL_PID=Developer",
                 "--env","MSSQL_MEMORY_LIMIT_MB=2048","--memory","3g","--memory-swap","3g"]
    try:
        db=container_id(docker("create","--pull","never","--name","academy-lab-"+token,
            "--label",label,"--network","none","--cpus","2","--pids-limit","512",
            "--security-opt","no-new-privileges",*db_args,IMAGES[engine],env=env))
        docker("start",db)
        worker=container_id(docker("create","--pull","never","-i","--name","academy-worker-"+token,
            "--label",label,"--network","container:"+db,"--memory","256m","--memory-swap","256m",
            "--cpus","1","--pids-limit","64","--read-only","--tmpfs","/tmp:rw,noexec,nosuid,size=16m",
            "--cap-drop","ALL","--security-opt","no-new-privileges","--user","65532:65532",
            WORKER_IMAGE))
        result=docker("start","-a","-i",worker,input=payload,timeout=120)
        return parse_reply(result,engine,lab_id)
    finally:
        cleanup(token)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine",choices=ENGINES)
    parser.add_argument("--lab",choices=SUPPORTED,required=True)
    parser.add_argument("--file",type=Path,required=True)
    parser.add_argument("--accept-local-container-execution",action="store_true",
                        help="Confirm local Docker use and, for SQL Server, Developer edition licence terms.")
    args=parser.parse_args()
    if not args.accept_local_container_execution:
        parser.error("Explicit local-container execution confirmation is required.")
    try:
        with args.file.open("rb") as source:
            data=source.read(MAX_SQL_BYTES+1)
        if len(data)>MAX_SQL_BYTES:
            raise ValueError("SQL file exceeds the pilot limit.")
        result=run(args.engine,args.lab,data.decode("utf-8"))
    except Exception:
        print("Native attempt could not complete. Check local Docker, image setup, input limits and cleanup.",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2))
    return 0 if result["passed"] else 1 if result["status"]=="review" else 2


if __name__=="__main__":
    sys.exit(main())
