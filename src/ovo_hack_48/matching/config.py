# Maximum recommendation score.

MAX_MATCH_SCORE = 100


# Primary matching weights.

MATCHING_WEIGHTS = {
    "audience": 35,
    "content": 25,
    "performance": 20,
    "commercial": 10,
    "growth": 10,
}


# Audience compatibility weights.

AUDIENCE_WEIGHTS = {
    "interests": 12,
    "time_demographics": 10,
    "geography": 7,
    "behaviors": 6,
}


# Content compatibility weights.

CONTENT_WEIGHTS = {
    "niche": 15,
    "content_style": 10,
}


# Niche relevance coefficients.

NICHE_RELEVANCE = {
    "primary": 1.00,
    "secondary": 0.80,
    "growth_interest": 0.50,
    "open_category": 0.20,
}


# Number of recent completed months used for performance analysis.

PERFORMANCE_LOOKBACK_MONTHS = 3


# Default performance weights.

PERFORMANCE_WEIGHTS = {
    "engagement": 8,
    "views": 7,
    "follower_growth": 5,
}


# Campaign objective-specific performance weights.
# Each objective distributes the same 20 performance points.

OBJECTIVE_PERFORMANCE_WEIGHTS = {
    "brand_awareness": {
        "engagement": 5,
        "views": 11,
        "follower_growth": 4,
    },
    "product_launch": {
        "engagement": 7,
        "views": 9,
        "follower_growth": 4,
    },
    "engagement": {
        "engagement": 12,
        "views": 5,
        "follower_growth": 3,
    },
    "conversions": {
        "engagement": 10,
        "views": 6,
        "follower_growth": 4,
    },
    "website_traffic": {
        "engagement": 9,
        "views": 7,
        "follower_growth": 4,
    },
}


# Creator growth opportunity weights.

GROWTH_WEIGHTS = {
    "explicit_interest": 5,
    "audience_affinity": 3,
    "category_expansion": 2,
}


# Commercial compatibility.
# Eligible offers at the minimum authorized rate receive
# partial credit. Offers meeting the asking rate receive full credit.

COMMERCIAL_MINIMUM_SCORE = 0.50
COMMERCIAL_MAXIMUM_SCORE = 1.00


# Default number of creator recommendations.

DEFAULT_TOP_K = 5