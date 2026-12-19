from datetime import date, timedelta

import numpy as np

from ovo_hack_48.generation.config import (
    ENGAGEMENT_NOISE_STD,
    GROWTH_NOISE_STD,
    GROWTH_TRAJECTORIES,
    HISTORY_MONTHS,
    INTERACTION_WEIGHTS,
    PLATFORM_POST_FREQUENCY,
    PLATFORM_VIEW_RATIOS,
    REFERENCE_DATE,
    VIEW_NOISE_STD,
)

from ovo_hack_48.generation.distributions import rng

from ovo_hack_48.generation.models import (
    CreatorAccount,
    MonthlyPerformance,
)


def generate_growth_rate() -> float:
    """Select a growth trajectory and baseline monthly growth rate."""

    trajectories = list(GROWTH_TRAJECTORIES.keys())

    probabilities = [
        GROWTH_TRAJECTORIES[name]["probability"]
        for name in trajectories
    ]

    trajectory = str(
        rng.choice(trajectories, p=probabilities)
    )

    parameters = GROWTH_TRAJECTORIES[trajectory]

    return float(
        rng.uniform(
            parameters["min_growth"],
            parameters["max_growth"],
        )
    )


def get_historical_months() -> list[date]:
    """Return completed calendar months in reverse chronological order."""

    months = []

    current_month = REFERENCE_DATE.replace(day=1)

    for _ in range(HISTORY_MONTHS):

        previous_month = (
            current_month - timedelta(days=1)
        ).replace(day=1)

        months.append(previous_month)

        current_month = previous_month

    return months


def generate_account_performance(
    account: CreatorAccount,
) -> list[MonthlyPerformance]:
    """Generate historical performance for one platform account."""

    records = []

    baseline_growth = generate_growth_rate()

    followers_end = account.followers

    min_posts, max_posts = PLATFORM_POST_FREQUENCY[
        account.platform
    ]

    min_views, max_views = PLATFORM_VIEW_RATIOS[
        account.platform
    ]

    baseline_view_ratio = rng.uniform(
        min_views,
        max_views,
    )

    interaction_probabilities = list(
        INTERACTION_WEIGHTS.values()
    )

    for month in get_historical_months():

        growth_rate = rng.normal(
            baseline_growth,
            GROWTH_NOISE_STD,
        )

        growth_rate = float(
            np.clip(growth_rate, -0.20, 0.30)
        )

        followers_start = max(
            1,
            round(followers_end / (1 + growth_rate)),
        )

        average_followers = (
            followers_start + followers_end
        ) / 2

        posts_published = int(
            rng.integers(min_posts, max_posts + 1)
        )

        view_variation = rng.lognormal(
            mean=0,
            sigma=VIEW_NOISE_STD,
        )

        total_views = max(
            1,
            round(
                average_followers
                * posts_published
                * baseline_view_ratio
                * view_variation
            ),
        )

        engagement_variation = rng.lognormal(
            mean=0,
            sigma=ENGAGEMENT_NOISE_STD,
        )

        monthly_engagement = float(
            np.clip(
                account.engagement_rate * engagement_variation,
                0,
                1,
            )
        )

        total_interactions = min(
            total_views,
            round(
                average_followers
                * posts_published
                * monthly_engagement
            ),
        )

        interaction_counts = rng.multinomial(
            total_interactions,
            interaction_probabilities,
        )

        interactions = dict(
            zip(
                INTERACTION_WEIGHTS.keys(),
                interaction_counts.tolist(),
                strict=True,
            )
        )

        records.append(
            MonthlyPerformance(
                account_id=account.account_id,
                month=month,
                followers_start=followers_start,
                followers_end=followers_end,
                posts_published=posts_published,
                total_views=total_views,
                total_likes=interactions["likes"],
                total_comments=interactions["comments"],
                total_shares=interactions["shares"],
                total_saves=interactions["saves"],
            )
        )

        followers_end = followers_start

    return list(reversed(records))


def generate_performance_history(
    accounts: list[CreatorAccount],
) -> list[MonthlyPerformance]:
    """Generate historical performance for all platform accounts."""

    history = []

    for account in accounts:

        records = generate_account_performance(account)

        history.extend(records)

    return history