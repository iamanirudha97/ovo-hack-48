import json

from decimal import Decimal
from unittest.mock import MagicMock

import pytest


ENDPOINT = "/api/v1/replies/interpret"


def mock_reply(intent, rate=None):

    return MagicMock(
        output_text=json.dumps({
            "intent": intent,
            "proposed_rate": rate,
            "currency": "USD" if rate is not None else None,
            "reasoning": "Mock reply classification.",
        })
    )


@pytest.mark.parametrize(
    "message, intent, rate",
    [
        ("I accept.", "accept", None),
        ("I cannot participate.", "reject", None),
        ("Can you offer $2500?", "counteroffer", 2500),
        ("What is the deadline?", "question", None),
        (
            "I require creative control.",
            "counteroffer",
            None,
        ),
    ],
)
def test_reply_interpretation(
    client, mock_llm, message, intent, rate
):

    mock_llm.side_effect = None
    mock_llm.return_value = mock_reply(intent, rate)

    response = client.post(
        ENDPOINT,
        json={"message": message},
    )

    assert response.status_code == 200

    result = response.json()

    assert result["intent"] == intent
    assert result["reasoning"]

    if rate is None:
        assert result["proposed_rate"] is None
        assert result["currency"] is None
    else:
        assert Decimal(result["proposed_rate"]) == rate
        assert result["currency"] == "USD"

    mock_llm.assert_called_once()


@pytest.mark.parametrize(
    "message",
    ["", "   ", None, 123, "x" * 5001],
)
def test_invalid_reply(client, mock_llm, message):

    response = client.post(
        ENDPOINT,
        json={"message": message},
    )

    assert response.status_code == 422
    mock_llm.assert_not_called()


def test_reply_validation_retry(client, mock_llm):

    mock_llm.side_effect = [
        MagicMock(output_text="Invalid JSON"),
        mock_reply("accept"),
    ]

    response = client.post(
        ENDPOINT,
        json={"message": "I accept."},
    )

    assert response.status_code == 200
    assert response.json()["intent"] == "accept"
    assert mock_llm.call_count == 2


def test_reply_validation_failure(client, mock_llm):

    mock_llm.side_effect = [
        MagicMock(output_text="Invalid JSON"),
        MagicMock(output_text="Invalid JSON"),
    ]

    response = client.post(
        ENDPOINT,
        json={"message": "I accept."},
    )

    assert response.status_code == 502

    assert (
        response.json()["error"]["code"]
        == "BAD_GATEWAY"
    )

    assert mock_llm.call_count == 2