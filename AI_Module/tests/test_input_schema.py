import pytest
from pydantic import ValidationError

from ai.schemas.input_schema import ProjectInput


def test_valid_project_input():
    result = ProjectInput(
        project_name="BriefReady",
        project_description="AI project analysis platform",
        clarification_answers={"Q1": "Yes"}
    )

    assert result.project_name == "BriefReady"
    assert result.project_description == "AI project analysis platform"
    assert result.clarification_answers == {"Q1": "Yes"}


def test_default_clarification_answers():
    result = ProjectInput(
        project_name="BriefReady",
        project_description="AI project analysis platform"
    )

    assert result.clarification_answers == {}


def test_empty_project_name():
    with pytest.raises(ValidationError):
        ProjectInput(
            project_name="",
            project_description="Test description"
        )


def test_empty_project_description():
    with pytest.raises(ValidationError):
        ProjectInput(
            project_name="Test",
            project_description=""
        )


def test_incorrect_clarification_answers_type():
    with pytest.raises(ValidationError):
        ProjectInput(
            project_name="Test",
            project_description="Test description",
            clarification_answers=["Not", "a", "dictionary"]
        )


def test_incorrect_answer_value_type():
    with pytest.raises(ValidationError):
        ProjectInput(
            project_name="Test",
            project_description="Test description",
            clarification_answers={"Q1": 123}
        )