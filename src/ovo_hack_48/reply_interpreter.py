import json
import logging

from pydantic import ValidationError

from ovo_hack_48.llm import generate_response
from ovo_hack_48.models import CreatorReply
from ovo_hack_48.prompt_loader import load_prompt


logger = logging.getLogger(__name__)


def interpret_reply(message: str) -> CreatorReply:
    """Classify a creator reply with one validation retry."""

    template = load_prompt("interpret_reply.txt")

    instructions = template.replace(
        "{schema}",
        json.dumps(CreatorReply.model_json_schema(), indent=2),
    )

    for attempt in range(2):
        response = generate_response(
            instructions=instructions,
            message=message,
        )

        try:
            result = CreatorReply.model_validate_json(response)

            logger.info("Creator reply validated successfully")

            return result

        except ValidationError as error:
            if attempt == 1:
                logger.error("Validation failed after retry")
                raise

            logger.warning(
                "Invalid structured output | retrying | errors=%s",
                error.error_count(),
            )

            instructions += (
                "\nThe previous response failed validation. "
                "Return only valid JSON matching the schema."
            )