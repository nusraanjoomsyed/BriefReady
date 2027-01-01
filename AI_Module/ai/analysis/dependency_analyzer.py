import json
from ai.llm_client import generate_response


def analyze_dependencies(requirements: list) -> list:
    prompt = f"""
    Analyze the following project requirements and identify dependencies.

    Requirements:
    {json.dumps(requirements, indent=2)}

    Identify which requirements depend on other requirements.

    For each dependency, return:
    - requirement
    - depends_on
    - explanation

    Only identify meaningful dependencies.
    Do not invent requirements or assume dependencies without evidence.

    Return ONLY a valid JSON array.
    If no dependencies exist, return [].
    """

    response = generate_response(prompt)

    try:
        dependencies = json.loads(response)

        if not isinstance(dependencies, list):
            raise ValueError("Expected a JSON array")

        return dependencies

    except json.JSONDecodeError as error:
        raise ValueError(
            "AI returned invalid JSON for dependencies"
        ) from error
