import pytest


def test_creator_population(client):

    response = client.get("/api/v1/creators")

    assert response.status_code == 200

    creators = response.json()

    assert len(creators) == 150
    assert len({c["creator_id"] for c in creators}) == 150
    assert sum(len(c["accounts"]) for c in creators) == 300


def test_creator_profile(client):

    response = client.get("/api/v1/creators/CR001")

    assert response.status_code == 200

    creator = response.json()

    assert creator["name"] == "Tyler Brooks"
    assert creator["primary_niche"] == "fitness"
    assert "skincare" in creator["secondary_niches"]
    assert len(creator["accounts"]) == 2

    for account in creator["accounts"]:

        assert account["followers"] > 0
        assert account["rate_cards"]
        assert account["performance"]["views"] >= 0

        assert (
            account["audience"]["account_id"]
            == account["account_id"]
        )


def test_cross_niche_discovery(client):

    response = client.get(
        "/api/v1/creators",
        params={"niche": "skincare"},
    )

    assert response.status_code == 200

    assert any(
        creator["creator_id"] == "CR001"
        for creator in response.json()
    )


@pytest.mark.parametrize(
    "platform",
    ["youtube", "instagram", "tiktok"],
)
def test_platform_filter(client, platform):

    response = client.get(
        "/api/v1/creators",
        params={"platform": platform},
    )

    assert response.status_code == 200

    creators = response.json()

    assert creators

    assert all(
        any(
            account["platform"] == platform
            for account in creator["accounts"]
        )
        for creator in creators
    )


def test_creator_privacy(client):

    private_fields = {
        "minimum_rate",
        "max_discount",
        "negotiation_profile",
        "excluded_categories",
    }

    for endpoint in [
        "/api/v1/creators",
        "/api/v1/creators/CR001",
    ]:

        response = client.get(endpoint)

        assert response.status_code == 200

        for field in private_fields:
            assert f'"{field}"' not in response.text


def test_unknown_creator(client):

    response = client.get("/api/v1/creators/CR999")

    assert response.status_code == 404