import os

from unittest.mock import patch

import pytest

from fastapi.testclient import TestClient


# Allow offline tests without real API credentials.

os.environ.setdefault("ADAPTION_API_KEY", "offline-test-key")
os.environ.setdefault("ADAPTION_MODEL", "qwen3.5-397b")


from ovo_hack_48.api.main import app
from ovo_hack_48.api.routes.negotiation import (
    get_conversation_directory,
)
from ovo_hack_48.llm import client as llm_client


@pytest.fixture(autouse=True)
def mock_llm():
    """Prevent real LLM requests during automated tests."""

    with patch.object(
        llm_client.responses,
        "create",
    ) as mocked:

        mocked.side_effect = AssertionError(
            "Unexpected LLM request during offline testing"
        )

        yield mocked


@pytest.fixture
def client(tmp_path):
    """Provide an isolated FastAPI test client."""

    app.dependency_overrides[get_conversation_directory] = (
        lambda: tmp_path
    )

    try:
        with TestClient(
            app,
            raise_server_exceptions=False,
        ) as test_client:

            yield test_client

    finally:
        app.dependency_overrides.pop(
            get_conversation_directory,
            None,
        )