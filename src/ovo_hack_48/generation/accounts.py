from datetime import timedelta

from ovo_hack_48.generation.config import (
    CREATOR_PLATFORM_DISTRIBUTION,
    CURRENCY,
    PLATFORMS,
    PLATFORM_DELIVERABLES,
    REFERENCE_DATE,
)

from ovo_hack_48.generation.distributions import (
    generate_engagement_rate,
    generate_followers,
    generate_pricing_variation,
    generate_sponsorship_rate,
    rng,
)

from ovo_hack_48.generation.models import (
    Creator,
    CreatorAccount,
    RateCard,
)


def generate_platform_counts() -> list[int]:
    """Generate randomized platform counts for creators."""

    platform_counts = []

    for count, frequency in CREATOR_PLATFORM_DISTRIBUTION.items():
        platform_counts.extend([count] * frequency)

    rng.shuffle(platform_counts)

    return platform_counts


def generate_rate_cards(
    creator: Creator,
    platform: str,
    followers: int,
    engagement_rate: float,
) -> list[RateCard]:
    """Generate consistent deliverable rates for an account."""

    rate_cards = []

    pricing_variation = generate_pricing_variation()

    for deliverable in PLATFORM_DELIVERABLES[platform]:

        rates = generate_sponsorship_rate(
            followers=followers,
            engagement_rate=engagement_rate,
            platform=platform,
            deliverable=deliverable,
            negotiation_profile=creator.negotiation_profile,
            discount=float(creator.max_discount),
            pricing_variation=pricing_variation,
        )

        rate_cards.append(
            RateCard(
                deliverable=deliverable,
                asking_rate=rates["asking_rate"],
                minimum_rate=rates["minimum_rate"],
            )
        )

    return rate_cards


def generate_account(
    account_number: int,
    creator: Creator,
    platform: str,
) -> CreatorAccount:
    """Generate a single platform-specific creator account."""

    account_id = f"ACC{account_number:03d}"

    followers = generate_followers()

    engagement_rate = generate_engagement_rate(followers)

    rate_cards = generate_rate_cards(
        creator=creator,
        platform=platform,
        followers=followers,
        engagement_rate=engagement_rate,
    )

    availability_delay = int(
        rng.choice(
            [0, 3, 7, 14, 30],
            p=[0.40, 0.20, 0.20, 0.15, 0.05],
        )
    )

    available_from = REFERENCE_DATE + timedelta(
        days=availability_delay
    )

    return CreatorAccount(
        account_id=account_id,
        creator_id=creator.creator_id,
        platform=platform,
        followers=followers,
        engagement_rate=engagement_rate,
        currency=CURRENCY,
        available_from=available_from,
        rate_cards=rate_cards,
    )


def generate_accounts(
    creators: list[Creator],
) -> list[CreatorAccount]:
    """Generate platform accounts for all creators."""

    accounts = []

    platform_counts = generate_platform_counts()

    if len(creators) != len(platform_counts):
        raise ValueError(
            "Creator count does not match platform distribution"
        )

    account_number = 1

    for creator, count in zip(
        creators,
        platform_counts,
        strict=True,
    ):

        platforms = rng.choice(
            PLATFORMS,
            size=count,
            replace=False,
        ).tolist()

        for platform in platforms:

            account = generate_account(
                account_number=account_number,
                creator=creator,
                platform=platform,
            )

            accounts.append(account)

            account_number += 1

    return accounts