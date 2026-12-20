import json

from unittest.mock import MagicMock

import pytest


ENDPOINT = "/api/v1/campaigns/CMP003"


def test_recommendation_ranking(client):

    response = client.get(
        f"{ENDPOINT}/recommendations"
    )

    assert response.status_code == 200

    matches = response.json()["recommendations"]

    assert len(matches) == 5

    scores = [
        match["scores"]["total_score"]
        for match in matches
    ]

    assert scores == sorted(scores, reverse=True)
    assert all(0 <= score <= 100 for score in scores)

    assert matches[0]["creator_name"] == "Allison Hill"
    assert matches[2]["creator_name"] == "Angelica Tucker"
    assert matches[2]["scores"]["total_score"] == 58.43


def test_recommendation_determinism(client):

    first = client.get(f"{ENDPOINT}/recommendations")
    second = client.get(f"{ENDPOINT}/recommendations")

    assert first.status_code == second.status_code == 200
    assert first.json() == second.json()


@pytest.mark.parametrize(
    "top_k, expected",
    [(1, 1), (3, 3), (5, 5), (100, 41)],
)
def test_top_k(client, top_k, expected):

    response = client.get(
        f"{ENDPOINT}/recommendations",
        params={"top_k": top_k},
    )

    assert response.status_code == 200
    assert response.json()["total_recommendations"] == expected


@pytest.mark.parametrize("top_k", [-1, 0, 101])
def test_invalid_top_k(client, top_k):

    response = client.get(
        f"{ENDPOINT}/recommendations",
        params={"top_k": top_k},
    )

    assert response.status_code == 422


def test_all_campaign_recommendations(client, mock_llm):

    campaigns = client.get("/api/v1/campaigns").json()

    total = 0
    negotiations = 0

    for campaign in campaigns:

        campaign_id = campaign["campaign_id"]

        response = client.get(
            f"/api/v1/campaigns/{campaign_id}/recommendations"
        )

        assert response.status_code == 200

        matches = response.json()["recommendations"]

        assert len(matches) == 5

        assert len({
            m["eligibility"]["creator_id"]
            for m in matches
        }) == 5

        for match in matches:

            eligibility = match["eligibility"]

            assert eligibility["eligible"]
            assert eligibility["campaign_id"] == campaign_id

            total += 1
            negotiations += int(
                eligibility["negotiation_required"]
            )

    assert total == 300
    assert negotiations == 19

    mock_llm.assert_not_called()


def test_ai_assessment_preserves_ranking(client, mock_llm):

    original = client.get(
        f"{ENDPOINT}/recommendations"
    ).json()["recommendations"]

    payload = {
        "assessments": [
            {
                "creator_id": match["eligibility"]["creator_id"],
                "strengths": ["Relevant audience"],
                "limitations": [],
                "explanation": (
                    "Creative assessment for "
                    + match["creator_name"]
                ),
            }
            for match in reversed(original)
        ]
    }

    mock_llm.side_effect = None

    mock_llm.return_value = MagicMock(
        output_text=json.dumps(payload)
    )

    response = client.post(
        f"{ENDPOINT}/assessments"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["assessment_status"] == "completed"

    for before, after in zip(
        original,
        result["recommendations"],
        strict=True,
    ):

        assert before["scores"] == after["scores"]
        assert before["eligibility"] == after["eligibility"]
        assert before["creator_name"] in after["explanation"]

    mock_llm.assert_called_once()


def test_ai_assessment_fallback(client, mock_llm):

    mock_llm.side_effect = None

    mock_llm.return_value = MagicMock(
        output_text="Invalid JSON"
    )

    response = client.post(
        f"{ENDPOINT}/assessments"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["assessment_status"] == "fallback"
    assert result["total_recommendations"] == 5
    assert mock_llm.call_count == 2