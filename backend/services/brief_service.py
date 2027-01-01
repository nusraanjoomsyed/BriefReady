from schemas import AppError
from services import ai_service, analysis_service, project_service
from services.database.db_connection import db


def _all(project_id):
    return sorted(db.find("briefs", project_id=project_id), key=lambda b: b["version"])


def _save(project_id, content, source):
    with db.lock:
        return db.insert("briefs", {"project_id": project_id, "content": content,
                                    "source": source, "version": len(_all(project_id)) + 1})


def latest(project_id):
    project_service.get(project_id)
    records = _all(project_id)
    if not records:
        raise AppError("No brief yet", 404)
    return records[-1]


def generate(project_id):
    analysis_service.latest(project_id)  # an analysis must exist
    content = ai_service.generate_brief(analysis_service.build_context(project_id))
    return _save(project_id, content, "ai")


def edit(project_id, content):
    latest(project_id)
    ai_service.validator.validate_brief(content)
    return _save(project_id, content, "manual_edit")  # old versions are kept


def to_markdown(brief):
    content = brief["content"]
    parts = [f"# {content['title']}"]
    parts += [f"## {s['heading']}\n\n{s['content']}" for s in content["sections"]]
    return "\n\n".join(parts) + "\n"
