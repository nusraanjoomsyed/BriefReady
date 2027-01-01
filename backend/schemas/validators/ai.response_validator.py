from schemas import AppError
from schemas.project import ANALYSIS_LISTS, PRIORITIES, STATUSES


def _check(condition, reason):
    if not condition:
        raise AppError(f"Invalid AI response: {reason}", 502)


def _has_text(item, *keys):
    return isinstance(item, dict) and all(
        isinstance(item.get(k), str) and item[k].strip() for k in keys)


def validate_analysis(result):
    _check(isinstance(result, dict), "not an object")
    for key in ANALYSIS_LISTS:
        _check(isinstance(result.get(key), list), f"'{key}' must be a list")
    for item in result["requirements"]:
        _check(_has_text(item, "text", "status") and item["status"] in STATUSES, "bad requirement")
    for item in result["questions"]:
        _check(_has_text(item, "text", "priority") and item["priority"] in PRIORITIES, "bad question")
    for item in result["dependencies"]:
        _check(_has_text(item, "from", "to", "explanation"), "dependency needs an explanation")
    return result


def validate_brief(result):
    _check(_has_text(result, "title"), "brief needs a title")
    sections = result.get("sections")
    _check(isinstance(sections, list) and sections, "brief needs sections")
    _check(all(_has_text(s, "heading", "content") for s in sections), "bad section")
    return result
