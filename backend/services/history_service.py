from schemas import AppError
from services import analysis_service, project_service
from services.database.db_connection import db

KINDS = {"analysis": "analyses", "brief": "briefs"}


def reopen(project_id):
    context = analysis_service.build_context(project_id)
    briefs = db.find("briefs", project_id=project_id)
    context["latest_brief"] = max(briefs, key=lambda b: b["version"], default=None)
    return context


def history(project_id):
    project_service.get(project_id)
    result = {kind: [{"version": r["version"], "created_at": r["created_at"]}
                     for r in db.find(table, project_id=project_id)]
              for kind, table in KINDS.items()}
    result["changes"] = db.find("changes", project_id=project_id)
    return result


def add_change(project_id, information):
    project_service.get(project_id)
    return db.insert("changes", {"project_id": project_id, "information": information})


def get_version(project_id, kind, version):
    project_service.get(project_id)
    if kind not in KINDS:
        raise AppError("kind must be 'analysis' or 'brief'")
    found = db.find(KINDS[kind], project_id=project_id, version=version)
    if not found:
        raise AppError("Version not found", 404)
    return found[0]
