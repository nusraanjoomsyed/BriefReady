from flask import Blueprint, jsonify, request

from schemas.validators.project_validator import json_body, validate_project
from services import json_service, project_service

bp = Blueprint("projects", __name__)


@bp.post("")
def create():
    # Accepts JSON, or multipart/form-data when a .json file is attached
    body = json_body() if request.is_json else request.form.to_dict()
    data = validate_project(body)
    upload = request.files.get("file")
    data["json_data"] = json_service.parse_upload(upload) if upload else None
    return jsonify(project_service.create(data)), 201


@bp.get("")
def list_all():
    return jsonify(project_service.list_all())


@bp.get("/<project_id>")
def get(project_id):
    return jsonify(project_service.get(project_id))


@bp.patch("/<project_id>")
def update(project_id):
    data = validate_project(json_body(), partial=True)
    return jsonify(project_service.update(project_id, data))
