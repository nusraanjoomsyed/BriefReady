import json
from ai.llm_client import generate_response


def detect_ambiguities(requirements: list) -> list:
    prompt = f"""
    Analyze these project requirements and identify ambiguous or vague statements.

    Requirements:
    {json.dumps(requirements, indent=2)}

    For every ambiguity, identify:
    - requirement
    - issue
    - missing_detail

    Do not mark a requirement ambiguous unless there is a genuine lack of clarity.
    Do not invent missing information.

    Return ONLY a valid JSON array.
    If no ambiguities exist, return [].
    """

    response = generate_response(prompt)

    try:
        ambiguities = json.loads(response)

        if not isinstance(ambiguities, list):
            raise ValueError("Expected a JSON array")

        return ambiguities

    except json.JSONDecodeError as error:
        raise ValueError(
            "AI returned invalid JSON for ambiguities"
        ) from error
