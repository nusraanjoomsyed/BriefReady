
import json
import pytest

from pydantic import ValidationError
from ai.analysis.project_analyzer import analyze_project_details


def valid_response():
    return {
        "requirements": [
            {
                "requirement": "Users can register accounts",
                "category": "Functional",
                "priority": "High"
            }
        ],
        "ambiguities": [],
        "contradictions": [],
        "dependencies": [],
        "clarification_questions": []
    }


def test_valid_analysis(monkeypatch):
    response = valid_response()

    monkeypatch.setattr(
        "ai.analysis.project_analyzer.generate_response",
        lambda prompt: json.dumps(response)
    )

    result = analyze_project_details(
        "Test Project",
        "Users can register accounts."
    )

    assert result["requirements"][0]["category"] == "Functional"
    assert result["requirements"][0]["priority"] == "High"


def test_invalid_json(monkeypatch):
    monkeypatch.setattr(
        "ai.analysis.project_analyzer.generate_response",
        lambda prompt: "This is not JSON"
    )

    with pytest.raises(ValueError, match="invalid JSON"):
        analyze_project_details("Test Project", "Test description")


def test_missing_output_field(monkeypatch):
    response = valid_response()
    del response["dependencies"]

    monkeypatch.setattr(
        "ai.analysis.project_analyzer.generate_response",
        lambda prompt: json.dumps(response)
    )

    with pytest.raises(ValueError, match="missing required fields"):
        analyze_project_details("Test Project", "Test description")


def test_incorrect_list_type(monkeypatch):
    response = valid_response()
    response["requirements"] = "Not a list"

    monkeypatch.setattr(
        "ai.analysis.project_analyzer.generate_response",
        lambda prompt: json.dumps(response)
    )

    with pytest.raises(ValueError, match="expected a list"):
        analyze_project_details("Test Project", "Test description")


def test_invalid_requirement_category(monkeypatch):
    response = valid_response()
    response["requirements"][0]["category"] = "WrongCategory"

    monkeypatch.setattr(
        "ai.analysis.project_analyzer.generate_response",
        lambda prompt: json.dumps(response)
    )

    with pytest.raises(ValidationError):
        analyze_project_details("Test Project", "Test description")


def test_invalid_priority(monkeypatch):
    response = valid_response()
    response["requirements"][0]["priority"] = "Urgent"

    monkeypatch.setattr(
        "ai.analysis.project_analyzer.generate_response",
        lambda prompt: json.dumps(response)
    )

    with pytest.raises(ValidationError):
        analyze_project_details("Test Project", "Test description")
