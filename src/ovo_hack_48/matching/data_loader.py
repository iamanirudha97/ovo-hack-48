import logging

from collections import defaultdict
from pathlib import Path

from pydantic import TypeAdapter

from ovo_hack_48.generation.models import (
    AudienceProfile,
    AudienceSegment,
    Brand,
    Campaign,
    Creator,
    CreatorAccount,
    MonthlyPerformance,
    RateCard,
)


logger = logging.getLogger(__name__)


def load_records(
    path: Path,
    model: type,
) -> list:
    """Load and validate records from a JSON dataset."""

    if not path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {path}"
        )

    records = TypeAdapter(
        list[model]
    ).validate_json(
        path.read_bytes()
    )

    if not records:
        raise ValueError(
            f"Empty dataset: {path}"
        )

    logger.info(
        "Loaded dataset | file=%s | records=%d",
        path.name,
        len(records),
    )

    return records


class MatchingData:
    """In-memory datasets and lookup indexes for creator matching."""

    def __init__(
        self,
        data_dir: Path = Path("data"),
    ):

        creators = load_records(
            data_dir / "creators.json",
            Creator,
        )

        accounts = load_records(
            data_dir / "accounts.json",
            CreatorAccount,
        )

        profiles = load_records(
            data_dir / "audience_profiles.json",
            AudienceProfile,
        )

        segments = load_records(
            data_dir / "audience_segments.json",
            AudienceSegment,
        )

        performance = load_records(
            data_dir / "performance.json",
            MonthlyPerformance,
        )

        brands = load_records(
            data_dir / "brands.json",
            Brand,
        )

        campaigns = load_records(
            data_dir / "campaigns.json",
            Campaign,
        )

        # Primary lookup indexes.

        self.creators: dict[str, Creator] = {
            creator.creator_id: creator
            for creator in creators
        }

        self.accounts: dict[str, CreatorAccount] = {
            account.account_id: account
            for account in accounts
        }

        self.audience_profiles: dict[str, AudienceProfile] = {
            profile.account_id: profile
            for profile in profiles
        }

        self.brands: dict[str, Brand] = {
            brand.brand_id: brand
            for brand in brands
        }

        self.campaigns: dict[str, Campaign] = {
            campaign.campaign_id: campaign
            for campaign in campaigns
        }

        # Prevent duplicate identifiers from being silently overwritten.

        indexes = [
            ("creators", creators, self.creators),
            ("accounts", accounts, self.accounts),
            ("profiles", profiles, self.audience_profiles),
            ("brands", brands, self.brands),
            ("campaigns", campaigns, self.campaigns),
        ]

        for name, records, index in indexes:

            if len(records) != len(index):
                raise ValueError(
                    f"Duplicate identifiers in {name}"
                )

        # Creator and platform account indexes.

        self.accounts_by_creator: dict[
            str, list[CreatorAccount]
        ] = defaultdict(list)

        self.accounts_by_platform: dict[
            str, list[CreatorAccount]
        ] = defaultdict(list)

        # Account-specific sponsorship rate cards.

        self.rate_cards: dict[
            tuple[str, str], RateCard
        ] = {}

        for account in accounts:

            if account.creator_id not in self.creators:
                raise ValueError(
                    f"Unknown creator: {account.creator_id}"
                )

            self.accounts_by_creator[
                account.creator_id
            ].append(account)

            self.accounts_by_platform[
                account.platform
            ].append(account)

            for card in account.rate_cards:

                key = (
                    account.account_id,
                    card.deliverable,
                )

                self.rate_cards[key] = card

        # Time-specific audience demographics.

        self.audience_segments: dict[
            tuple[str, str, str], AudienceSegment
        ] = {}

        for segment in segments:

            key = (
                segment.account_id,
                segment.time_window,
                segment.age_group,
            )

            if key in self.audience_segments:
                raise ValueError(
                    f"Duplicate audience segment: {key}"
                )

            if segment.account_id not in self.accounts:
                raise ValueError(
                    f"Unknown account: {segment.account_id}"
                )

            self.audience_segments[key] = segment

        # Historical performance grouped by account.

        self.performance_by_account: dict[
            str, list[MonthlyPerformance]
        ] = defaultdict(list)

        for record in performance:

            if record.account_id not in self.accounts:
                raise ValueError(
                    f"Unknown account: {record.account_id}"
                )

            self.performance_by_account[
                record.account_id
            ].append(record)

        for records in self.performance_by_account.values():

            records.sort(
                key=lambda record: record.month,
                reverse=True,
            )

        # Campaigns grouped by brand.

        self.campaigns_by_brand: dict[
            str, list[Campaign]
        ] = defaultdict(list)

        for campaign in campaigns:

            if campaign.brand_id not in self.brands:
                raise ValueError(
                    f"Unknown brand: {campaign.brand_id}"
                )

            self.campaigns_by_brand[
                campaign.brand_id
            ].append(campaign)

        if set(self.audience_profiles) != set(self.accounts):
            raise ValueError(
                "Audience profile coverage mismatch"
            )

        if set(self.performance_by_account) != set(self.accounts):
            raise ValueError(
                "Performance coverage mismatch"
            )

        logger.info("Matching data indexes initialized")