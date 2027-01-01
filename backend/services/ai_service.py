"""The only file that talks to the AI module. No AI reasoning lives here."""
import importlib.util

import requests

from config import BASE_DIR, Config
from schemas import AppError
from schemas.project import ANALYSIS_LISTS

# The dot in 'ai.response_validator.py' blocks a normal import, so load by path
_spec = importlib.util.spec_from_file_location(
    "ai_response_validator",
    BASE_DIR / "schemas" / "validators" / "ai.response_validator.py")
validator = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validator)


def _call(task, context):
    if Config.AI_MODE == "mock":
        return _mock(task, context)
    if Config.AI_MODE == "module":
        from services import ai_module
        try:
            return ai_module.run(task, context)
        except Exception as error:  # missing key, no internet, rate limit, bad output
            raise AppError(f"AI module failed: {error}", 502)
    try:
        response = requests.post(f"{Config.AI_SERVICE_URL}/{task}",
                                 json=context, timeout=Config.AI_TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.Timeout:
        raise AppError("AI service timed out", 504)
    except (requests.RequestException, ValueError):
        raise AppError("AI service is unavailable or returned bad data", 502)


def _mock(task, context):
    """Placeholder output. It never makes up client information."""
    if task == "analyze":
        result = {key: [] for key in ANALYSIS_LISTS}
        result["questions"] = [{"text": "[MOCK] What is the main goal?", "priority": "High"}]
        return result
    return {"title": context["project"]["name"],
            "sections": [{"heading": "[MOCK] Description",
                          "content": context["project"]["description"]}]}


def analyze(context):
    return validator.validate_analysis(_call("analyze", context))


def generate_brief(context):
    return validator.validate_brief(_call("brief", context))
