import logging

from datetime import datetime
from decimal import Decimal
from pathlib import Path
from threading import Lock

from adaption import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
)

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from ovo_hack_48.api.dependencies import get_matching_data
from ovo_hack_48.matching.data_loader import MatchingData

from ovo_hack_48.negotiation.engine import (
    generate_creator_response,
    process_brand_message,
    start_conversation,
)

from ovo_hack_48.negotiation.models import (
    MAX_COUNTEROFFERS,
    Conversation,
    ConversationStatus,
    Message,
)

from ovo_hack_48.negotiation.persistence import (
    CONVERSATION_DIR,
    list_conversations,
    load_conversation,
    save_conversation,
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/negotiations",
    tags=["Negotiations"],
)


# Prevent concurrent updates to the same conversation
# within a single application process.

conversation_locks = [Lock() for _ in range(64)]


def get_conversation_directory() -> Path:
    """Provide the conversation storage directory."""

    return CONVERSATION_DIR


class StartNegotiationRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    campaign_id: str = Field(min_length=1)
    account_id: str = Field(min_length=1)


class SendMessageRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    message: str = Field(
        min_length=1,
        max_length=5000,
    )


class ConversationSummary(BaseModel):

    conversation_id: str

    campaign_id: str
    campaign_name: str
    brand_name: str

    creator_id: str
    creator_name: str
    account_id: str
    platform: str

    status: ConversationStatus

    counteroffer_count: int
    max_counteroffers: int
    is_terminal: bool

    agreed_rate: Decimal | None
    currency: str

    message_count: int
    last_message: str | None
    updated_at: datetime | None


class ConversationDetails(ConversationSummary):

    messages: list[Message]
    pending_terms: list[str]


def build_summary(
    data: MatchingData,
    conversation: Conversation,
) -> ConversationSummary:
    """Build a dashboard-friendly conversation summary."""

    campaign = data.campaigns[conversation.campaign_id]
    brand = data.brands[campaign.brand_id]
    creator = data.creators[conversation.creator_id]
    account = data.accounts[conversation.account_id]

    latest = (
        conversation.messages[-1]
        if conversation.messages
        else None
    )

    return ConversationSummary(
        conversation_id=conversation.conversation_id,
        campaign_id=campaign.campaign_id,
        campaign_name=campaign.campaign_name,
        brand_name=brand.name,
        creator_id=creator.creator_id,
        creator_name=creator.name,
        account_id=account.account_id,
        platform=account.platform,
        status=conversation.status,
        counteroffer_count=conversation.counteroffer_count,
        max_counteroffers=MAX_COUNTEROFFERS,
        is_terminal=conversation.is_terminal,
        agreed_rate=conversation.agreed_rate,
        currency=conversation.currency,
        message_count=len(conversation.messages),
        last_message=latest.message if latest else None,
        updated_at=latest.timestamp if latest else None,
    )


def build_details(
    data: MatchingData,
    conversation: Conversation,
) -> ConversationDetails:
    """Build the complete chat response."""

    summary = build_summary(data, conversation)

    return ConversationDetails(
        **summary.model_dump(),
        messages=conversation.messages,
        pending_terms=conversation.pending_terms,
    )


def get_saved_conversation(
    conversation_id: str,
    directory: Path,
) -> Conversation:
    """Retrieve a saved negotiation."""

    try:
        return load_conversation(
            conversation_id,
            directory=directory,
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid conversation ID or saved conversation",
        )


def handle_inference_error(error: Exception) -> None:
    """Translate inference failures into safe API errors."""

    logger.error(
        "Negotiation inference failure | error=%s",
        type(error).__name__,
    )

    if isinstance(error, APITimeoutError):
        raise HTTPException(
            status_code=504,
            detail="AI response timed out. Please retry.",
        )

    if isinstance(error, APIStatusError):
        if error.status_code == 429:
            raise HTTPException(
                status_code=429,
                detail="AI rate limit reached. Please retry later.",
            )

    raise HTTPException(
        status_code=502,
        detail="Unable to generate a validated AI response.",
    )


@router.post(
    "",
    response_model=ConversationDetails,
    status_code=201,
)
def create_negotiation(
    request: StartNegotiationRequest,
    data: MatchingData = Depends(get_matching_data),
    directory: Path = Depends(get_conversation_directory),
):
    """Start a negotiation with an eligible creator."""

    if request.campaign_id not in data.campaigns:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found",
        )

    if request.account_id not in data.accounts:
        raise HTTPException(
            status_code=404,
            detail="Creator account not found",
        )

    try:
        conversation = start_conversation(
            data=data,
            campaign_id=request.campaign_id,
            account_id=request.account_id,
        )

    except ValueError:
        raise HTTPException(
            status_code=422,
            detail="Creator is ineligible for this campaign",
        )

    try:
        conversation = generate_creator_response(
            data=data,
            conversation=conversation,
        )

    except (
        APIConnectionError,
        APITimeoutError,
        APIStatusError,
        ValueError,
    ) as error:
        handle_inference_error(error)
        raise

    save_conversation(
        conversation,
        directory=directory,
    )

    return build_details(data, conversation)


@router.post(
    "/{conversation_id}/messages",
    response_model=ConversationDetails,
)
def send_message(
    conversation_id: str,
    request: SendMessageRequest,
    data: MatchingData = Depends(get_matching_data),
    directory: Path = Depends(get_conversation_directory),
):
    """Process a new brand message."""

    lock = conversation_locks[
        hash(conversation_id) % len(conversation_locks)
    ]

    with lock:

        conversation = get_saved_conversation(
            conversation_id,
            directory,
        )

        if conversation.is_terminal:
            raise HTTPException(
                status_code=409,
                detail="Conversation has already ended",
            )

        try:
            updated = process_brand_message(
                data=data,
                conversation=conversation,
                message=request.message,
            )

        except (
            APIConnectionError,
            APITimeoutError,
            APIStatusError,
            ValueError,
        ) as error:
            handle_inference_error(error)
            raise

        save_conversation(
            updated,
            directory=directory,
        )

        return build_details(data, updated)


@router.get(
    "",
    response_model=list[ConversationSummary],
)
def get_negotiations(
    campaign_id: str | None = None,
    creator_id: str | None = None,
    status: ConversationStatus | None = None,
    data: MatchingData = Depends(get_matching_data),
    directory: Path = Depends(get_conversation_directory),
):
    """List saved negotiations with optional filters."""

    results = []

    for conversation_id in list_conversations(
        directory=directory,
    ):

        try:
            conversation = load_conversation(
                conversation_id,
                directory=directory,
            )

            if (
                campaign_id is not None
                and conversation.campaign_id != campaign_id
            ):
                continue

            if (
                creator_id is not None
                and conversation.creator_id != creator_id
            ):
                continue

            if status is not None and conversation.status != status:
                continue

            results.append(
                build_summary(data, conversation)
            )

        except (ValueError, FileNotFoundError, KeyError):
            logger.warning(
                "Skipping invalid conversation | id=%s",
                conversation_id,
            )

    return results


@router.get(
    "/{conversation_id}",
    response_model=ConversationDetails,
)
def get_negotiation(
    conversation_id: str,
    data: MatchingData = Depends(get_matching_data),
    directory: Path = Depends(get_conversation_directory),
):
    """Retrieve a complete conversation history."""

    conversation = get_saved_conversation(
        conversation_id,
        directory,
    )

    return build_details(data, conversation)
    