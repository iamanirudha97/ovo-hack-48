import json
import logging
from concurrent.futures import ThreadPoolExecutor

from pydantic import TypeAdapter, ValidationError

from ovo_hack_48.generation.config import (
    BRAND_GENERATION_BATCH_SIZE,
    MARKET_SEGMENTS,
    NICHES,
    NUM_BRANDS,
)
from ovo_hack_48.generation.distributions import rng
from ovo_hack_48.generation.models import Brand
from ovo_hack_48.llm import generate_response
from ovo_hack_48.prompt_loader import load_prompt


logger = logging.getLogger(__name__)

brand_adapter = TypeAdapter(list[Brand])


def generate_brand_specifications() -> list[dict[str, str]]:
    """Generate brand specifications with coverage across all niches."""

    if NUM_BRANDS < len(NICHES):
        raise ValueError("Insufficient brands for niche coverage")

    categories = list(NICHES)

    remaining = NUM_BRANDS - len(categories)

    categories.extend(
        rng.choice(
            NICHES,
            size=remaining,
            replace=True,
        ).tolist()
    )

    rng.shuffle(categories)

    specifications = []

    for index, category in enumerate(categories, start=1):

        specifications.append(
            {
                "brand_id": f"BR{index:03d}",
                "category": category,
                "market_segment": str(
                    rng.choice(MARKET_SEGMENTS)
                ),
            }
        )

    return specifications


def generate_brand_batch(
    specifications: list[dict[str, str]],
) -> list[Brand]:
    """Generate and validate a batch of fictional brands."""

    template = load_prompt("generate_brands.txt")

    instructions = template.replace(
        "{schema}",
        json.dumps(Brand.model_json_schema(), indent=2),
    )

    message = json.dumps(specifications, indent=2)

    batch_id = specifications[0]["brand_id"]

    for attempt in range(2):

        logger.info(
            "Generating brand batch | start=%s | attempt=%d",
            batch_id,
            attempt + 1,
        )

        response = generate_response(
            instructions=instructions,
            message=message,
        )

        try:
            brands = brand_adapter.validate_json(response)

            if len(brands) != len(specifications):
                raise ValueError("Incorrect number of brands")

            for brand, specification in zip(
                brands,
                specifications,
                strict=True,
            ):

                if brand.brand_id != specification["brand_id"]:
                    raise ValueError("Brand ID mismatch")

                if brand.category != specification["category"]:
                    raise ValueError("Brand category mismatch")

                if (
                    brand.market_segment
                    != specification["market_segment"]
                ):
                    raise ValueError("Market segment mismatch")

            names = {
                brand.name.casefold()
                for brand in brands
            }

            if len(names) != len(brands):
                raise ValueError("Duplicate brand names in batch")

            logger.info(
                "Brand batch validated | start=%s | count=%d",
                batch_id,
                len(brands),
            )

            return brands

        except (ValidationError, ValueError) as error:

            if attempt == 1:
                logger.error(
                    "Brand batch validation failed | start=%s",
                    batch_id,
                )
                raise

            logger.warning(
                "Invalid brand batch | start=%s | retrying | error=%s",
                batch_id,
                error,
            )

            instructions += (
                "\nThe previous response failed validation. "
                "Return only a valid JSON array. Preserve all "
                "specifications exactly and use unique brand names."
            )

    raise RuntimeError("Brand generation failed")


def generate_brands(max_workers: int = 3) -> list[Brand]:
    """Generate all brands using bounded concurrent requests."""

    specifications = generate_brand_specifications()

    batches = [
        specifications[index:index + BRAND_GENERATION_BATCH_SIZE]
        for index in range(
            0,
            len(specifications),
            BRAND_GENERATION_BATCH_SIZE,
        )
    ]

    logger.info(
        "Starting brand generation | brands=%d | batches=%d | workers=%d",
        len(specifications),
        len(batches),
        max_workers,
    )

    brands = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:

        results = executor.map(
            generate_brand_batch,
            batches,
        )

        for batch in results:
            brands.extend(batch)

    brand_ids = {
        brand.brand_id
        for brand in brands
    }

    brand_names = {
        brand.name.casefold()
        for brand in brands
    }

    if len(brands) != NUM_BRANDS:
        raise ValueError("Incorrect total brand count")

    if len(brand_ids) != NUM_BRANDS:
        raise ValueError("Duplicate brand IDs")

    if len(brand_names) != NUM_BRANDS:
        raise ValueError("Duplicate brand names across batches")

    if {brand.category for brand in brands} != set(NICHES):
        raise ValueError("Incomplete niche coverage")

    logger.info(
        "Brand generation completed | count=%d",
        len(brands),
    )

    return brands