from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ovo_hack_48.api.dependencies import get_matching_data
from ovo_hack_48.generation.models import Brand, Campaign
from ovo_hack_48.matching.data_loader import MatchingData
from functools import lru_cache

from ovo_hack_48.matching.engine import recommend_creators

router = APIRouter(tags=["Campaigns"])


class CampaignSummary(BaseModel):
    """Lightweight campaign information for listing."""

    campaign_id: str
    campaign_name: str
    brand_id: str
    brand_name: str
    category: str
    product_name: str
    platform: str
    deliverable: str
    objective: str
    budget_per_creator: Decimal
    currency: str
    start_date: date
    end_date: date
    negotiation_count: int


class CampaignDetails(BaseModel):
    """Complete campaign and associated brand information."""

    campaign: Campaign
    brand: Brand


@lru_cache(maxsize=128)
def get_negotiation_count(
    data: MatchingData,
    campaign_id: str,
) -> int:
    """Count negotiable creators among the top five matches."""

    matches = recommend_creators(
        data=data,
        campaign_id=campaign_id,
        top_k=5,
    )

    return sum(
        match.eligibility.negotiation_required
        for match in matches
    )

@router.get(
    "/brands",
    response_model=list[Brand],
)
def list_brands(
    data: MatchingData = Depends(get_matching_data),
):
    """Retrieve all available brands."""

    return sorted(
        data.brands.values(),
        key=lambda brand: brand.name.casefold(),
    )


@router.get(
    "/campaigns",
    response_model=list[CampaignSummary],
)
def list_campaigns(
    brand_id: str | None = None,
    platform: str | None = None,
    category: str | None = None,
    objective: str | None = None,
    data: MatchingData = Depends(get_matching_data),
):
    """Retrieve campaigns with optional filters."""

    results = []

    for campaign in data.campaigns.values():

        brand = data.brands[campaign.brand_id]

        if brand_id is not None and campaign.brand_id != brand_id:
            continue

        if platform is not None and campaign.platform != platform:
            continue

        if category is not None and brand.category != category:
            continue

        if objective is not None and campaign.objective != objective:
            continue

        results.append(
            CampaignSummary(
                campaign_id=campaign.campaign_id,
                campaign_name=campaign.campaign_name,
                brand_id=brand.brand_id,
                brand_name=brand.name,
                category=brand.category,
                product_name=campaign.product_name,
                platform=campaign.platform,
                deliverable=campaign.deliverable,
                objective=campaign.objective,
                budget_per_creator=campaign.budget_per_creator,
                currency=campaign.currency,
                start_date=campaign.start_date,
                end_date=campaign.end_date,
                negotiation_count=get_negotiation_count(
                    data,
                    campaign.campaign_id,
                ),
            )
        )

    return sorted(
        results,
        key=lambda item: item.campaign_id,
    )


@router.get(
    "/campaigns/{campaign_id}",
    response_model=CampaignDetails,
)
def get_campaign(
    campaign_id: str,
    data: MatchingData = Depends(get_matching_data),
):
    """Retrieve complete campaign details."""

    campaign = data.campaigns.get(campaign_id)

    if campaign is None:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found",
        )

    brand = data.brands[campaign.brand_id]

    return CampaignDetails(
        campaign=campaign,
        brand=brand,
    )