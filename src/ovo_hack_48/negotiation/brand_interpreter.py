import json
import logging
import re

from decimal import Decimal
from pydantic import ValidationError

from ovo_hack_48.generation.models import Campaign
from ovo_hack_48.llm import generate_response
from ovo_hack_48.prompt_loader import load_prompt
from ovo_hack_48.negotiation.models import (
    BrandInterpretation,
    Conversation,
)

from ovo_hack_48.config import get_settings


logger = logging.getLogger(__name__)


def validate_explicit_rate(
    message: str,
    interpretation: BrandInterpretation,
) -> BrandInterpretation:
    """Remove monetary values inferred solely from conversation history."""

    if interpretation.proposed_rate is None:
        return interpretation

    numbers = re.findall(
        r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?(?!\w)",
        message,
    )

    explicit_numbers = {
        Decimal(number.replace(",", ""))
        for number in numbers
    }

    if interpretation.proposed_rate not in explicit_numbers:

        logger.warning(
            "Removing proposed rate absent from latest message"
        )

        return interpretation.model_copy(
            update={
                "proposed_rate": None,
                "currency": None,
            }
        )

    return interpretation


def interpret_brand_message(
    campaign: Campaign,
    conversation: Conversation,
    message: str,
) -> BrandInterpretation:
    """Interpret a brand message using negotiation history."""

    if not message.strip():
        raise ValueError("Brand message cannot be empty")

    if conversation.is_terminal:
        raise ValueError("Conversation has already ended")

    if conversation.campaign_id != campaign.campaign_id:
        raise ValueError("Campaign mismatch")

    template = load_prompt("interpret_brand.txt")

    instructions = template.replace(
        "{schema}",
        json.dumps(
            BrandInterpretation.model_json_schema()
        ),
    )

    payload = {
        "campaign": {
            "campaign_name": campaign.campaign_name,
            "product_name": campaign.product_name,
            "product_price": str(campaign.product_price),
            "platform": campaign.platform,
            "deliverable": campaign.deliverable,
            "original_budget": str(
                campaign.budget_per_creator
            ),
            "currency": campaign.currency,
            "compensation_model": campaign.compensation_model,
            "start_date": campaign.start_date.isoformat(),
            "end_date": campaign.end_date.isoformat(),
            "creative_brief": campaign.creative_brief,
            "original_offer": campaign.offer_message,
        },
        "conversation_status": conversation.status.value,
        "conversation_history": [
            {
                "role": item.role,
                "message": item.message,
            }
            for item in conversation.messages
        ],
        "latest_brand_message": message.strip(),
    }

    serialized = json.dumps(
        payload,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    logger.info(
        "Interpreting brand message | conversation=%s",
        conversation.conversation_id,
    )

    for attempt in range(2):

        response = generate_response(
            instructions=instructions,
            message=serialized,
            model=get_settings().brand_interpretation_model,
        )

        try:
            result = BrandInterpretation.model_validate_json(
                response
            )

            logger.info(
                "Brand interpretation successful | "
                "intent=%s | terms_changed=%s",
                result.intent.value,
                result.terms_changed,
            )

            return validate_explicit_rate(message, result)

        except ValidationError as error:

            if attempt == 1:
                logger.error(
                    "Brand interpretation validation failed"
                )
                raise

            logger.warning(
                "Invalid brand interpretation | "
                "retrying | errors=%d",
                error.error_count(),
            )

            instructions += (
                "\nThe previous response failed validation. "
                "Return only valid JSON matching the schema."
            )