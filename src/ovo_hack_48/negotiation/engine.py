import json
import logging
import re

from ovo_hack_48.llm import generate_response
from ovo_hack_48.prompt_loader import load_prompt
from ovo_hack_48.negotiation.guardrails import (
    validate_creator_decision,
)

from decimal import Decimal
from uuid import uuid4

from ovo_hack_48.matching.data_loader import MatchingData
from ovo_hack_48.matching.eligibility import evaluate_eligibility
from ovo_hack_48.models import ReplyIntent
from ovo_hack_48.negotiation.models import (
    BrandIntent,
    Conversation,
    ConversationStatus,
    CreatorDecision,
    MAX_COUNTEROFFERS,
    Message,
    NegotiationAction,
)

from ovo_hack_48.negotiation.brand_interpreter import (
    interpret_brand_message,
)

logger = logging.getLogger(__name__)

def start_conversation(
    data: MatchingData,
    campaign_id: str,
    account_id: str,
) -> Conversation:
    """Initialize negotiation using an eligible creator account."""

    if campaign_id not in data.campaigns:
        raise ValueError("Unknown campaign")

    if account_id not in data.accounts:
        raise ValueError("Unknown creator account")

    campaign = data.campaigns[campaign_id]
    account = data.accounts[account_id]

    creator = data.creators[account.creator_id]
    brand = data.brands[campaign.brand_id]

    eligibility = evaluate_eligibility(
        creator,
        account,
        campaign,
        brand,
    )

    if not eligibility.eligible:
        raise ValueError(
            f"Ineligible creator: {eligibility.exclusion_reasons}"
        )

    initial_offer = Message(
        role="brand",
        message=campaign.offer_message,
        brand_intent=BrandIntent.OFFER,
        proposed_rate=campaign.budget_per_creator,
        currency=campaign.currency,
    )

    return Conversation(
        conversation_id=f"CONV-{uuid4().hex}",
        campaign_id=campaign_id,
        creator_id=creator.creator_id,
        account_id=account_id,
        messages=[initial_offer],
    )


def append_message(
    conversation: Conversation,
    message: Message,
    *,
    agreed_rate: Decimal | None = None,
    changed_terms: list[str] | None = None,
) -> Conversation:
    """Append a message and validate the resulting state."""

    if conversation.is_terminal:
        raise ValueError("Conversation has already ended")

    messages = [*conversation.messages, message]

    pending_terms = list(
        dict.fromkeys([
            *conversation.pending_terms,
            *(changed_terms or []),
        ])
    )

    if message.brand_intent == BrandIntent.WITHDRAW:
        status = ConversationStatus.WITHDRAWN

    elif message.brand_intent == BrandIntent.DEFER:
        status = ConversationStatus.STALLED

    elif message.intent == ReplyIntent.ACCEPT:

        if pending_terms:
            raise ValueError(
                "Cannot accept with unresolved contractual terms"
            )

        status = ConversationStatus.ACCEPTED

    elif message.intent == ReplyIntent.REJECT:
        status = ConversationStatus.REJECTED

    elif (
        message.intent == ReplyIntent.COUNTEROFFER
        or conversation.counteroffer_count > 0
    ):
        status = ConversationStatus.NEGOTIATING

    else:
        status = ConversationStatus.ACTIVE

    return Conversation(
        conversation_id=conversation.conversation_id,
        campaign_id=conversation.campaign_id,
        creator_id=conversation.creator_id,
        account_id=conversation.account_id,
        messages=messages,
        status=status,
        pending_terms=pending_terms,
        agreed_rate=agreed_rate,
        currency=conversation.currency,
    )

def validate_acceptance_amounts(
    message: str,
    agreed_rate: Decimal,
    asking_rate: Decimal,
) -> None:
    """Validate acceptance amounts and explicit discounts."""

    numbers = re.findall(
        r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?(?!\w)",
        message,
    )

    amounts = {
        Decimal(number.replace(",", ""))
        for number in numbers
    }

    if not amounts or amounts == {agreed_rate}:
        return

    money_pattern = (
        r"\$\s*(\d+(?:,\d{3})*(?:\.\d{1,2})?)"
        r"(?![\w%]|[.,]\d)"
    )

    discounts = re.findall(
        money_pattern + r"\s+(?:USD\s+)?discount\b",
        message,
        re.IGNORECASE,
    )

    if len(numbers) == 2 and len(discounts) == 1:

        discount = Decimal(
            discounts[0].replace(",", "")
        )

        if (
            discount > 0
            and discount + agreed_rate == asking_rate
            and amounts == {discount, agreed_rate}
            and len(re.findall(money_pattern, message)) == 2
        ):
            return

    raise ValueError(
        "Acceptance message contains conflicting amounts"
    )


def generate_creator_response(
    data: MatchingData,
    conversation: Conversation,
) -> Conversation:
    """Generate and validate the next creator response."""

    if conversation.is_terminal:
        raise ValueError("Conversation has already ended")

    if conversation.status == ConversationStatus.STALLED:
        raise ValueError("Conversation is stalled")

    if not conversation.messages:
        raise ValueError("No conversation history")

    latest = conversation.messages[-1]

    if latest.role != "brand":
        raise ValueError("Waiting for brand response")

    campaign = data.campaigns[conversation.campaign_id]
    creator = data.creators[conversation.creator_id]
    account = data.accounts[conversation.account_id]
    brand = data.brands[campaign.brand_id]

    if account.creator_id != creator.creator_id:
        raise ValueError("Creator account mismatch")

    card = data.rate_cards[
        (account.account_id, campaign.deliverable)
    ]

    payload = {
        "creator": {
            "name": creator.name,
            "bio": creator.bio,
            "primary_niche": creator.primary_niche,
            "secondary_niches": creator.secondary_niches,
            "growth_interests": creator.growth_interests,
            "content_styles": creator.content_styles,
            "available_from": account.available_from.isoformat(),
        },
        "brand": {
            "name": brand.name,
            "description": brand.description,
        },
        "campaign": {
            "name": campaign.campaign_name,
            "product": campaign.product_name,
            "platform": campaign.platform,
            "deliverable": campaign.deliverable,
            "creative_brief": campaign.creative_brief,
            "start_date": campaign.start_date.isoformat(),
            "end_date": campaign.end_date.isoformat(),
        },
        "negotiation_parameters": {
            "profile": creator.negotiation_profile,
            "asking_rate": str(card.asking_rate),
            "minimum_rate": str(card.minimum_rate),
            "currency": account.currency,
            "counteroffers_made": conversation.counteroffer_count,
            "remaining_counteroffers": (
                MAX_COUNTEROFFERS
                - conversation.counteroffer_count
            ),
        },
        "conversation_history": [
            {
                "role": item.role,
                "message": item.message,
            }
            for item in conversation.messages
        ],
        "interpreted_brand_message": {
            "intent": latest.brand_intent.value,
            "proposed_rate": (
                str(latest.proposed_rate)
                if latest.proposed_rate is not None
                else None
            ),
            "currency": latest.currency,
            "terms_changed": bool(conversation.pending_terms),
            "changed_terms": conversation.pending_terms,
        },
    }

    template = load_prompt("negotiate_creator.txt")

    instructions = template.replace(
        "{schema}",
        json.dumps(CreatorDecision.model_json_schema()),
    )

    serialized = json.dumps(
        payload,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    logger.info(
        "Generating creator decision | conversation=%s",
        conversation.conversation_id,
    )

    for attempt in range(2):

        response = generate_response(
            instructions=instructions,
            message=serialized,
        )

        try:
            decision = CreatorDecision.model_validate_json(
                response
            )

            creator_message = Message(
                role="creator",
                message=decision.message,
                intent=decision.action.value,
                proposed_rate=decision.proposed_rate,
                currency=decision.currency,
            )

            agreed_rate = validate_creator_decision(
                conversation,
                creator_message,
                card,
            )

            if decision.action == NegotiationAction.COUNTEROFFER:

                if (
                    conversation.counteroffer_count == 0
                    and latest.proposed_rate is not None
                    and latest.proposed_rate < card.asking_rate
                    and decision.proposed_rate != card.asking_rate
                ):
                    raise ValueError(
                        "Initial counteroffer must use asking rate"
                    )

            # Verify monetary amounts in outgoing messages.

            numbers = re.findall(
                r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?(?!\w)",
                decision.message,
            )

            amounts = {
                Decimal(number.replace(",", ""))
                for number in numbers
            }

            if decision.action == NegotiationAction.COUNTEROFFER:

                if amounts != {decision.proposed_rate}:
                    raise ValueError(
                        "Counteroffer message contains "
                        "missing or conflicting amounts"
                    )

            if decision.action == NegotiationAction.ACCEPT:

                validate_acceptance_amounts(
                    message=decision.message,
                    agreed_rate=agreed_rate,
                    asking_rate=card.asking_rate,
                )

            confidential_phrases = [
                "minimum rate",
                "minimum acceptable",
                "minimum compensation",
                "negotiation profile",
                "discount limit",
                "authorized minimum",
                "maximum discount",
                "reservation price",
            ]

            if any(
                phrase in decision.message.lower()
                for phrase in confidential_phrases
            ):
                raise ValueError(
                    "Potential confidential information disclosure"
                )

            if (
                card.minimum_rate in amounts
                and card.minimum_rate != decision.proposed_rate
                and card.minimum_rate != agreed_rate
            ):
                raise ValueError(
                    "Potential minimum rate disclosure"
                )

            updated = append_message(
                conversation,
                creator_message,
                agreed_rate=agreed_rate,
            )

            logger.info(
                "Creator decision validated | action=%s | status=%s",
                decision.action.value,
                updated.status.value,
            )

            return updated

        except ValueError as error:

            logger.warning(
                "LLM response validation failed | attempt=%d | error=%s",
                attempt + 1,
                error,
            )

            if attempt == 1:
                raise

            instructions += (
                "\nThe previous decision failed validation. "
                "Review the commercial constraints and conversation. "
                "Ensure your response is consistent with the action. "
                "Do not disclose confidential negotiation details. "
                "Return valid structured JSON."
            )



def process_brand_message(
    data: MatchingData,
    conversation: Conversation,
    message: str,
) -> Conversation:
    """Interpret a brand message and advance the negotiation."""

    if conversation.is_terminal:
        raise ValueError("Conversation has already ended")

    if not message.strip():
        raise ValueError("Message cannot be empty")

    campaign = data.campaigns[conversation.campaign_id]

    interpretation = interpret_brand_message(
        campaign=campaign,
        conversation=conversation,
        message=message,
    )

    brand_message = Message(
        role="brand",
        message=message,
        brand_intent=interpretation.intent,
        proposed_rate=interpretation.proposed_rate,
        currency=interpretation.currency,
    )

    updated = append_message(
        conversation=conversation,
        message=brand_message,
        changed_terms=interpretation.changed_terms,
    )

    logger.info(
        "Brand message processed | intent=%s | status=%s",
        interpretation.intent.value,
        updated.status.value,
    )

    if updated.is_terminal:
        return updated

    if updated.status == ConversationStatus.STALLED:
        return updated

    return generate_creator_response(
        data=data,
        conversation=updated,
    )