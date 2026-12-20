from datetime import timedelta
import json
import logging
from pathlib import Path

from concurrent.futures import ThreadPoolExecutor, as_completed

from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

from ovo_hack_48.generation.models import CreatorAccount

from pydantic import TypeAdapter

from ovo_hack_48.generation.config import (
    CAMPAIGN_GENERATION_BATCH_SIZE,
    AGE_GROUPS,
    AUDIENCE_GEOGRAPHY_WEIGHTS,
    CAMPAIGN_BUDGET_PERCENTILES,
    CAMPAIGN_BUDGET_WEIGHTS,
    CAMPAIGN_CONTENT_STYLE_COUNT,
    CAMPAIGN_DURATION,
    CAMPAIGN_OBJECTIVES,
    CAMPAIGN_PLATFORM_WEIGHTS,
    CAMPAIGN_START_DELAY,
    CAMPAIGN_TARGET_AGE_COUNT,
    CAMPAIGN_TARGET_BEHAVIOR_COUNT,
    CAMPAIGN_TARGET_GEOGRAPHY_COUNT,
    CAMPAIGN_TARGET_INTEREST_COUNT,
    CAMPAIGN_TARGET_TIME_WINDOW_COUNT,
    CONTENT_STYLES,
    CURRENCY,
    DEFAULT_COMPENSATION_MODEL,
    NICHES,
    NICHE_ACTIVITY_WEIGHTS,
    NICHE_AGE_WEIGHTS,
    NICHE_AUDIENCE_BEHAVIORS,
    NUM_CAMPAIGNS,
    PLATFORM_DELIVERABLES,
    REFERENCE_DATE,
    TIME_WINDOWS,
)

from ovo_hack_48.generation.distributions import (
    generate_product_price,
    rng,
)

from ovo_hack_48.generation.models import (
    Brand,
    Campaign,
    CampaignContent,
)

from ovo_hack_48.llm import generate_response
from ovo_hack_48.prompt_loader import load_prompt


logger = logging.getLogger(__name__)

content_adapter = TypeAdapter(list[CampaignContent])
campaign_adapter = TypeAdapter(list[Campaign])


def sample_preferences(
    options: list[str],
    count_range: tuple[int, int],
    weights: list[float] | None = None,
) -> list[str]:
    """Select unique preferences with optional probability weights."""

    minimum, maximum = count_range

    if not 1 <= minimum <= maximum <= len(options):
        raise ValueError("Invalid preference count range")

    count = int(
        rng.integers(minimum, maximum + 1)
    )

    return rng.choice(
        options,
        size=count,
        replace=False,
        p=weights,
    ).tolist()

@lru_cache(maxsize=1)
def load_creator_rate_distributions() -> dict:
    """Load asking rates grouped by platform and deliverable."""

    path = Path("data/accounts.json")

    accounts = TypeAdapter(
        list[CreatorAccount]
    ).validate_json(
        path.read_bytes()
    )

    distributions = defaultdict(list)

    for account in accounts:
        for card in account.rate_cards:

            key = (
                account.platform,
                card.deliverable,
            )

            distributions[key].append(
                float(card.asking_rate)
            )

    return dict(distributions)


def generate_campaign_budget(
    platform: str,
    deliverable: str,
) -> int:
    """Generate a market-calibrated sponsorship budget."""

    distributions = load_creator_rate_distributions()

    rates = distributions.get(
        (platform, deliverable)
    )

    if not rates:
        raise ValueError(
            f"No creator rates for {platform}/{deliverable}"
        )

    tier = str(
        rng.choice(
            list(CAMPAIGN_BUDGET_WEIGHTS),
            p=list(CAMPAIGN_BUDGET_WEIGHTS.values()),
        )
    )

    minimum, maximum = (
        CAMPAIGN_BUDGET_PERCENTILES[tier]
    )

    percentile = rng.uniform(minimum, maximum)

    raw_budget = np.percentile(
        rates,
        percentile,
    )

    increment = 25

    return max(
        50,
        round(float(raw_budget) / increment) * increment,
    )


def generate_campaign_interests(
    category: str,
) -> list[str]:
    """Include the product category and optional additional interests."""

    minimum, maximum = CAMPAIGN_TARGET_INTEREST_COUNT

    count = int(
        rng.integers(minimum, maximum + 1)
    )

    additional_categories = [
        niche
        for niche in NICHES
        if niche != category
    ]

    additional_interests = rng.choice(
        additional_categories,
        size=count - 1,
        replace=False,
    ).tolist()

    return [category, *additional_interests]


def generate_campaign_specifications(
    brands: list[Brand],
) -> list[dict]:
    """Generate structured campaign parameters for existing brands."""

    if not brands:
        raise ValueError("At least one brand is required")

    if NUM_CAMPAIGNS % len(brands) != 0:
        raise ValueError(
            "Campaigns must be evenly distributed across brands"
        )

    if len({brand.brand_id for brand in brands}) != len(brands):
        raise ValueError("Duplicate brand IDs")

    campaigns_per_brand = NUM_CAMPAIGNS // len(brands)

    specifications = []

    for brand in brands:

        category = brand.category

        for _ in range(campaigns_per_brand):

            campaign_id = f"CMP{len(specifications) + 1:03d}"

            platform = str(
                rng.choice(
                    list(CAMPAIGN_PLATFORM_WEIGHTS),
                    p=list(CAMPAIGN_PLATFORM_WEIGHTS.values()),
                )
            )

            deliverable = str(
                rng.choice(
                    list(PLATFORM_DELIVERABLES[platform])
                )
            )

            objective = str(
                rng.choice(CAMPAIGN_OBJECTIVES)
            )

            product_price = generate_product_price(
                category=category,
                market_segment=brand.market_segment,
            )

            budget = generate_campaign_budget(
                platform=platform,
                deliverable=deliverable,
            )

            start_delay = int(
                rng.integers(
                    CAMPAIGN_START_DELAY[0],
                    CAMPAIGN_START_DELAY[1] + 1,
                )
            )

            duration = int(
                rng.integers(
                    CAMPAIGN_DURATION[0],
                    CAMPAIGN_DURATION[1] + 1,
                )
            )

            start_date = REFERENCE_DATE + timedelta(
                days=start_delay
            )

            end_date = start_date + timedelta(
                days=duration
            )

            specifications.append(
                {
                    "campaign_id": campaign_id,
                    "brand_id": brand.brand_id,
                    "objective": objective,

                    "product_price": str(product_price),

                    "platform": platform,
                    "deliverable": deliverable,

                    "budget_per_creator": budget,
                    "currency": CURRENCY,
                    "compensation_model": DEFAULT_COMPENSATION_MODEL,

                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),

                    "target_age_groups": sample_preferences(
                        AGE_GROUPS,
                        CAMPAIGN_TARGET_AGE_COUNT,
                        NICHE_AGE_WEIGHTS[category],
                    ),

                    "target_interests": generate_campaign_interests(
                        category
                    ),

                    "target_behaviors": sample_preferences(
                        NICHE_AUDIENCE_BEHAVIORS[category],
                        CAMPAIGN_TARGET_BEHAVIOR_COUNT,
                    ),

                    "target_time_windows": sample_preferences(
                        list(TIME_WINDOWS),
                        CAMPAIGN_TARGET_TIME_WINDOW_COUNT,
                        NICHE_ACTIVITY_WEIGHTS[category],
                    ),

                    "target_geographies": sample_preferences(
                        list(AUDIENCE_GEOGRAPHY_WEIGHTS),
                        CAMPAIGN_TARGET_GEOGRAPHY_COUNT,
                        list(AUDIENCE_GEOGRAPHY_WEIGHTS.values()),
                    ),

                    "preferred_content_styles": sample_preferences(
                        CONTENT_STYLES,
                        CAMPAIGN_CONTENT_STYLE_COUNT,
                    ),
                }
            )

    return specifications


def validate_campaign_batch(
    campaigns: list[Campaign],
    specifications: list[dict],
) -> None:
    """Verify that generated campaigns preserve structured parameters."""

    if len(campaigns) != len(specifications):
        raise ValueError("Incorrect campaign count")

    for campaign, specification in zip(
        campaigns,
        specifications,
        strict=True,
    ):

        expected = Campaign.model_validate({
            **specification,
            **campaign.model_dump(
                include=set(CampaignContent.model_fields)
                - {"campaign_id"}
            ),
        })

        if campaign != expected:
            raise ValueError(
                f"Specification mismatch: {campaign.campaign_id}"
            )


def normalize_campaign_content(
    content: CampaignContent,
) -> CampaignContent:
    """Convert internal identifiers into natural-language text."""

    replacements = {
        "YouTube dedicated_video": "dedicated YouTube video",
        "dedicated_video": "dedicated video",
        "day_in_the_life": "day-in-the-life",
        "product_review": "product review",
        "brand_awareness": "brand awareness",
        "product_launch": "product launch",
        "website_traffic": "website traffic",
        "early_morning": "early morning",
        "late_morning": "late morning",
    }

    data = content.model_dump()

    for field in (
        "product_description",
        "creative_brief",
        "call_to_action",
        "offer_message",
    ):

        text = data[field]

        for identifier, replacement in replacements.items():
            text = text.replace(identifier, replacement)

        data[field] = text

    return CampaignContent.model_validate(data)

def generate_campaign_batch(
    specifications: list[dict],
    brand_lookup: dict[str, Brand],
) -> list[Campaign]:
    """Generate campaign content using Adaption."""

    template = load_prompt("generate_campaigns.txt")

    instructions = template.replace(
        "{schema}",
        json.dumps(
            CampaignContent.model_json_schema(),
            indent=2,
        ),
    )

    payload = [
        {
            "brand": brand_lookup[
                specification["brand_id"]
            ].model_dump(mode="json"),

            "campaign": specification,
        }
        for specification in specifications
    ]

    message = json.dumps(payload, indent=2)

    batch_id = specifications[0]["campaign_id"]

    for attempt in range(2):

        logger.info(
            "Generating campaign batch | start=%s | attempt=%d",
            batch_id,
            attempt + 1,
        )

        response = generate_response(
            instructions=instructions,
            message=message,
        )

        try:
            contents = content_adapter.validate_json(response)

            if len(contents) != len(specifications):
                raise ValueError("Incorrect campaign content count")

            campaigns = []

            for specification, content in zip(
                specifications,
                contents,
                strict=True,
            ):

                if content.campaign_id != specification["campaign_id"]:
                    raise ValueError("Campaign ID mismatch")
                
                content = normalize_campaign_content(content)
                
                campaign = Campaign.model_validate({
                    **specification,
                    **content.model_dump(
                        exclude={"campaign_id"}
                    ),
                })

                campaigns.append(campaign)

            validate_campaign_batch(
                campaigns,
                specifications,
            )

            logger.info(
                "Campaign batch validated | start=%s | count=%d",
                batch_id,
                len(campaigns),
            )

            return campaigns

        except ValueError as error:

            if attempt == 1:
                logger.error(
                    "Campaign validation failed | start=%s",
                    batch_id,
                )
                raise

            logger.warning(
                "Invalid campaign output | start=%s | retrying | error=%s",
                batch_id,
                error,
            )

            instructions += (
                "\nThe previous response failed validation. "
                "Return a valid JSON array with exactly one "
                "object per campaign. Preserve campaign IDs "
                "and input ordering."
            )

    raise RuntimeError("Campaign generation failed")


def save_campaigns(
    campaigns: list[Campaign],
    output_path: Path,
) -> None:
    """Persist validated campaigns using an atomic file replacement."""

    serialized = campaign_adapter.dump_json(
        campaigns,
        indent=2,
    )

    temporary_path = output_path.with_suffix(".tmp")

    temporary_path.write_bytes(serialized)

    temporary_path.replace(output_path)


def generate_campaigns(
    brands: list[Brand],
    max_workers: int = 3,
    data_dir: Path = Path("data"),
) -> list[Campaign]:
    """Generate campaigns with concurrent execution and recovery."""

    data_dir.mkdir(parents=True, exist_ok=True)

    checkpoint_dir = data_dir / "campaign_batches"

    checkpoint_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = data_dir / "campaigns.json"

    sample_path = data_dir / "campaigns_v3_sample.json"

    specifications_path = (
        checkpoint_dir / "specifications.json"
    )

    brand_lookup = {
        brand.brand_id: brand
        for brand in brands
    }

    # Preserve the same specifications across interrupted runs.

    if specifications_path.exists():

        specifications = json.loads(
            specifications_path.read_text(encoding="utf-8")
        )

        logger.info("Loaded saved campaign specifications")

    else:

        specifications = generate_campaign_specifications(
            brands
        )

        temporary_path = specifications_path.with_suffix(".tmp")

        temporary_path.write_text(
            json.dumps(specifications, indent=2),
            encoding="utf-8",
        )

        temporary_path.replace(specifications_path)

    if len(specifications) != NUM_CAMPAIGNS:
        raise ValueError("Incorrect specification count")

    if len({
        spec["campaign_id"]
        for spec in specifications
    }) != NUM_CAMPAIGNS:
        raise ValueError("Duplicate campaign specifications")

    if any(
        spec["brand_id"] not in brand_lookup
        for spec in specifications
    ):
        raise ValueError("Unknown brand in campaign specifications")

    if output_path.exists():

        campaigns = campaign_adapter.validate_json(
            output_path.read_bytes()
        )

        validate_campaign_batch(
            campaigns,
            specifications,
        )

        logger.info("Loaded existing complete campaign dataset")

        return campaigns

    batches = [
        specifications[
            index:index + CAMPAIGN_GENERATION_BATCH_SIZE
        ]
        for index in range(
            0,
            len(specifications),
            CAMPAIGN_GENERATION_BATCH_SIZE,
        )
    ]

    completed = {}
    pending = {}
    failed = {}

    for index, batch in enumerate(batches):

        batch_path = (
            checkpoint_dir / f"batch_{index + 1:03d}.json"
        )

        if batch_path.exists():

            campaigns = campaign_adapter.validate_json(
                batch_path.read_bytes()
            )

            validate_campaign_batch(campaigns, batch)

            completed[index] = campaigns

            logger.info(
                "Recovered saved batch | batch=%d",
                index + 1,
            )

        elif index == 0 and sample_path.exists():

            campaigns = campaign_adapter.validate_json(
                sample_path.read_bytes()
            )

            validate_campaign_batch(campaigns, batch)

            save_campaigns(campaigns, batch_path)

            completed[index] = campaigns

            logger.info("Reused validated V3 sample")

        else:

            pending[index] = batch

    logger.info(
        "Campaign generation | total=%d | recovered=%d | pending=%d",
        len(batches),
        len(completed),
        len(pending),
    )

    with ThreadPoolExecutor(
        max_workers=max_workers
    ) as executor:

        futures = {
            executor.submit(
                generate_campaign_batch,
                batch,
                brand_lookup,
            ): index
            for index, batch in pending.items()
        }

        for future in as_completed(futures):

            index = futures[future]

            batch_path = (
                checkpoint_dir / f"batch_{index + 1:03d}.json"
            )

            try:
                campaigns = future.result()

                save_campaigns(campaigns, batch_path)

                completed[index] = campaigns

                logger.info(
                    "Batch saved | batch=%d | progress=%d/%d",
                    index + 1,
                    len(completed),
                    len(batches),
                )

            except Exception as error:

                failed[index + 1] = str(error)

                logger.error(
                    "Batch failed | batch=%d | error=%s",
                    index + 1,
                    error,
                )

    if failed:
        raise RuntimeError(
            f"Failed campaign batches: {sorted(failed)}. "
            "Rerun generation to resume."
        )

    campaigns = [
        campaign
        for index in range(len(batches))
        for campaign in completed[index]
    ]

    validate_campaign_batch(
        campaigns,
        specifications,
    )

    save_campaigns(campaigns, output_path)

    logger.info(
        "Campaign generation completed | count=%d",
        len(campaigns),
    )

    return campaigns