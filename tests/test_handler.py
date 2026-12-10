import pytest
from fault_handling.handler import handle_input
from fault_handling.models import Fault
from fault_handling.codes import FaultCode

def test_team1_complete_pipeline():
    data = {
        "station_id": 1,
        "device_id": 25,
        "sensor_type": "FLOW",
        "validation_status": "invalid",
        "error_code": ["Invalid flow reading"],
        "timestamp": "2026-12-09T12:00:00+00:00"
    }
    faults = handle_input(data, "TEAM1")

    assert len(faults) == 1
    assert isinstance(faults[0], Fault)
    assert faults[0].fault_code == FaultCode.FLOW_SENSOR_INVALID
    assert faults[0].station_id == "1"
    assert faults[0].device_id == "25"
    assert faults[0].sensor_type == "FLOW"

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

    faults = handle_input(data, "TEAM3")

    assert len(faults) == 2
    assert faults[0].fault_code == FaultCode.RFID_READ_FAILED
    assert faults[1].fault_code == FaultCode.TANK_LEVEL_HIGH
    assert faults[0].event_id == "100"
    assert faults[0].cycle_id == "200"
    assert faults[0].retryable is True

def test_team2_complete_pipeline():
    data = {
        "station_id": 1,
        "sensor_id": 001,
        "sensor_status": "fault",
        "sensor_type": "Probe"
    }

    faults = handle_input(data, "TEAM2")

    assert len(faults) == 1
    assert isinstance(faults[0], Fault)
    assert faults[0].device_id == "001"
    assert faults[0].fault_code == FaultCode.UNKNOWN_FAULT

def test_team4_transmission_failure():
    data = {
        "request_id": "REQ001",
        "station_id": 1,
        "event_id": 100
    }

    transmission = {
        "http_status": 500,
        "error": "Server error"
    }

    faults = handle_input(data, "TEAM4", transmission)

    assert len(faults) == 1
    assert isinstance(faults[0], Fault)
    assert faults[0].request_id == "REQ001"
    assert faults[0].fault_code == FaultCode.UNKNOWN_FAULT
    assert faults[0].message == "Server error"

def test_team7_failed_ingestion():
    data = {
        "record_id": 123,
        "station_id": 1,
        "record_type": "DisposalEvent",
        "ingestion_status": "failed",
        "attempt_count": 3,
        "last_error": "Upload failed"
    }

    faults = handle_input(data, "TEAM7")

    assert len(faults) == 1
    assert isinstance(faults[0], Fault)
    assert faults[0].record_id == "123"
    assert faults[0].message == "Upload failed"
    assert faults[0].fault_code == FaultCode.UNKNOWN_FAULT

def test_unknown_fault():
    data = {
        "station_id": 1,
        "device_id": 10,
        "sensor_type": "UNKNOWN"
    }

    faults = handle_input(data, "TEAM1")

    assert len(faults) == 1
    assert faults[0].fault_code == FaultCode.UNKNOWN_FAULT

def test_team3_empty_fault_list():
    data = {
        "station_id": 1,
        "event_id": 100,
        "faults": []
    }

    faults = handle_input(data, "TEAM3")

    assert faults == []

def test_invalid_input():
    with pytest.raises(TypeError):
        handle_input("invalid input", "TEAM1")
