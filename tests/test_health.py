def test_liveness(client):

    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_readiness(client):

    response = client.get("/readyz")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_readiness_failure(client):

    client.app.state.ready = False

    try:
        response = client.get("/readyz")

        assert response.status_code == 503

        assert (
            response.json()["error"]["code"]
            == "SERVICE_UNAVAILABLE"
        )

        assert client.get("/healthz").status_code == 200

    finally:
        client.app.state.ready = True


def test_openapi_documentation(client):

    response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    assert schema["info"]["version"] == "1.0.0"


def test_api_versioning(client):

    schema = client.get("/openapi.json").json()

    for path in schema["paths"]:

        if path not in {"/healthz", "/readyz"}:
            assert path.startswith("/api/v1/")


def test_unknown_endpoint(client):

    response = client.get("/api/v1/unknown")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"