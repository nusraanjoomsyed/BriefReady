
from groq import (
    Groq,
    APITimeoutError,
    APIConnectionError,
    AuthenticationError,
    RateLimitError,
    InternalServerError,
    APIStatusError,
    APIError,
)

from ai.config import GROQ_API_KEY, GROQ_MODEL


client = Groq(
    api_key=GROQ_API_KEY,
    timeout=45.0,
    max_retries=0
)


def generate_response(prompt: str, json_mode: bool = True) -> str:

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_completion_tokens=4096,
            reasoning_effort="low",
            include_reasoning=False,
            **({"response_format": {"type": "json_object"}} if json_mode else {}),
        )

    except APITimeoutError as error:
        raise RuntimeError(
            "Groq API request timed out."
        ) from error

    except APIConnectionError as error:
        raise RuntimeError(
            "Unable to connect to Groq API. Check your internet connection."
        ) from error

    except AuthenticationError as error:
        raise RuntimeError(
            "Groq authentication failed. Check the API key in .env."
        ) from error

    except RateLimitError as error:
        raise RuntimeError(
            "Groq API rate limit reached. Please try again later."
        ) from error

    except InternalServerError as error:
        raise RuntimeError(
            "Groq server encountered an internal error."
        ) from error

    except APIStatusError as error:
        raise RuntimeError(
            f"Groq API returned HTTP status {error.status_code}."
        ) from error

    except APIError as error:
        raise RuntimeError(
            f"Groq API error: {error}"
        ) from error

    except Exception as error:
        raise RuntimeError(
            f"Unexpected error while communicating with Groq: {error}"
        ) from error

    choice = response.choices[0]
    result = choice.message.content

    print("DEBUG - Finish reason:", choice.finish_reason)
    print(
        "DEBUG - Completion tokens:",
        response.usage.completion_tokens if response.usage else "Unknown"
    )
    print(
        "DEBUG - Prompt tokens:",
        response.usage.prompt_tokens if response.usage else "Unknown"
    )
    print("DEBUG - Content received:", bool(result))

    if not result or not result.strip():
        raise RuntimeError(
            f"Groq returned empty content. "
            f"Finish reason: {choice.finish_reason}"
        )

    return result.strip()
