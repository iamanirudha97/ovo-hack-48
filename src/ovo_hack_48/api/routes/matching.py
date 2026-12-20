from typing import Literal
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from ovo_hack_48.api.dependencies import get_matching_data
from ovo_hack_48.matching.assessment import assess_creators
from ovo_hack_48.matching.config import DEFAULT_TOP_K
from ovo_hack_48.matching.data_loader import MatchingData
from ovo_hack_48.matching.engine import recommend_creators
from ovo_hack_48.matching.models import CreatorMatch


router = APIRouter(tags=["Matching"])

class CreatorRecommendation(CreatorMatch):
    """Creator recommendation with public commercial pricing."""

    asking_rate: Decimal
    currency: str

class RecommendationResponse(BaseModel):
    """Ranked creator recommendations for a campaign."""

    campaign_id: str
    campaign_name: str
    brand_name: str
    total_recommendations: int
    assessment_status: Literal[
        "not_requested",
        "completed",
        "fallback",
        "no_matches",
    ]
    recommendations: list[CreatorRecommendation]


def build_response(
    data: MatchingData,
    campaign_id: str,
    matches: list[CreatorMatch],
    assessment_requested: bool,
) -> RecommendationResponse:
    """Build a consistent API response."""

    campaign = data.campaigns[campaign_id]
    brand = data.brands[campaign.brand_id]

    if not matches:
        status = "no_matches"

    elif not assessment_requested:
        status = "not_requested"

    elif all(match.explanation for match in matches):
        status = "completed"

    else:
        status = "fallback"

    
    recommendations = []
    for match in matches:

        account_id = match.eligibility.account_id

        account = data.accounts[account_id]

        rate_card = data.rate_cards[
            (account_id, campaign.deliverable)
        ]

        recommendations.append(
            CreatorRecommendation(
                **dict(match),
                asking_rate=rate_card.asking_rate,
                currency=account.currency,
            )
        )

    return RecommendationResponse(
        campaign_id=campaign_id,
        campaign_name=campaign.campaign_name,
        brand_name=brand.name,
        total_recommendations=len(matches),
        assessment_status=status,
        recommendations=recommendations,
    )


@router.get(
    "/campaigns/{campaign_id}/recommendations",
    response_model=RecommendationResponse,
)
def get_recommendations(
    campaign_id: str,
    top_k: int = Query(default=DEFAULT_TOP_K, ge=1, le=100),
    data: MatchingData = Depends(get_matching_data),
):
    """Retrieve ranked creator recommendations."""

    if campaign_id not in data.campaigns:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found",
        )

    matches = recommend_creators(
        data=data,
        campaign_id=campaign_id,
        top_k=top_k,
    )

    return build_response(
        data=data,
        campaign_id=campaign_id,
        matches=matches,
        assessment_requested=False,
    )


@router.post(
    "/campaigns/{campaign_id}/assessments",
    response_model=RecommendationResponse,
)
def generate_assessments(
    campaign_id: str,
    top_k: int = Query(default=DEFAULT_TOP_K, ge=1, le=10),
    data: MatchingData = Depends(get_matching_data),
):
    """Generate AI creative assessments for ranked creators."""

    if campaign_id not in data.campaigns:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found",
        )

    matches = recommend_creators(
        data=data,
        campaign_id=campaign_id,
        top_k=top_k,
    )

    enriched_matches = assess_creators(
        data=data,
        campaign_id=campaign_id,
        matches=matches,
    )

    return build_response(
        data=data,
        campaign_id=campaign_id,
        matches=enriched_matches,
        assessment_requested=True,
    )