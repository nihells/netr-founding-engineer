from copy import deepcopy

import pytest

from validators import (
    validate_search_page,
    DataValidationError
)


def sample_response():
    return {
        "store_id": "S01",
        "keyword": "protein bar",
        "day": "2026-11-05",
        "page": 1,
        "total": 1,
        "has_next": False,
        "results": [
            {
                "position": 1,
                "product_id": "TEST001",
                "title": "Test Protein Bar",
                "brand": "Peakfuel",
                "price": 85,
                "mrp": 95,
                "in_stock": True,
                "sponsored": False
            }
        ]
    }


def validate(payload, expected_total=None):
    return validate_search_page(
        payload,
        store_id="S01",
        keyword="protein bar",
        day="2026-11-05",
        page=1,
        expected_total=expected_total
    )


def test_valid_response():
    response = validate(sample_response())

    assert response.total == 1
    assert len(response.results) == 1


def test_legitimate_empty_search():
    payload = sample_response()

    payload["total"] = 0
    payload["results"] = []

    response = validate(payload)

    assert response.total == 0
    assert response.results == []


def test_missing_total():
    payload = sample_response()

    del payload["total"]

    with pytest.raises(DataValidationError):
        validate(payload)


def test_wrong_store():
    payload = sample_response()

    payload["store_id"] = "S02"

    with pytest.raises(DataValidationError):
        validate(payload)


def test_wrong_keyword():
    payload = sample_response()

    payload["keyword"] = "oats"

    with pytest.raises(DataValidationError):
        validate(payload)


def test_wrong_day():
    payload = sample_response()

    payload["day"] = "2026-11-06"

    with pytest.raises(DataValidationError):
        validate(payload)


def test_wrong_page():
    payload = sample_response()

    payload["page"] = 2

    with pytest.raises(DataValidationError):
        validate(payload)


def test_missing_results():
    payload = sample_response()

    payload["results"] = []

    with pytest.raises(DataValidationError):
        validate(payload)


def test_invalid_pagination():
    payload = sample_response()

    payload["has_next"] = True

    with pytest.raises(DataValidationError):
        validate(payload)


def test_invalid_position():
    payload = sample_response()

    payload["results"][0]["position"] = 3

    with pytest.raises(DataValidationError):
        validate(payload)


def test_duplicate_positions():
    payload = sample_response()

    payload["total"] = 2

    payload["results"].append(
        deepcopy(payload["results"][0])
    )

    with pytest.raises(DataValidationError):
        validate(payload)


def test_inconsistent_total():
    with pytest.raises(DataValidationError):
        validate(
            sample_response(),
            expected_total=8
        )


def test_invalid_stock_type():
    payload = sample_response()

    payload["results"][0]["in_stock"] = "yes"

    with pytest.raises(DataValidationError):
        validate(payload)


def test_invalid_price():
    payload = sample_response()

    payload["results"][0]["price"] = -10

    with pytest.raises(DataValidationError):
        validate(payload)


def test_price_above_mrp():
    payload = sample_response()

    payload["results"][0]["price"] = 100

    with pytest.raises(DataValidationError):
        validate(payload)


def test_valid_full_first_page():
    payload = sample_response()

    payload["total"] = 20
    payload["has_next"] = True

    product = payload["results"][0]

    payload["results"] = [
        {
            **product,
            "position": position,
            "product_id": f"TEST{position:03d}"
        }
        for position in range(1, 9)
    ]

    response = validate(payload)

    assert response.total == 20
    assert len(response.results) == 8
    assert response.has_next is True