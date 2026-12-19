from ovo_hack_48.generation.models import (
    Brand,
    Campaign,
    Creator,
    CreatorAccount,
)

from ovo_hack_48.matching.data_loader import MatchingData
from ovo_hack_48.matching.models import EligibilityResult


def evaluate_eligibility(
    creator: Creator,
    account: CreatorAccount,
    campaign: Campaign,
    brand: Brand,
) -> EligibilityResult:
    """Evaluate hard eligibility constraints for one creator account."""

    if account.creator_id != creator.creator_id:
        raise ValueError("Creator-account relationship mismatch")

    if campaign.brand_id != brand.brand_id:
        raise ValueError("Campaign-brand relationship mismatch")

    if campaign.compensation_model != "flat_fee":
        raise ValueError("Only flat-fee campaigns are supported")

    exclusion_reasons = []

    negotiation_required = False

    available_at_start = (
        account.available_from <= campaign.start_date
    )

    # Platform compatibility.

    if account.platform != campaign.platform:

        exclusion_reasons.append(
            "Required platform unavailable"
        )

    # Deliverable compatibility.

    rate_card = next(
        (
            card
            for card in account.rate_cards
            if card.deliverable == campaign.deliverable
        ),
        None,
    )

    if rate_card is None:

        exclusion_reasons.append(
            "Required deliverable unavailable"
        )

    # Creator category restrictions.

    category = brand.category

    if category in creator.excluded_categories:

        exclusion_reasons.append(
            "Brand category explicitly excluded by creator"
        )

    else:

        familiar_category = (
            category == creator.primary_niche
            or category in creator.secondary_niches
        )

        growth_interest = (
            category in creator.growth_interests
        )

        if (
            not familiar_category
            and not growth_interest
            and not creator.open_to_new_categories
        ):

            exclusion_reasons.append(
                "Creator is closed to unrelated categories"
            )

    # Campaign availability.

    if account.available_from > campaign.end_date:

        exclusion_reasons.append(
            "Creator unavailable during campaign"
        )

    # Commercial compatibility.

    if account.currency != campaign.currency:

        exclusion_reasons.append(
            "Currency mismatch"
        )

    elif rate_card is not None:

        budget = campaign.budget_per_creator

        if budget < rate_card.minimum_rate:

            exclusion_reasons.append(
                "Campaign budget below creator minimum rate"
            )

        elif budget < rate_card.asking_rate:

            negotiation_required = True

    return EligibilityResult(
        creator_id=creator.creator_id,
        account_id=account.account_id,
        campaign_id=campaign.campaign_id,
        exclusion_reasons=exclusion_reasons,
        negotiation_required=(
            negotiation_required and not exclusion_reasons
        ),
        available_at_start=available_at_start,
    )


def filter_eligible_accounts(
    data: MatchingData,
    campaign: Campaign,
) -> list[EligibilityResult]:
    """Evaluate accounts on the campaign's required platform."""

    brand = data.brands.get(campaign.brand_id)

    if brand is None:
        raise ValueError(
            f"Unknown brand: {campaign.brand_id}"
        )

    candidates = data.accounts_by_platform.get(
        campaign.platform,
        [],
    )

    results = []

    for account in candidates:

        creator = data.creators[account.creator_id]

        result = evaluate_eligibility(
            creator=creator,
            account=account,
            campaign=campaign,
            brand=brand,
        )

        results.append(result)

    return results