from pathlib import Path


PROMPT_DIR = Path(__file__).resolve().parent / "prompts"


def load_prompt(filename: str) -> str:
    """Load a prompt template from the prompts directory."""

    prompt_path = PROMPT_DIR / filename

    return prompt_path.read_text(encoding="utf-8")