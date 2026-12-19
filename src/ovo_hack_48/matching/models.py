from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    computed_field,
    model_validator,
)

from ovo_hack_48.matching.config import MATCHING_WEIGHTS


class EligibilityResult(BaseModel):
    """Eligibility decision for a creator account."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    creator_id: str = Field(min_length=1)
    account_id: str = Field(min_length=1)
    campaign_id: str = Field(min_length=1)

    exclusion_reasons: list[str] = Field(
        default_factory=list
    )

    negotiation_required: bool = False

    available_at_start: bool

    @computed_field
    @property
    def eligible(self) -> bool:
        return not self.exclusion_reasons


class ScoreBreakdown(BaseModel):
    """Individual weighted matching scores."""

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    audience: float = Field(
        ge=0,
        le=MATCHING_WEIGHTS["audience"],
    )

    content: float = Field(
        ge=0,
        le=MATCHING_WEIGHTS["content"],
    )

    performance: float = Field(
        ge=0,
        le=MATCHING_WEIGHTS["performance"],
    )

    commercial: float = Field(
        ge=0,
        le=MATCHING_WEIGHTS["commercial"],
    )

    growth: float = Field(
        ge=0,
        le=MATCHING_WEIGHTS["growth"],
    )

    @computed_field
    @property
    def total_score(self) -> float:
        """Calculate the overall match score."""

        return round(
            self.audience
            + self.content
            + self.performance
            + self.commercial
            + self.growth,
            2,
        )


class CreatorMatch(BaseModel):
    """Complete recommendation for an eligible creator account."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    creator_name: str = Field(min_length=1)

    platform: str = Field(min_length=1)

    eligibility: EligibilityResult

    scores: ScoreBreakdown

    strengths: list[str] = Field(default_factory=list)

    limitations: list[str] = Field(default_factory=list)

    explanation: str | None = None

    @model_validator(mode="after")
    def validate_match(self):

        if not self.eligibility.eligible:
            raise ValueError(
                "Ineligible accounts cannot be recommended"
            )

        return self


class CreatorAssessment(BaseModel):
    """LLM-generated creative compatibility assessment."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    creator_id: str = Field(min_length=1)

    strengths: list[str] = Field(
        min_length=1,
        max_length=3,
    )

    limitations: list[str] = Field(
        max_length=2,
    )

    explanation: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_assessment(self):

        for statements in (
            self.strengths,
            self.limitations,
        ):

            if any(not item.strip() for item in statements):
                raise ValueError("Empty assessment statement")

            normalized = [
                item.strip().lower()
                for item in statements
            ]

            if len(normalized) != len(set(normalized)):
                raise ValueError("Duplicate assessment statements")

        return self


class CampaignAssessment(BaseModel):
    """Batch assessment of shortlisted creators."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    assessments: list[CreatorAssessment] = Field(
        min_length=1,
    )

    @model_validator(mode="after")
    def validate_assessments(self):

        creator_ids = [
            assessment.creator_id
            for assessment in self.assessments
        ]

        if len(creator_ids) != len(set(creator_ids)):
            raise ValueError("Duplicate creator assessments")

        return self