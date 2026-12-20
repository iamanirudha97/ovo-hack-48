import re

from decimal import Decimal

from ovo_hack_48.generation.models import RateCard
from ovo_hack_48.models import ReplyIntent
from ovo_hack_48.negotiation.models import (
    BrandIntent,
    Conversation,
    ConversationStatus,
    MAX_COUNTEROFFERS,
    Message,
)


def resolve_brand_offer(
    conversation: Conversation,
) -> Decimal | None:
    """Resolve the monetary offer from the latest brand message."""

    if not conversation.messages:
        return None

    latest = conversation.messages[-1]

    if latest.role != "brand":
        return None

    if latest.brand_intent in (
        BrandIntent.OFFER,
        BrandIntent.COUNTEROFFER,
    ):
        return latest.proposed_rate

    if latest.brand_intent == BrandIntent.ACCEPT:

        if len(conversation.messages) < 2:
            return None

        # Skip brand deferrals while preserving the
        # outstanding creator proposal.

        index = len(conversation.messages) - 2

        while index >= 0:

            candidate = conversation.messages[index]

            if (
                candidate.role == "brand"
                and candidate.brand_intent == BrandIntent.DEFER
            ):
                index -= 1
                continue

            break

        if index < 0:
            return None

        previous = conversation.messages[index]

        if (
            previous.role != "creator"
            or previous.intent != ReplyIntent.COUNTEROFFER
            or previous.proposed_rate is None
        ):
            return None

        if (
            latest.proposed_rate is not None
            and latest.proposed_rate != previous.proposed_rate
        ):
            raise ValueError(
                "Brand acceptance conflicts with creator counteroffer"
            )

        numbers = re.findall(
            r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?(?!\w)",
            latest.message,
        )

        explicit_numbers = {
            Decimal(number.replace(",", ""))
            for number in numbers
        }

        if explicit_numbers and explicit_numbers != {
            previous.proposed_rate
        }:
            raise ValueError(
                "Ambiguous or conflicting acceptance amount"
            )

        return previous.proposed_rate

    return None


def validate_creator_decision(
    conversation: Conversation,
    decision: Message,
    rate_card: RateCard,
    *,
    terms_changed: bool = False,
) -> Decimal | None:
    """Validate a proposed creator decision before committing it."""

    if conversation.is_terminal:
        raise ValueError("Conversation has already ended")

    if conversation.status == ConversationStatus.STALLED:
        raise ValueError("Conversation is stalled")

    if not conversation.messages:
        raise ValueError("Conversation has no brand message")

    if conversation.messages[-1].role != "brand":
        raise ValueError("Waiting for the brand to respond")

    if decision.role != "creator":
        raise ValueError("Expected a creator decision")

    if (
        terms_changed or conversation.pending_terms
    ) and decision.intent in (
        ReplyIntent.ACCEPT,
        ReplyIntent.COUNTEROFFER,
    ):
        raise ValueError(
            "Changed commercial terms require review"
        )

    if decision.intent == ReplyIntent.COUNTEROFFER:

        if conversation.counteroffer_count >= MAX_COUNTEROFFERS:
            raise ValueError("Counteroffer limit reached")

        if decision.proposed_rate is not None:

            if decision.proposed_rate < rate_card.minimum_rate:
                raise ValueError(
                    "Counteroffer below authorized minimum"
                )

            if decision.proposed_rate > rate_card.asking_rate:
                raise ValueError(
                    "Counteroffer exceeds authorized asking rate"
                )

            brand_offer = resolve_brand_offer(conversation)

            if (
                brand_offer is not None
                and decision.proposed_rate <= brand_offer
            ):
                raise ValueError(
                    "Monetary counteroffer must exceed brand offer"
                )

    if decision.intent == ReplyIntent.ACCEPT:

        brand_offer = resolve_brand_offer(conversation)

        if brand_offer is None:
            raise ValueError(
                "No confirmed monetary offer to accept"
            )

        if brand_offer < rate_card.minimum_rate:
            raise ValueError(
                "Acceptance below authorized minimum"
            )

        return brand_offer

    return None