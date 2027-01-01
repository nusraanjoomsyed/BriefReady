def build_project_context(
    project_name: str,
    project_description: str,
    clarification_answers: dict,
    previous_context: dict | None = None
) -> dict:

    context = {
        "project_name": project_name,
        "project_description": project_description,
        "clarification_answers": clarification_answers,
        "previous_context": previous_context or {}
    }

    return context
