"""Independent visual SQL assessments. Chart data is always produced by executed SQL."""
from collections import Counter
from contextlib import closing
from functools import lru_cache
from pathlib import Path
import json
import math

from .data import build
from .engine import execute, key, normal, SEEDS, SCALES

MAX_CHART_ROWS=100
ROOT=Path(__file__).resolve().parent

@lru_cache(maxsize=1)
def challenges():
    return {x["id"]:x for x in json.loads((ROOT/"visual_challenges.json").read_text(encoding="utf-8"))}

def task(task_id):
    if task_id not in challenges():
        raise ValueError("Choose a chart challenge.")
    return challenges()[task_id]

def catalogue():
    return [{k:v for k,v in x.items() if k not in ("solution","hint")} for x in challenges().values()]

@lru_cache(maxsize=80)
def expected(task_id,seed):
    with closing(build(seed,SCALES[seed])) as db:
        return execute(db,task(task_id)["solution"],MAX_CHART_ROWS)

def chart_data(result,spec):
    if len(result["columns"])!=len(spec["columns"]):
        return None
    rows=result["rows"]
    if not rows or any(r[0] is None or not isinstance(r[0],(str,int,float)) or len(str(r[0]))>100 or any(not isinstance(v,(int,float)) or not math.isfinite(v) or abs(v)>10**15 for v in r[1:]) for r in rows):
        return None
    if len(rows)>60 or (spec["kind"]=="funnel" and any(r[1]<0 for r in rows)):
        return None
    return {"columns":spec["columns"],"rows":rows,"kind":spec["kind"]}

def target(task_id):
    spec=task(task_id)
    data=chart_data(expected(task_id,SEEDS[0]),spec)
    if data is None:raise ValueError("Reference chart is unavailable.")
    return data

def run(task_id,sql):
    spec=task(task_id)
    with closing(build(SEEDS[0],SCALES[SEEDS[0]])) as db:
        actual=execute(db,sql,MAX_CHART_ROWS)
    return {"actual":actual,"chart":chart_data(actual,spec)}

def assess_rows(actual,reference):
    a=actual["rows"];e=reference["rows"]
    ac=Counter(key(r[:1]) for r in a);ec=Counter(key(r[:1]) for r in e)
    denominator=max(len(a),len(e),1)
    coverage=sum((ac&ec).values())/denominator
    width=len(reference["columns"])
    # Compare value cells only after matching the same category. Duplicate rows
    # cannot earn extra credit: each reference cell is available once.
    correct=0
    for j in range(1,width):
        av=Counter(key((r[0],r[j])) for r in a)
        ev=Counter(key((r[0],r[j])) for r in e)
        correct+=sum((av&ev).values())
    values=correct/(denominator*(width-1))
    order=float([key(r[:1]) for r in a]==[key(r[:1]) for r in e])
    exact=[key(r) for r in a]==[key(r) for r in e]
    return coverage,values,order,exact

def grade(task_id,sql):
    spec=task(task_id)
    actual=None
    details=[]
    exact=True
    for i,seed in enumerate(SEEDS):
        try:
            with closing(build(seed,SCALES[seed])) as db:
                result=execute(db,sql,MAX_CHART_ROWS)
        except ValueError as exc:
            if i==0:
                labels=[('Output columns',10),('Visible dataset categories',10),('Visible dataset values',25),('Visible dataset order',5),('Second dataset categories',10),('Second dataset values',35),('Second dataset order',5)]
                return {'score':0,'passed':False,'breakdown':[{'label':label,'points':0,'max':maximum} for label,maximum in labels],'actual':None,'chart':None,'message':str(exc)}
            details.extend([{"label":"Second dataset categories","points":0,"max":10},{"label":"Second dataset values","points":0,"max":35},{"label":"Second dataset order","points":0,"max":5}])
            exact=False
            break
        if i==0:actual=result
        reference=expected(task_id,seed)
        structure=len(result["columns"])==len(spec["columns"])
        if i==0:details.append({"label":"Output columns","points":10 if structure else 0,"max":10})
        coverage,values,order,ok=assess_rows(result,reference) if structure else (0,0,0,False)
        exact=exact and ok
        for label,fraction,maximum in (("Categories",coverage,10),("Values",values,25 if i==0 else 35),("Order",order,5)):
            details.append({"label":("Visible dataset " if i==0 else "Second dataset ")+label.lower(),"points":int(fraction*maximum+1e-9),"max":maximum})
    score=sum(x["points"] for x in details)
    # 100 means a complete match on both datasets, not rounded partial credit.
    if not exact:score=min(score,99)
    return {"score":score,"passed":exact,"breakdown":details,"actual":actual,"chart":chart_data(actual,spec),"message":"Both datasets match." if exact else "Compare your result with the target and check the marks below. The query needs to work on the second dataset too."}
