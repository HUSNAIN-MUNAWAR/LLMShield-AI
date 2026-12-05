from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_target_routes_require_authentication() -> None:
    response = TestClient(app).get("/api/targets")
    assert response.status_code == 401


def test_protected_router_accepts_demo_bearer_token() -> None:
    client = TestClient(app)
    token = client.post("/api/auth/demo-login?role=analyst").json()["access_token"]
    response = client.get("/api/targets", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
