from datetime import date


RANDOM_SEED = 42

REFERENCE_DATE = date(2026, 12, 18)

# Dataset sizes
NUM_CREATORS = 150
NUM_BRANDS = 30
NUM_CAMPAIGNS = 60
NUM_COLLABORATIONS = 300
NUM_REPLIES = 240

HISTORY_MONTHS = 12

# Number of creators by platform count
CREATOR_PLATFORM_DISTRIBUTION = {
    1: 40,
    2: 70,
    3: 40,
}

PLATFORMS = [
    "instagram",
    "youtube",
    "tiktok",
]

NICHES = [
    "fitness",
    "skincare",
    "luxury_fashion",
    "beauty",
    "technology",
    "gaming",
    "travel",
    "food",
    "finance",
    "lifestyle",
    "wellness",
    "home_decor",
]

AGE_GROUPS = [
    "18-24",
    "25-35",
    "36-45",
    "46-55",
    "56+",
]

TIME_WINDOWS = {
    "early_morning": (5, 9),
    "late_morning": (9, 12),
    "afternoon": (12, 17),
    "evening": (17, 21),
    "night": (21, 24),
    "overnight": (0, 5),
}

CAMPAIGN_OBJECTIVES = [
    "brand_awareness",
    "product_launch",
    "engagement",
    "conversions",
    "website_traffic",
]

MARKET_SEGMENTS = [
    "budget",
    "mid_range",
    "premium",
    "luxury",
]

CONTENT_STYLES = [
    "educational",
    "storytelling",
    "product_review",
    "tutorial",
    "day_in_the_life",
    "entertainment",
    "cinematic",
    "unboxing",
    "comparison",
]

AUDIENCE_BEHAVIORS = [
    "early_risers",
    "morning_workouts",
    "daily_wellness",
    "self_care",
    "online_shopping",
    "price_sensitive",
    "premium_shopping",
    "trend_following",
    "sustainable_living",
    "tech_enthusiasts",
    "frequent_travelers",
    "home_improvement",
]

CURRENCY = "USD"
TIMEZONE = "America/New_York"


PLATFORM_DELIVERABLES = {
    "instagram": {
        "story": 0.30,
        "post": 0.75,
        "reel": 1.00,
    },
    "youtube": {
        "short": 0.60,
        "integration": 1.30,
        "dedicated_video": 2.50,
    },
    "tiktok": {
        "video": 0.85,
    },
}

COMPENSATION_MODELS = [
    "flat_fee",
    "affiliate",
    "hybrid",
    "gifted",
]

DEFAULT_COMPENSATION_MODEL = "flat_fee"


# Synthetic retail price ranges in USD.
# Order: budget, mid_range, premium, luxury.

PRODUCT_PRICE_RANGES = {
    "fitness": [
        (10, 30), (30, 80), (80, 200), (200, 800)
    ],
    "skincare": [
        (5, 15), (15, 35), (35, 90), (90, 350)
    ],
    "luxury_fashion": [
        (50, 100), (100, 300), (300, 1000), (1000, 5000)
    ],
    "beauty": [
        (5, 20), (20, 50), (50, 120), (120, 400)
    ],
    "technology": [
        (20, 80), (80, 300), (300, 1000), (1000, 4000)
    ],
    "gaming": [
        (10, 40), (40, 100), (100, 300), (300, 1500)
    ],
    "travel": [
        (50, 150), (150, 500), (500, 1500), (1500, 10000)
    ],
    "food": [
        (2, 10), (10, 25), (25, 75), (75, 300)
    ],
    "finance": [
        (5, 15), (15, 40), (40, 100), (100, 500)
    ],
    "lifestyle": [
        (10, 30), (30, 100), (100, 300), (300, 1500)
    ],
    "wellness": [
        (10, 25), (25, 60), (60, 150), (150, 500)
    ],
    "home_decor": [
        (10, 40), (40, 150), (150, 500), (500, 3000)
    ],
}


# Synthetic creator negotiation preferences.
# Discounts are expressed as proportions of the asking rate.

NEGOTIATION_PROFILES = {
    "firm": {
        "probability": 0.15,
        "min_discount": 0.00,
        "max_discount": 0.00,
    },
    "moderate": {
        "probability": 0.60,
        "min_discount": 0.10,
        "max_discount": 0.20,
    },
    "flexible": {
        "probability": 0.25,
        "min_discount": 0.20,
        "max_discount": 0.30,
    },
}


# Age group order:
# 18-24, 25-35, 36-45, 46-55, 56+

NICHE_AGE_WEIGHTS = {
    "fitness": [0.30, 0.42, 0.18, 0.07, 0.03],
    "skincare": [0.28, 0.40, 0.20, 0.08, 0.04],
    "luxury_fashion": [0.15, 0.35, 0.28, 0.15, 0.07],
    "beauty": [0.40, 0.35, 0.15, 0.07, 0.03],
    "technology": [0.30, 0.38, 0.20, 0.08, 0.04],
    "gaming": [0.52, 0.30, 0.12, 0.04, 0.02],
    "travel": [0.22, 0.38, 0.24, 0.11, 0.05],
    "food": [0.20, 0.35, 0.25, 0.13, 0.07],
    "finance": [0.15, 0.38, 0.27, 0.13, 0.07],
    "lifestyle": [0.30, 0.35, 0.20, 0.10, 0.05],
    "wellness": [0.20, 0.38, 0.25, 0.12, 0.05],
    "home_decor": [0.12, 0.35, 0.30, 0.15, 0.08],
}

# Time window order:
# early_morning, late_morning, afternoon,
# evening, night, overnight

NICHE_ACTIVITY_WEIGHTS = {
    "fitness": [0.32, 0.15, 0.13, 0.25, 0.10, 0.05],
    "skincare": [0.20, 0.15, 0.12, 0.25, 0.23, 0.05],
    "luxury_fashion": [0.08, 0.15, 0.20, 0.30, 0.22, 0.05],
    "beauty": [0.15, 0.15, 0.15, 0.28, 0.22, 0.05],
    "technology": [0.08, 0.14, 0.20, 0.32, 0.20, 0.06],
    "gaming": [0.03, 0.07, 0.15, 0.35, 0.28, 0.12],
    "travel": [0.12, 0.18, 0.20, 0.27, 0.18, 0.05],
    "food": [0.15, 0.20, 0.20, 0.30, 0.10, 0.05],
    "finance": [0.22, 0.20, 0.20, 0.23, 0.10, 0.05],
    "lifestyle": [0.15, 0.15, 0.20, 0.28, 0.17, 0.05],
    "wellness": [0.28, 0.17, 0.15, 0.22, 0.13, 0.05],
    "home_decor": [0.10, 0.15, 0.22, 0.30, 0.18, 0.05],
}


TIME_AGE_MULTIPLIERS = {
    "early_morning": [0.75, 1.35, 1.20, 1.10, 1.00],
    "late_morning": [0.90, 1.10, 1.10, 1.05, 1.00],
    "afternoon": [1.10, 1.00, 1.00, 0.95, 0.90],
    "evening": [1.15, 1.05, 1.00, 0.95, 0.85],
    "night": [1.35, 1.10, 0.85, 0.70, 0.60],
    "overnight": [1.45, 1.05, 0.75, 0.60, 0.50],
}


AUDIENCE_GEOGRAPHY_WEIGHTS = {
    "USA": 0.70,
    "Canada": 0.10,
    "UK": 0.08,
    "Australia": 0.05,
    "Other": 0.07,
}


NICHE_AUDIENCE_BEHAVIORS = {
    "fitness": [
        "early_risers",
        "morning_workouts",
        "daily_wellness",
        "self_care",
    ],
    "skincare": [
        "self_care",
        "daily_wellness",
        "premium_shopping",
        "online_shopping",
    ],
    "luxury_fashion": [
        "premium_shopping",
        "trend_following",
        "frequent_travelers",
    ],
    "beauty": [
        "self_care",
        "trend_following",
        "online_shopping",
    ],
    "technology": [
        "tech_enthusiasts",
        "online_shopping",
        "trend_following",
    ],
    "gaming": [
        "tech_enthusiasts",
        "online_shopping",
        "trend_following",
    ],
    "travel": [
        "frequent_travelers",
        "premium_shopping",
        "sustainable_living",
    ],
    "food": [
        "daily_wellness",
        "price_sensitive",
        "sustainable_living",
    ],
    "finance": [
        "price_sensitive",
        "early_risers",
        "online_shopping",
    ],
    "lifestyle": [
        "trend_following",
        "online_shopping",
        "self_care",
    ],
    "wellness": [
        "early_risers",
        "daily_wellness",
        "self_care",
    ],
    "home_decor": [
        "home_improvement",
        "online_shopping",
        "sustainable_living",
    ],
}


AGE_CONCENTRATION = 60
ACTIVITY_CONCENTRATION = 40
GEOGRAPHY_CONCENTRATION = 80


# Historical performance generation
# Synthetic monthly growth assumptions

GROWTH_TRAJECTORIES = {
    "rapid_growth": {
        "probability": 0.15,
        "min_growth": 0.04,
        "max_growth": 0.10,
    },
    "steady_growth": {
        "probability": 0.40,
        "min_growth": 0.01,
        "max_growth": 0.04,
    },
    "stable": {
        "probability": 0.25,
        "min_growth": -0.005,
        "max_growth": 0.01,
    },
    "declining": {
        "probability": 0.20,
        "min_growth": -0.04,
        "max_growth": -0.005,
    },
}


# Monthly publishing frequency

PLATFORM_POST_FREQUENCY = {
    "instagram": (8, 25),
    "youtube": (2, 12),
    "tiktok": (12, 40),
}


# Expected views per post as a proportion of followers

PLATFORM_VIEW_RATIOS = {
    "instagram": (0.20, 0.80),
    "youtube": (0.15, 0.70),
    "tiktok": (0.30, 1.50),
}


# Distribution of engagement interactions

INTERACTION_WEIGHTS = {
    "likes": 0.80,
    "comments": 0.08,
    "shares": 0.07,
    "saves": 0.05,
}


# Monthly performance variability

GROWTH_NOISE_STD = 0.01
ENGAGEMENT_NOISE_STD = 0.15
VIEW_NOISE_STD = 0.25


# Campaign generation

# Maximum sponsorship budget per creator in USD.
# Synthetic assumptions for testing different budget scenarios.

CAMPAIGN_BUDGET_RANGES = {
    "small": (250, 1000),
    "medium": (1000, 5000),
    "large": (5000, 15000),
    "enterprise": (15000, 30000),
}

CAMPAIGN_BUDGET_WEIGHTS = {
    "small": 0.30,
    "medium": 0.40,
    "large": 0.25,
    "enterprise": 0.05,
}


# Campaign scheduling, expressed in days.

CAMPAIGN_START_DELAY = (3, 45)
CAMPAIGN_DURATION = (7, 30)


# Campaign platform preferences.

CAMPAIGN_PLATFORM_WEIGHTS = {
    "instagram": 0.40,
    "youtube": 0.30,
    "tiktok": 0.30,
}


# Number of audience preferences per campaign.

CAMPAIGN_TARGET_AGE_COUNT = (1, 2)
CAMPAIGN_TARGET_INTEREST_COUNT = (1, 3)
CAMPAIGN_TARGET_BEHAVIOR_COUNT = (1, 3)
CAMPAIGN_TARGET_TIME_WINDOW_COUNT = (1, 2)
CAMPAIGN_TARGET_GEOGRAPHY_COUNT = (1, 2)


# Number of preferred creative styles.

CAMPAIGN_CONTENT_STYLE_COUNT = (1, 2)


# Synthetic dataset generation using Adaption.

BRAND_GENERATION_BATCH_SIZE = 5
CAMPAIGN_GENERATION_BATCH_SIZE = 5