import logging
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


def generate_response(instructions: str, message: str) -> str:
    """Generate a text response using the configured LLM."""

    start_time = time.perf_counter()

    logger.info(
        "Starting LLM inference | model=%s",
        settings.adaption_model,
    )

    try:
        response = client.responses.create(
            model=settings.adaption_model,
            instructions=instructions,
            input=message,
        )

        if not response.output_text or not response.output_text.strip():
            logger.error("LLM returned an empty response")
            raise ValueError("LLM returned an empty response")

        logger.info("LLM inference successful")

        return response.output_text.strip()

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
            "LLM request completed | duration=%.2fs",
            elapsed_time,
        )