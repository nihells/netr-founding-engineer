from datetime import date

import pytest

from ai_planner import (
    QueryPlan,
    validate_plan,
    get_available_filters,
    QueryPlanningError,
)

from ai_evidence import retrieve_evidence

from analytics import get_metrics

from ai_assistant import (
    GroundedAnswer,
    add_coverage_note,
)


def make_plan(**overrides):

    values = {
        "intent": "visibility",
        "start_date": date(2026, 11, 14),
        "end_date": date(2026, 11, 14),
    }

    values.update(overrides)

    return QueryPlan(**values)


def test_default_brand():

    result = retrieve_evidence(make_plan())

    assert result["brand"] == "Peakfuel"

    assert result["evidence"]["E1"]["data"][
        "visibility"
    ] == 26.30


def test_explicit_date_comparison():

    plan = make_plan(
        comparison_start_date=date(2026, 11, 1),
        comparison_end_date=date(2026, 11, 1),
    )

    validate_plan(plan, get_available_filters())

    result = retrieve_evidence(plan)

    assert result["comparison_mode"] == "explicit"

    assert result["comparison_period"] == {
        "start_date": "2026-11-01",
        "end_date": "2026-11-01",
    }

    assert result["evidence"]["E1"]["data"][
        "visibility"
    ] == 26.30

    assert result["evidence"]["E2"]["data"][
        "visibility"
    ] == 31.31


def test_default_comparison_preserved():

    result = retrieve_evidence(make_plan())

    assert result["comparison_mode"] == (
        "previous_equal_length"
    )

    assert result["comparison_period"] == {
        "start_date": "2026-11-13",
        "end_date": "2026-11-13",
    }


def test_competitor_brand_metrics():

    plan = make_plan(brand="Brawn")

    validate_plan(plan, get_available_filters())

    result = retrieve_evidence(plan)

    assert result["brand"] == "Brawn"

    assert result["evidence"]["E1"]["data"][
        "visibility"
    ] == 29.21


def test_brand_case_normalization():

    plan = make_plan(brand="brawn")

    validate_plan(plan, get_available_filters())

    assert plan.brand == "Brawn"


def test_unknown_brand_rejected():

    plan = make_plan(brand="UnknownBrand")

    with pytest.raises(QueryPlanningError):

        validate_plan(
            plan,
            get_available_filters(),
        )


def test_incomplete_comparison_rejected():

    plan = make_plan(
        comparison_start_date=date(2026, 11, 1),
    )

    with pytest.raises(QueryPlanningError):

        validate_plan(
            plan,
            get_available_filters(),
        )


def test_outside_comparison_rejected():

    plan = make_plan(
        comparison_start_date=date(2026, 11, 20),
        comparison_end_date=date(2026, 11, 20),
    )

    with pytest.raises(QueryPlanningError):

        validate_plan(
            plan,
            get_available_filters(),
        )


def test_reversed_comparison_rejected():

    plan = make_plan(
        comparison_start_date=date(2026, 11, 10),
        comparison_end_date=date(2026, 11, 1),
    )

    with pytest.raises(QueryPlanningError):

        validate_plan(
            plan,
            get_available_filters(),
        )


def test_comparison_period_coverage_warning():

    plan = make_plan(
        comparison_start_date=date(2026, 11, 9),
        comparison_end_date=date(2026, 11, 9),
    )

    result = retrieve_evidence(plan)

    answer = GroundedAnswer(
        answer="Visibility was 26.30%. [E1]",
        evidence_ids=["E1"],
    )

    updated = add_coverage_note(
        answer,
        result,
    )

    assert "Comparison-period data coverage" in (
        updated.answer
    )

    assert "61.81%" in updated.answer

    assert "55 searches" in updated.answer

    assert "E2" in updated.evidence_ids


def test_weekly_comparison_preserved():

    plan = make_plan(
        start_date=date(2026, 11, 8),
        end_date=date(2026, 11, 14),
        keyword="protein bar",
    )

    result = retrieve_evidence(plan)

    assert result["comparison_period"] == {
        "start_date": "2026-11-01",
        "end_date": "2026-11-07",
    }

    assert result["evidence"]["E1"]["data"][
        "visibility"
    ] == 27.08

    assert result["evidence"]["E2"]["data"][
        "visibility"
    ] == 33.04

    assert result["evidence"]["E3"]["data"][
        "visibility"
    ] == -5.95


def test_competitor_stock_alerts():

    plan = make_plan(
        intent="stock",
        brand="Brawn",
    )

    result = retrieve_evidence(plan)

    assert result["brand"] == "Brawn"

    assert "E9" in result["evidence"]

    alerts = result["evidence"]["E9"]["data"]

    assert alerts["total_alerts"] >= 0

    assert alerts["returned_alerts"] == len(
        alerts["alerts"]
    )

    assert alerts["returned_alerts"] <= 20