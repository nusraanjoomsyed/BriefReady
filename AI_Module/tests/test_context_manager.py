from ai.processing.context_manager import build_project_context


def test_build_project_context():
    result = build_project_context(
        project_name="BriefReady",
        project_description="AI project analysis tool",
        clarification_answers={"Q1": "Yes"}
    )

    assert result["project_name"] == "BriefReady"
    assert result["project_description"] == "AI project analysis tool"
    assert result["clarification_answers"] == {"Q1": "Yes"}
    assert result["previous_context"] == {}


def test_context_with_previous_data():
    previous = {
        "requirements": ["User login", "Admin dashboard"]
    }

    result = build_project_context(
        project_name="BriefReady",
        project_description="AI project analysis tool",
        clarification_answers={},
        previous_context=previous
    )

    assert result["previous_context"] == previous


def test_empty_clarification_answers():
    result = build_project_context(
        project_name="Test",
        project_description="Test project",
        clarification_answers={}
    )

    assert result["clarification_answers"] == {}


def test_empty_previous_context():
    result = build_project_context(
        project_name="Test",
        project_description="Test project",
        clarification_answers={},
        previous_context={}
    )

    assert result["previous_context"] == {}