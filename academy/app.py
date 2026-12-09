"""Local SQL academy server. Do not expose this unauthenticated service to a network."""
from contextlib import closing
import json
from pathlib import Path
from flask import Flask,jsonify,request,render_template
from .data import build,DATA_VERSION
from .engine import public_curriculum,exercises,execute,grade,preview,schema_info
from . import visual
from .project_answers import project_walkthrough,project_hint,run_project_query
from .labs import lab_list,grade_lab,LABS,FIXTURE
from .engines import course_coverage,course_track
from .native_lab_verify import inventory as native_lab_inventory
from .native_learner_contract import DML, TRANSACTIONS

app=Flask(__name__)
app.config["MAX_CONTENT_LENGTH"]=20000

@app.get("/")
def index():
    return render_template("academy.html")

@app.get("/api/course")
def course():
    return jsonify({"visual":visual.catalogue(),"modules":public_curriculum(),"schema":schema_info(),"labs":lab_list(),"lab_fixture":FIXTURE,"version":DATA_VERSION,"projects":json.loads((Path(__file__).resolve().parent/"projects.json").read_text()),"engines":json.loads((Path(__file__).resolve().parent/"engine_track.json").read_text()), "native_coverage":[{k:v for k,v in item.items() if k in ("id","module","level","status")} for item in course_coverage()], "native_labs":[{k:v for k,v in item.items() if k in ("id","level","title","status")} for item in native_lab_inventory()], "native_learner":{"dml":list(DML),"transactions":list(TRANSACTIONS),"mode":"experimental_local_cli"}})

@app.get("/api/native/course/<exercise_id>/<dialect>")
def native_course_reference(exercise_id,dialect):
    if dialect not in ("postgres","sqlserver"):
        return jsonify(error="Unknown native engine."),404
    item=next((r for r in course_track() if r["id"]==exercise_id),None)
    if item is None:
        return jsonify(error="Unknown or not-yet-ported exercise."),404
    response=jsonify(id=exercise_id,dialect=dialect,sql=item[dialect],note=item["note"])
    response.headers["Cache-Control"]="no-store"
    return response

@app.get("/api/native/labs/<lab_id>/<dialect>")
def native_lab_reference(lab_id,dialect):
    if dialect not in ("postgres","sqlserver"):
        return jsonify(error="Unknown native engine."),404
    item=next((r for r in native_lab_inventory() if r["id"]==lab_id),None)
    if item is None:
        return jsonify(error="Unknown native lab."),404
    response=jsonify(id=lab_id,dialect=dialect,statements=item[dialect],note=item["note"],mode="fixed_reference_only")
    response.headers["Cache-Control"]="no-store"
    return response

@app.get("/api/projects/<project_id>/walkthrough")
def walkthrough(project_id):
    try:
        response=jsonify(project_walkthrough(project_id))
    except KeyError:
        return jsonify(error="Unknown project."),404
    response.headers["Cache-Control"]="no-store"
    return response

@app.get("/api/projects/<project_id>/hints/<int:task>/<int:step>")
def hint(project_id,task,step):
    try:
        response=jsonify(project_hint(project_id,task,step))
    except KeyError:
        return jsonify(error="Unknown project, task or hint."),404
    response.headers["Cache-Control"]="no-store"
    return response

@app.post("/api/practice")
def practice():
    if not request.is_json:
        return jsonify(error="JSON required."),415
    if request.headers.get("Origin") and request.headers["Origin"]!=request.host_url.rstrip("/"):
        return jsonify(error="Origin not permitted."),403
    payload=request.get_json(silent=True)
    if not isinstance(payload,dict):
        return jsonify(error="Invalid request."),400
    try:
        action=payload.get("action")
        sql=payload.get("sql")
        exercise_id=payload.get("id")
        if action=="project_run":return jsonify(run_project_query(exercise_id,payload.get("task"),payload.get("dataset"),sql))
        if action=="visual_target":return jsonify(visual.target(exercise_id))
        if action=="visual_run":return jsonify(visual.run(exercise_id,sql))
        if action=="visual_grade":return jsonify(visual.grade(exercise_id,sql))
        if action=="visual_hint":return jsonify(hint=visual.task(exercise_id)["hint"])
        if action=="visual_solution":return jsonify(solution=visual.task(exercise_id)["solution"])
        if action=="lab":
            return jsonify(grade_lab(exercise_id,sql))
        if action=="grade":
            return jsonify(grade(exercise_id,sql))
        if action=="run":
            with closing(build()) as db:
                return jsonify(preview(execute(db,sql)))
        if action=="solution":
            if exercise_id in exercises():
                return jsonify(solution=exercises()[exercise_id]["solution"])
            lab=next((x for x in LABS if x["id"]==exercise_id),None)
            if lab:return jsonify(solution=lab["solution"])
        return jsonify(error="Unknown action or exercise."),400
    except (ValueError,TypeError) as exc:
        return jsonify(error=str(exc)),400

if __name__=="__main__":
    app.run(host="127.0.0.1",port=8000,debug=False,threaded=False)
