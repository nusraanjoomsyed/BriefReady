from flask import Blueprint, Response, jsonify

from schemas.validators.project_validator import json_body
from services import brief_service

bp = Blueprint("briefs", __name__)


@bp.post("/<project_id>/briefs")
def generate(project_id):  # the ONLY place that asks the AI for a brief
    return jsonify(brief_service.generate(project_id)), 201


@bp.get("/<project_id>/briefs/latest")
def latest(project_id):
    return jsonify(brief_service.latest(project_id))


@bp.put("/<project_id>/briefs/latest")
def edit(project_id):  # manual edit, no AI call
    return jsonify(brief_service.edit(project_id, json_body().get("content")))


@bp.get("/<project_id>/briefs/export")
def export(project_id):
    text = brief_service.to_markdown(brief_service.latest(project_id))
    return Response(text, mimetype="text/markdown",
                    headers={"Content-Disposition": "attachment; filename=brief.md"})
