from ai.pipeline import analyze_project
from ai.schemas.input_schema import ProjectInput


def mock_analysis():
    return {
        "requirements": [
            {
                "requirement": "Users can register",
                "category": "Functional",
                "priority": "High"
            }
        ],
        "ambiguities": [],
        "contradictions": [],
        "dependencies": [],
        "clarification_questions": [
            {
                "question": "Should email verification be required?",
                "reason": "Verification method is unclear.",
                "priority": "Medium"
            }
        ]
    }


def test_successful_pipeline(monkeypatch):
    monkeypatch.setattr(
        "ai.pipeline.analyze_project_details",
        lambda project_name, project_description: mock_analysis()
    )

    project = ProjectInput(
        project_name="BriefReady",
        project_description="AI project analysis platform"
    )

    result = analyze_project(project)

    assert result["project_name"] == "BriefReady"
    assert len(result["requirements"]) == 1
    assert len(result["clarification_questions"]) == 1


def test_clarification_answers_preserved(monkeypatch):
    monkeypatch.setattr(
        "ai.pipeline.analyze_project_details",
        lambda project_name, project_description: mock_analysis()
    )

    project = ProjectInput(
        project_name="BriefReady",
        project_description="AI project analysis platform",
        clarification_answers={
            "Q1": "Yes, email verification is required."
        }
    )

    result = analyze_project(project)

    assert result["clarification_answers"] == {
        "Q1": "Yes, email verification is required."
    }


def test_expected_output_keys(monkeypatch):
    monkeypatch.setattr(
        "ai.pipeline.analyze_project_details",
        lambda project_name, project_description: mock_analysis()
    )

    project = ProjectInput(
        project_name="Test",
        project_description="Test description"
    )

    result = analyze_project(project)

    expected_keys = {
        "project_name",
        "requirements",
        "ambiguities",
        "contradictions",
        "dependencies",
        "clarification_questions",
        "clarification_answers",
        "to_be_confirmed"
    }

    assert set(result.keys()) == expected_keys


def test_analyzer_error_propagation(monkeypatch):
    def raise_error(project_name, project_description):
        raise ValueError("Analysis failed")

    monkeypatch.setattr(
        "ai.pipeline.analyze_project_details",
        raise_error
    )

    project = ProjectInput(
        project_name="Test",
        project_description="Test description"
    )

    try:
        analyze_project(project)
        assert False, "Expected ValueError was not raised"
    except ValueError as error:
        assert str(error) == "Analysis failed"