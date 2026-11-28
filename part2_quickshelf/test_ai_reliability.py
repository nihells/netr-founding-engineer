from types import SimpleNamespace
from unittest.mock import MagicMock

import httpx
import pytest

import ai_client

from ai_client import (
    GeminiClient,
    AIServiceError,
)

from ai_assistant import (
    AnswerValidationError,
    validate_answer,
    add_coverage_note,
    generate_grounded_answer,
)


@pytest.fixture
def evidence():

    return {
        "E1": {
            "description": "Current metrics",
            "data": {
                "visibility": 27.96,
                "expected_searches": 144,
                "measured_searches": 144,
                "complete_searches": 89,
                "first_screen_coverage": 100,
                "complete_search_coverage": 61.81,
            },
        },
        "E3": {
            "description": "Metric changes",
            "data": {
                "visibility": -1.60,
            },
        },
    }


@pytest.fixture
def mocked_client(monkeypatch):

    monkeypatch.setenv(
        "GEMINI_API_KEY",
        "test-key-not-real",
    )

    monkeypatch.setattr(
        ai_client.time,
        "sleep",
        lambda seconds: None,
    )

    sdk_client = MagicMock()

    sdk_client.__enter__.return_value = sdk_client

    monkeypatch.setattr(
        ai_client.genai,
        "Client",
        lambda **kwargs: sdk_client,
    )

    return GeminiClient(), sdk_client


# ----------------------------------------
# Evidence validation tests
# ----------------------------------------


def test_valid_evidence_reference(evidence):

    result = validate_answer(
        {
            "answer": "Visibility was 27.96% [E1].",
            "evidence_ids": ["E1"],
        },
        evidence,
    )

    assert result.evidence_ids == ["E1"]


def test_multiple_inline_references(evidence):

    result = validate_answer(
        {
            "answer": (
                "Visibility was 27.96% "
                "with a decline [E1, E3]."
            ),
            "evidence_ids": ["E1", "E3"],
        },
        evidence,
    )

    assert result.evidence_ids == ["E1", "E3"]


def test_missing_inline_reference(evidence):

    with pytest.raises(AnswerValidationError):

        validate_answer(
            {
                "answer": "Visibility was 27.96%.",
                "evidence_ids": ["E1"],
            },
            evidence,
        )


def test_unknown_evidence_reference(evidence):

    with pytest.raises(AnswerValidationError):

        validate_answer(
            {
                "answer": "Visibility was 27.96% [E99].",
                "evidence_ids": ["E99"],
            },
            evidence,
        )


def test_mismatched_evidence_reference(evidence):

    with pytest.raises(AnswerValidationError):

        validate_answer(
            {
                "answer": "Visibility was 27.96% [E1].",
                "evidence_ids": ["E3"],
            },
            evidence,
        )


def test_duplicate_references(evidence):

    result = validate_answer(
        {
            "answer": (
                "Visibility was 27.96% [E1]. "
                "Coverage was 100% [E1]."
            ),
            "evidence_ids": ["E1", "E1"],
        },
        evidence,
    )

    assert result.evidence_ids == ["E1"]


def test_malformed_reference(evidence):

    with pytest.raises(AnswerValidationError):

        validate_answer(
            {
                "answer": "Visibility was 27.96% [E1, invalid].",
                "evidence_ids": ["E1"],
            },
            evidence,
        )


def test_empty_answer(evidence):

    with pytest.raises(AnswerValidationError):

        validate_answer(
            {
                "answer": "   ",
                "evidence_ids": ["E1"],
            },
            evidence,
        )


def test_invalid_answer_structure(evidence):

    with pytest.raises(AnswerValidationError):

        validate_answer(
            {
                "message": "Visibility was 27.96%.",
            },
            evidence,
        )


# ----------------------------------------
# Coverage warning tests
# ----------------------------------------


def test_incomplete_pagination_warning(evidence):

    answer = validate_answer(
        {
            "answer": "Visibility was 27.96% [E1].",
            "evidence_ids": ["E1"],
        },
        evidence,
    )

    result = add_coverage_note(
        answer,
        {"evidence": evidence},
    )

    assert "55 searches" in result.answer
    assert "61.81%" in result.answer
    assert "144 expected" in result.answer
    assert "Full-result analysis" in result.answer


def test_missing_first_screen_warning(evidence):

    evidence["E1"]["data"].update(
        {
            "measured_searches": 100,
            "complete_searches": 90,
            "first_screen_coverage": 69.44,
            "complete_search_coverage": 62.5,
        }
    )

    answer = validate_answer(
        {
            "answer": "Visibility was 27.96% [E1].",
            "evidence_ids": ["E1"],
        },
        evidence,
    )

    result = add_coverage_note(
        answer,
        {"evidence": evidence},
    )

    assert "100 of 144" in result.answer
    assert "69.44%" in result.answer
    assert "Unmeasured searches" in result.answer


def test_complete_coverage_no_extra_warning(evidence):

    evidence["E1"]["data"].update(
        {
            "complete_searches": 144,
            "complete_search_coverage": 100,
        }
    )

    original = "Visibility was 27.96% [E1]."

    answer = validate_answer(
        {
            "answer": original,
            "evidence_ids": ["E1"],
        },
        evidence,
    )

    result = add_coverage_note(
        answer,
        {"evidence": evidence},
    )

    assert result.answer == original


def test_coverage_note_adds_required_evidence(evidence):

    answer = validate_answer(
        {
            "answer": "Visibility declined [E3].",
            "evidence_ids": ["E3"],
        },
        evidence,
    )

    result = add_coverage_note(
        answer,
        {"evidence": evidence},
    )

    assert "E1" in result.evidence_ids
    assert "[E1]" in result.answer


# ----------------------------------------
# Corrective generation tests
# ----------------------------------------


def test_corrective_answer_generation(evidence):

    client = MagicMock()

    client.generate.side_effect = [
        {
            "answer": "Visibility was 27.96%.",
            "evidence_ids": ["E1"],
        },
        {
            "answer": "Visibility was 27.96% [E1].",
            "evidence_ids": ["E1"],
        },
    ]

    result = generate_grounded_answer(
        "What was our visibility?",
        {"evidence": evidence},
        client,
    )

    assert client.generate.call_count == 2
    assert "[E1]" in result.answer


def test_corrective_generation_limit(evidence):

    client = MagicMock()

    client.generate.return_value = {
        "answer": "Visibility was 27.96%.",
        "evidence_ids": ["E1"],
    }

    with pytest.raises(AnswerValidationError):

        generate_grounded_answer(
            "What was our visibility?",
            {"evidence": evidence},
            client,
        )

    assert client.generate.call_count == 2


# ----------------------------------------
# Simulated Gemini connection tests
# ----------------------------------------


def test_successful_text_generation(mocked_client):

    client, sdk = mocked_client

    sdk.models.generate_content.return_value = (
        SimpleNamespace(text="AI ready.")
    )

    assert client.generate("Test") == "AI ready."

    assert sdk.models.generate_content.call_count == 1


def test_timeout_retry(mocked_client):

    client, sdk = mocked_client

    sdk.models.generate_content.side_effect = [
        httpx.ReadTimeout("Simulated timeout"),
        SimpleNamespace(text="Recovered"),
    ]

    assert client.generate("Test") == "Recovered"

    assert sdk.models.generate_content.call_count == 2


def test_connection_error_retry(mocked_client):

    client, sdk = mocked_client

    sdk.models.generate_content.side_effect = [
        httpx.ConnectError("Simulated network failure"),
        SimpleNamespace(text="Recovered"),
    ]

    assert client.generate("Test") == "Recovered"

    assert sdk.models.generate_content.call_count == 2


def test_retry_limit(mocked_client):

    client, sdk = mocked_client

    sdk.models.generate_content.side_effect = (
        httpx.ReadTimeout("Simulated timeout")
    )

    with pytest.raises(AIServiceError):

        client.generate("Test")

    assert sdk.models.generate_content.call_count == 3


def test_invalid_json_retry(mocked_client):

    client, sdk = mocked_client

    sdk.models.generate_content.side_effect = [
        SimpleNamespace(text="invalid JSON"),
        SimpleNamespace(text='{"status": "ok"}'),
    ]

    result = client.generate(
        "Return JSON",
        json_mode=True,
    )

    assert result == {"status": "ok"}

    assert sdk.models.generate_content.call_count == 2


def test_empty_response_retry(mocked_client):

    client, sdk = mocked_client

    sdk.models.generate_content.side_effect = [
        SimpleNamespace(text=""),
        SimpleNamespace(text="Recovered"),
    ]

    assert client.generate("Test") == "Recovered"

    assert sdk.models.generate_content.call_count == 2


def test_permanent_error_no_retry(mocked_client):

    client, sdk = mocked_client

    class AuthenticationError(Exception):
        code = 401

    sdk.models.generate_content.side_effect = (
        AuthenticationError("Simulated authentication error")
    )

    with pytest.raises(AIServiceError):

        client.generate("Test")

    assert sdk.models.generate_content.call_count == 1


def test_rate_limit_retry(mocked_client):

    client, sdk = mocked_client

    class RateLimitError(Exception):
        code = 429

    sdk.models.generate_content.side_effect = [
        RateLimitError("Simulated rate limit"),
        SimpleNamespace(text="Recovered"),
    ]

    assert client.generate("Test") == "Recovered"

    assert sdk.models.generate_content.call_count == 2


def test_unknown_error_no_retry(mocked_client):

    client, sdk = mocked_client

    sdk.models.generate_content.side_effect = (
        ValueError("Simulated unexpected error")
    )

    with pytest.raises(AIServiceError):

        client.generate("Test")

    assert sdk.models.generate_content.call_count == 1