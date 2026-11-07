def test_minimal_api(client):
    assert client.get("/api/health").json() == {"status": "ok"}
    assert client.get("/docs").status_code == 200
    assert client.get("/api/me").status_code == 404
    assert client.get("/static/app.js").status_code == 404
    assert set(client.get("/openapi.json").json()["paths"]) == {"/api/health"}


def test_allowed_frontend_origin(client):
    response = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_other_origin_not_allowed(client):
    response = client.get("/api/health", headers={"Origin": "https://other.example"})
    assert "access-control-allow-origin" not in response.headers


def test_frontend_can_send_json_and_authorization(client):
    response = client.options(
        "/api/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type, Authorization",
        },
    )
    assert response.status_code == 200
