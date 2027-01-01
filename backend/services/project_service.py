from schemas import AppError
from services.database.db_connection import db


def create(data):
    return db.insert("projects", data)


def list_all():
    rows = []
    for p in db.find("projects"):
        analyses = db.find("analyses", project_id=p["id"])
        briefs = db.find("briefs", project_id=p["id"])
        status = "Brief ready" if briefs else "Analysed" if analyses else "New"
        dates = [r["created_at"] for r in [p, *analyses, *briefs]]
        rows.append({**p, "status": status, "updated_at": max(dates)})
    return sorted(rows, key=lambda r: r["updated_at"], reverse=True)


def get(project_id):
    project = db.get("projects", project_id)
    if not project:
        raise AppError("Project not found", 404)
    return project


def update(project_id, data):
    get(project_id)
    return db.update("projects", project_id, data)
