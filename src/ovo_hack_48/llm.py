import logging
import re
import time

from adaption import (
    Adaption,
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
)

from ovo_hack_48.config import get_settings


logger = logging.getLogger(__name__)

settings = get_settings()

client = Adaption(
    api_key=settings.adaption_api_key.get_secret_value(),
    timeout=settings.adaption_timeout,
    max_retries=settings.adaption_max_retries,
)


def normalize_llm_response(text: str) -> str:
    """Remove enclosing Markdown JSON code fences."""

    text = text.strip()

    match = re.fullmatch(
        r"```(?:json)?\s*\n(.*?)\n\s*```",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )

    if match:
        return match.group(1).strip()

    return text


def generate_response(
    instructions: str,
    message: str,
    *,
    model: str | None = None,
    max_output_tokens: int | None = None,
) -> str:
    """Generate a response using the selected or default model."""

    selected_model = (
        settings.adaption_model
        if model is None
        else model.strip()
    )

    if not selected_model.strip():
        raise ValueError("Model name cannot be empty")

    start_time = time.perf_counter()

    logger.info(
        "Starting LLM inference | model=%s",
        selected_model,
    )

    try:
        options = {}

        if max_output_tokens is not None:

            if max_output_tokens <= 0:
                raise ValueError(
                    "max_output_tokens must be positive"
                )

            options["max_output_tokens"] = max_output_tokens

        response = client.responses.create(
            model=selected_model,
            instructions=instructions,
            input=message,
            **options,
        )

        if not response.output_text or not response.output_text.strip():
            logger.error("LLM returned an empty response")
            raise ValueError("LLM returned an empty response")

        logger.info("LLM inference successful")

        return normalize_llm_response(response.output_text)

    except APITimeoutError:
        logger.error("LLM request timed out")
        raise

    except APIConnectionError:
        logger.error("Unable to connect to Adaption API")
        raise

    except APIStatusError as error:
        logger.error(
            "Adaption API error | status_code=%s",
            error.status_code,
        )
        raise

    finally:
        elapsed_time = time.perf_counter() - start_time

        logger.info(
            "LLM request completed | model=%s | duration=%.2fs",
            selected_model,
            elapsed_time,
        )