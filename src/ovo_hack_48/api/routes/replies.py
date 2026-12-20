import logging

from adaption import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
)

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from ovo_hack_48.models import CreatorReply
from ovo_hack_48.reply_interpreter import interpret_reply


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/replies",
    tags=["Reply Interpretation"],
)


class InterpretReplyRequest(BaseModel):
    """Incoming creator reply."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    message: str = Field(
        min_length=1,
        max_length=5000,
    )


@router.post(
    "/interpret",
    response_model=CreatorReply,
)
def interpret_creator_reply(
    request: InterpretReplyRequest,
) -> CreatorReply:
    """Classify a creator reply and extract proposed compensation."""

    try:
        return interpret_reply(
            message=request.message,
        )

    except APITimeoutError:
        raise HTTPException(
            status_code=504,
            detail="AI response timed out. Please retry.",
        )

    except APIConnectionError:
        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable.",
        )

    except APIStatusError as error:

        logger.error(
            "Reply interpretation API error | status=%s",
            error.status_code,
        )

        if error.status_code == 429:
            raise HTTPException(
                status_code=429,
                detail="AI rate limit reached. Please retry later.",
            )

        raise HTTPException(
            status_code=502,
            detail="AI service returned an unexpected response.",
        )

    except ValueError:

        logger.warning("Creator reply validation failed")

        raise HTTPException(
            status_code=502,
            detail="Unable to generate a validated interpretation.",
        )