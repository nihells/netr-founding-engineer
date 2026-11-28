from datetime import date

from fastapi import APIRouter, HTTPException

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

from config import START_DATE, END_DATE

from ai_client import AIServiceError

from ai_planner import (
    QueryPlanningError,
    get_available_filters,
)

from ai_assistant import (
    ask_question,
    AnswerValidationError,
)


router = APIRouter(
    prefix="/api",
    tags=["AI Assistant"],
)


class AssistantFilters(BaseModel):

    model_config = ConfigDict(extra="forbid")

    city: str | None = None
    keyword: str | None = None
    store_id: str | None = None


class AskRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    question: str = Field(
        min_length=1,
        max_length=1000,
    )

    reporting_day: date = END_DATE

    filters: AssistantFilters = Field(
        default_factory=AssistantFilters
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "Question cannot be empty."
            )

        return value


def validate_request(request):

    if not (
        START_DATE
        <= request.reporting_day
        <= END_DATE
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                f"Reporting date must be between "
                f"{START_DATE} and {END_DATE}."
            ),
        )

    available = get_available_filters()

    filters = request.filters

    if (
        filters.city is not None
        and filters.city not in available["cities"]
    ):

        raise HTTPException(
            status_code=400,
            detail="Unknown city.",
        )

    if (
        filters.keyword is not None
        and filters.keyword not in available["keywords"]
    ):

        raise HTTPException(
            status_code=400,
            detail="Unknown keyword.",
        )

    stores = {
        store["store_id"]: store
        for store in available["stores"]
    }

    if filters.store_id is not None:

        if filters.store_id not in stores:

            raise HTTPException(
                status_code=400,
                detail="Unknown store.",
            )

        if (
            filters.city is not None
            and stores[filters.store_id]["city"]
            != filters.city
        ):

            raise HTTPException(
                status_code=400,
                detail=(
                    "Selected store does not belong "
                    "to the selected city."
                ),
            )


@router.post("/ask")
def ask_assistant(request: AskRequest):

    validate_request(request)

    try:

        result = ask_question(
            question=request.question,
            reporting_day=request.reporting_day,
            filters=request.filters.model_dump(),
        )

        return result

    except QueryPlanningError:

        raise HTTPException(
            status_code=422,
            detail=(
                "Unable to interpret the question. "
                "Please try rephrasing it."
            ),
        ) from None

    except AnswerValidationError:

        raise HTTPException(
            status_code=502,
            detail=(
                "The AI returned an invalid response. "
                "Please try again."
            ),
        ) from None

    except AIServiceError:

        raise HTTPException(
            status_code=503,
            detail=(
                "The AI service is temporarily unavailable. "
                "Please try again later."
            ),
        ) from None