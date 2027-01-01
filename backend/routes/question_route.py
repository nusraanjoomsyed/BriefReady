from flask import Blueprint, jsonify

from schemas.validators.project_validator import json_body, validate_answers
from services import analysis_service

bp = Blueprint("questions", __name__)


@bp.post("/<project_id>/answers")
def submit(project_id):
    answers = validate_answers(json_body())
    return jsonify(analysis_service.save_answers(project_id, answers)), 201


@bp.get("/<project_id>/answers")
def list_answers(project_id):
    return jsonify(analysis_service.get_answers(project_id))
