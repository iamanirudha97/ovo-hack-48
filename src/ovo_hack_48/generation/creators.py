from decimal import Decimal

from faker import Faker

from ovo_hack_48.generation.config import (
    CONTENT_STYLES,
    NICHES,
    NUM_CREATORS,
    RANDOM_SEED,
)
from ovo_hack_48.generation.distributions import (
    generate_negotiation_profile,
    rng,
)
from ovo_hack_48.generation.models import Creator


fake = Faker("en_US")
fake.seed_instance(RANDOM_SEED)


RELATED_NICHES = {
    "fitness": ["wellness", "skincare", "lifestyle", "food"],
    "skincare": ["beauty", "wellness", "lifestyle"],
    "luxury_fashion": ["beauty", "skincare", "travel", "lifestyle"],
    "beauty": ["skincare", "luxury_fashion", "wellness"],
    "technology": ["gaming", "finance", "lifestyle"],
    "gaming": ["technology", "lifestyle"],
    "travel": ["food", "lifestyle", "luxury_fashion"],
    "food": ["travel", "fitness", "wellness"],
    "finance": ["technology", "lifestyle"],
    "lifestyle": ["travel", "beauty", "fitness", "home_decor"],
    "wellness": ["fitness", "skincare", "food"],
    "home_decor": ["lifestyle", "technology", "luxury_fashion"],
}


def generate_creator(creator_number: int) -> Creator:
    """Generate a synthetic creator profile."""

    creator_id = f"CR{creator_number:03d}"

    primary_niche = str(rng.choice(NICHES))

    related = RELATED_NICHES[primary_niche]

    secondary_niches = rng.choice(
        related,
        size=int(rng.integers(1, 3)),
        replace=False,
    ).tolist()

    content_styles = rng.choice(
        CONTENT_STYLES,
        size=int(rng.integers(1, 4)),
        replace=False,
    ).tolist()

    open_to_new_categories = bool(
        rng.choice([True, False], p=[0.75, 0.25])
    )

    growth_interests = []

    if open_to_new_categories:
        growth_interests = rng.choice(
            related,
            size=int(rng.integers(1, 3)),
            replace=False,
        ).tolist()

    eligible_exclusions = [
        niche
        for niche in NICHES
        if niche != primary_niche
        and niche not in secondary_niches
        and niche not in growth_interests
    ]

    excluded_categories = rng.choice(
        eligible_exclusions,
        size=int(rng.integers(0, 3)),
        replace=False,
    ).tolist()

    profile, discount = generate_negotiation_profile()

    return Creator(
        creator_id=creator_id,
        name=fake.name(),
        country="USA",
        languages=["English"],
        primary_niche=primary_niche,
        secondary_niches=secondary_niches,
        content_styles=content_styles,
        bio=None,
        growth_interests=growth_interests,
        excluded_categories=excluded_categories,
        open_to_new_categories=open_to_new_categories,
        negotiation_profile=profile,
        max_discount=Decimal(str(discount)),
    )


def generate_tyler() -> Creator:
    """Create the predefined cross-niche demonstration scenario."""

    return Creator(
        creator_id="CR001",
        name="Tyler Brooks",
        country="USA",
        languages=["English"],
        primary_niche="fitness",
        secondary_niches=["skincare", "wellness"],
        content_styles=["educational", "day_in_the_life"],
        bio=None,
        growth_interests=["skincare", "lifestyle"],
        excluded_categories=["gaming"],
        open_to_new_categories=True,
        negotiation_profile="moderate",
        max_discount=Decimal("0.15"),
    )


def generate_creators() -> list[Creator]:
    """Generate the complete creator population."""

    creators = [generate_tyler()]

    for creator_number in range(2, NUM_CREATORS + 1):
        creators.append(generate_creator(creator_number))

    return creators