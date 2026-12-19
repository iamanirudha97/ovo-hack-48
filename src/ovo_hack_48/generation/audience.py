import numpy as np

from ovo_hack_48.generation.config import (
    ACTIVITY_CONCENTRATION,
    AGE_CONCENTRATION,
    AGE_GROUPS,
    AUDIENCE_GEOGRAPHY_WEIGHTS,
    GEOGRAPHY_CONCENTRATION,
    NICHE_ACTIVITY_WEIGHTS,
    NICHE_AGE_WEIGHTS,
    NICHE_AUDIENCE_BEHAVIORS,
    NICHES,
    REFERENCE_DATE,
    TIME_AGE_MULTIPLIERS,
    TIME_WINDOWS,
)

from ovo_hack_48.generation.distributions import (
    generate_proportions,
    rng,
)

from ovo_hack_48.generation.models import (
    AudienceProfile,
    AudienceSegment,
    Creator,
    CreatorAccount,
)


def generate_audience_interests(
    creator: Creator,
) -> dict[str, float]:
    """Generate audience interests correlated with creator niches."""

    interests = {}

    for niche in NICHES:

        if niche == creator.primary_niche:
            score = rng.uniform(0.65, 0.95)

        elif niche in creator.secondary_niches:
            score = rng.uniform(0.35, 0.75)

        else:
            score = rng.uniform(0.02, 0.30)

        interests[niche] = round(float(score), 4)

    return interests


def generate_audience_behaviors(
    creator: Creator,
) -> list[str]:
    """Generate behavioral preferences from creator niches."""

    behaviors = list(
        NICHE_AUDIENCE_BEHAVIORS[creator.primary_niche]
    )

    for niche in creator.secondary_niches:
        behaviors.extend(
            NICHE_AUDIENCE_BEHAVIORS[niche]
        )

    unique_behaviors = sorted(set(behaviors))

    count = int(
        rng.integers(
            2,
            min(5, len(unique_behaviors)) + 1,
        )
    )

    return rng.choice(
        unique_behaviors,
        size=count,
        replace=False,
    ).tolist()


def generate_geographic_distribution() -> dict[str, float]:
    """Generate audience geographic proportions."""

    return generate_proportions(
        categories=list(AUDIENCE_GEOGRAPHY_WEIGHTS.keys()),
        weights=list(AUDIENCE_GEOGRAPHY_WEIGHTS.values()),
        concentration=GEOGRAPHY_CONCENTRATION,
    )


def generate_activity_distribution(
    creator: Creator,
) -> dict[str, float]:
    """Generate audience activity across viewing windows."""

    return generate_proportions(
        categories=list(TIME_WINDOWS.keys()),
        weights=NICHE_ACTIVITY_WEIGHTS[creator.primary_niche],
        concentration=ACTIVITY_CONCENTRATION,
    )


def generate_audience_segments(
    account: CreatorAccount,
    creator: Creator,
) -> list[AudienceSegment]:
    """Generate age distributions for each viewing window."""

    segments = []

    baseline_weights = np.array(
        NICHE_AGE_WEIGHTS[creator.primary_niche]
    )

    for window in TIME_WINDOWS:

        multipliers = np.array(
            TIME_AGE_MULTIPLIERS[window]
        )

        adjusted_weights = baseline_weights * multipliers

        age_distribution = generate_proportions(
            categories=AGE_GROUPS,
            weights=adjusted_weights.tolist(),
            concentration=AGE_CONCENTRATION,
        )

        for age_group, share in age_distribution.items():

            segments.append(
                AudienceSegment(
                    account_id=account.account_id,
                    time_window=window,
                    age_group=age_group,
                    audience_share_within_window=share,
                )
            )

    return segments


def calculate_overall_age_distribution(
    segments: list[AudienceSegment],
    activity_distribution: dict[str, float],
) -> dict[str, float]:
    """Calculate overall age proportions using weighted aggregation."""

    age_distribution = {
        age_group: 0.0
        for age_group in AGE_GROUPS
    }

    for segment in segments:

        window_share = activity_distribution[
            segment.time_window
        ]

        age_distribution[segment.age_group] += (
            window_share
            * segment.audience_share_within_window
        )

    return age_distribution


def generate_audiences(
    creators: list[Creator],
    accounts: list[CreatorAccount],
) -> tuple[list[AudienceProfile], list[AudienceSegment]]:
    """Generate audience profiles and demographic segments."""

    creator_lookup = {
        creator.creator_id: creator
        for creator in creators
    }

    profiles = []
    all_segments = []

    for account in accounts:

        creator = creator_lookup[account.creator_id]

        activity = generate_activity_distribution(creator)

        segments = generate_audience_segments(
            account=account,
            creator=creator,
        )

        age_distribution = calculate_overall_age_distribution(
            segments=segments,
            activity_distribution=activity,
        )

        profile = AudienceProfile(
            account_id=account.account_id,
            snapshot_date=REFERENCE_DATE,
            age_distribution=age_distribution,
            geographic_distribution=generate_geographic_distribution(),
            activity_distribution=activity,
            audience_interests=generate_audience_interests(creator),
            audience_behaviors=generate_audience_behaviors(creator),
        )

        profiles.append(profile)
        all_segments.extend(segments)

    return profiles, all_segments