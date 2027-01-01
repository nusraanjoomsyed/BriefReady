import json

from schemas import AppError


def parse_upload(file):
    """Parse in memory; the uploaded file is never written to disk."""
    if not (file.filename or "").lower().endswith(".json"):
        raise AppError("Only .json files are allowed")
    try:
        data = json.loads(file.read().decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError, RecursionError):
        raise AppError("The file is not valid UTF-8 JSON")
    if not isinstance(data, (dict, list)) or not data:
        raise AppError("JSON must be a non-empty object or list")
    return data
