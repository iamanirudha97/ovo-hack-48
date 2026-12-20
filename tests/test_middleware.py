import json

from unittest.mock import patch
from uuid import UUID


def test_request_id(client):

    response = client.get("/healthz")

    request_id = response.headers["X-Request-ID"]

    assert UUID(request_id).version == 4


def test_unique_request_ids(client):

    identifiers = {
        client.get("/healthz").headers["X-Request-ID"]
        for _ in range(10)
    }

    assert len(identifiers) == 10


def test_error_request_id(client):

    response = client.get("/api/v1/creators/CR999")

    assert response.status_code == 404
    assert "X-Request-ID" in response.headers


def test_structured_logging(client):

    with patch(
        "ovo_hack_48.api.middleware.logger"
    ) as logger:

        response = client.get("/api/v1/campaigns")

        assert response.status_code == 200

        record = json.loads(
            logger.info.call_args.args[0]
        )

        assert record["method"] == "GET"
        assert record["status_code"] == 200
        assert record["duration_ms"] >= 0

        assert (
            record["request_id"]
            == response.headers["X-Request-ID"]
        )


def test_log_privacy(client):

    with patch(
        "ovo_hack_48.api.middleware.logger"
    ) as logger:

        response = client.get(
            "/api/v1/creators",
            params={"search": "CONFIDENTIAL_VALUE"},
        )

        assert response.status_code == 200

        record = logger.info.call_args.args[0]

        assert "CONFIDENTIAL_VALUE" not in record


def test_react_cors(client):

    response = client.get(
        "/healthz",
        headers={
            "Origin": "http://localhost:5173"
        },
    )

    assert (
        response.headers["access-control-allow-origin"]
        == "http://localhost:5173"
    )

    assert "x-request-id" in response.headers[
        "access-control-expose-headers"
    ].lower()


def test_internal_error_sanitization(client):

    with patch(
        "ovo_hack_48.api.routes.matching.recommend_creators",
        side_effect=RuntimeError("PRIVATE_INTERNAL_ERROR"),
    ):

        response = client.get(
            "/api/v1/campaigns/CMP003/recommendations"
        )

        assert response.status_code == 500
        assert "PRIVATE_INTERNAL_ERROR" not in response.text
        assert "X-Request-ID" in response.headers

        assert (
            response.json()["error"]["code"]
            == "INTERNAL_ERROR"
        )