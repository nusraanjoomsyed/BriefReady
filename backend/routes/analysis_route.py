from flask import Blueprint, jsonify

from schemas.validators.project_validator import json_body, validate_edits
from services import analysis_service

bp = Blueprint("analysis", __name__)


@bp.post("/<project_id>/analysis")
def analyze(project_id):
    return jsonify(analysis_service.run(project_id, reanalysis=False)), 201


@bp.post("/<project_id>/analysis/reanalyze")
def reanalyze(project_id):
    return jsonify(analysis_service.run(project_id, reanalysis=True)), 201


@bp.get("/<project_id>/analysis")
def latest(project_id):
    return jsonify(analysis_service.latest(project_id))


@bp.put("/<project_id>/analysis/<int:version>/edits")
def edit(project_id, version):
    edits = validate_edits(json_body())
    return jsonify(analysis_service.save_edits(project_id, version, edits))


@bp.get("/<project_id>/analysis/export")
def export(project_id):
    response = jsonify(analysis_service.latest(project_id))
    response.headers["Content-Disposition"] = "attachment; filename=analysis.json"
    return response
