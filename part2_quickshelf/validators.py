from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError
)

from config import PAGE_SIZE, MAX_PAGES


class DataValidationError(Exception):
    pass


class ProductResult(BaseModel):
    model_config = ConfigDict(strict=True)

    position: Annotated[
        int, Field(ge=1, le=PAGE_SIZE * MAX_PAGES)
    ]

    product_id: Annotated[str, Field(min_length=1)]
    title: Annotated[str, Field(min_length=1)]
    brand: Annotated[str, Field(min_length=1)]

    price: Annotated[float, Field(ge=0, allow_inf_nan=False)]
    mrp: Annotated[float, Field(ge=0, allow_inf_nan=False)]

    in_stock: bool
    sponsored: bool


class SearchPage(BaseModel):
    model_config = ConfigDict(strict=True)

    store_id: str
    keyword: str
    day: str

    page: Annotated[int, Field(ge=1, le=MAX_PAGES)]

    total: Annotated[
        int, Field(ge=0, le=PAGE_SIZE * MAX_PAGES)
    ]

    has_next: bool

    results: Annotated[
        list[ProductResult],
        Field(max_length=PAGE_SIZE)
    ]


def validate_search_page(
    payload,
    store_id,
    keyword,
    day,
    page,
    expected_total=None
):
    try:
        response = SearchPage.model_validate(payload)

    except ValidationError as exc:
        raise DataValidationError(
            f"Invalid response schema: {exc}"
        ) from exc

    if response.store_id != store_id:
        raise DataValidationError(
            f"Store mismatch: expected {store_id}, "
            f"received {response.store_id}"
        )

    if response.keyword != keyword:
        raise DataValidationError(
            f"Keyword mismatch: expected {keyword}, "
            f"received {response.keyword}"
        )

    if response.day != day:
        raise DataValidationError(
            f"Date mismatch: expected {day}, "
            f"received {response.day}"
        )

    if response.page != page:
        raise DataValidationError(
            f"Page mismatch: expected {page}, "
            f"received {response.page}"
        )

    if expected_total is not None:
        if response.total != expected_total:
            raise DataValidationError(
                f"Inconsistent total: expected "
                f"{expected_total}, received {response.total}"
            )

    offset = (page - 1) * PAGE_SIZE

    if page > 1 and offset >= response.total:
        raise DataValidationError(
            "Page requested beyond reported total"
        )

    expected_count = min(
        PAGE_SIZE,
        max(0, response.total - offset)
    )

    if len(response.results) != expected_count:
        raise DataValidationError(
            f"Result count mismatch: expected "
            f"{expected_count}, received "
            f"{len(response.results)}"
        )

    expected_has_next = (
        page * PAGE_SIZE < response.total
    )

    if response.has_next != expected_has_next:
        raise DataValidationError(
            "Pagination flag does not match reported total"
        )

    expected_positions = list(
        range(
            offset + 1,
            offset + expected_count + 1
        )
    )

    actual_positions = [
        item.position for item in response.results
    ]

    if actual_positions != expected_positions:
        raise DataValidationError(
            f"Invalid positions: expected "
            f"{expected_positions}, received "
            f"{actual_positions}"
        )

    for item in response.results:
        if item.price > item.mrp:
            raise DataValidationError(
                f"Price exceeds MRP for {item.product_id}"
            )

    return response