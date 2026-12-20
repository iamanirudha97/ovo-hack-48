from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ovo_hack_48.models import ReplyIntent


MAX_COUNTEROFFERS = 3


class ConversationStatus(str, Enum):
    ACTIVE = "active"
    NEGOTIATING = "negotiating"
    STALLED = "stalled"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


class BrandIntent(str, Enum):
    OFFER = "offer"
    ACCEPT = "accept"
    COUNTEROFFER = "counteroffer"
    QUESTION = "question"
    DEFER = "defer"
    WITHDRAW = "withdraw"
    OTHER = "other"


class Message(BaseModel):
    """A single brand or creator message."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    role: Literal["brand", "creator"]

    message: str = Field(min_length=1)

    intent: ReplyIntent | Literal["answer"] | None = None
    brand_intent: BrandIntent | None = None

    proposed_rate: Decimal | None = Field(
        default=None,
        gt=0,
    )

    currency: Literal["USD"] | None = None

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @model_validator(mode="after")
    def validate_message(self):

        if self.role == "creator" and self.intent is None:
            raise ValueError("Creator message requires intent")

        if self.role == "brand" and self.brand_intent is None:
            raise ValueError("Brand message requires brand intent")

        if self.role == "brand" and self.intent is not None:
            raise ValueError(
                "Brand message cannot contain creator intent"
            )

        if self.role == "creator" and self.brand_intent is not None:
            raise ValueError(
                "Creator message cannot contain brand intent"
            )

        if (self.proposed_rate is None) != (self.currency is None):
            raise ValueError(
                "Rate and currency must be supplied together"
            )

        if (
            self.role == "creator"
            and self.proposed_rate is not None
            and self.intent != ReplyIntent.COUNTEROFFER
        ):
            raise ValueError(
                "Only creator counteroffers can propose rates"
            )

        return self


class Conversation(BaseModel):
    """Complete negotiation history for a campaign and creator."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    conversation_id: str = Field(min_length=1)
    campaign_id: str = Field(min_length=1)
    creator_id: str = Field(min_length=1)
    account_id: str = Field(min_length=1)

    status: ConversationStatus = ConversationStatus.ACTIVE

    messages: list[Message] = Field(default_factory=list)
    pending_terms: list[str] = Field(default_factory=list)
    
    agreed_rate: Decimal | None = Field(
        default=None,
        gt=0,
    )

    currency: Literal["USD"] = "USD"

    @model_validator(mode="after")
    def validate_conversation(self):

        if not self.messages:

            if self.status != ConversationStatus.ACTIVE:
                raise ValueError(
                    "Empty conversation must be active"
                )

            if self.agreed_rate is not None:
                raise ValueError(
                    "Empty conversation cannot have an agreed rate"
                )

            return self

        if self.messages[0].role != "brand":
            raise ValueError("Brand must initiate conversation")

        counteroffers = 0

        for index, message in enumerate(self.messages):

            if message.intent == ReplyIntent.COUNTEROFFER:
                counteroffers += 1

            if index == 0:
                continue

            previous = self.messages[index - 1]

            if previous.intent in (
                ReplyIntent.ACCEPT,
                ReplyIntent.REJECT,
            ):
                raise ValueError(
                    "Messages cannot follow a terminal decision"
                )

            if previous.brand_intent == BrandIntent.WITHDRAW:
                raise ValueError(
                    "Messages cannot follow brand withdrawal"
                )

            if (
                previous.brand_intent == BrandIntent.DEFER
                and message.role != "brand"
            ):
                raise ValueError(
                    "Only the brand can resume a stalled conversation"
                )

            if previous.role == message.role:

                resuming = (
                    previous.brand_intent == BrandIntent.DEFER
                    and message.role == "brand"
                )

                if not resuming:
                    raise ValueError(
                        "Message roles must alternate"
                    )

        if counteroffers > MAX_COUNTEROFFERS:
            raise ValueError(
                "Maximum counteroffer limit exceeded"
            )

        last = self.messages[-1]

        if last.brand_intent == BrandIntent.WITHDRAW:
            expected_status = ConversationStatus.WITHDRAWN

        elif last.brand_intent == BrandIntent.DEFER:
            expected_status = ConversationStatus.STALLED

        elif last.intent == ReplyIntent.ACCEPT:
            expected_status = ConversationStatus.ACCEPTED

        elif last.intent == ReplyIntent.REJECT:
            expected_status = ConversationStatus.REJECTED

        elif counteroffers > 0:
            expected_status = ConversationStatus.NEGOTIATING

        else:
            expected_status = ConversationStatus.ACTIVE

        if self.status != expected_status:
            raise ValueError(
                f"Expected conversation status: "
                f"{expected_status.value}"
            )

        if self.status == ConversationStatus.ACCEPTED:

            if self.agreed_rate is None:
                raise ValueError(
                    "Acceptance requires an agreed rate"
                )

        elif self.agreed_rate is not None:
            raise ValueError(
                "Only accepted conversations have an agreed rate"
            )

        return self

    @property
    def counteroffer_count(self) -> int:
        """Count creator counteroffers."""

        return sum(
            message.intent == ReplyIntent.COUNTEROFFER
            for message in self.messages
        )

    @property
    def is_terminal(self) -> bool:
        """Determine whether the conversation has ended."""

        return self.status in (
            ConversationStatus.ACCEPTED,
            ConversationStatus.REJECTED,
            ConversationStatus.WITHDRAWN,
        )


class BrandInterpretation(BaseModel):
    """Structured interpretation of an incoming brand message."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    intent: BrandIntent

    proposed_rate: Decimal | None = Field(
        default=None,
        gt=0,
    )

    currency: Literal["USD"] | None = None

    terms_changed: bool

    changed_terms: list[str] = Field(
        default_factory=list
    )

    reasoning: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_interpretation(self):

        if (self.proposed_rate is None) != (self.currency is None):
            raise ValueError(
                "Rate and currency must be supplied together"
            )

        monetary_intents = (
            BrandIntent.OFFER,
            BrandIntent.COUNTEROFFER,
            BrandIntent.ACCEPT,
        )

        if (
            self.proposed_rate is not None
            and self.intent not in monetary_intents
        ):
            raise ValueError(
                "Unexpected monetary amount for brand intent"
            )

        if self.terms_changed != bool(self.changed_terms):
            raise ValueError(
                "Changed terms must match terms_changed flag"
            )

        if any(not term.strip() for term in self.changed_terms):
            raise ValueError(
                "Changed terms cannot contain empty descriptions"
            )

        return self


class NegotiationAction(str, Enum):
    ACCEPT = "accept"
    REJECT = "reject"
    COUNTEROFFER = "counteroffer"
    QUESTION = "question"
    ANSWER = "answer"


class CreatorDecision(BaseModel):
    """Structured negotiation decision generated by the LLM."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    action: NegotiationAction

    message: str = Field(min_length=1)

    proposed_rate: Decimal | None = Field(
        default=None,
        gt=0,
    )

    currency: Literal["USD"] | None = None

    reasoning: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_decision(self):

        if (self.proposed_rate is None) != (self.currency is None):
            raise ValueError(
                "Rate and currency must be supplied together"
            )

        if (
            self.action == NegotiationAction.COUNTEROFFER
            and self.proposed_rate is None
        ):
            raise ValueError(
                "Monetary counteroffer requires a proposed rate"
            )

        if (
            self.action != NegotiationAction.COUNTEROFFER
            and self.proposed_rate is not None
        ):
            raise ValueError(
                "Only counteroffers can contain proposed rates"
            )

        return self