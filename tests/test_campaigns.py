from decimal import Decimal


def test_list_campaigns(client):

    response = client.get("/api/v1/campaigns")

    assert response.status_code == 200

    campaigns = response.json()

    assert len(campaigns) == 60
    assert len({c["campaign_id"] for c in campaigns}) == 60


def test_list_brands(client):

    response = client.get("/api/v1/brands")

    assert response.status_code == 200
    assert len(response.json()) == 30


def test_campaign_details(client):

    response = client.get("/api/v1/campaigns/CMP003")

    assert response.status_code == 200

    result = response.json()

    campaign = result["campaign"]
    brand = result["brand"]

    assert campaign["brand_id"] == brand["brand_id"]
    assert brand["name"] == "Lumina Dermatology"
    assert campaign["platform"] == "youtube"
    assert Decimal(campaign["budget_per_creator"]) == 1650


def test_campaign_filters(client):

    filters = {
        "platform": "youtube",
        "category": "skincare",
        "objective": "product_launch",
    }

    response = client.get(
        "/api/v1/campaigns",
        params=filters,
    )

    assert response.status_code == 200

    campaigns = response.json()

    assert campaigns

    assert all(
        all(c[key] == value for key, value in filters.items())
        for c in campaigns
    )


def test_unknown_campaign(client):

    response = client.get("/api/v1/campaigns/CMP999")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"