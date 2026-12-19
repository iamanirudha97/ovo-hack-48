from decimal import Decimal
from math import ceil

import numpy as np

from ovo_hack_48.generation.config import (
    MARKET_SEGMENTS,
    NEGOTIATION_PROFILES,
    PLATFORM_DELIVERABLES,
    PRODUCT_PRICE_RANGES,
    RANDOM_SEED,
)


rng = np.random.default_rng(RANDOM_SEED)

def generate_followers() -> int:
    """Generate right-skewed follower counts."""

    followers = rng.lognormal(
        mean=np.log(50_000),
        sigma=1.2,
    )

    return int(np.clip(followers, 1_000, 5_000_000))


def generate_engagement_rate(followers: int) -> float:
    """Generate a follower-dependent engagement proportion."""

    if followers <= 0:
        raise ValueError("Followers must be positive")

    expected_rate = 0.06 * (followers / 10_000) ** -0.15

    expected_rate = np.clip(expected_rate, 0.01, 0.10)

    concentration = 150

    alpha = expected_rate * concentration
    beta = (1 - expected_rate) * concentration

    engagement_rate = rng.beta(alpha, beta)

    return round(float(engagement_rate), 6)


def generate_proportions(
    categories: list[str],
    weights: list[float],
    concentration: float = 50,
) -> dict[str, float]:
    """Generate correlated proportions that sum to one."""

    if not categories or len(categories) != len(weights):
        raise ValueError("Categories and weights must match")

    if len(set(categories)) != len(categories):
        raise ValueError("Categories must be unique")

    probabilities = np.asarray(weights, dtype=float)

    if not np.all(np.isfinite(probabilities)) or np.any(
        probabilities <= 0
    ):
        raise ValueError("Weights must be positive and finite")

    if not np.isfinite(concentration) or concentration <= 0:
        raise ValueError("Concentration must be positive and finite")

    probabilities = probabilities / probabilities.sum()

    proportions = rng.dirichlet(
        probabilities * concentration
    )

    return {
        category: float(proportion)
        for category, proportion in zip(
            categories, proportions, strict=True
        )
    }

def generate_sponsorship_rate(
    followers: int,
    engagement_rate: float,
    platform: str,
    deliverable: str,
    negotiation_profile: str,
    discount: float,
    pricing_variation: float,
) -> dict[str, Decimal]:
    """Generate consistent asking and minimum sponsorship rates."""

    if followers <= 0:
        raise ValueError("Followers must be positive")

    if not 0 <= engagement_rate <= 1:
        raise ValueError("Engagement rate must be between 0 and 1")

    if platform not in PLATFORM_DELIVERABLES:
        raise ValueError(f"Unsupported platform: {platform}")

    if deliverable not in PLATFORM_DELIVERABLES[platform]:
        raise ValueError(f"Unsupported deliverable: {deliverable}")

    if negotiation_profile not in NEGOTIATION_PROFILES:
        raise ValueError("Invalid negotiation profile")

    if not np.isfinite(pricing_variation) or pricing_variation <= 0:
        raise ValueError("Pricing variation must be positive and finite")

    preferences = NEGOTIATION_PROFILES[negotiation_profile]

    min_discount = preferences["min_discount"]
    max_discount = preferences["max_discount"]

    if not min_discount <= discount <= max_discount:
        raise ValueError("Discount outside negotiation profile range")

    base_rate = 500 * (followers / 50_000) ** 0.80

    engagement_multiplier = np.clip(
        engagement_rate / 0.04,
        0.60,
        2.00,
    )

    deliverable_multiplier = (
        PLATFORM_DELIVERABLES[platform][deliverable]
    )

    raw_rate = (
        base_rate
        * engagement_multiplier
        * deliverable_multiplier
        * pricing_variation
    )

    if raw_rate < 500:
        increment = 25
    elif raw_rate < 2000:
        increment = 50
    elif raw_rate < 10000:
        increment = 100
    else:
        increment = 500

    asking_rate = max(
        50,
        round(raw_rate / increment) * increment,
    )

    # Treat the discount as the maximum authorized concession.
    authorized_discount = Decimal(str(discount))

    asking_rate = Decimal(str(asking_rate))

    calculated_minimum = asking_rate * (
        Decimal("1") - authorized_discount
    )

    # Round upward to protect the creator's minimum compensation.
    minimum_increment = Decimal("5")

    minimum_rate = (
        ceil(calculated_minimum / minimum_increment)
        * minimum_increment
    )

    return {
        "asking_rate": asking_rate,
        "minimum_rate": minimum_rate,
    }
    

def generate_negotiation_profile() -> tuple[str, float]:
    """Generate a creator's negotiation profile and discount."""

    profiles = list(NEGOTIATION_PROFILES.keys())

    probabilities = [
        NEGOTIATION_PROFILES[profile]["probability"]
        for profile in profiles
    ]

    profile = str(rng.choice(profiles, p=probabilities))

    preferences = NEGOTIATION_PROFILES[profile]

    discount = rng.uniform(
        preferences["min_discount"],
        preferences["max_discount"],
    )

    return profile, round(float(discount), 4)


def generate_product_price(
    category: str,
    market_segment: str,
) -> Decimal:
    """Generate a category-specific synthetic retail price."""

    if category not in PRODUCT_PRICE_RANGES:
        raise ValueError(f"Unsupported category: {category}")

    if market_segment not in MARKET_SEGMENTS:
        raise ValueError(
            f"Unsupported market segment: {market_segment}"
        )

    segment_index = MARKET_SEGMENTS.index(market_segment)

    minimum, maximum = PRODUCT_PRICE_RANGES[category][segment_index]

    median = np.sqrt(minimum * maximum)

    for _ in range(100):
        price = rng.lognormal(
            mean=np.log(median),
            sigma=0.30,
        )

        if minimum <= price <= maximum:
            return Decimal(str(round(float(price), 2)))

    raise RuntimeError("Unable to generate a valid product price")



def generate_pricing_variation() -> float:
    """Generate a shared pricing multiplier for a creator account."""

    return float(
        rng.lognormal(
            mean=0,
            sigma=0.20,
        )
    )