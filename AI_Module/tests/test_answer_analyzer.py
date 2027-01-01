import json
import pytest

from ai.processing.answer_analyzer import analyze_answers


def valid_response():
    return {
        "new_requirements": [
            "Users should receive email notifications."
        ],
        "updated_requirements": [],
        "unanswered_questions": [],
        "to_be_confirmed": []
    }


def mock_response(monkeypatch, response):
    monkeypatch.setattr(
        "ai.processing.answer_analyzer.generate_response",
        lambda prompt: json.dumps(response)
    )


def test_valid_answer_analysis(monkeypatch):
    response = valid_response()
    mock_response(monkeypatch, response)

    result = analyze_answers(
        ["Should users receive notifications?"],
        {"Q1": "Yes, through email."}
    )

    assert result == response


def test_invalid_json(monkeypatch):
    monkeypatch.setattr(
        "ai.processing.answer_analyzer.generate_response",
        lambda prompt: "Invalid JSON"
    )

    with pytest.raises(ValueError, match="invalid JSON"):
        analyze_answers([], {})


def test_non_object_response(monkeypatch):
    monkeypatch.setattr(
        "ai.processing.answer_analyzer.generate_response",
        lambda prompt: "[]"
    )

    with pytest.raises(ValueError, match="Expected a JSON object"):
        analyze_answers([], {})


def test_missing_key(monkeypatch):
    response = valid_response()
    del response["to_be_confirmed"]
    mock_response(monkeypatch, response)

    with pytest.raises(ValueError, match="missing or unexpected fields"):
        analyze_answers([], {})


def test_unexpected_key(monkeypatch):
    response = valid_response()
    response["extra_field"] = []
    mock_response(monkeypatch, response)

    with pytest.raises(ValueError, match="missing or unexpected fields"):
        analyze_answers([], {})


def test_incorrect_list_type(monkeypatch):
    response = valid_response()
    response["new_requirements"] = "Not a list"
    mock_response(monkeypatch, response)

    with pytest.raises(ValueError, match="expected a list"):
        analyze_answers([], {})


def test_empty_findings(monkeypatch):
    response = {
        "new_requirements": [],
        "updated_requirements": [],
        "unanswered_questions": [],
        "to_be_confirmed": []
    }
    mock_response(monkeypatch, response)

    result = analyze_answers([], {})

    assert result == response