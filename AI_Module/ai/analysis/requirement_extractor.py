import json
from ai.llm_client import generate_response


def extract_requirements(project_name: str, project_description: str) -> list:
    prompt = f"""
    Analyze the following project and extract its requirements.

    Project Name: {project_name}
    Project Description: {project_description}

    Identify:
    1. Functional requirements
    2. Non-functional requirements

    Return ONLY a valid JSON array.
    Each item must contain:
    - requirement
    - category
    - priority

    Do not invent requirements that are not supported by the description.
    If information is unclear, do not guess.
    """

    response = generate_response(prompt)

    try:
        requirements = json.loads(response)

        if not isinstance(requirements, list):
            raise ValueError("Expected a JSON array")

        return requirements

    except json.JSONDecodeError as error:
        raise ValueError(
            "AI returned invalid JSON for requirements"
        ) from error
