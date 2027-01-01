import uuid

from schemas import AppError
from services import ai_service, project_service
from services.database.db_connection import db


def _all(project_id):
    return sorted(db.find("analyses", project_id=project_id), key=lambda a: a["version"])


def latest(project_id):
    project_service.get(project_id)
    records = _all(project_id)
    if not records:
        raise AppError("No analysis yet", 404)
    return records[-1]


def get_answers(project_id):
    project_service.get(project_id)
    return db.find("answers", project_id=project_id)


def build_context(project_id):
    """Everything the AI needs to know about a project."""
    records = _all(project_id)
    return {"project": project_service.get(project_id),
            "latest_analysis": records[-1] if records else None,
            "all_edits": [{"version": r["version"], **r["edits"]} for r in records if r["edits"]],
            "answers": db.find("answers", project_id=project_id),
            "changes": db.find("changes", project_id=project_id)}


def run(project_id, reanalysis):
    context = build_context(project_id)
    if reanalysis and not context["latest_analysis"]:
        raise AppError("Run the initial analysis first", 409)
    if not reanalysis and context["latest_analysis"]:
        raise AppError("Analysis exists; use /reanalyze", 409)

    result = ai_service.analyze(context)
    answered = {a["question"].strip().lower() for a in context["answers"]}
    result["questions"] = [{**q, "id": uuid.uuid4().hex} for q in result["questions"]
                           if q["text"].strip().lower() not in answered]
    with db.lock:
        return db.insert("analyses", {"project_id": project_id,
                                      "version": len(_all(project_id)) + 1,
                                      "result": result, "edits": {}})


def save_edits(project_id, version, edits):
    project_service.get(project_id)
    record = next((r for r in _all(project_id) if r["version"] == version), None)
    if not record:
        raise AppError("Analysis version not found", 404)
    # The original AI result stays untouched; edits are stored beside it
    return db.update("analyses", record["id"], {"edits": {**record["edits"], **edits}})


def save_answers(project_id, answers):
    project_service.get(project_id)
    questions = {}
    for record in _all(project_id):
        for q in record["result"]["questions"] + record["edits"].get("questions", []):
            questions[q["id"]] = q["text"]
    if any(a["question_id"] not in questions for a in answers):
        raise AppError("Unknown question_id")
    return [db.insert("answers", {**a, "project_id": project_id,
                                  "question": questions[a["question_id"]]})
            for a in answers]
