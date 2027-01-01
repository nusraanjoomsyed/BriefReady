"""Routes for the web frontend: the page itself and /api/ui/*."""
import time
from collections import deque

from flask import Blueprint, current_app, jsonify, send_from_directory

from config import BASE_DIR
from schemas import AppError
from schemas.validators.project_validator import json_body
from services import ui_service

bp = Blueprint("ui", __name__)
FRONTEND = BASE_DIR.parent / "frontend"
BUILD = BASE_DIR / "web" / "dist"
recent = deque()  # times of analyses in the last 24 hours


def limit():
    """Protects the Groq quota when the link is public."""
    now = time.time()
    while recent and now - recent[0] > 86400:
        recent.popleft()
    if len(recent) >= current_app.config["DAILY_ANALYSIS_LIMIT"]:
        raise AppError("Daily AI limit reached. Try again tomorrow.", 429)
    recent.append(now)


@bp.get("/")
def index():
    return send_from_directory(FRONTEND, "index.html")


@bp.get("/styles.css")
def styles():
    return send_from_directory(FRONTEND, "styles.css")


@bp.get("/assets/<path:name>")
def assets(name):
    return send_from_directory(FRONTEND / "assets", name)


@bp.get("/dist/app.js")
def script():  # the build that is wired to this backend
    return send_from_directory(BUILD, "app.js")


@bp.post("/api/ui/analyze")
def analyze():
    limit()
    return jsonify(ui_service.analyze(json_body().get("project"))), 201


@bp.post("/api/ui/sync")
def sync():
    body = json_body()
    for project in body.get("projects") or []:
        ui_service.save_project(project)
    for project_id in body.get("deleted") or []:
        ui_service.delete_project(str(project_id))
    return jsonify(ok=True)
