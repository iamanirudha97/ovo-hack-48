from ovo_hack_48.matching.config import DEFAULT_TOP_K
from ovo_hack_48.matching.data_loader import MatchingData
from ovo_hack_48.matching.eligibility import filter_eligible_accounts
from ovo_hack_48.matching.models import (
    CreatorMatch,
    ScoreBreakdown,
)
from ovo_hack_48.matching.scoring import (
    build_performance_index,
    score_audience,
    score_commercial,
    score_content,
    score_growth,
    score_performance,
)


def recommend_creators(
    data: MatchingData,
    campaign_id: str,
    top_k: int = DEFAULT_TOP_K,
) -> list[CreatorMatch]:
    """Return the highest-ranked eligible creators for a campaign."""

    if campaign_id not in data.campaigns:
        raise ValueError(f"Unknown campaign: {campaign_id}")

    if type(top_k) is not int or top_k <= 0:
        raise ValueError("top_k must be a positive integer")

    campaign = data.campaigns[campaign_id]
    brand = data.brands[campaign.brand_id]

    eligibility_results = filter_eligible_accounts(
        data, campaign
    )

    performance_index = build_performance_index(data)

    recommendations = []

    for result in eligibility_results:

        if not result.eligible:
            continue

        creator = data.creators[result.creator_id]
        account = data.accounts[result.account_id]

        audience = score_audience(
            data, account, campaign
        )

        content = score_content(
            creator, campaign, brand
        )

        performance = score_performance(
            account, campaign, performance_index
        )

        commercial = score_commercial(
            data, account, campaign
        )

        growth = score_growth(
            data, creator, account, brand
        )

        scores = ScoreBreakdown(
            audience=audience["total"],
            content=content["total"],
            performance=performance["total"],
            commercial=commercial["total"],
            growth=growth["total"],
        )

        recommendation = CreatorMatch(
            creator_name=creator.name,
            platform=account.platform,
            eligibility=result,
            scores=scores,
        )

        recommendations.append(recommendation)

    recommendations.sort(
        key=lambda match: (
            -match.scores.total_score,
            match.eligibility.creator_id,
        )
    )

    return recommendations[:top_k]