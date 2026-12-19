from datetime import date
from decimal import Decimal
from math import isclose

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ovo_hack_48.models import ReplyIntent

from ovo_hack_48.generation.config import (
    AGE_GROUPS,
    AUDIENCE_BEHAVIORS,
    AUDIENCE_GEOGRAPHY_WEIGHTS,
    CAMPAIGN_OBJECTIVES,
    COMPENSATION_MODELS,
    CONTENT_STYLES,
    CURRENCY,
    DEFAULT_COMPENSATION_MODEL,
    MARKET_SEGMENTS,
    NEGOTIATION_PROFILES,
    NICHES,
    PLATFORM_DELIVERABLES,
    TIME_WINDOWS,
)

class Creator(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    creator_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    country: str = Field(min_length=1)
    languages: list[str] = Field(min_length=1)

    primary_niche: str
    secondary_niches: list[str] = Field(default_factory=list)

    content_styles: list[str] = Field(min_length=1)
    bio: str | None = None

    growth_interests: list[str] = Field(default_factory=list)
    excluded_categories: list[str] = Field(default_factory=list)
    open_to_new_categories: bool

    negotiation_profile: str
    max_discount: Decimal = Field(ge=0, le=1)

    @model_validator(mode="after")
    def validate_creator(self):

        if self.primary_niche not in NICHES:
            raise ValueError("Invalid primary niche")

        if self.primary_niche in self.secondary_niches:
            raise ValueError("Primary niche cannot be a secondary niche")

        categories = (
            self.secondary_niches
            + self.growth_interests
            + self.excluded_categories
        )

        if not set(categories).issubset(NICHES):
            raise ValueError("Unsupported creator category")

        if not set(self.content_styles).issubset(CONTENT_STYLES):
            raise ValueError("Unsupported content style")

        if set(self.growth_interests) & set(self.excluded_categories):
            raise ValueError("Growth and excluded categories overlap")

        if self.negotiation_profile not in NEGOTIATION_PROFILES:
            raise ValueError("Invalid negotiation profile")

        profile = NEGOTIATION_PROFILES[self.negotiation_profile]

        minimum = Decimal(str(profile["min_discount"]))
        maximum = Decimal(str(profile["max_discount"]))

        if not minimum <= self.max_discount <= maximum:
            raise ValueError("Discount outside negotiation profile")

        return self


class RateCard(BaseModel):
    model_config = ConfigDict(extra="forbid")

    deliverable: str = Field(min_length=1)
    asking_rate: Decimal = Field(gt=0)
    minimum_rate: Decimal = Field(gt=0)

    @model_validator(mode="after")
    def validate_rates(self):

        if self.minimum_rate > self.asking_rate:
            raise ValueError("Minimum rate exceeds asking rate")

        if self.asking_rate % 25 != 0:
            raise ValueError("Asking rate must be a multiple of 25")

        if self.minimum_rate % 5 != 0:
            raise ValueError("Minimum rate must be a multiple of 5")

        return self


class CreatorAccount(BaseModel):
    model_config = ConfigDict(extra="forbid")

    account_id: str = Field(min_length=1)
    creator_id: str = Field(min_length=1)

    platform: str
    followers: int = Field(gt=0)
    engagement_rate: float = Field(ge=0, le=1)

    currency: str = CURRENCY
    available_from: date

    rate_cards: list[RateCard] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_account(self):

        if self.platform not in PLATFORM_DELIVERABLES:
            raise ValueError("Unsupported platform")

        if self.currency != CURRENCY:
            raise ValueError("Unsupported currency")

        supported = PLATFORM_DELIVERABLES[self.platform]

        deliverables = [
            card.deliverable for card in self.rate_cards
        ]

        if len(deliverables) != len(set(deliverables)):
            raise ValueError("Duplicate deliverables")

        if not set(deliverables).issubset(supported):
            raise ValueError("Unsupported platform deliverable")

        return self



class AudienceProfile(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    account_id: str = Field(min_length=1)
    snapshot_date: date

    age_distribution: dict[str, float]
    geographic_distribution: dict[str, float]
    activity_distribution: dict[str, float]

    audience_interests: dict[str, float] = Field(min_length=1)
    audience_behaviors: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_audience(self):

        distributions = {
            "age": (
                self.age_distribution,
                AGE_GROUPS,
            ),
            "geography": (
                self.geographic_distribution,
                AUDIENCE_GEOGRAPHY_WEIGHTS,
            ),
            "activity": (
                self.activity_distribution,
                TIME_WINDOWS,
            ),
        }

        for name, (distribution, expected_keys) in distributions.items():

            if set(distribution) != set(expected_keys):
                raise ValueError(f"Invalid {name} distribution keys")

            if not all(0 <= value <= 1 for value in distribution.values()):
                raise ValueError(f"Invalid {name} proportion")

            if not isclose(sum(distribution.values()), 1.0, abs_tol=1e-6):
                raise ValueError(f"{name} distribution must sum to 1")

        if not set(self.audience_interests).issubset(NICHES):
            raise ValueError("Unsupported audience interest")

        if not all(
            0 <= value <= 1
            for value in self.audience_interests.values()
        ):
            raise ValueError("Invalid audience interest score")

        if not set(self.audience_behaviors).issubset(AUDIENCE_BEHAVIORS):
            raise ValueError("Unsupported audience behavior")

        if len(self.audience_behaviors) != len(set(self.audience_behaviors)):
            raise ValueError("Duplicate audience behaviors")

        return self


class AudienceSegment(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    account_id: str = Field(min_length=1)
    time_window: str
    age_group: str

    audience_share_within_window: float = Field(ge=0, le=1)

    @model_validator(mode="after")
    def validate_segment(self):

        if self.time_window not in TIME_WINDOWS:
            raise ValueError("Unsupported time window")

        if self.age_group not in AGE_GROUPS:
            raise ValueError("Unsupported age group")

        return self


class MonthlyPerformance(BaseModel):
    model_config = ConfigDict(extra="forbid")

    account_id: str = Field(min_length=1)
    month: date

    followers_start: int = Field(gt=0)
    followers_end: int = Field(gt=0)

    posts_published: int = Field(ge=0)

    total_views: int = Field(ge=0)
    total_likes: int = Field(ge=0)
    total_comments: int = Field(ge=0)
    total_shares: int = Field(ge=0)
    total_saves: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_performance(self):

        if self.month.day != 1:
            raise ValueError(
                "Month must represent the first day of the month"
            )

        if self.posts_published == 0 and (
            self.total_views > 0
            or self.total_likes > 0
            or self.total_comments > 0
            or self.total_shares > 0
            or self.total_saves > 0
        ):
            raise ValueError(
                "New-post performance requires published content"
            )

        if self.total_views == 0 and (
            self.total_likes > 0
            or self.total_comments > 0
            or self.total_shares > 0
            or self.total_saves > 0
        ):
            raise ValueError(
                "Interactions cannot exist without views"
            )

        return self


class Brand(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    brand_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    description: str = Field(min_length=1)

    category: str
    market_segment: str

    @model_validator(mode="after")
    def validate_brand(self):

        if self.category not in NICHES:
            raise ValueError("Unsupported brand category")

        if self.market_segment not in MARKET_SEGMENTS:
            raise ValueError("Unsupported market segment")

        return self


class Campaign(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        allow_inf_nan=False,
    )

    campaign_id: str = Field(min_length=1)
    brand_id: str = Field(min_length=1)

    campaign_name: str = Field(min_length=1)
    objective: str

    product_name: str = Field(min_length=1)
    product_description: str = Field(min_length=1)
    product_price: Decimal = Field(gt=0)

    platform: str
    deliverable: str

    budget_per_creator: Decimal = Field(gt=0)
    currency: str = CURRENCY
    compensation_model: str = DEFAULT_COMPENSATION_MODEL

    start_date: date
    end_date: date

    target_age_groups: list[str] = Field(min_length=1)
    target_interests: list[str] = Field(min_length=1)
    target_behaviors: list[str] = Field(min_length=1)
    target_time_windows: list[str] = Field(min_length=1)
    target_geographies: list[str] = Field(min_length=1)

    preferred_content_styles: list[str] = Field(min_length=1)

    creative_brief: str = Field(min_length=1)
    call_to_action: str = Field(min_length=1)
    offer_message: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_campaign(self):

        if self.objective not in CAMPAIGN_OBJECTIVES:
            raise ValueError("Unsupported campaign objective")

        if self.platform not in PLATFORM_DELIVERABLES:
            raise ValueError("Unsupported platform")

        if self.deliverable not in PLATFORM_DELIVERABLES[self.platform]:
            raise ValueError("Unsupported platform deliverable")

        if self.currency != CURRENCY:
            raise ValueError("Unsupported currency")

        if self.compensation_model not in COMPENSATION_MODELS:
            raise ValueError("Unsupported compensation model")

        if self.end_date <= self.start_date:
            raise ValueError("Campaign must end after its start date")

        preferences = {
            "age groups": (
                self.target_age_groups,
                AGE_GROUPS,
            ),
            "interests": (
                self.target_interests,
                NICHES,
            ),
            "behaviors": (
                self.target_behaviors,
                AUDIENCE_BEHAVIORS,
            ),
            "time windows": (
                self.target_time_windows,
                TIME_WINDOWS,
            ),
            "geographies": (
                self.target_geographies,
                AUDIENCE_GEOGRAPHY_WEIGHTS,
            ),
            "content styles": (
                self.preferred_content_styles,
                CONTENT_STYLES,
            ),
        }

        for name, (values, supported) in preferences.items():

            if not set(values).issubset(supported):
                raise ValueError(f"Unsupported {name}")

            if len(values) != len(set(values)):
                raise ValueError(f"Duplicate {name}")

        return self


class CampaignContent(BaseModel):
    """Validate AI-generated campaign content."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    campaign_id: str = Field(min_length=1)
    campaign_name: str = Field(min_length=1)
    product_name: str = Field(min_length=1)
    product_description: str = Field(min_length=1)
    creative_brief: str = Field(min_length=1)
    call_to_action: str = Field(min_length=1)
    offer_message: str = Field(min_length=1)


class SyntheticReply(BaseModel):
    """Synthetic creator reply with expected evaluation labels."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    reply_id: str = Field(min_length=1)
    campaign_id: str = Field(min_length=1)

    message: str = Field(min_length=1)

    expected_intent: ReplyIntent

    expected_proposed_rate: Decimal | None = Field(
        default=None,
        gt=0,
    )

    expected_currency: str | None = None

    @model_validator(mode="after")
    def validate_reply(self):

        if self.expected_intent != ReplyIntent.COUNTEROFFER:

            if self.expected_proposed_rate is not None:
                raise ValueError(
                    "Only counteroffers can contain proposed rates"
                )

        if self.expected_proposed_rate is not None:

            if self.expected_currency != CURRENCY:
                raise ValueError(
                    "Monetary counteroffers require USD currency"
                )

        if (
            self.expected_proposed_rate is None
            and self.expected_currency is not None
        ):
            raise ValueError(
                "Currency requires a proposed rate"
            )

        return self


class ReplyContent(BaseModel):
    """Validate AI-generated creator reply content."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    reply_id: str = Field(min_length=1)
    message: str = Field(min_length=1)