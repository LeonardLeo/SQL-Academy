"""Read the checked-in project references without exposing them in the course catalogue."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = {
    "B": "BEGINNER-WALKTHROUGHS.md",
    "I": "INTERMEDIATE-WALKTHROUGHS.md",
    "A": "ADVANCED-WALKTHROUGHS.md",
    "M": "MASTERY-WALKTHROUGHS.md",
}
PROJECT_ID = re.compile(r"[BIAM]-P[1-5]")
SECTION = re.compile(r"^## ([BIAM]-P[1-5]): (.+)$", re.MULTILINE)
QUERY = re.compile(
    r"<!-- query:([A-Za-z0-9-]+) -->\s*" + "\x60\x60\x60sql\n" +
    r"(.*?)\n" + "\x60\x60\x60", re.DOTALL
)


def source(prefix):
    return (ROOT / FILES[prefix]).read_text(encoding="utf-8")


def native_queries():
    """The five portable M-P5 audit statements, in documented order."""
    return [(key, sql) for key, sql in QUERY.findall(source("M")) if key.startswith("M-P5-")]


def project_walkthrough(project_id):
    """Return only the requested project as plain text, headings and SQL blocks."""
    if not isinstance(project_id, str) or not PROJECT_ID.fullmatch(project_id):
        raise KeyError(project_id)
    doc = source(project_id[0])
    sections = list(SECTION.finditer(doc))
    for i, section in enumerate(sections):
        if section.group(1) != project_id:
            continue
        end = sections[i + 1].start() if i + 1 < len(sections) else len(doc)
        body = doc[section.end():end].strip()
        # Stop before general review instructions, but retain M-P5's reproduction notes.
        body = re.split(r"^## ", body, maxsplit=1, flags=re.MULTILINE)[0].strip()
        blocks = []
        position = 0
        for match in QUERY.finditer(body):
            blocks.extend(prose_blocks(body[position:match.start()]))
            key, sql = match.groups()
            if not key.startswith(project_id + "-"):
                raise ValueError("Walkthrough query is assigned to the wrong project.")
            blocks.append({"kind": "sql", "id": key, "text": sql})
            position = match.end()
        blocks.extend(prose_blocks(body[position:]))
        if not any(b["kind"] == "sql" for b in blocks):
            raise ValueError("Walkthrough contains no SQL.")
        return {"id": project_id, "title": section.group(2), "blocks": blocks}
    raise KeyError(project_id)


def prose_blocks(text):
    blocks = []
    for part in re.split(r"\n\s*\n", text.strip()):
        if not part.strip():
            continue
        kind = "heading" if part.startswith("### ") else "text"
        if kind == "heading":
            part = part[4:]
        # The UI renders prose as text, never as HTML or arbitrary Markdown.
        part = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", part)
        part = re.sub(r"\x60([^\x60]+)\x60", r"\1", part)
        blocks.append({"kind": kind, "text": part})
    return blocks


def project_hint(project_id, task, step):
    """Return exactly one requested hint (one-based task and step)."""
    if not isinstance(project_id, str) or not PROJECT_ID.fullmatch(project_id):
        raise KeyError(project_id)
    if type(task) is not int or type(step) is not int or step not in (1, 2):
        raise KeyError((task, step))
    catalogue = json.loads((ROOT / "project_hints.json").read_text(encoding="utf-8"))
    hints = catalogue[project_id]
    if not 1 <= task <= len(hints):
        raise KeyError(task)
    return {"id": project_id, "task": task, "step": step, "text": hints[task - 1][step - 1]}


def run_project_query(project_id, task, dataset, sql):
    """Run a single read-only project query. Results are practice evidence, not grades."""
    from contextlib import closing
    from .data import build, DATA_VERSION
    from .engine import execute, preview, validate_sql, SEEDS, SCALES
    if not isinstance(project_id, str) or not PROJECT_ID.fullmatch(project_id):
        raise ValueError("Unknown project.")
    projects = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
    project = next((p for p in projects if p["id"] == project_id), None)
    if project is None or type(task) is not int or not 1 <= task <= len(project["tasks"]):
        raise ValueError("Unknown project task.")
    if not isinstance(dataset, str) or dataset not in ("standard", "alternate"):
        raise ValueError("Choose the standard or alternate dataset.")
    sql = validate_sql(sql)
    seed = SEEDS[0 if dataset == "standard" else 1]
    scale = SCALES[seed]
    with closing(build(seed, scale)) as db:
        result = preview(execute(db, sql))
    return {**result, "id": project_id, "task": task, "dataset": dataset,
            "seed": seed, "scale": scale, "data_version": DATA_VERSION}
