
import pytest
import httpx

from types import SimpleNamespace
from unittest.mock import Mock

from groq import (
    APITimeoutError,
    APIConnectionError,
    AuthenticationError,
    RateLimitError,
    InternalServerError,
    APIStatusError,
)

from ai import llm_client


def create_http_request():
    return httpx.Request("POST", "https://api.groq.com")


def create_http_response(status_code):
    request = create_http_request()

    return httpx.Response(
        status_code,
        request=request
    )


def test_successful_response(monkeypatch):
    mock_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                finish_reason="stop",
                message=SimpleNamespace(
                    content='{"result": "success"}'
                )
            )
        ],
        usage=SimpleNamespace(
            completion_tokens=20,
            prompt_tokens=10
        )
    )

    mock_create = Mock(return_value=mock_response)

    monkeypatch.setattr(
        llm_client.client.chat.completions,
        "create",
        mock_create
    )

    result = llm_client.generate_response("Test prompt")

    assert result == '{"result": "success"}'
    mock_create.assert_called_once()


def test_empty_response(monkeypatch):
    mock_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                finish_reason="stop",
                message=SimpleNamespace(content=None)
            )
        ],
        usage=None
    )

    monkeypatch.setattr(
        llm_client.client.chat.completions,
        "create",
        Mock(return_value=mock_response)
    )

    with pytest.raises(RuntimeError, match="empty content"):
        llm_client.generate_response("Test prompt")


def test_api_timeout(monkeypatch):
    error = APITimeoutError(request=create_http_request())

    monkeypatch.setattr(
        llm_client.client.chat.completions,
        "create",
        Mock(side_effect=error)
    )

    with pytest.raises(RuntimeError, match="timed out"):
        llm_client.generate_response("Test prompt")


def test_connection_error(monkeypatch):
    error = APIConnectionError(
        message="Connection failed",
        request=create_http_request()
    )

    monkeypatch.setattr(
        llm_client.client.chat.completions,
        "create",
        Mock(side_effect=error)
    )

    with pytest.raises(RuntimeError, match="Unable to connect"):
        llm_client.generate_response("Test prompt")


def test_authentication_error(monkeypatch):
    error = AuthenticationError(
        "Invalid API key",
        response=create_http_response(401),
        body=None
    )

    monkeypatch.setattr(
        llm_client.client.chat.completions,
        "create",
        Mock(side_effect=error)
    )

    with pytest.raises(RuntimeError, match="authentication failed"):
        llm_client.generate_response("Test prompt")


def test_rate_limit_error(monkeypatch):
    error = RateLimitError(
        "Rate limit exceeded",
        response=create_http_response(429),
        body=None
    )

    monkeypatch.setattr(
        llm_client.client.chat.completions,
        "create",
        Mock(side_effect=error)
    )

    with pytest.raises(RuntimeError, match="rate limit reached"):
        llm_client.generate_response("Test prompt")


def test_internal_server_error(monkeypatch):
    error = InternalServerError(
        "Server error",
        response=create_http_response(500),
        body=None
    )

    monkeypatch.setattr(
        llm_client.client.chat.completions,
        "create",
        Mock(side_effect=error)
    )

    with pytest.raises(RuntimeError, match="internal error"):
        llm_client.generate_response("Test prompt")


def test_other_api_status_error(monkeypatch):
    error = APIStatusError(
        "Unexpected API status",
        response=create_http_response(503),
        body=None
    )

    monkeypatch.setattr(
        llm_client.client.chat.completions,
        "create",
        Mock(side_effect=error)
    )

    with pytest.raises(RuntimeError, match="HTTP status 503"):
        llm_client.generate_response("Test prompt")


def test_unexpected_error(monkeypatch):
    monkeypatch.setattr(
        llm_client.client.chat.completions,
        "create",
        Mock(side_effect=ValueError("Unexpected problem"))
    )

    with pytest.raises(RuntimeError, match="Unexpected error"):
        llm_client.generate_response("Test prompt")
