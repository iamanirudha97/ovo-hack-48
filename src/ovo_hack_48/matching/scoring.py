from statistics import mean
from bisect import bisect_left, bisect_right

from ovo_hack_48.generation.models import (
    Brand,
    Campaign,
    Creator,
    CreatorAccount,
)

from ovo_hack_48.matching.config import (
    AUDIENCE_WEIGHTS,
    COMMERCIAL_MAXIMUM_SCORE,
    COMMERCIAL_MINIMUM_SCORE,
    CONTENT_WEIGHTS,
    GROWTH_WEIGHTS,
    MATCHING_WEIGHTS,
    NICHE_RELEVANCE,
    OBJECTIVE_PERFORMANCE_WEIGHTS,
    PERFORMANCE_LOOKBACK_MONTHS,
)

from ovo_hack_48.matching.data_loader import MatchingData


def score_audience(
    data: MatchingData,
    account: CreatorAccount,
    campaign: Campaign,
) -> dict[str, float]:
    """Calculate weighted audience compatibility."""

    profile = data.audience_profiles[
        account.account_id
    ]

    # Audience interest compatibility.

    interest_affinity = mean(
        profile.audience_interests.get(interest, 0.0)
        for interest in campaign.target_interests
    )

    interest_score = (
        interest_affinity
        * AUDIENCE_WEIGHTS["interests"]
    )

    # Joint time-window and age-group compatibility.

    joint_audience_share = 0.0

    for window in campaign.target_time_windows:

        activity_share = profile.activity_distribution[
            window
        ]

        age_share = sum(
            data.audience_segments[
                (
                    account.account_id,
                    window,
                    age_group,
                )
            ].audience_share_within_window
            for age_group in campaign.target_age_groups
        )

        joint_audience_share += (
            activity_share * age_share
        )

    time_demographic_score = (
        joint_audience_share
        * AUDIENCE_WEIGHTS["time_demographics"]
    )

    # Geographic compatibility.

    geographic_share = sum(
        profile.geographic_distribution[geography]
        for geography in campaign.target_geographies
    )

    geography_score = (
        geographic_share
        * AUDIENCE_WEIGHTS["geography"]
    )

    # Audience behavior compatibility.

    target_behaviors = set(
        campaign.target_behaviors
    )

    audience_behaviors = set(
        profile.audience_behaviors
    )

    matched_behaviors = (
        target_behaviors & audience_behaviors
    )

    behavior_alignment = (
        len(matched_behaviors)
        / len(target_behaviors)
    )

    behavior_score = (
        behavior_alignment
        * AUDIENCE_WEIGHTS["behaviors"]
    )

    # Aggregate weighted scores.

    total = (
        interest_score
        + time_demographic_score
        + geography_score
        + behavior_score
    )

    maximum = MATCHING_WEIGHTS["audience"]

    if not 0 <= total <= maximum + 1e-9:
        raise ValueError("Audience score outside valid range")

    return {
        "interests": round(interest_score, 4),
        "time_demographics": round(time_demographic_score, 4),
        "geography": round(geography_score, 4),
        "behaviors": round(behavior_score, 4),
        "total": round(min(total, maximum), 4),
    }



def score_content(
    creator: Creator,
    campaign: Campaign,
    brand: Brand,
) -> dict[str, float]:
    """Calculate niche and creative style compatibility."""

    if campaign.brand_id != brand.brand_id:
        raise ValueError("Campaign-brand relationship mismatch")

    category = brand.category

    # Determine the strongest applicable niche relationship.

    if category == creator.primary_niche:

        relevance = NICHE_RELEVANCE["primary"]

    elif category in creator.secondary_niches:

        relevance = NICHE_RELEVANCE["secondary"]

    elif category in creator.growth_interests:

        relevance = NICHE_RELEVANCE["growth_interest"]

    elif creator.open_to_new_categories:

        relevance = NICHE_RELEVANCE["open_category"]

    else:

        relevance = 0.0

    niche_score = (
        relevance
        * CONTENT_WEIGHTS["niche"]
    )

    # Creative style compatibility.

    requested_styles = set(
        campaign.preferred_content_styles
    )

    creator_styles = set(
        creator.content_styles
    )

    matched_styles = (
        requested_styles & creator_styles
    )

    style_alignment = (
        len(matched_styles)
        / len(requested_styles)
    )

    style_score = (
        style_alignment
        * CONTENT_WEIGHTS["content_style"]
    )

    # Aggregate weighted scores.

    total = niche_score + style_score

    maximum = MATCHING_WEIGHTS["content"]

    if not 0 <= total <= maximum + 1e-9:
        raise ValueError("Content score outside valid range")

    return {
        "niche": round(niche_score, 4),
        "content_style": round(style_score, 4),
        "total": round(min(total, maximum), 4),
    }


def calculate_performance_metrics(
    data: MatchingData,
    account: CreatorAccount,
) -> dict[str, float]:
    """Calculate performance over recent completed months."""

    history = data.performance_by_account[
        account.account_id
    ][:PERFORMANCE_LOOKBACK_MONTHS]

    if len(history) < PERFORMANCE_LOOKBACK_MONTHS:
        raise ValueError(
            f"Insufficient history: {account.account_id}"
        )

    total_interactions = 0
    total_views = 0
    total_posts = 0
    follower_exposure = 0.0

    for record in history:

        total_interactions += (
            record.total_likes
            + record.total_comments
            + record.total_shares
            + record.total_saves
        )

        average_followers = (
            record.followers_start
            + record.followers_end
        ) / 2

        total_views += record.total_views
        total_posts += record.posts_published

        follower_exposure += (
            average_followers * record.posts_published
        )

    if total_posts == 0 or follower_exposure <= 0:
        raise ValueError("Invalid performance exposure")

    starting_followers = history[-1].followers_start
    ending_followers = history[0].followers_end

    return {
        "engagement": total_interactions / follower_exposure,
        "views": total_views / total_posts,
        "follower_growth": (
            ending_followers - starting_followers
        ) / starting_followers,
    }


def calculate_percentile(
    value: float,
    sorted_values: list[float],
) -> float:
    """Calculate normalized percentile with average tied ranks."""

    size = len(sorted_values)

    if size == 0:
        raise ValueError("Empty reference population")

    if size == 1:
        return 0.5

    left = bisect_left(sorted_values, value)
    right = bisect_right(sorted_values, value)

    average_rank = (left + right - 1) / 2

    percentile = average_rank / (size - 1)

    return max(0.0, min(1.0, percentile))


def build_performance_index(
    data: MatchingData,
) -> dict[str, dict[str, float]]:
    """Precompute performance percentiles within each platform."""

    performance_index = {}

    for accounts in data.accounts_by_platform.values():

        raw_metrics = {
            account.account_id: calculate_performance_metrics(
                data,
                account,
            )
            for account in accounts
        }

        metric_names = (
            "engagement",
            "views",
            "follower_growth",
        )

        distributions = {
            metric: sorted(
                values[metric]
                for values in raw_metrics.values()
            )
            for metric in metric_names
        }

        for account_id, metrics in raw_metrics.items():

            performance_index[account_id] = {
                metric: calculate_percentile(
                    metrics[metric],
                    distributions[metric],
                )
                for metric in metric_names
            }

    return performance_index


def score_performance(
    account: CreatorAccount,
    campaign: Campaign,
    performance_index: dict[str, dict[str, float]],
) -> dict[str, float]:
    """Calculate objective-specific historical performance scores."""

    percentiles = performance_index[account.account_id]

    weights = OBJECTIVE_PERFORMANCE_WEIGHTS[
        campaign.objective
    ]

    engagement_score = (
        percentiles["engagement"]
        * weights["engagement"]
    )

    views_score = (
        percentiles["views"]
        * weights["views"]
    )

    growth_score = (
        percentiles["follower_growth"]
        * weights["follower_growth"]
    )

    total = engagement_score + views_score + growth_score

    maximum = MATCHING_WEIGHTS["performance"]

    if not 0 <= total <= maximum + 1e-9:
        raise ValueError("Performance score outside valid range")

    return {
        "engagement": round(engagement_score, 4),
        "views": round(views_score, 4),
        "follower_growth": round(growth_score, 4),
        "total": round(min(total, maximum), 4),
    }



def score_commercial(
    data: MatchingData,
    account: CreatorAccount,
    campaign: Campaign,
) -> dict[str, float]:
    """Calculate commercial compatibility for an eligible account."""

    rate_card = data.rate_cards[
        (account.account_id, campaign.deliverable)
    ]

    budget = campaign.budget_per_creator
    asking_rate = rate_card.asking_rate
    minimum_rate = rate_card.minimum_rate

    if budget < minimum_rate:
        raise ValueError("Budget below creator minimum rate")

    if budget >= asking_rate:
        compatibility = COMMERCIAL_MAXIMUM_SCORE

    else:
        negotiation_position = float(
            (budget - minimum_rate)
            / (asking_rate - minimum_rate)
        )

        compatibility = (
            COMMERCIAL_MINIMUM_SCORE
            + negotiation_position
            * (
                COMMERCIAL_MAXIMUM_SCORE
                - COMMERCIAL_MINIMUM_SCORE
            )
        )

    total = compatibility * MATCHING_WEIGHTS["commercial"]

    return {
        "compatibility": round(compatibility, 4),
        "total": round(total, 4),
    }


def score_growth(
    data: MatchingData,
    creator: Creator,
    account: CreatorAccount,
    brand: Brand,
) -> dict[str, float]:
    """Calculate alignment with creator growth opportunities."""

    profile = data.audience_profiles[account.account_id]

    category = brand.category

    explicit_interest = (
        GROWTH_WEIGHTS["explicit_interest"]
        if category in creator.growth_interests
        else 0.0
    )

    affinity = profile.audience_interests.get(
        category, 0.0
    )

    audience_affinity = (
        affinity * GROWTH_WEIGHTS["audience_affinity"]
    )

    expansion_opportunity = (
        creator.open_to_new_categories
        and category != creator.primary_niche
        and (
            category in creator.secondary_niches
            or category in creator.growth_interests
        )
    )

    category_expansion = (
        GROWTH_WEIGHTS["category_expansion"]
        if expansion_opportunity
        else 0.0
    )

    total = (
        explicit_interest
        + audience_affinity
        + category_expansion
    )

    return {
        "explicit_interest": round(explicit_interest, 4),
        "audience_affinity": round(audience_affinity, 4),
        "category_expansion": round(category_expansion, 4),
        "total": round(total, 4),
    }