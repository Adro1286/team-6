import pytest
from datetime import datetime, timezone
from fault_handling.parameters import (
    normalize_id,
    normalize_timestamp,
    extract_parameters
)

def test_normalize_id():
    assert normalize_id(123) == "123"
    assert normalize_id("ABC123") == "ABC123"
    assert normalize_id(None) is None

def test_normalize_timestamp():
    timestamp = "2026-12-09T12:00:00+00:00"
    result = normalize_timestamp(timestamp)
  
    assert isinstance(result, datetime)
    assert result == datetime.fromisoformat(timestamp)

def test_invalid_timestamp():
    result = normalize_timestamp("not-a-date")

    assert isinstance(result, datetime)
    assert result.tzinfo is not None

def test_extract_parameters():
    data = {
        "source": "TEAM1",
        "station_id": 123,
        "device_id": 456,
        "sensor_type": "FLOW",
        "timestamp": "2026-12-09T12:00:00+00:00",
        "error_code": "Invalid flow value",
        "retryable": False,
        "context": {"original_value": -10}
    }

    result = extract_parameters(data)

    assert result["station_id"] == "123"
    assert result["device_id"] == "456"
    assert result["sensor_type"] == "FLOW"
    assert result["error_code"] == "Invalid flow value"
    assert result["retryable"] is False
    assert result["context"]["original_value"] == -10

def test_missing_parameters():
    result = extract_parameters({})

    assert result["station_id"] is None
    assert result["device_id"] is None
    assert result["cycle_id"] is None
    assert result["event_id"] is None
    assert result["retryable"] is False
    assert isinstance(result["timestamp"], datetime)

def test_invalid_input():
    with pytest.raises(TypeError):
        extract_parameters("not a dictionary")

def test_context_is_copied():
    original = {"context": {"error": "test"}}
    result = extract_parameters(original)
    result["context"]["error"] = "changed"

    assert original["context"]["error"] == "test"
