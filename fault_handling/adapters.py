"""
Adapters
Accept the teams data
Extract relevant fields
Convert field names and values
adapt_input() always returns a list because Team 3 can provide multiple faults in 1 event
"""

from collections.abc import Mapping
from typing import Any

def _as_text(value: Any) -> str | None:
    if value is None:
        return None
    return str(value)
  
#preserve the original input for debugging
def _copy_context(data: Mapping[str, Any]) -> dict:
    return dict(data)

#adapt_input function
def adapt_input(
    data: Mapping[str, Any],
    source: str,
    transmission_result: Mapping[str, Any] | None = None
) -> list[dict]:

    if not isinstance(data, Mapping):
        raise TypeError("input data must be dictionary")
    source = source.upper()

    if source == "TEAM1":
        return adapt_team1(data)
    elif source == "TEAM2":
        return adapt_team2(data)
    elif source == "TEAM3":
        return adapt_team3(data)
    elif source == "TEAM4":
        return adapt_team4(data, transmission_result)
    elif source == "TEAM7":
        return adapt_team7(data)
    else:
        raise ValueError(f"Unknown input source: {source}")

"""
team 1
"""

def adapt_team1(data: Mapping[str, Any]) -> list[dict]:
    """
    Team 1 can return error_code as either a string
    or a list of strings.
    """
    raw_error = data.get("error_code")

    if isinstance(raw_error, list):
        error_text = "; ".join(str(item) for item in raw_error)
    elif raw_error is None:
        error_text = ""
    else:
        error_text = str(raw_error)

    normalized = {
        "source": "TEAM1",
        "station_id": _as_text(data.get("station_id")),
        "device_id": _as_text(data.get("device_id")),
        "sensor_type": data.get("sensor_type"),
        "device_status": data.get("device_status"),
        "validation_status": data.get("validation_status"),
        "error_code": error_text,
        "timestamp": data.get("timestamp"),
        "context": _copy_context(data)
    }
    return [normalized]

"""
team 2
"""

def _get_team2_readings(data: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    """
    Individual sensor readings
    POST response containing a 'data' field
    GET response containing multiple sensor readings
    Overview response containing equipment categories
    """
    #post
    wrapped = data.get("data")
    if isinstance(wrapped, Mapping):
        reading = {
          **data,
          **wrapped
        }
      return [reading]

    #individual sensor
    if "sensor_id" in data and "sensor_status" in data:
        return [data]

    #GET response 
    readings = [
        value for value in data.values()
        if isinstance(value, Mapping)
        and "sensor_status" in value
    ]
    if readings:
        return readings

    #overview response
    equipment = data.get("equipment")
  
    if isinstance(equipment, Mapping):
        readings = []
        for category in equipment.values():
            if not isinstance(category, Mapping):
                continue
            devices = category.get("devices", [])
            if isinstance(devices, list):
                readings.extend(
                    device for device in devices
                    if isinstance(device, Mapping)
                )
        if readings:
            return readings
    return [data]

def adapt_team2(data: Mapping[str, Any]) -> list[dict]:
    """
    Normalize Team 2
    Team 2 uses sensor_id, Team 6 uses device_id
    """
    readings = _get_team2_readings(data)
    normalized_records = []
  
    for reading in readings:
        sensor_status = reading.get("sensor_status")
        if sensor_status is not None:
            sensor_status = str(sensor_status).upper()
        normalized = {
            "source": "TEAM2",
            "station_id": _as_text(reading.get("station_id")),
            "device_id": _as_text(reading.get("sensor_id")),
            "sensor_type": reading.get("sensor_type"),
            "device_status": sensor_status,
            "timestamp": (
                reading.get("sensor_timestamp")
                or reading.get("probe_timestamp")
            ),
            #equipment-specific
            "current_state": reading.get("position_state"),
            "position_percentage": reading.get("position_percentage"),
            "tank_volume": reading.get("tank_volume"),
            "tank_detector": reading.get("tank_detector"),
            "context": _copy_context(reading)
        }
        normalized_records.append(normalized)
    return normalized_records


"""
team 3
"""
def adapt_team3(data: Mapping[str, Any]) -> list[dict]:
    """
    a disposal event can contain multiple faults
    each fault becomes its own record
    """
    faults = data.get("faults", [])

    if faults is None:
        faults = []

    if not isinstance(faults, list):
        raise TypeError("Team 3 faults must be provided as a list")

    normalized_records = []

    for fault in faults:
        if not isinstance(fault, Mapping):
            raise TypeError(
                "Each Team 3 fault must be dictionary-like"
            )
        normalized = {
            "source": "TEAM3",
            "station_id": _as_text(data.get("station_id")),
            "event_id": _as_text(data.get("event_id")),
            "cycle_id": _as_text(data.get("cycle_id")),
            "fault_code": fault.get("fault_code"),
            "stage": fault.get("stage"),
            "timestamp": (
                fault.get("timestamp")
                or data.get("reported_at")
                or data.get("created_at")
            ),
            "retryable": fault.get("retryable", False),
            "message": fault.get("message") or "",
            "context": {
                "event": _copy_context(data),
                "fault_record": _copy_context(fault)
            }
        }
        normalized_records.append(normalized)
    """
    confirm whether Team 6 should also create faults when the faults list is empty
    """
    return normalized_records

"""
team 4
"""
def adapt_team4(
    data: Mapping[str, Any],
    transmission_result: Mapping[str, Any] | None = None
) -> list[dict]:
    """
    team 4s envelope contains the original team 3 event
    """
    records = []
    #extract team 4 envelope
    envelope = data.get("envelope", data)
    if not isinstance(envelope, Mapping):
        raise TypeError("Team 4 envelope must be dictionary-like")
    payload = envelope.get("payload")
  
    #extract team 3 faults inside the payload
    if isinstance(payload, Mapping):
        team3_records = adapt_team3(payload)
        for record in team3_records:
            record["source"] = "TEAM4_PAYLOAD"
            record["request_id"] = _as_text(
                envelope.get("request_id")
            )
            record["context"]["team4_envelope"] = _copy_context(
                envelope
            )
            records.append(record)
          
    # Process the separate send_event() result
    if transmission_result is not None:
        if not isinstance(transmission_result, Mapping):
            raise TypeError(
                "Team 4 transmission result must be dictionary-like"
            )
        http_status = transmission_result.get("http_status")
        error = transmission_result.get("error")
        try:
          status_code = int(http_status) if http_status is not None else None
        except (ValueError, TypeError):
          status_code = None
        #successful HTTP responses are not faults
        failed = (
            error is not None
            or (
                http_status is not None
                and int(http_status) >= 400
            )
        )
        if failed:
            normalized = {
                "source": "TEAM4_TRANSMISSION",
                "station_id": _as_text(envelope.get("station_id")),
                "event_id": _as_text(envelope.get("event_id")),
                "cycle_id": _as_text(envelope.get("cycle_id")),
                "request_id": _as_text(envelope.get("request_id")),
                "http_status": http_status,
                "error_code": error,
                "message": error or f"HTTP error: {http_status}",
                "transmission_response": transmission_result.get(
                    "response"
                ),
                "context": {
                    "envelope": _copy_context(envelope),
                    "transmission_result": _copy_context(
                        transmission_result
                    )
                }
            }
            records.append(normalized)
    return records

"""
team 7
"""

def adapt_team7(data: Mapping[str, Any]) -> list[dict]:
    """
    UploadedRecord contains
    record_id, station_id, record_type, timestamp,
    schema_version, payload, ingestion_status,
    attempt_count, and last_error

    the upload API response may contain
    status, message, record_id, and ingestion_status
    """
    last_error = (
        data.get("last_error")
        or data.get("message")
        or ""
    )
    normalized = {
        "source": "TEAM7",
        "station_id": _as_text(data.get("station_id")),
        "record_id": _as_text(data.get("record_id")),
        "record_type": data.get("record_type"),
        "schema_version": data.get("schema_version"),
        "timestamp": data.get("timestamp"),
        "received_at": data.get("received_at"),
        "ingestion_status": (
            data.get("ingestion_status")
            or data.get("status")
        ),
        "attempt_count": data.get("attempt_count"),
        "error_code": last_error,
        "message": last_error,
        "payload": data.get("payload"),
        "context": _copy_context(data)
    }
    return [normalized]
