import pytest

import app as speed_app
from app import app, readings


@pytest.fixture(autouse=True)
def clear_readings():
    readings.clear()
    speed_app.next_reading_id = 1
    app.config["TESTING"] = True


@pytest.fixture
def client():
    return app.test_client()


def test_get_empty_readings(client):
    response = client.get("/api/readings")
    assert response.status_code == 200
    assert response.get_json() == []


def test_post_creates_reading_and_returns_sensor_and_ecu_fields(client):
    response = client.post("/api/readings", json={"speed_kmh": 30})
    assert response.status_code == 201
    assert response.get_json() == {
        "id": 1,
        "speed_kmh": 30,
        "sensor_id": "wheel-speed-01",
        "status": "Normal Speed",
        "ecu_action": "NORMAL_MONITORING",
    }


@pytest.mark.parametrize(
    ("payload", "expected_status"),
    [
        ({"speed_kmh": -1}, 422),
        ({"speed_kmh": "30"}, 400),
        ({"other": 30}, 400),
    ],
)
def test_post_rejects_invalid_readings(client, payload, expected_status):
    response = client.post("/api/readings", json=payload)
    assert response.status_code == expected_status
    assert "error" in response.get_json()


def test_get_one_reading_and_missing_reading(client):
    created = client.post("/api/readings", json={"speed_kmh": 101})
    reading_id = created.get_json()["id"]

    response = client.get(f"/api/readings/{reading_id}")
    assert response.status_code == 200
    assert response.get_json()["status"] == "Overspeed Warning"

    missing = client.get("/api/readings/999")
    assert missing.status_code == 404
    assert missing.get_json() == {"error": "reading not found"}


def test_put_replaces_reading(client):
    created = client.post("/api/readings", json={"speed_kmh": 30})
    reading_id = created.get_json()["id"]

    response = client.put(
        f"/api/readings/{reading_id}",
        json={"speed_kmh": 101, "sensor_id": "rear-wheel-02"},
    )
    assert response.status_code == 200
    assert response.get_json()["speed_kmh"] == 101
    assert response.get_json()["sensor_id"] == "rear-wheel-02"
    assert response.get_json()["ecu_action"] == "OVERSPEED_ALERT"


def test_put_requires_complete_resource(client):
    created = client.post("/api/readings", json={"speed_kmh": 30})
    reading_id = created.get_json()["id"]

    response = client.put(f"/api/readings/{reading_id}", json={"speed_kmh": 40})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_patch_updates_only_given_field(client):
    created = client.post(
        "/api/readings", json={"speed_kmh": 30, "sensor_id": "front-wheel-01"}
    )
    reading_id = created.get_json()["id"]

    response = client.patch(
        f"/api/readings/{reading_id}", json={"speed_kmh": 100}
    )
    assert response.status_code == 200
    assert response.get_json()["speed_kmh"] == 100
    assert response.get_json()["sensor_id"] == "front-wheel-01"


def test_delete_removes_reading(client):
    created = client.post("/api/readings", json={"speed_kmh": 30})
    reading_id = created.get_json()["id"]

    response = client.delete(f"/api/readings/{reading_id}")
    assert response.status_code == 204
    assert response.data == b""
    assert client.get(f"/api/readings/{reading_id}").status_code == 404