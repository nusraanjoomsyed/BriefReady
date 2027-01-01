from flask import Blueprint, jsonify

from schemas.validators.project_validator import json_body, require_text
from services import history_service

bp = Blueprint("history", __name__)


@bp.get("/<project_id>/reopen")
def reopen(project_id):
    return jsonify(history_service.reopen(project_id))


@bp.get("/<project_id>/history")
def history(project_id):
    return jsonify(history_service.history(project_id))


@bp.post("/<project_id>/changes")
def add_change(project_id):
    text = require_text(json_body(), "information", 10000)
    return jsonify(history_service.add_change(project_id, text)), 201


@bp.get("/<project_id>/versions/<kind>/<int:version>")
def version(project_id, kind, version):
    return jsonify(history_service.get_version(project_id, kind, version))
