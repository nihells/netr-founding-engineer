from datetime import date
from unittest.mock import MagicMock

import pytest

from fastapi.testclient import TestClient

from main import app

import ai_routes

from ai_client import AIServiceError
from ai_planner import QueryPlanningError, QueryPlan
from ai_assistant import AnswerValidationError
from ai_evidence import retrieve_evidence


@pytest.fixture
def client():

    with TestClient(app) as test_client:

        yield test_client


@pytest.fixture(autouse=True)
def prevent_live_ai(monkeypatch):

    def blocked_ai(*args, **kwargs):

        raise AssertionError(
            "Live AI calls are disabled in backend tests"
        )

    monkeypatch.setattr(
        ai_routes,
        "ask_question",
        blocked_ai,
    )


# ----------------------------------------
# Basic API endpoints
# ----------------------------------------


def test_root_endpoint(client):

    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "running"
    assert data["brand"] == "Peakfuel"
    assert data["documentation"] == "/docs"


def test_health_endpoint(client):

    response = client.get("/api/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"
    assert data["database"] == "connected"
    assert data["crawl_jobs"] == 2016


def test_metadata_endpoint(client):

    response = client.get("/api/metadata")

    assert response.status_code == 200

    data = response.json()

    assert data["brand"] == "Peakfuel"
    assert data["start_date"] == "2026-11-01"
    assert data["end_date"] == "2026-11-14"

    assert data["default_reporting_day"] == (
        "2026-11-14"
    )

    assert len(data["stores"]) == 12
    assert len(data["keywords"]) == 12

    assert set(data["cities"]) == {
        "Bengaluru",
        "Pune",
    }


def test_openapi_documentation(client):

    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    assert "/api/dashboard" in paths
    assert "/api/metrics" in paths
    assert "/api/data-quality" in paths
    assert "/api/ask" in paths


# ----------------------------------------
# Dashboard calculations
# ----------------------------------------


def test_default_dashboard(client):

    response = client.get("/api/dashboard")

    assert response.status_code == 200

    data = response.json()

    assert data["reporting_day"] == "2026-11-14"
    assert data["comparison_available"] is True

    metrics = data["metrics"]

    assert metrics["visibility"] == 26.30
    assert metrics["organic_visibility"] == 24.68
    assert metrics["sponsored_visibility"] == 1.62
    assert metrics["stock_availability"] == 90.39

    assert data["changes"]["visibility"] == -0.55

    assert len(data["trends"]) == 14
    assert len(data["keywords"]) == 12
    assert len(data["stores"]) == 12
    assert len(data["cities"]) == 2


def test_dashboard_known_sample(client):

    response = client.get(
        "/api/dashboard",
        params={
            "reporting_day": "2026-11-05",
            "city": "Bengaluru",
            "store_id": "S01",
            "keyword": "protein bar",
        },
    )

    assert response.status_code == 200

    data = response.json()

    metrics = data["metrics"]

    assert metrics["visibility"] == 25.0
    assert metrics["organic_visibility"] == 25.0
    assert metrics["sponsored_visibility"] == 0.0
    assert metrics["stock_availability"] == 100.0

    assert metrics["expected_searches"] == 1
    assert metrics["measured_searches"] == 1
    assert metrics["observed_slots"] == 8
    assert metrics["brand_slots"] == 2


def test_dashboard_city_filter(client):

    response = client.get(
        "/api/dashboard",
        params={
            "city": "Pune",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filters"]["city"] == "Pune"
    assert len(data["stores"]) == 5

    assert data["metrics"]["expected_searches"] == 60

    assert all(
        store["city"] == "Pune"
        for store in data["stores"]
    )


def test_dashboard_keyword_filter(client):

    response = client.get(
        "/api/dashboard",
        params={
            "keyword": "protein bar",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["metrics"]["expected_searches"] == 12
    assert len(data["keywords"]) == 1

    assert data["keywords"][0]["keyword"] == (
        "protein bar"
    )


def test_dashboard_partial_pagination(client):

    response = client.get(
        "/api/dashboard",
        params={
            "reporting_day": "2026-11-09",
        },
    )

    assert response.status_code == 200

    metrics = response.json()["metrics"]

    assert metrics["expected_searches"] == 144
    assert metrics["measured_searches"] == 144
    assert metrics["complete_searches"] == 89
    assert metrics["invalid_first_screens"] == 0

    assert metrics["first_screen_coverage"] == 100.0

    assert metrics["complete_search_coverage"] == (
        61.81
    )

    assert metrics["visibility"] == 27.96


def test_dashboard_first_historical_day(client):

    response = client.get(
        "/api/dashboard",
        params={
            "reporting_day": "2026-11-01",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["comparison_available"] is False
    assert data["changes"]["visibility"] is None

    assert data["previous_metrics"]["visibility"] is None

    assert len(data["trends"]) == 1

    assert data["trends"][0]["day"] == (
        "2026-11-01"
    )


# ----------------------------------------
# Historical metrics and data quality
# ----------------------------------------


def test_full_historical_metrics(client):

    response = client.get("/api/metrics")

    assert response.status_code == 200

    metrics = response.json()["metrics"]

    assert metrics["expected_searches"] == 2016
    assert metrics["measured_searches"] == 2016
    assert metrics["complete_searches"] == 1961
    assert metrics["empty_searches"] == 70
    assert metrics["invalid_first_screens"] == 0

    assert metrics["visibility"] == 28.67
    assert metrics["first_screen_coverage"] == 100.0

    assert metrics["complete_search_coverage"] == (
        97.27
    )


def test_weekly_protein_bar_metrics(client):

    response = client.get(
        "/api/metrics",
        params={
            "start_date": "2026-11-08",
            "end_date": "2026-11-14",
            "keyword": "protein bar",
        },
    )

    assert response.status_code == 200

    metrics = response.json()["metrics"]

    assert metrics["visibility"] == 27.08
    assert metrics["expected_searches"] == 84
    assert metrics["measured_searches"] == 84
    assert metrics["complete_searches"] == 79

    assert metrics["complete_search_coverage"] == (
        94.05
    )


def test_data_quality_endpoint(client):

    response = client.get("/api/data-quality")

    assert response.status_code == 200

    data = response.json()

    assert data["complete"] == 1961
    assert data["partial"] == 55
    assert data["failed"] == 0
    assert data["pending"] == 0

    assert data["expected_searches"] == 2016
    assert data["measured_searches"] == 2016
    assert data["unmeasured_searches"] == 0
    assert data["invalid_first_screens"] == 0
    assert data["measured_empty_searches"] == 70

    assert data["saved_pages"] == 5602
    assert data["saved_products"] == 39496

    assert data["first_screen_coverage"] == 100.0

    assert data["complete_search_coverage"] == (
        97.27
    )

    assert len(data["affected_stores"]) == 5

    assert sum(
        item["affected_searches"]
        for item in data["affected_stores"]
    ) == 55


def test_data_quality_metrics_consistency(client):

    quality = client.get(
        "/api/data-quality"
    ).json()

    metrics = client.get(
        "/api/metrics"
    ).json()["metrics"]

    for field in (
        "expected_searches",
        "measured_searches",
        "unmeasured_searches",
        "complete_searches",
        "invalid_first_screens",
        "first_screen_coverage",
        "complete_search_coverage",
    ):

        assert quality[field] == metrics[field]


# ----------------------------------------
# Invalid GET requests
# ----------------------------------------


@pytest.mark.parametrize(
    "params, expected_detail",
    [
        (
            {"city": "Unknown City"},
            "Unknown city",
        ),
        (
            {"keyword": "unknown keyword"},
            "Unknown keyword",
        ),
        (
            {"store_id": "S999"},
            "Unknown store",
        ),
        (
            {
                "city": "Pune",
                "store_id": "S01",
            },
            "Store does not belong to selected city",
        ),
    ],
)
def test_invalid_dashboard_filters(
    client,
    params,
    expected_detail,
):

    response = client.get(
        "/api/dashboard",
        params=params,
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        expected_detail
    )


@pytest.mark.parametrize(
    "reporting_day",
    [
        "2026-10-31",
        "2026-11-15",
    ],
)
def test_dashboard_outside_dataset(
    client,
    reporting_day,
):

    response = client.get(
        "/api/dashboard",
        params={
            "reporting_day": reporting_day,
        },
    )

    assert response.status_code == 400


def test_invalid_date_format(client):

    response = client.get(
        "/api/dashboard",
        params={
            "reporting_day": "invalid-date",
        },
    )

    assert response.status_code == 422


def test_reversed_metrics_date_range(client):

    response = client.get(
        "/api/metrics",
        params={
            "start_date": "2026-11-14",
            "end_date": "2026-11-01",
        },
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Start date cannot exceed end date"
    )


def test_metrics_outside_dataset(client):

    response = client.get(
        "/api/metrics",
        params={
            "start_date": "2026-10-01",
            "end_date": "2026-11-14",
        },
    )

    assert response.status_code == 400


# ----------------------------------------
# Dashboard and AI evidence consistency
# ----------------------------------------


def test_dashboard_ai_evidence_consistency(client):

    dashboard_response = client.get(
        "/api/dashboard",
        params={
            "reporting_day": "2026-11-14",
        },
    )

    assert dashboard_response.status_code == 200

    dashboard = dashboard_response.json()

    plan = QueryPlan(
        intent="visibility",
        start_date=date(2026, 11, 14),
        end_date=date(2026, 11, 14),
        city=None,
        keyword=None,
        store_id=None,
        reason=None,
    )

    evidence = retrieve_evidence(plan)

    assert evidence["status"] == "ok"

    assert dashboard["metrics"] == (
        evidence["evidence"]["E1"]["data"]
    )

    assert dashboard["changes"] == (
        evidence["evidence"]["E3"]["data"]
    )


def test_weekly_ai_evidence_precision():

    plan = QueryPlan(
        intent="visibility",
        start_date=date(2026, 11, 8),
        end_date=date(2026, 11, 14),
        city=None,
        keyword="protein bar",
        store_id=None,
        reason=None,
    )

    evidence = retrieve_evidence(plan)

    changes = evidence["evidence"]["E3"]["data"]

    assert changes["visibility"] == -5.95
    assert changes["organic_visibility"] == -4.61
    assert changes["sponsored_visibility"] == -1.34
    assert changes["stock_availability"] == 1.02


# ----------------------------------------
# AI endpoint validation
# ----------------------------------------


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"question": ""},
        {"question": "   "},
        {"question": "x" * 1001},
        {
            "question": "Visibility?",
            "unexpected_field": True,
        },
        {
            "question": "Visibility?",
            "filters": {
                "unknown_filter": "test",
            },
        },
    ],
)
def test_invalid_ai_request(client, payload):

    response = client.post(
        "/api/ask",
        json=payload,
    )

    assert response.status_code == 422


def test_ai_reporting_date_outside_dataset(client):

    response = client.post(
        "/api/ask",
        json={
            "question": "What was our visibility?",
            "reporting_day": "2026-11-20",
        },
    )

    assert response.status_code == 400


@pytest.mark.parametrize(
    "filters",
    [
        {"city": "Unknown City"},
        {"keyword": "unknown keyword"},
        {"store_id": "S999"},
        {
            "city": "Pune",
            "store_id": "S01",
        },
    ],
)
def test_invalid_ai_filters(client, filters):

    response = client.post(
        "/api/ask",
        json={
            "question": "What was our visibility?",
            "filters": filters,
        },
    )

    assert response.status_code == 400


# ----------------------------------------
# Simulated AI responses
# ----------------------------------------


def test_ai_success_response(
    client,
    monkeypatch,
):

    simulated_response = {
        "status": "ok",
        "question": "What was our visibility?",
        "answer": "Visibility was 25% [E1].",
        "evidence_ids": ["E1"],
        "evidence": {
            "E1": {
                "description": "Verified metrics",
                "data": {
                    "visibility": 25.0,
                },
            },
        },
        "model": "simulated-test-model",
        "response_time_ms": 10,
    }

    mocked_ask = MagicMock(
        return_value=simulated_response
    )

    monkeypatch.setattr(
        ai_routes,
        "ask_question",
        mocked_ask,
    )

    response = client.post(
        "/api/ask",
        json={
            "question": "  What was our visibility?  ",
            "reporting_day": "2026-11-05",
            "filters": {
                "city": "Bengaluru",
                "keyword": "protein bar",
                "store_id": "S01",
            },
        },
    )

    assert response.status_code == 200

    assert response.json() == simulated_response

    mocked_ask.assert_called_once_with(
        question="What was our visibility?",
        reporting_day=date(2026, 11, 5),
        filters={
            "city": "Bengaluru",
            "keyword": "protein bar",
            "store_id": "S01",
        },
    )


def test_ai_unsupported_response(
    client,
    monkeypatch,
):

    simulated_response = {
        "status": "unsupported",
        "question": "What was our revenue?",
        "answer": "Revenue data is unavailable.",
        "evidence_ids": [],
        "evidence": {},
    }

    monkeypatch.setattr(
        ai_routes,
        "ask_question",
        MagicMock(
            return_value=simulated_response
        ),
    )

    response = client.post(
        "/api/ask",
        json={
            "question": "What was our revenue?",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "unsupported"
    assert data["evidence"] == {}


@pytest.mark.parametrize(
    "error_type, expected_status, expected_detail",
    [
        (
            QueryPlanningError,
            422,
            (
                "Unable to interpret the question. "
                "Please try rephrasing it."
            ),
        ),
        (
            AnswerValidationError,
            502,
            (
                "The AI returned an invalid response. "
                "Please try again."
            ),
        ),
        (
            AIServiceError,
            503,
            (
                "The AI service is temporarily unavailable. "
                "Please try again later."
            ),
        ),
    ],
)
def test_ai_error_handling(
    client,
    monkeypatch,
    error_type,
    expected_status,
    expected_detail,
):

    mocked_ask = MagicMock(
        side_effect=error_type(
            "Simulated private internal error"
        )
    )

    monkeypatch.setattr(
        ai_routes,
        "ask_question",
        mocked_ask,
    )

    response = client.post(
        "/api/ask",
        json={
            "question": "What was our visibility?",
        },
    )

    assert response.status_code == expected_status

    assert response.json()["detail"] == (
        expected_detail
    )

    assert "Simulated private internal error" not in (
        response.text
    )


# ----------------------------------------
# Frontend connection permissions
# ----------------------------------------


def test_allowed_frontend_cors(client):

    response = client.options(
        "/api/ask",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": (
                "content-type"
            ),
        },
    )

    assert response.status_code == 200

    assert response.headers[
        "access-control-allow-origin"
    ] == "http://localhost:5173"


def test_unapproved_origin_cors(client):

    response = client.options(
        "/api/ask",
        headers={
            "Origin": "https://unapproved.example",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 400

    assert "access-control-allow-origin" not in (
        response.headers
    )