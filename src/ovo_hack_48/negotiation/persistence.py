import logging
import re

from pathlib import Path
from tempfile import NamedTemporaryFile

from ovo_hack_48.negotiation.models import Conversation


logger = logging.getLogger(__name__)

CONVERSATION_DIR = Path("data/conversations")


def get_conversation_path(
    conversation_id: str,
    directory: Path = CONVERSATION_DIR,
) -> Path:
    """Build a safe conversation file path."""

    if not re.fullmatch(r"[A-Za-z0-9_-]+", conversation_id):
        raise ValueError("Invalid conversation ID")

    return directory / f"{conversation_id}.json"


def save_conversation(
    conversation: Conversation,
    directory: Path = CONVERSATION_DIR,
) -> Path:
    """Validate and atomically save a conversation."""

    path = get_conversation_path(
        conversation.conversation_id,
        directory,
    )

    directory.mkdir(parents=True, exist_ok=True)

    serialized = conversation.model_dump_json(indent=2)

    Conversation.model_validate_json(serialized)

    temporary_path = None

    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=directory,
            suffix=".tmp",
            delete=False,
        ) as temporary:

            temporary_path = Path(temporary.name)
            temporary.write(serialized)

        temporary_path.replace(path)

    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    logger.info(
        "Conversation saved | id=%s | messages=%d | status=%s",
        conversation.conversation_id,
        len(conversation.messages),
        conversation.status.value,
    )

    return path


def load_conversation(
    conversation_id: str,
    directory: Path = CONVERSATION_DIR,
) -> Conversation:
    """Load and validate a previously saved conversation."""

    path = get_conversation_path(
        conversation_id,
        directory,
    )

    if not path.is_file():
        raise FileNotFoundError(
            f"Conversation not found: {conversation_id}"
        )

    conversation = Conversation.model_validate_json(
        path.read_bytes()
    )

    if conversation.conversation_id != conversation_id:
        raise ValueError("Conversation ID mismatch")

    return conversation


def list_conversations(
    directory: Path = CONVERSATION_DIR,
) -> list[str]:
    """List saved conversation IDs, newest modified first."""

    if not directory.exists():
        return []

    files = sorted(
        directory.glob("*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )

    return [path.stem for path in files if path.is_file()]