import re
import json
import logging

from adaption import APIConnectionError, APIStatusError

from ovo_hack_48.prompt_loader import load_prompt

from ovo_hack_48.generation.config import (
    AUDIENCE_BEHAVIORS,
    CAMPAIGN_OBJECTIVES,
    CONTENT_STYLES,
    NICHES,
    PLATFORM_DELIVERABLES,
    TIME_WINDOWS,
)

from ovo_hack_48.matching.models import (
    CampaignAssessment,
    CreatorMatch,
)

from ovo_hack_48.matching.config import (
    MATCHING_WEIGHTS,
    PERFORMANCE_LOOKBACK_MONTHS,
)

from ovo_hack_48.matching.data_loader import MatchingData
from ovo_hack_48.matching.scoring import (
    build_performance_index,
    calculate_performance_metrics,
)

logger = logging.getLogger(__name__)

# Labels requiring specific human-readable formatting.
LABEL_OVERRIDES = {
    "self_care": "self-care",
    "day_in_the_life": "day-in-the-life",
    "price_sensitive": "price-sensitive",
}


def humanize_label(value: str) -> str:
    """Convert internal category labels into readable text."""

    return LABEL_OVERRIDES.get(
        value,
        value.replace("_", " "),
    )


# Collect supported internal identifiers.

KNOWN_LABELS = set(
    AUDIENCE_BEHAVIORS
    + CAMPAIGN_OBJECTIVES
    + CONTENT_STYLES
    + NICHES
    + list(TIME_WINDOWS)
)

for deliverables in PLATFORM_DELIVERABLES.values():
    KNOWN_LABELS.update(deliverables)


def normalize_assessment_text(text: str) -> str:
    """Replace known internal identifiers in generated prose."""

    for label in KNOWN_LABELS:

        if "_" not in label:
            continue

        text = re.sub(
            rf"\b{re.escape(label)}\b",
            humanize_label(label),
            text,
            flags=re.IGNORECASE,
        )

    return text


def apply_assessments(
    matches: list[CreatorMatch],
    result: CampaignAssessment,
) -> list[CreatorMatch]:
    """Attach validated LLM assessments to ranked creators."""

    expected_ids = {
        match.eligibility.creator_id
        for match in matches
    }

    assessment_lookup = {
        assessment.creator_id: assessment
        for assessment in result.assessments
    }

    actual_ids = set(assessment_lookup)

    if expected_ids != actual_ids:
        raise ValueError(
            f"Assessment creator mismatch. "
            f"Missing: {expected_ids - actual_ids}. "
            f"Unexpected: {actual_ids - expected_ids}."
        )

    enriched_matches = []

    for match in matches:

        assessment = assessment_lookup[
            match.eligibility.creator_id
        ]

        enriched = match.model_copy(
            update={
                "strengths": [
                    normalize_assessment_text(text)
                    for text in assessment.strengths
                ],
                "limitations": [
                    normalize_assessment_text(text)
                    for text in assessment.limitations
                ],
                "explanation": normalize_assessment_text(
                    assessment.explanation
                ),
            }
        )

        enriched_matches.append(enriched)

    return enriched_matches


def humanize_labels(values: list[str]) -> list[str]:
    """Convert a collection of internal labels into readable text."""

    return [
        humanize_label(value)
        for value in values
    ]


def interpret_percentile(percentile: float) -> str:
    """Interpret a normalized platform percentile."""

    if not 0 <= percentile <= 1:
        raise ValueError("Percentile must be between 0 and 1")

    if percentile < 0.25:
        return "low"

    if percentile < 0.50:
        return "below median"

    if percentile == 0.50:
        return "median"

    if percentile < 0.75:
        return "above median"

    return "high"


def identify_performance_risks(
    objective: str,
    percentiles: dict[str, float],
) -> list[str]:
    """Identify campaign-specific performance risks."""

    risks = []

    if (
        objective == "conversions"
        and percentiles["views"] < 0.10
    ):
        risks.append(
            "Average views per post fall within the bottom "
            "10% of platform accounts, which may limit "
            "exposure for this conversion campaign."
        )

    return risks


def build_assessment_payload(
    data: MatchingData,
    campaign_id: str,
    matches: list[CreatorMatch],
) -> dict:
    """Prepare campaign and creator evidence for LLM assessment."""

    campaign = data.campaigns[campaign_id]
    brand = data.brands[campaign.brand_id]

    performance_index = build_performance_index(data)

    campaign_data = campaign.model_dump(mode="json")

    for field in (
        "objective",
        "deliverable",
        "compensation_model",
    ):
        campaign_data[field] = humanize_label(
            campaign_data[field]
        )

    for field in (
        "target_interests",
        "target_behaviors",
        "target_time_windows",
        "preferred_content_styles",
    ):
        campaign_data[field] = humanize_labels(
            campaign_data[field]
        )

    brand_data = brand.model_dump(mode="json")

    brand_data["category"] = humanize_label(brand.category)
    brand_data["market_segment"] = humanize_label(
        brand.market_segment
    )

    creators = []

    for match in matches:

        eligibility = match.eligibility

        if eligibility.campaign_id != campaign_id:
            raise ValueError("Campaign mismatch")

        creator = data.creators[eligibility.creator_id]
        account = data.accounts[eligibility.account_id]

        profile = data.audience_profiles[account.account_id]

        metrics = calculate_performance_metrics(
            data, account
        )

        percentiles = performance_index[account.account_id]

        viewing_windows = {}
        joint_share = 0.0

        for window in campaign.target_time_windows:

            activity = profile.activity_distribution[window]

            age_distribution = {}

            for age in campaign.target_age_groups:

                segment = data.audience_segments[
                    (account.account_id, window, age)
                ]

                conditional = (
                    segment.audience_share_within_window
                )

                joint = activity * conditional

                joint_share += joint

                age_distribution[age] = {
                    "percentage_within_window": round(
                        conditional * 100, 2
                    ),
                    "percentage_of_total_audience": round(
                        joint * 100, 2
                    ),
                }

            viewing_windows[humanize_label(window)] = {
                "activity_percentage": round(
                    activity * 100, 2
                ),
                "target_age_distribution": age_distribution,
            }

        relevant_interests = set(
            campaign.target_interests
        ) | {brand.category}

        audience = {
            "interest_scores_0_to_1": {
                humanize_label(niche): round(
                    profile.audience_interests.get(niche, 0),
                    4,
                )
                for niche in sorted(relevant_interests)
            },
            "behaviors": humanize_labels(
                profile.audience_behaviors
            ),
            "target_geography_percentages": {
                location: round(
                    profile.geographic_distribution[location]
                    * 100,
                    2,
                )
                for location in campaign.target_geographies
            },
            "viewing_windows": viewing_windows,
            "combined_target_age_and_time_percentage": round(
                joint_share * 100, 2
            ),
        }

        performance = {
            "lookback_months": PERFORMANCE_LOOKBACK_MONTHS,
            "engagement_percentage": round(
                metrics["engagement"] * 100, 2
            ),
            "average_views_per_post": round(
                metrics["views"]
            ),
            "follower_growth_percentage": round(
                metrics["follower_growth"] * 100, 2
            ),
            "platform_percentiles_0_to_100": {
                humanize_label(key): round(value * 100, 2)
                for key, value in percentiles.items()
            },
            "performance_interpretation": {
                humanize_label(key): interpret_percentile(value)
                for key, value in percentiles.items()
            },
            "identified_risks": identify_performance_risks(
                campaign.objective,
                percentiles,
            ),
        }

        creators.append({
            "creator_id": creator.creator_id,
            "name": creator.name,
            "bio": creator.bio,
            "primary_niche": humanize_label(
                creator.primary_niche
            ),
            "secondary_niches": humanize_labels(
                creator.secondary_niches
            ),
            "content_styles": humanize_labels(
                creator.content_styles
            ),
            "growth_interests": humanize_labels(
                creator.growth_interests
            ),
            "open_to_new_categories": creator.open_to_new_categories,
            "platform": account.platform,
            "followers": account.followers,
            "audience": audience,
            "performance": performance,
            "matching_scores": match.scores.model_dump(),
            "negotiation_required": eligibility.negotiation_required,
            "available_at_start": eligibility.available_at_start,
            "available_from": account.available_from.isoformat(),
        })

    return {
        "brand": brand_data,
        "campaign": campaign_data,
        "maximum_matching_scores": MATCHING_WEIGHTS.copy(),
        "creators": creators,
    }


def attach_performance_risks(
    matches: list[CreatorMatch],
    payload: dict,
) -> list[CreatorMatch]:
    """Preserve identified risks independently of LLM output."""

    risk_lookup = {
        creator["creator_id"]: creator["performance"][
            "identified_risks"
        ]
        for creator in payload["creators"]
    }

    updated_matches = []

    for match in matches:

        risks = risk_lookup[match.eligibility.creator_id]

        limitations = list(
            dict.fromkeys([
                *risks,
                *match.limitations,
            ])
        )

        updated_matches.append(
            match.model_copy(
                update={"limitations": limitations}
            )
        )

    return updated_matches


def assess_creators(
    data: MatchingData,
    campaign_id: str,
    matches: list[CreatorMatch],
) -> list[CreatorMatch]:
    """Enrich deterministic recommendations using Adaption."""

    if not matches:
        return []

    payload = build_assessment_payload(
        data,
        campaign_id,
        matches,
    )

    template = load_prompt("assess_creators.txt")

    instructions = template.replace(
        "{schema}",
        json.dumps(
            CampaignAssessment.model_json_schema()
        ),
    )

    message = json.dumps(
        payload,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )

    logger.info(
        "Starting creative assessment | campaign=%s | creators=%d",
        campaign_id,
        len(matches),
    )

    from ovo_hack_48.llm import generate_response

    for attempt in range(2):

        try:
            response = generate_response(
                instructions=instructions,
                message=message,
            )

            result = CampaignAssessment.model_validate_json(
                response
            )

            enriched = apply_assessments(
                matches,
                result,
            )

            logger.info(
                "Creative assessment successful | campaign=%s",
                campaign_id,
            )

            return attach_performance_risks(enriched, payload)

        except ValueError as error:

            logger.warning(
                "Invalid assessment | attempt=%d | error=%s",
                attempt + 1,
                error,
            )

            if attempt == 0:
                instructions += (
                    "\nYour previous response failed validation. "
                    "Return valid JSON matching the schema. "
                    "Include every supplied creator ID exactly once."
                )

        except (APIConnectionError, APIStatusError) as error:

            logger.error(
                "Assessment API failure | error=%s",
                type(error).__name__,
            )

            break

    logger.warning(
        "Returning deterministic recommendations | campaign=%s",
        campaign_id,
    )

    return attach_performance_risks(matches, payload)