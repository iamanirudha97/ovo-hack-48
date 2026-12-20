from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict

from ovo_hack_48.api.dependencies import get_matching_data
from ovo_hack_48.generation.models import AudienceProfile
from ovo_hack_48.matching.data_loader import MatchingData
from ovo_hack_48.matching.scoring import (
    calculate_performance_metrics,
)


router = APIRouter(tags=["Creators"])


class PublicRateCard(BaseModel):
    """Brand-visible sponsorship pricing."""

    model_config = ConfigDict(from_attributes=True)

    deliverable: str
    asking_rate: Decimal


class AccountSummary(BaseModel):
    """Platform account preview."""

    model_config = ConfigDict(from_attributes=True)

    account_id: str
    platform: str
    followers: int
    engagement_rate: float


class PerformanceSummary(BaseModel):
    """Recent historical performance metrics."""

    engagement: float
    views: float
    follower_growth: float


class AccountDetails(AccountSummary):
    """Public account information and audience analytics."""

    currency: str
    available_from: date
    rate_cards: list[PublicRateCard]
    audience: AudienceProfile
    performance: PerformanceSummary


class CreatorSummary(BaseModel):
    """Creator information for dashboard cards."""

    creator_id: str
    name: str
    primary_niche: str
    secondary_niches: list[str]
    content_styles: list[str]
    bio: str | None
    accounts: list[AccountSummary]


class CreatorDetails(BaseModel):
    """Complete public creator profile."""

    creator_id: str
    name: str
    country: str
    languages: list[str]
    primary_niche: str
    secondary_niches: list[str]
    content_styles: list[str]
    bio: str | None
    growth_interests: list[str]
    open_to_new_categories: bool
    accounts: list[AccountDetails]


@router.get(
    "/creators",
    response_model=list[CreatorSummary],
)
def list_creators(
    search: str | None = None,
    niche: str | None = None,
    platform: str | None = None,
    content_style: str | None = None,
    data: MatchingData = Depends(get_matching_data),
):
    """Browse creators using optional dashboard filters."""

    results = []

    for creator in data.creators.values():

        accounts = data.accounts_by_creator[
            creator.creator_id
        ]

        if search and search.strip().casefold() not in (
            creator.name.casefold()
        ):
            continue

        if niche is not None:
            if (
                creator.primary_niche != niche
                and niche not in creator.secondary_niches
            ):
                continue

        if platform is not None:
            if not any(
                account.platform == platform
                for account in accounts
            ):
                continue

        if content_style is not None:
            if content_style not in creator.content_styles:
                continue

        results.append(
            CreatorSummary(
                creator_id=creator.creator_id,
                name=creator.name,
                primary_niche=creator.primary_niche,
                secondary_niches=creator.secondary_niches,
                content_styles=creator.content_styles,
                bio=creator.bio,
                accounts=[
                    AccountSummary.model_validate(account)
                    for account in accounts
                ],
            )
        )

    return sorted(
        results,
        key=lambda creator: creator.name.casefold(),
    )


@router.get(
    "/creators/{creator_id}",
    response_model=CreatorDetails,
)
def get_creator(
    creator_id: str,
    data: MatchingData = Depends(get_matching_data),
):
    """Retrieve a creator profile and platform analytics."""

    creator = data.creators.get(creator_id)

    if creator is None:
        raise HTTPException(
            status_code=404,
            detail="Creator not found",
        )

    account_details = []

    for account in data.accounts_by_creator[creator_id]:

        audience = data.audience_profiles[
            account.account_id
        ]

        performance = calculate_performance_metrics(
            data,
            account,
        )

        account_details.append(
            AccountDetails(
                account_id=account.account_id,
                platform=account.platform,
                followers=account.followers,
                engagement_rate=account.engagement_rate,
                currency=account.currency,
                available_from=account.available_from,
                rate_cards=[
                    PublicRateCard.model_validate(card)
                    for card in account.rate_cards
                ],
                audience=audience,
                performance=PerformanceSummary(
                    **performance
                ),
            )
        )

    return CreatorDetails(
        creator_id=creator.creator_id,
        name=creator.name,
        country=creator.country,
        languages=creator.languages,
        primary_niche=creator.primary_niche,
        secondary_niches=creator.secondary_niches,
        content_styles=creator.content_styles,
        bio=creator.bio,
        growth_interests=creator.growth_interests,
        open_to_new_categories=creator.open_to_new_categories,
        accounts=account_details,
    )