import json
from ai.llm_client import generate_response


def generate_clarification_questions(
    requirements: list,
    ambiguities: list,
    contradictions: list
) -> list:

    prompt = f"""
    Analyze the following project information and generate useful clarification questions.

    Requirements:
    {json.dumps(requirements, indent=2)}

    Ambiguities:
    {json.dumps(ambiguities, indent=2)}

    Contradictions:
    {json.dumps(contradictions, indent=2)}

    Generate specific questions that help resolve missing information,
    unclear requirements, and contradictions.

    For each question, return:
    - question
    - reason
    - priority

    Priority must be High, Medium, or Low.

    Avoid duplicate questions.
    Do not ask questions about information that is already clear.

    Return ONLY a valid JSON array.
    If no clarification is needed, return [].
    """

    response = generate_response(prompt)

    try:
        questions = json.loads(response)

        if not isinstance(questions, list):
            raise ValueError("Expected a JSON array")

        return questions

    except json.JSONDecodeError as error:
        raise ValueError(
            "AI returned invalid JSON for clarification questions"
        ) from error
