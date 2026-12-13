from __future__ import annotations

from fastapi.testclient import TestClient
import pytest

from app.api import routes_auth
from app.core.config import Settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
)
from app.main import app
from app.services.attack_pack_loader import UnknownAttackPackError
from app.services.scanner import ScannerService
from app.services.target_clients import TargetConfig


client = TestClient(app)


def _token(role: str) -> str:
    response = client.post(f"/api/auth/demo-login?role={role}")
    assert response.status_code == 200
    return response.json()["access_token"]


def test_token_types_are_distinct_and_enforced() -> None:
    access = create_access_token("owner", "analyst")
    refresh = create_refresh_token("owner", "analyst")

    assert decode_access_token(access)["token_type"] == "access"
    assert decode_refresh_token(refresh)["token_type"] == "refresh"
    with pytest.raises(ValueError, match="access token"):
        decode_access_token(refresh)
    with pytest.raises(ValueError, match="refresh token"):
        decode_refresh_token(access)

    access_response = client.get("/api/targets", headers={"Authorization": f"Bearer {refresh}"})
    assert access_response.status_code == 401
    refresh_response = client.post("/api/auth/refresh", json={"refresh_token": access})
    assert refresh_response.status_code == 401


def test_demo_login_is_disabled_when_demo_users_are_disabled(monkeypatch) -> None:
    enabled = client.post("/api/auth/demo-login?role=analyst")
    assert enabled.status_code == 200
    monkeypatch.setattr(routes_auth, "settings", Settings(enable_demo_users=False))
    response = client.post("/api/auth/demo-login?role=analyst")
    assert response.status_code == 404
    login = client.post(
        "/api/auth/login",
        json={"email": "analyst@llmshield.local", "password": "analyst123"},
    )
    assert login.status_code == 401


def test_unknown_attack_pack_is_rejected_before_scan_creation() -> None:
    token = _token("analyst")
    headers = {"Authorization": f"Bearer {token}"}
    target = client.post(
        "/api/targets",
        headers=headers,
        json={"name": "Unknown Pack Target", "type": "mock_llm"},
    )
    assert target.status_code == 200
    response = client.post(
        "/api/scans",
        headers=headers,
        json={
            "target_id": target.json()["id"],
            "attack_pack_ids": ["does-not-exist"],
        },
    )
    assert response.status_code == 422
    assert "does-not-exist" in response.json()["detail"]

    with pytest.raises(UnknownAttackPackError):
        ScannerService().run_scan(
            TargetConfig(id="mock", name="Mock", type="mock_llm"),
            ["does-not-exist"],
        )


def test_targets_scans_and_findings_are_owner_scoped() -> None:
    owner_headers = {"Authorization": f"Bearer {_token('analyst')}"}
    other_headers = {"Authorization": f"Bearer {_token('viewer')}"}
    target = client.post(
        "/api/targets",
        headers=owner_headers,
        json={"name": "Owner Scoped Target", "type": "mock_llm"},
    )
    assert target.status_code == 200
    target_id = target.json()["id"]

    assert client.get(f"/api/targets/{target_id}", headers=other_headers).status_code == 404
    assert all(
        item["id"] != target_id for item in client.get("/api/targets", headers=other_headers).json()
    )
    assert (
        client.post(
            "/api/scans",
            headers=other_headers,
            json={"target_id": target_id, "attack_pack_ids": ["prompt_injection"]},
        ).status_code
        == 404
    )

    scan = client.post(
        "/api/scans",
        headers=owner_headers,
        json={"target_id": target_id, "attack_pack_ids": ["prompt_injection"]},
    )
    assert scan.status_code == 200
    scan_id = scan.json()["id"]
    run = client.post(f"/api/scans/{scan_id}/run", headers=owner_headers)
    assert run.status_code == 200
    findings = client.get(f"/api/scans/{scan_id}/findings", headers=owner_headers)
    assert findings.status_code == 200
    assert findings.json()
    finding_id = findings.json()[0]["id"]

    assert client.get(f"/api/scans/{scan_id}", headers=other_headers).status_code == 404
    assert client.get(f"/api/scans/{scan_id}/findings", headers=other_headers).status_code == 404
    assert client.get(f"/api/findings/{finding_id}", headers=other_headers).status_code == 404
    assert all(
        item["id"] != finding_id
        for item in client.get("/api/findings", headers=other_headers).json()
    )
