from decimal import Decimal, ROUND_CEILING

import numpy as np
import json
import logging

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from pydantic import TypeAdapter

from ovo_hack_48.generation.config import (
    CURRENCY,
    NUM_REPLIES,
    RANDOM_SEED,
)

from ovo_hack_48.generation.models import (
    Campaign,
    ReplyContent,
    SyntheticReply,
)

from ovo_hack_48.llm import generate_response
from ovo_hack_48.prompt_loader import load_prompt
from ovo_hack_48.models import ReplyIntent

logger = logging.getLogger(__name__)

reply_content_adapter = TypeAdapter(list[ReplyContent])
reply_adapter = TypeAdapter(list[SyntheticReply])

REPLY_BATCH_SIZE = 8
REPLY_STYLES = [
    "professional",
    "casual",
    "enthusiastic",
    "concise",
    "polite",
    "informal",
    "indirect",
]


REPLY_SCENARIOS = {
    "accept": [
        "Explicit acceptance",
        "Enthusiastic acceptance",
        "Acceptance with request for next steps",
        "Informal confirmation",
        "Acceptance confirming the proposed compensation",
        "Acceptance confirming availability",
    ],

    "reject": [
        "Scheduling conflict",
        "Existing competitor partnership",
        "Product does not align with personal interests",
        "Politely decline without providing a reason",
        "Insufficient compensation without proposing new terms",
        "Indirect but definitive rejection",
    ],

    "question": [
        "Ask about content usage rights",
        "Ask about payment timeline",
        "Ask about creative freedom",
        "Ask about exclusivity requirements",
        "Ask about product shipping",
        "Ask about revision requirements",
        "Ask about content approval process",
        "Ask whether the budget is flexible without proposing terms",
    ],

    "monetary_counteroffer": [
        "Request a higher sponsorship fee",
        "Express interest but require higher compensation",
        "Propose a specific higher rate as a question",
        "State a minimum acceptable rate",
        "Politely negotiate the offered compensation",
    ],

    "non_monetary_counteroffer": [
        "Request a later campaign deadline as a condition",
        "Require a different publishing date",
        "Require creative control as a condition of acceptance",
        "Propose a different campaign start date",
    ],
}


def generate_counteroffer_rate(
    budget: Decimal,
    rng: np.random.Generator,
) -> Decimal:
    """Generate a synthetic counteroffer above the offered budget."""

    if budget <= 0:
        raise ValueError("Budget must be positive")

    increase = Decimal(
        str(round(float(rng.uniform(0.10, 0.40)), 4))
    )

    proposed_rate = budget * (Decimal("1") + increase)

    if budget < 1000:
        increment = Decimal("25")
    elif budget < 5000:
        increment = Decimal("50")
    else:
        increment = Decimal("100")

    return (
        proposed_rate / increment
    ).to_integral_value(
        rounding=ROUND_CEILING
    ) * increment


def generate_reply_specifications(
    campaigns: list[Campaign],
) -> list[dict]:
    """Generate balanced synthetic creator reply specifications."""

    if not campaigns:
        raise ValueError("Campaigns are required")

    if len(campaigns) * len(ReplyIntent) != NUM_REPLIES:
        raise ValueError("Unexpected campaign count")

    if len({
        campaign.campaign_id
        for campaign in campaigns
    }) != len(campaigns):
        raise ValueError("Duplicate campaign IDs")

    rng = np.random.default_rng(RANDOM_SEED)

    non_monetary_count = len(campaigns) // 4

    non_monetary_indices = set(
        rng.choice(
            len(campaigns),
            size=non_monetary_count,
            replace=False,
        ).tolist()
    )

    specifications = []

    for index, campaign in enumerate(campaigns):

        for intent in ReplyIntent:

            proposed_rate = None
            currency = None

            scenario_group = intent.value

            if intent == ReplyIntent.COUNTEROFFER:

                if index in non_monetary_indices:

                    scenario_group = "non_monetary_counteroffer"

                else:

                    scenario_group = "monetary_counteroffer"

                    proposed_rate = generate_counteroffer_rate(
                        campaign.budget_per_creator,
                        rng,
                    )

                    currency = CURRENCY

            scenario = str(
                rng.choice(REPLY_SCENARIOS[scenario_group])
            )

            style = str(
                rng.choice(REPLY_STYLES)
            )

            specifications.append(
                {
                    "reply_id": f"REP{len(specifications) + 1:03d}",

                    "campaign_id": campaign.campaign_id,

                    "expected_intent": intent.value,

                    "expected_proposed_rate": (
                        str(proposed_rate)
                        if proposed_rate is not None
                        else None
                    ),

                    "expected_currency": currency,

                    "scenario": scenario,

                    "communication_style": style,
                }
            )

    return specifications


def generate_reply_batch(
    specifications: list[dict],
    campaign_lookup: dict[str, Campaign],
) -> list[SyntheticReply]:
    """Generate and validate synthetic creator replies."""

    template = load_prompt("generate_replies.txt")

    instructions = template.replace(
        "{schema}",
        json.dumps(
            ReplyContent.model_json_schema(),
            indent=2,
        ),
    )

    payload = [
        {
            "offer_message": campaign_lookup[
                item["campaign_id"]
            ].offer_message,

            "reply_specification": item,
        }
        for item in specifications
    ]

    message = json.dumps(payload, indent=2)

    batch_id = specifications[0]["reply_id"]

    for attempt in range(2):

        logger.info(
            "Generating reply batch | start=%s | attempt=%d",
            batch_id,
            attempt + 1,
        )

        response = generate_response(
            instructions=instructions,
            message=message,
        )

        try:
            contents = reply_content_adapter.validate_json(
                response
            )

            if len(contents) != len(specifications):
                raise ValueError("Incorrect reply count")

            replies = []

            for specification, content in zip(
                specifications,
                contents,
                strict=True,
            ):

                if content.reply_id != specification["reply_id"]:
                    raise ValueError("Reply ID mismatch")

                reply = SyntheticReply(
                    reply_id=content.reply_id,
                    campaign_id=specification["campaign_id"],
                    message=content.message,
                    expected_intent=specification[
                        "expected_intent"
                    ],
                    expected_proposed_rate=specification[
                        "expected_proposed_rate"
                    ],
                    expected_currency=specification[
                        "expected_currency"
                    ],
                )

                replies.append(reply)

            messages = {
                reply.message.casefold()
                for reply in replies
            }

            if len(messages) != len(replies):
                raise ValueError("Duplicate replies within batch")

            logger.info(
                "Reply batch validated | start=%s | count=%d",
                batch_id,
                len(replies),
            )

            return replies

        except ValueError as error:

            if attempt == 1:
                logger.error(
                    "Reply validation failed | start=%s",
                    batch_id,
                )
                raise

            logger.warning(
                "Invalid reply output | retrying | error=%s",
                error,
            )

            instructions += (
                "\nThe previous response failed validation. "
                "Return exactly one unique reply per specification. "
                "Preserve reply IDs and ordering. "
                "Return only a valid JSON array."
            )

    raise RuntimeError("Reply generation failed")

def validate_saved_reply(
    reply: SyntheticReply,
    specification: dict,
) -> None:
    """Verify preserved evaluation labels and identifiers."""

    expected = SyntheticReply(
        reply_id=specification["reply_id"],
        campaign_id=specification["campaign_id"],
        message=reply.message,
        expected_intent=specification["expected_intent"],
        expected_proposed_rate=specification[
            "expected_proposed_rate"
        ],
        expected_currency=specification["expected_currency"],
    )

    if reply != expected:
        raise ValueError(
            f"Reply specification mismatch: {reply.reply_id}"
        )


def save_replies(
    replies: list[SyntheticReply],
    output_path: Path,
) -> None:
    """Persist synthetic replies using atomic file replacement."""

    serialized = reply_adapter.dump_json(
        replies,
        indent=2,
    )

    temporary_path = output_path.with_suffix(".tmp")

    temporary_path.write_bytes(serialized)

    temporary_path.replace(output_path)


def generate_replies(
    campaigns: list[Campaign],
    max_workers: int = 3,
    data_dir: Path = Path("data"),
) -> list[SyntheticReply]:
    """Generate synthetic replies with checkpoint recovery."""

    data_dir.mkdir(parents=True, exist_ok=True)

    output_path = data_dir / "replies.json"
    sample_path = data_dir / "replies_sample.json"
    checkpoint_path = data_dir / "replies_checkpoint.json"

    specifications = generate_reply_specifications(campaigns)

    specification_lookup = {
        item["reply_id"]: item
        for item in specifications
    }

    campaign_lookup = {
        campaign.campaign_id: campaign
        for campaign in campaigns
    }

    completed = {}

    # Recover existing validated records.

    for path in (
        sample_path,
        checkpoint_path,
        output_path,
    ):

        if not path.exists():
            continue

        saved_replies = reply_adapter.validate_json(
            path.read_bytes()
        )

        for reply in saved_replies:

            if reply.reply_id not in specification_lookup:
                raise ValueError(
                    f"Unknown reply ID: {reply.reply_id}"
                )

            validate_saved_reply(
                reply,
                specification_lookup[reply.reply_id],
            )

            if (
                reply.reply_id in completed
                and completed[reply.reply_id] != reply
            ):
                raise ValueError(
                    f"Conflicting reply: {reply.reply_id}"
                )

            completed[reply.reply_id] = reply

        logger.info(
            "Loaded saved replies | file=%s | count=%d",
            path,
            len(saved_replies),
        )

    pending = [
        item
        for item in specifications
        if item["reply_id"] not in completed
    ]

    batches = [
        pending[index:index + REPLY_BATCH_SIZE]
        for index in range(
            0,
            len(pending),
            REPLY_BATCH_SIZE,
        )
    ]

    logger.info(
        "Reply generation | total=%d | recovered=%d | "
        "pending=%d | batches=%d | workers=%d",
        NUM_REPLIES,
        len(completed),
        len(pending),
        len(batches),
        max_workers,
    )

    failed = []

    with ThreadPoolExecutor(
        max_workers=max_workers
    ) as executor:

        futures = {
            executor.submit(
                generate_reply_batch,
                batch,
                campaign_lookup,
            ): batch[0]["reply_id"]
            for batch in batches
        }

        for future in as_completed(futures):

            batch_id = futures[future]

            try:
                replies = future.result()

            except Exception as error:

                failed.append(batch_id)

                logger.error(
                    "Reply batch failed | start=%s | error=%s",
                    batch_id,
                    error,
                )

                continue

            for reply in replies:
                completed[reply.reply_id] = reply

            save_replies(
                list(completed.values()),
                checkpoint_path,
            )

            logger.info(
                "Checkpoint saved | progress=%d/%d",
                len(completed),
                NUM_REPLIES,
            )

    if failed:
        raise RuntimeError(
            f"Failed reply batches: {failed}. "
            "Rerun generation to resume."
        )

    replies = [
        completed[item["reply_id"]]
        for item in specifications
    ]

    if len(replies) != NUM_REPLIES:
        raise ValueError("Incorrect total reply count")

    if len({
        reply.reply_id
        for reply in replies
    }) != NUM_REPLIES:
        raise ValueError("Duplicate reply IDs")

    save_replies(replies, output_path)

    logger.info(
        "Reply generation completed | count=%d",
        len(replies),
    )

    return replies


