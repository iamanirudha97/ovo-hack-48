import json
import logging

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

from ovo_hack_48.generation.models import Creator
from ovo_hack_48.llm import generate_response
from ovo_hack_48.prompt_loader import load_prompt


logger = logging.getLogger(__name__)

BIO_BATCH_SIZE = 10


class CreatorBio(BaseModel):
    """AI-generated creator biography."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    creator_id: str = Field(min_length=1)
    bio: str = Field(min_length=1)


bio_adapter = TypeAdapter(list[CreatorBio])
creator_adapter = TypeAdapter(list[Creator])


def generate_bio_batch(
    creators: list[Creator],
) -> list[CreatorBio]:
    """Generate one batch of creator biographies."""

    template = load_prompt("generate_bios.txt")

    instructions = template.replace(
        "{schema}",
        json.dumps(
            CreatorBio.model_json_schema(),
            indent=2,
        ),
    )

    fields = {
        "creator_id",
        "name",
        "primary_niche",
        "secondary_niches",
        "content_styles",
        "growth_interests",
    }

    payload = [
        creator.model_dump(
            mode="json",
            include=fields,
        )
        for creator in creators
    ]

    message = json.dumps(payload, indent=2)

    for attempt in range(2):

        response = generate_response(
            instructions=instructions,
            message=message,
        )

        try:
            bios = bio_adapter.validate_json(response)

            if len(bios) != len(creators):
                raise ValueError("Incorrect biography count")

            for creator, bio in zip(
                creators,
                bios,
                strict=True,
            ):

                if creator.creator_id != bio.creator_id:
                    raise ValueError("Creator ID mismatch")

            if len({
                item.bio.casefold()
                for item in bios
            }) != len(bios):
                raise ValueError("Duplicate biographies")

            return bios

        except ValueError:

            if attempt == 1:
                raise

            logger.warning(
                "Invalid biography batch | retrying"
            )

            instructions += (
                "\nReturn valid JSON with exactly one unique "
                "biography per creator. Preserve creator IDs "
                "and input ordering."
            )

    raise RuntimeError("Biography generation failed")


def generate_bios(
    creators: list[Creator],
    max_workers: int = 3,
    data_dir: Path = Path("data"),
) -> list[Creator]:
    """Enrich creator profiles with generated biographies."""

    data_dir.mkdir(parents=True, exist_ok=True)

    sample_path = data_dir / "bios_sample.json"
    checkpoint_path = data_dir / "bios_checkpoint.json"
    output_path = data_dir / "creators.json"

    creator_lookup = {
        creator.creator_id: creator
        for creator in creators
    }

    if len(creator_lookup) != len(creators):
        raise ValueError("Duplicate creator IDs")

    completed = {}

    if output_path.exists():

        saved = creator_adapter.validate_json(
            output_path.read_bytes()
        )

        if len(saved) != len(creators):
            raise ValueError("Saved creator count mismatch")

        for original, existing in zip(
            creators,
            saved,
            strict=True,
        ):

            if (
                original.model_dump(exclude={"bio"})
                != existing.model_dump(exclude={"bio"})
            ):
                raise ValueError(
                    f"Creator mismatch: {original.creator_id}"
                )

            if existing.bio:
                completed[existing.creator_id] = CreatorBio(
                    creator_id=existing.creator_id,
                    bio=existing.bio,
                )

        if len(completed) == len(creators):
            logger.info("Reusing complete creator dataset")
            return saved

    for path in (sample_path, checkpoint_path):

        if not path.exists():
            continue

        saved_bios = bio_adapter.validate_json(
            path.read_bytes()
        )

        for item in saved_bios:

            if item.creator_id not in creator_lookup:
                raise ValueError("Unknown creator ID")

            if (
                item.creator_id in completed
                and completed[item.creator_id] != item
            ):
                raise ValueError(
                    f"Conflicting bio: {item.creator_id}"
                )

            completed[item.creator_id] = item

    pending = [
        creator
        for creator in creators
        if creator.creator_id not in completed
    ]

    batches = [
        pending[index:index + BIO_BATCH_SIZE]
        for index in range(
            0,
            len(pending),
            BIO_BATCH_SIZE,
        )
    ]

    logger.info(
        "Bio generation | total=%d | recovered=%d | "
        "pending=%d | batches=%d",
        len(creators),
        len(completed),
        len(pending),
        len(batches),
    )

    failures = []

    with ThreadPoolExecutor(
        max_workers=max_workers
    ) as executor:

        futures = {
            executor.submit(
                generate_bio_batch,
                batch,
            ): batch[0].creator_id
            for batch in batches
        }

        for future in as_completed(futures):

            batch_id = futures[future]

            try:
                bios = future.result()

            except Exception as error:

                failures.append(batch_id)

                logger.error(
                    "Bio batch failed | start=%s | error=%s",
                    batch_id,
                    error,
                )

                continue

            for item in bios:
                completed[item.creator_id] = item

            temporary_path = checkpoint_path.with_suffix(".tmp")

            temporary_path.write_bytes(
                bio_adapter.dump_json(
                    list(completed.values()),
                    indent=2,
                )
            )

            temporary_path.replace(checkpoint_path)

            logger.info(
                "Bio checkpoint saved | progress=%d/%d",
                len(completed),
                len(creators),
            )

    if failures:
        raise RuntimeError(
            f"Failed bio batches: {failures}. "
            "Rerun generation to resume."
        )

    enriched_creators = [
        Creator.model_validate({
            **creator.model_dump(),
            "bio": completed[creator.creator_id].bio,
        })
        for creator in creators
    ]

    temporary_path = output_path.with_suffix(".tmp")

    temporary_path.write_bytes(
        creator_adapter.dump_json(
            enriched_creators,
            indent=2,
        )
    )

    temporary_path.replace(output_path)

    return enriched_creators