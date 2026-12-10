from collections.abc import Mapping
from datetime import datetime, timezone
from typing import Any

def normalize_id(value: Any) -> str | None:
    if value is None:
        return None
    return str(value)

def normalize_timestamp(value: Any) -> datetime:
    if value is None:
        return datetime.now(timezone.utc)
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            timestamp = datetime.fromisoformat(
                value.replace("Z", "+00:00")
            )
            #assume UTC if no timezone provided
            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=timezone.utc)
            return timestamp
        except ValueError:
            return datetime.now(timezone.utc)
    return datetime.now(timezone.utc)

def extract_parameters(data: Mapping[str, Any]) -> dict:
    if not isinstance(data, Mapping):
        raise TypeError("Input data must be dictionary-like")
    return {
        "timestamp": normalize_timestamp(data.get("timestamp")),
        "station_id": normalize_id(data.get("station_id")),
        "device_id": normalize_id(data.get("device_id")),
        "component_type": data.get("component_type"),
        "sensor_type": data.get("sensor_type"),
        "cycle_id": normalize_id(data.get("cycle_id")),
        "event_id": normalize_id(data.get("event_id")),
        "record_id": normalize_id(data.get("record_id")),
        "request_id": normalize_id(data.get("request_id")),
        "stage": data.get("stage"),
        "current_state": data.get("current_state"),
        "error_code": data.get("error_code"),
        "retryable": bool(data.get("retryable", False)),
        #preserve original information for debugging
        "context": dict(data.get("context") or {})
    }
