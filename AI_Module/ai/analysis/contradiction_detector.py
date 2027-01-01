import json
from ai.llm_client import generate_response


def detect_contradictions(requirements: list) -> list:
    prompt = f"""
    Analyze the following project requirements and identify contradictions.

    Requirements:
    {json.dumps(requirements, indent=2)}

    Identify only genuine conflicts between requirements.

    For each contradiction, return:
    - requirement_1
    - requirement_2
    - explanation

    Do not assume a contradiction without sufficient evidence.
    Do not invent requirements.

    Return ONLY a valid JSON array.
    If no contradictions exist, return [].
    """

    response = generate_response(prompt)

    try:
        contradictions = json.loads(response)

        if not isinstance(contradictions, list):
            raise ValueError("Expected a JSON array")

        return contradictions

    except json.JSONDecodeError as error:
        raise ValueError(
            "AI returned invalid JSON for contradictions"
        ) from error
