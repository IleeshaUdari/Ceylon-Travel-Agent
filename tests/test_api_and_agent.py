from pathlib import Path
import sys

from fastapi.testclient import TestClient
import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import main  # noqa: E402
from agent import CeylonTravelAgentService  # noqa: E402
from services import DestinationService, TravelDataService  # noqa: E402


@pytest.fixture()
def isolated_client(tmp_path: Path):
    temp_store = tmp_path / "test_travel_store.json"
    dest_svc = DestinationService(store_path=temp_store)
    data_svc = TravelDataService(store_path=temp_store)
    agent_svc = CeylonTravelAgentService(destination_service=dest_svc, data_service=data_svc)

    orig_dest = main.destination_service
    orig_data = main.data_service
    orig_agent = main.agent_service

    main.destination_service = dest_svc
    main.data_service = data_svc
    main.agent_service = agent_svc

    try:
        yield TestClient(main.app)
    finally:
        main.destination_service = orig_dest
        main.data_service = orig_data
        main.agent_service = orig_agent


def test_health_and_seeded_data(isolated_client: TestClient):
    resp = isolated_client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "healthy"
    assert body["destinations_count"] == 14
    assert body["travelers_count"] == 5
    assert body["train_routes_count"] >= 5


def test_destination_crud_and_filters(isolated_client: TestClient):
    create_payload = {
        "name": "Royal Palace Park",
        "city": "Kandy",
        "province": "Central",
        "category": "Nature",
        "description": "Hillside park overlooking Kandy town.",
        "entry_fee": 200.0,
        "rating": 4,
        "is_unesco": False,
        "tags": ["park", "viewpoint"],
    }
    created = isolated_client.post("/destinations", json=create_payload)
    assert created.status_code == 201
    created_data = created.json()
    dest_id = created_data["id"]
    assert created_data["name"] == "Royal Palace Park"

    # Duplicate name should fail with 409
    dup = isolated_client.post("/destinations", json=create_payload)
    assert dup.status_code == 409

    # Filter by city & max_entry_fee
    filtered = isolated_client.get("/destinations", params={"city": "Kandy", "max_entry_fee": 500})
    assert filtered.status_code == 200
    names = [d["name"] for d in filtered.json()]
    assert "Royal Palace Park" in names
    assert "Temple of Tooth" not in names

    # Update
    upd = isolated_client.put(f"/destinations/{dest_id}", json={"entry_fee": 350.0, "rating": 5})
    assert upd.status_code == 200
    assert upd.json()["entry_fee"] == 350.0
    assert upd.json()["rating"] == 5

    # Delete
    deleted = isolated_client.delete(f"/destinations/{dest_id}")
    assert deleted.status_code == 200
    assert deleted.json()["deleted"] is True

    # Missing after delete -> 404
    missing = isolated_client.get(f"/destinations/{dest_id}")
    assert missing.status_code == 404


def test_traveler_train_and_weather_endpoints(isolated_client: TestClient):
    tr_resp = isolated_client.get("/trains/search", params={"origin": "Colombo", "destination": "Galle"})
    assert tr_resp.status_code == 200
    tr_body = tr_resp.json()
    assert tr_body["available"] is True
    assert tr_body["route"]["train"] == "Ruhunu Kumari"
    assert tr_body["return_fare_LKR"] == 500.0

    no_tr = isolated_client.get("/trains/search", params={"origin": "Negombo", "destination": "Ella"})
    assert no_tr.status_code == 200
    assert no_tr.json()["available"] is False
    assert "bus" in no_tr.json()["message"].lower()

    w_resp = isolated_client.get("/weather/Kandy")
    assert w_resp.status_code == 200
    assert "Kandy" == w_resp.json()["city"]

    new_t = isolated_client.post(
        "/travelers",
        json={
            "name": "Kavinda",
            "home_city": "Colombo",
            "weekend_budget_LKR": 8000,
            "preferred_category": "Heritage",
        },
    )
    assert new_t.status_code == 201
    uid = new_t.json()["user_id"]

    upd_t = isolated_client.put(f"/travelers/{uid}", json={"weekend_budget_LKR": 9500})
    assert upd_t.status_code == 200
    assert upd_t.json()["weekend_budget_LKR"] == 9500.0


def test_agent_synced_with_destination_crud(isolated_client: TestClient):
    # Add a brand new destination in Matara and ensure the agent sees it
    isolated_client.post(
        "/destinations",
        json={
            "name": "Polhena Coral Reef",
            "city": "Matara",
            "province": "Southern",
            "category": "Beach",
            "description": "Calm reef lagoon ideal for snorkeling with sea turtles.",
            "entry_fee": 0.0,
            "rating": 5,
            "is_unesco": False,
            "tags": ["beach", "snorkeling"],
        },
    )

    plan_resp = isolated_client.post(
        "/agent/plan",
        json={
            "user_id": "1",
            "question": "Plan a weekend trip to Matara",
            "thread_id": "test-thread-1",
            "mode": "deterministic",
        },
    )
    assert plan_resp.status_code == 200
    plan = plan_resp.json()
    assert plan["destination"] == "Matara"
    assert plan["within_budget"] is True
    assert "Galu Kumari" in plan["transport"]
    assert plan["cost_breakdown"]["return_transport_LKR"] == 600.0
    assert any(a["name"] == "Polhena Coral Reef" for a in plan["attractions_matched"])
    assert len(plan["tool_trace"]) == 4

    hist = isolated_client.get("/agent/history/test-thread-1")
    assert hist.status_code == 200
    assert len(hist.json()) == 1


def test_agent_openai_mode_without_key_returns_400(isolated_client: TestClient, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    resp = isolated_client.post(
        "/agent/plan",
        json={
            "user_id": "1",
            "question": "Plan a weekend trip for me",
            "thread_id": "t2",
            "mode": "openai",
        },
    )
    assert resp.status_code == 400
