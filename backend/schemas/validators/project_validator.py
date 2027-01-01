from flask import request

from schemas import AppError
from schemas.project import PROJECT_FIELDS


def json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise AppError("Request body must be a JSON object")
    return data


def require_text(data, field, limit):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise AppError(f"'{field}' is required")
    if len(value) > limit:
        raise AppError(f"'{field}' must be at most {limit} characters")
    return value.strip()


def validate_project(data, partial=False):
    clean = {field: require_text(data, field, limit)
             for field, limit in PROJECT_FIELDS.items()
             if not partial or field in data}
    if not clean:
        raise AppError("Send 'name' and/or 'description'")
    return clean


def validate_answers(data):
    items = data.get("answers")
    if not isinstance(items, list) or not items:
        raise AppError("'answers' must be a non-empty list")
    if not all(isinstance(item, dict) for item in items):
        raise AppError("Each answer must be an object")
    return [{"question_id": require_text(item, "question_id", 64),
             "answer": require_text(item, "answer", 5000)} for item in items]


def validate_edits(data):
    edits = {key: data[key] for key in ("requirements", "questions", "deliverables") if key in data}
    if not edits or not all(isinstance(v, list) for v in edits.values()):
        raise AppError("Send requirements, questions or deliverables as lists")
    for question in edits.get("questions", []):
        if not isinstance(question, dict) or not {"id", "text", "priority"} <= question.keys():
            raise AppError("Each question needs 'id', 'text' and 'priority'")
    for item in edits.get("requirements", []):
        if not isinstance(item, dict) or not {"text", "status"} <= item.keys():
            raise AppError("Each requirement needs 'text' and 'status'")
    return edits
