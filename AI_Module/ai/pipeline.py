
from ai.schemas.input_schema import ProjectInput
from ai.analysis.project_analyzer import analyze_project_details


def analyze_project(project_input: ProjectInput) -> dict:

    analysis = analyze_project_details(
        project_name=project_input.project_name,
        project_description=project_input.project_description
    )

    return {
        "project_name": project_input.project_name,
        "requirements": analysis["requirements"],
        "ambiguities": analysis["ambiguities"],
        "contradictions": analysis["contradictions"],
        "dependencies": analysis["dependencies"],
        "clarification_questions": analysis["clarification_questions"],
        "clarification_answers": project_input.clarification_answers,
        "to_be_confirmed": []
    }
