import argparse
import logging
import time

from collections import Counter, defaultdict
from math import isclose
from pathlib import Path

import numpy as np

from pydantic import TypeAdapter

from ovo_hack_48.generation import config as cfg

from ovo_hack_48.generation.accounts import generate_accounts
from ovo_hack_48.generation.audience import generate_audiences
from ovo_hack_48.generation.creators import (
    fake,
    generate_creators,
)
from ovo_hack_48.generation.distributions import rng
from ovo_hack_48.generation.performance import (
    generate_performance_history,
    get_historical_months,
)

from ovo_hack_48.generation.models import (
    AudienceProfile,
    AudienceSegment,
    Brand,
    Campaign,
    Creator,
    CreatorAccount,
    MonthlyPerformance,
    SyntheticReply,
)


logger = logging.getLogger(__name__)

DATA_DIR = Path("data")


def save_dataset(
    filename: str,
    records: list,
    model: type,
) -> None:
    """Validate, serialize and persist a dataset atomically."""

    path = DATA_DIR / filename

    adapter = TypeAdapter(list[model])

    serialized = adapter.dump_json(
        records,
        indent=2,
    )

    restored = adapter.validate_json(serialized)

    if restored != records:
        raise ValueError(
            f"Serialization mismatch: {filename}"
        )

    temporary_path = path.with_suffix(".tmp")

    temporary_path.write_bytes(serialized)

    temporary_path.replace(path)

    logger.info(
        "Saved dataset | file=%s | records=%d",
        filename,
        len(records),
    )


def load_dataset(
    filename: str,
    model: type,
) -> list:
    """Load and validate an existing dataset."""

    path = DATA_DIR / filename

    adapter = TypeAdapter(list[model])

    records = adapter.validate_json(
        path.read_bytes()
    )

    logger.info(
        "Loaded dataset | file=%s | records=%d",
        filename,
        len(records),
    )

    return records


def validate_datasets(
    creators: list[Creator],
    accounts: list[CreatorAccount],
    profiles: list[AudienceProfile],
    segments: list[AudienceSegment],
    performance: list[MonthlyPerformance],
    brands: list[Brand],
    campaigns: list[Campaign],
    replies: list[SyntheticReply],
) -> None:
    """Validate dataset counts, relationships and consistency."""

    expected_accounts = sum(
        count * frequency
        for count, frequency
        in cfg.CREATOR_PLATFORM_DISTRIBUTION.items()
    )

    expected_segments = (
        expected_accounts
        * len(cfg.TIME_WINDOWS)
        * len(cfg.AGE_GROUPS)
    )

    expected_counts = {
        "creators": (len(creators), cfg.NUM_CREATORS),
        "accounts": (len(accounts), expected_accounts),
        "profiles": (len(profiles), expected_accounts),
        "segments": (len(segments), expected_segments),
        "performance": (
            len(performance),
            expected_accounts * cfg.HISTORY_MONTHS,
        ),
        "brands": (len(brands), cfg.NUM_BRANDS),
        "campaigns": (len(campaigns), cfg.NUM_CAMPAIGNS),
        "replies": (len(replies), cfg.NUM_REPLIES),
    }

    for name, (actual, expected) in expected_counts.items():

        if actual != expected:
            raise ValueError(
                f"{name}: expected {expected}, received {actual}"
            )

    creator_ids = {c.creator_id for c in creators}
    account_ids = {a.account_id for a in accounts}
    brand_ids = {b.brand_id for b in brands}
    campaign_ids = {c.campaign_id for c in campaigns}
    reply_ids = {r.reply_id for r in replies}

    identifiers = {
        "creator": (creator_ids, creators),
        "account": (account_ids, accounts),
        "brand": (brand_ids, brands),
        "campaign": (campaign_ids, campaigns),
        "reply": (reply_ids, replies),
    }

    for name, (ids, records) in identifiers.items():

        if len(ids) != len(records):
            raise ValueError(f"Duplicate {name} IDs")

    if any(
        not creator.bio or not creator.bio.strip()
        for creator in creators
    ):
        raise ValueError("Missing creator biography")

    # Creator-account integrity.

    if {a.creator_id for a in accounts} != creator_ids:
        raise ValueError("Creator-account relationship mismatch")

    account_pairs = {
        (a.creator_id, a.platform)
        for a in accounts
    }

    if len(account_pairs) != len(accounts):
        raise ValueError("Duplicate creator-platform pair")

    ownership = Counter(
        a.creator_id for a in accounts
    )

    if dict(Counter(ownership.values())) != (
        cfg.CREATOR_PLATFORM_DISTRIBUTION
    ):
        raise ValueError("Incorrect platform ownership distribution")

    creator_lookup = {
        creator.creator_id: creator
        for creator in creators
    }

    # Commercial integrity.

    for account in accounts:

        creator = creator_lookup[account.creator_id]

        for card in account.rate_cards:

            authorized_floor = card.asking_rate * (
                1 - creator.max_discount
            )

            if card.minimum_rate < authorized_floor:
                raise ValueError(
                    f"Unauthorized discount: {account.account_id}"
                )

    # Audience integrity.

    if {p.account_id for p in profiles} != account_ids:
        raise ValueError("Audience profile relationship mismatch")

    segment_keys = set()

    window_totals = defaultdict(float)

    for segment in segments:

        if segment.account_id not in account_ids:
            raise ValueError("Unknown audience segment account")

        key = (
            segment.account_id,
            segment.time_window,
            segment.age_group,
        )

        if key in segment_keys:
            raise ValueError("Duplicate audience segment")

        segment_keys.add(key)

        window_totals[
            (segment.account_id, segment.time_window)
        ] += segment.audience_share_within_window

    for key, total in window_totals.items():

        if not isclose(total, 1.0, abs_tol=1e-6):
            raise ValueError(
                f"Invalid audience distribution: {key}"
            )

    # Historical performance integrity.

    history = defaultdict(list)

    for record in performance:

        if record.account_id not in account_ids:
            raise ValueError("Unknown performance account")

        history[record.account_id].append(record)

    expected_months = list(
        reversed(get_historical_months())
    )

    for account in accounts:

        records = sorted(
            history[account.account_id],
            key=lambda record: record.month,
        )

        if [r.month for r in records] != expected_months:
            raise ValueError(
                f"Invalid history: {account.account_id}"
            )

        if records[-1].followers_end != account.followers:
            raise ValueError("Current follower count mismatch")

        for previous, current in zip(records, records[1:]):

            if previous.followers_end != current.followers_start:
                raise ValueError("Follower continuity violation")

    # Brand-campaign integrity.

    if {c.brand_id for c in campaigns} != brand_ids:
        raise ValueError("Brand-campaign relationship mismatch")

    campaign_counts = Counter(
        c.brand_id for c in campaigns
    )

    if any(
        count != cfg.NUM_CAMPAIGNS // cfg.NUM_BRANDS
        for count in campaign_counts.values()
    ):
        raise ValueError("Incorrect campaigns per brand")

    # Evaluation dataset integrity.

    campaign_lookup = {
        campaign.campaign_id: campaign
        for campaign in campaigns
    }

    reply_intents = defaultdict(list)

    for reply in replies:

        if reply.campaign_id not in campaign_ids:
            raise ValueError("Unknown reply campaign")

        reply_intents[reply.campaign_id].append(
            reply.expected_intent.value
        )

        if reply.expected_proposed_rate is not None:

            campaign = campaign_lookup[reply.campaign_id]

            if (
                reply.expected_proposed_rate
                <= campaign.budget_per_creator
            ):
                raise ValueError(
                    f"Invalid counteroffer: {reply.reply_id}"
                )

    expected_intents = {
        "accept",
        "reject",
        "counteroffer",
        "question",
    }

    for campaign_id in campaign_ids:

        intents = reply_intents[campaign_id]

        if len(intents) != 4 or set(intents) != expected_intents:
            raise ValueError(
                f"Invalid reply distribution: {campaign_id}"
            )

    logger.info("All dataset integrity checks passed")


def generate_data(
    offline: bool = False,
) -> None:
    """Generate and persist the complete synthetic dataset."""

    start = time.perf_counter()

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Reset deterministic numerical generation.

    rng.bit_generator.state = (
        np.random.default_rng(cfg.RANDOM_SEED)
        .bit_generator.state
    )

    fake.seed_instance(cfg.RANDOM_SEED)

    logger.info("Starting synthetic dataset generation")

    # Preserve the original numerical generation order.

    creators = generate_creators()

    accounts = generate_accounts(creators)

    profiles, segments = generate_audiences(
        creators,
        accounts,
    )

    performance = generate_performance_history(
        accounts
    )

    logger.info("Numerical generation completed")

    # Load or generate creator biographies.

    if (DATA_DIR / "creators.json").exists():

        saved_creators = load_dataset(
            "creators.json",
            Creator,
        )

        if len(saved_creators) != len(creators):
            raise ValueError("Creator count mismatch")

        for original, saved in zip(
            creators,
            saved_creators,
            strict=True,
        ):

            if (
                original.model_dump(exclude={"bio"})
                != saved.model_dump(exclude={"bio"})
            ):
                raise ValueError(
                    f"Creator mismatch: {original.creator_id}"
                )

        creators = saved_creators

    elif offline:

        raise FileNotFoundError("Missing data/creators.json")

    else:

        from ovo_hack_48.generation.bios import generate_bios

        creators = generate_bios(
            creators,
            data_dir=DATA_DIR,
        )

    # Load or generate brands.

    if (DATA_DIR / "brands.json").exists():

        brands = load_dataset(
            "brands.json",
            Brand,
        )

    elif offline:

        raise FileNotFoundError("Missing data/brands.json")

    else:

        from ovo_hack_48.generation.brands import generate_brands

        rng.bit_generator.state = (
            np.random.default_rng(cfg.RANDOM_SEED)
            .bit_generator.state
        )

        brands = generate_brands()

        save_dataset("brands.json", brands, Brand)

    # Load or generate campaigns.

    if (DATA_DIR / "campaigns.json").exists():

        campaigns = load_dataset(
            "campaigns.json",
            Campaign,
        )

    elif offline:

        raise FileNotFoundError("Missing data/campaigns.json")

    else:

        from ovo_hack_48.generation.campaigns import (
            generate_campaigns,
        )

        rng.bit_generator.state = (
            np.random.default_rng(cfg.RANDOM_SEED)
            .bit_generator.state
        )

        campaigns = generate_campaigns(
            brands,
            data_dir=DATA_DIR,
        )

    # Load or generate evaluation replies.

    if (DATA_DIR / "replies.json").exists():

        replies = load_dataset(
            "replies.json",
            SyntheticReply,
        )

    elif offline:

        raise FileNotFoundError("Missing data/replies.json")

    else:

        from ovo_hack_48.generation.replies import (
            generate_replies,
        )

        replies = generate_replies(
            campaigns,
            data_dir=DATA_DIR,
        )

    validate_datasets(
        creators=creators,
        accounts=accounts,
        profiles=profiles,
        segments=segments,
        performance=performance,
        brands=brands,
        campaigns=campaigns,
        replies=replies,
    )

    # Persist numerical datasets.

    save_dataset(
        "accounts.json",
        accounts,
        CreatorAccount,
    )

    save_dataset(
        "audience_profiles.json",
        profiles,
        AudienceProfile,
    )

    save_dataset(
        "audience_segments.json",
        segments,
        AudienceSegment,
    )

    save_dataset(
        "performance.json",
        performance,
        MonthlyPerformance,
    )

    elapsed = time.perf_counter() - start

    rate_cards = sum(
        len(account.rate_cards)
        for account in accounts
    )

    print("\nDATASET GENERATION SUMMARY")

    print("Creators:", len(creators))
    print("Creator accounts:", len(accounts))
    print("Rate cards:", rate_cards)
    print("Audience profiles:", len(profiles))
    print("Audience segments:", len(segments))
    print("Performance records:", len(performance))
    print("Brands:", len(brands))
    print("Campaigns:", len(campaigns))
    print("Evaluation replies:", len(replies))

    print(
        "Creator biographies:",
        sum(bool(c.bio) for c in creators),
    )

    print(f"Execution time: {elapsed:.2f} seconds")
    print("Offline mode:", offline)

    print("\nAll datasets generated and validated successfully.")


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
    )

    parser = argparse.ArgumentParser(
        description="Generate OVO synthetic datasets"
    )

    parser.add_argument(
        "--offline",
        action="store_true",
        help="Reuse existing AI-generated datasets without API calls",
    )

    args = parser.parse_args()

    generate_data(offline=args.offline)