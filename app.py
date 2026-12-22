from flask import Flask, jsonify, request

from speed_checker import check_speed

app = Flask(__name__)
readings: dict[int, dict[str, object]] = {}
next_reading_id = 1


def make_reading(reading_id: int, speed_kmh: float, sensor_id: str) -> dict[str, object]:
    status = check_speed(speed_kmh)
    ecu_action = {
        "Vehicle Stopped": "IDLE",
        "Normal Speed": "NORMAL_MONITORING",
        "Overspeed Warning": "OVERSPEED_ALERT",
    }[status]
    return {
        "id": reading_id,
        "speed_kmh": speed_kmh,
        "sensor_id": sensor_id,
        "status": status,
        "ecu_action": ecu_action,
    }


def read_payload(require_sensor: bool = False) -> tuple[float, str]:
    if not request.is_json:
        raise TypeError("request body must be JSON")
    payload = request.get_json()
    if not isinstance(payload, dict) or "speed_kmh" not in payload:
        raise TypeError("JSON body must include speed_kmh")

    speed_kmh = payload["speed_kmh"]
    check_speed(speed_kmh)
    sensor_id = payload.get("sensor_id")
    if sensor_id is None and not require_sensor:
        sensor_id = "wheel-speed-01"
    if not isinstance(sensor_id, str) or not sensor_id.strip():
        raise TypeError("sensor_id must be a non-empty string")
    return speed_kmh, sensor_id


def error_response(error: Exception):
    status_code = 422 if isinstance(error, ValueError) else 400
    return jsonify({"error": str(error)}), status_code


@app.get("/api/readings")
def get_readings():
    return jsonify(list(readings.values())), 200


@app.get("/api/readings/<int:reading_id>")
def get_reading(reading_id: int):
    reading = readings.get(reading_id)
    if reading is None:
        return jsonify({"error": "reading not found"}), 404
    return jsonify(reading), 200


@app.post("/api/readings")
def create_reading():
    global next_reading_id
    try:
        speed_kmh, sensor_id = read_payload()
    except (TypeError, ValueError) as error:
        return error_response(error)

    reading = make_reading(next_reading_id, speed_kmh, sensor_id)
    readings[next_reading_id] = reading
    next_reading_id += 1
    return jsonify(reading), 201


@app.put("/api/readings/<int:reading_id>")
def replace_reading(reading_id: int):
    if reading_id not in readings:
        return jsonify({"error": "reading not found"}), 404
    try:
        speed_kmh, sensor_id = read_payload(require_sensor=True)
    except (TypeError, ValueError) as error:
        return error_response(error)

    readings[reading_id] = make_reading(reading_id, speed_kmh, sensor_id)
    return jsonify(readings[reading_id]), 200


@app.patch("/api/readings/<int:reading_id>")
def update_reading(reading_id: int):
    reading = readings.get(reading_id)
    if reading is None:
        return jsonify({"error": "reading not found"}), 404
    if not request.is_json:
        return jsonify({"error": "request body must be JSON"}), 400
    payload = request.get_json()
    if not isinstance(payload, dict) or not payload:
        return jsonify({"error": "provide speed_kmh and/or sensor_id"}), 400
    if set(payload) - {"speed_kmh", "sensor_id"}:
        return jsonify({"error": "only speed_kmh and sensor_id can be updated"}), 400

    speed_kmh = payload.get("speed_kmh", reading["speed_kmh"])
    sensor_id = payload.get("sensor_id", reading["sensor_id"])
    try:
        check_speed(speed_kmh)
        if not isinstance(sensor_id, str) or not sensor_id.strip():
            raise TypeError("sensor_id must be a non-empty string")
    except (TypeError, ValueError) as error:
        return error_response(error)

    readings[reading_id] = make_reading(reading_id, speed_kmh, sensor_id)
    return jsonify(readings[reading_id]), 200


@app.delete("/api/readings/<int:reading_id>")
def delete_reading(reading_id: int):
    if readings.pop(reading_id, None) is None:
        return jsonify({"error": "reading not found"}), 404
    return "", 204


if __name__ == "__main__":
    app.run(debug=True)