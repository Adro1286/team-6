import pytest
from fault_handling.adapters import adapt_input

"""
team 1
"""
def test_team1_flow_sensor():
    data = {
        "station_id": 123,
        "device_id": 456,
        "sensor_type": "Flow",
        "device_status": "FAULT",
        "validation_status": "invalid",
        "error_code": ["Invalid flow value"],
        "timestamp": "2026-12-01"
    }

    result = adapt_input(data, "TEAM1")

    assert len(result) == 1
    assert result[0]["source"] == "TEAM1"
    assert result[0]["station_id"] == "123"
    assert result[0]["device_id"] == "456"
    assert result[0]["error_code"] == "Invalid flow value"
    assert result[0]["context"] == data

def test_team1_multiple_errors():
    data = {
        "error_code": ["Invalid flow", "Sensor disconnected"]
    }
  
    result = adapt_input(data, "TEAM1")

    assert result[0]["error_code"] == (
        "Invalid flow; Sensor disconnected"
    )

"""
team 2
"""
def test_team2_individual_reading():
    data = {
        "sensor_id": 123,
        "sensor_status": "fault",
        "sensor_type": "Probe",
        "probe_timestamp": "2026-12-09"
    }

    result = adapt_input(data, "TEAM2")

    assert len(result) == 1
    assert result[0]["source"] == "TEAM2"
    assert result[0]["device_id"] == "123"
    assert result[0]["device_status"] == "FAULT"
    assert result[0]["timestamp"] == "2026-12-09"

def test_team2_post_response():
    data = {
        "station_id": 10,
        "data": {
            "sensor_id": 123,
            "sensor_status": "offline",
            "sensor_type": "Probe"
        }
    }
  
    result = adapt_input(data, "TEAM2")

    assert len(result) == 1
    assert result[0]["station_id"] == "10"
    assert result[0]["device_id"] == "123"
    assert result[0]["device_status"] == "OFFLINE"

def test_team2_multiple_readings():
    data = {
        "probe": {
            "sensor_id": 1,
            "sensor_status": "ready"
        },
        "pump": {
            "sensor_id": 2,
            "sensor_status": "busy"
        }
    }

    result = adapt_input(data, "TEAM2")

    assert len(result) == 2
    assert result[0]["device_id"] == "1"
    assert result[1]["device_id"] == "2"


"""
team 3
"""
def test_team3_multiple_faults():
    data = {
        "station_id": 1,
        "event_id": 100,
        "cycle_id": 200,
        "faults": [
            {
                "fault_code": "RFID_READ_FAILED",
                "stage": "IDENTIFIED",
                "retryable": True,
                "message": "RFID failed"
            },
            {
                "fault_code": "TANK_LEVEL_HIGH",
                "stage": "VOLUME_VALIDATED",
                "retryable": False,
                "message": "Tank level too high"
            }
        ]
    }

    result = adapt_input(data, "TEAM3")

    assert len(result) == 2
    assert result[0]["fault_code"] == "RFID_READ_FAILED"
    assert result[1]["fault_code"] == "TANK_LEVEL_HIGH"
    assert result[0]["station_id"] == "1"
    assert result[0]["event_id"] == "100"

def test_team3_empty_faults():
    data = {
        "station_id": 1,
        "event_id": 100,
        "faults": []
    }

    result = adapt_input(data, "TEAM3")

    assert result == []

def test_team3_invalid_fault_list():
    data = {
        "faults": "not a list"
    }

    with pytest.raises(TypeError):
        adapt_input(data, "TEAM3")

"""
team 4
"""
def test_team4_successful_transmission():
    data = {
        "request_id": "REQ123",
        "station_id": 1,
        "event_id": 100,
        "payload": {
            "event_id": 100,
            "faults": [
                {
                    "fault_code": "RFID_READ_FAILED",
                    "message": "RFID failed"
                }
            ]
        }
    }

    transmission = {
        "http_status": 200,
        "response": "Success"
    }

    result = adapt_input(data, "TEAM4", transmission)

    assert len(result) == 1
    assert result[0]["source"] == "TEAM4_PAYLOAD"
    assert result[0]["request_id"] == "REQ123"

def test_team4_http_failure():
    data = {
        "request_id": "REQ001",
        "station_id": 1,
        "event_id": 100
    }

    transmission = {
        "http_status": 500,
        "error": "Server error"
    }

    result = adapt_input(data, "TEAM4", transmission)

    assert len(result) == 1
    assert result[0]["source"] == "TEAM4_TRANSMISSION"
    assert result[0]["http_status"] == 500
    assert result[0]["message"] == "Server error"

def test_team4_connection_failure():
    data = {
        "request_id": "REQ123",
        "station_id": 1,
        "event_id": 100
    }

    transmission = {
        "http_status": None,
        "error": "Connection failed"
    }

    result = adapt_input(data, "TEAM4", transmission)

    assert len(result) == 1
    assert result[0]["source"] == "TEAM4_TRANSMISSION"
    assert result[0]["error_code"] == "Connection failed"

def test_team4_invalid_http_status():
    data = {
        "request_id": "REQ123"
    }

    transmission = {
        "http_status": "invalid",
        "error": None
    }

    result = adapt_input(data, "TEAM4", transmission)

    assert result == []


"""
team 7
"""
def test_team7_failed_ingestion():
    data = {
        "record_id": 123,
        "station_id": 1,
        "record_type": "DisposalEvent",
        "ingestion_status": "failed",
        "attempt_count": 3,
        "last_error": "Upload failed"
    }

    result = adapt_input(data, "TEAM7")

    assert len(result) == 1
    assert result[0]["source"] == "TEAM7"
    assert result[0]["record_id"] == "123"
    assert result[0]["ingestion_status"] == "failed"
    assert result[0]["attempt_count"] == 3
    assert result[0]["error_code"] == "Upload failed"


"""
general
"""
def test_unknown_source():
    with pytest.raises(ValueError):
        adapt_input({}, "TEAM6")


def test_invalid_input():
    with pytest.raises(TypeError):
        adapt_input("not a dictionary", "TEAM1")
