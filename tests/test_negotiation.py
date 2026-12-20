import json

from decimal import Decimal
from unittest.mock import MagicMock

import pytest


ENDPOINT = "/api/v1/negotiations"


def brand(intent, rate=None, changes=None):

    return MagicMock(
        output_text=json.dumps({
            "intent": intent,
            "proposed_rate": rate,
            "currency": "USD" if rate is not None else None,
            "terms_changed": bool(changes),
            "changed_terms": changes or [],
            "reasoning": "Mock brand interpretation.",
        })
    )


def creator(action, message, rate=None):

    return MagicMock(
        output_text=json.dumps({
            "action": action,
            "message": message,
            "proposed_rate": rate,
            "currency": "USD" if rate is not None else None,
            "reasoning": "Mock creator decision.",
        })
    )


@pytest.fixture
def conversation(client, mock_llm):

    mock_llm.side_effect = [
        creator(
            "counteroffer",
            "My standard rate is $325.",
            325,
        )
    ]

    response = client.post(
        ENDPOINT,
        json={
            "campaign_id": "CMP011",
            "account_id": "ACC068",
        },
    )

    assert response.status_code == 201

    return response.json()


def test_start_negotiation(conversation):

    assert conversation["creator_name"] == "James Ferrell"
    assert conversation["status"] == "negotiating"
    assert conversation["counteroffer_count"] == 1
    assert conversation["message_count"] == 2
    assert conversation["is_terminal"] is False


def test_conversation_persistence(client, conversation):

    cid = conversation["conversation_id"]

    response = client.get(f"{ENDPOINT}/{cid}")

    assert response.status_code == 200
    assert response.json() == conversation


def test_counteroffer_and_acceptance(
    client, conversation, mock_llm
):

    cid = conversation["conversation_id"]

    mock_llm.side_effect = [
        brand("counteroffer", 310),
        creator("accept", "I accept $310."),
    ]

    response = client.post(
        f"{ENDPOINT}/{cid}/messages",
        json={"message": "Would $310 work for you?"},
    )

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "accepted"
    assert Decimal(result["agreed_rate"]) == 310
    assert result["is_terminal"] is True


def test_deferred_acceptance(
    client, conversation, mock_llm
):

    cid = conversation["conversation_id"]
    url = f"{ENDPOINT}/{cid}/messages"

    mock_llm.side_effect = [
        brand("defer"),
    ]

    response = client.post(
        url,
        json={"message": "We will get back to you."},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "stalled"

    mock_llm.side_effect = [
        brand("accept"),
        creator("accept", "Happy to confirm the agreement."),
    ]

    response = client.post(
        url,
        json={"message": "We accept your latest rate."},
    )

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "accepted"
    assert Decimal(result["agreed_rate"]) == 325
    assert result["counteroffer_count"] == 1


def test_brand_withdrawal(
    client, conversation, mock_llm
):

    cid = conversation["conversation_id"]

    mock_llm.side_effect = [
        brand("withdraw"),
    ]

    response = client.post(
        f"{ENDPOINT}/{cid}/messages",
        json={"message": "We cancelled the campaign."},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "withdrawn"
    assert response.json()["is_terminal"] is True


def test_terminal_state_protection(
    client, conversation, mock_llm
):

    cid = conversation["conversation_id"]
    url = f"{ENDPOINT}/{cid}/messages"

    mock_llm.side_effect = [
        brand("withdraw"),
    ]

    response = client.post(
        url,
        json={"message": "We cancelled the campaign."},
    )

    assert response.status_code == 200

    before = mock_llm.call_count

    response = client.post(
        url,
        json={"message": "Can we negotiate again?"},
    )

    assert response.status_code == 409
    assert mock_llm.call_count == before


def test_contractual_changes(
    client, conversation, mock_llm
):

    cid = conversation["conversation_id"]

    mock_llm.side_effect = [
        brand(
            "counteroffer",
            325,
            ["Additional Instagram Reel"],
        ),
        creator(
            "question",
            "Could you clarify the additional deliverable?",
        ),
    ]

    response = client.post(
        f"{ENDPOINT}/{cid}/messages",
        json={
            "message": "We can pay $325 for two Reels."
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["pending_terms"]
    assert result["agreed_rate"] is None
    assert result["counteroffer_count"] == 1


def test_below_minimum_acceptance_blocked(
    client, conversation, mock_llm
):

    cid = conversation["conversation_id"]

    mock_llm.side_effect = [
        brand("counteroffer", 200),
        creator("accept", "I accept $200."),
        creator("accept", "I accept $200."),
    ]

    response = client.post(
        f"{ENDPOINT}/{cid}/messages",
        json={"message": "Our final offer is $200."},
    )

    assert response.status_code == 502

    saved = client.get(f"{ENDPOINT}/{cid}").json()

    assert saved == conversation
    assert saved["agreed_rate"] is None


def test_ineligible_creator(client, mock_llm):

    response = client.post(
        ENDPOINT,
        json={
            "campaign_id": "CMP028",
            "account_id": "ACC001",
        },
    )

    assert response.status_code == 422
    mock_llm.assert_not_called()


def test_negotiation_privacy(conversation):

    serialized = json.dumps(conversation)

    for field in [
        "minimum_rate",
        "max_discount",
        "negotiation_profile",
        "reasoning",
    ]:
        assert f'"{field}"' not in serialized


def test_unknown_conversation(client):

    response = client.get(
        f"{ENDPOINT}/CONV-UNKNOWN"
    )

    assert response.status_code == 404


def test_conversation_listing(client, conversation):

    response = client.get(ENDPOINT)

    assert response.status_code == 200

    records = response.json()

    assert len(records) == 1

    assert (
        records[0]["conversation_id"]
        == conversation["conversation_id"]
    )