import pytest

from ai.brief.brief_generator import generate_final_brief


def test_successful_brief_generation(monkeypatch):
    expected_brief = """
    Project Overview:
    BriefReady is an AI-powered project analysis tool.
    """

    monkeypatch.setattr(
        "ai.brief.brief_generator.generate_response",
        lambda prompt: expected_brief
    )

    result = generate_final_brief({
        "project_name": "BriefReady",
        "requirements": []
    })

    assert result == expected_brief


def test_empty_analysis_input(monkeypatch):
    expected_brief = "Project information is insufficient."

    monkeypatch.setattr(
        "ai.brief.brief_generator.generate_response",
        lambda prompt: expected_brief
    )

    result = generate_final_brief({})

    assert result == expected_brief


def test_api_error_handling(monkeypatch):
    def raise_error(prompt):
        raise RuntimeError("Groq API request failed")

    monkeypatch.setattr(
        "ai.brief.brief_generator.generate_response",
        raise_error
    )

    with pytest.raises(RuntimeError, match="Groq API request failed"):
        generate_final_brief({
            "project_name": "BriefReady"
        })


def test_prompt_contains_analysis_data(monkeypatch):
    captured_prompt = {}

    def mock_response(prompt):
        captured_prompt["value"] = prompt
        return "Generated project brief"

    monkeypatch.setattr(
        "ai.brief.brief_generator.generate_response",
        mock_response
    )

    analysis = {
        "project_name": "BriefReady",
        "requirements": ["User registration"]
    }

    generate_final_brief(analysis)

    assert "BriefReady" in captured_prompt["value"]
    assert "User registration" in captured_prompt["value"]
    assert "Do not invent features" in captured_prompt["value"]