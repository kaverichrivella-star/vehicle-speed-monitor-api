# Vehicle Speed Monitor API

A small Python testing project that models a wheel-speed sensor sending a reading to a simplified ECU decision rule. It is an educational simulation only; it does not connect to or control a real vehicle.

## Speed rule

| Input speed | Result |
| --- | --- |
| `0` km/h | Vehicle Stopped |
| `1` to `100` km/h | Normal Speed |
| Above `100` km/h | Overspeed Warning |

Negative, non-finite, boolean, and non-numeric speeds are rejected. The boundary tests explicitly cover `0`, `1`, `30`, `100`, and `101` km/h.

## Run it

Requires Python 3.10 or newer.

```powershell
python -m pip install -r requirements.txt
python -m pytest -v
python run_tests.py
python app.py
```

The API starts at `http://127.0.0.1:5000`. Readings are held in memory and reset when the app restarts.

## API endpoints

All request bodies use JSON. A reading contains a speed, a sensor ID, the rule result, and a simulated ECU action.

| Method | Endpoint | Purpose | Success |
| --- | --- | --- | --- |
| GET | `/api/readings` | List readings | `200` |
| GET | `/api/readings/1` | Get one reading | `200` |
| POST | `/api/readings` | Create a reading | `201` |
| PUT | `/api/readings/1` | Replace a reading; requires both writable fields | `200` |
| PATCH | `/api/readings/1` | Update only supplied writable fields | `200` |
| DELETE | `/api/readings/1` | Delete a reading | `204` |

Invalid request data returns `400` (malformed or missing fields) or `422` (invalid speed value). An unknown reading returns `404`.

Example POST body:

```json
{
  "speed_kmh": 101,
  "sensor_id": "front-wheel-01"
}
```

Example response (`201 Created`):

```json
{
  "id": 1,
  "speed_kmh": 101,
  "sensor_id": "front-wheel-01",
  "status": "Overspeed Warning",
  "ecu_action": "OVERSPEED_ALERT"
}
```

## Try it in Postman

1. Start the app with `python app.py` and create a Postman request to `http://127.0.0.1:5000/api/readings`.
2. Send `POST` with **Body > raw > JSON** using the example above. Check for status `201`, `status`, and `ecu_action` in the response.
3. Use the returned `id` to try `GET /api/readings/1`, `PUT /api/readings/1`, `PATCH /api/readings/1`, and `DELETE /api/readings/1`.
4. For PUT, send both `speed_kmh` and `sensor_id`; for PATCH, send only the field to change. Check status codes and response JSON after each request.
5. Try `speed_kmh: -1` to verify the API returns `422` with an error response.

The pytest suite uses Flask's test client to assert the same methods, status codes, response bodies, valid cases, invalid cases, and boundaries automatically.