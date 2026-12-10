from fault_handling.classifier import classify_fault
from fault_handling.codes import FaultCode

def test_fault():
    data = {
        "fault_code": "RFID_READ_FAILED"
    }
    assert classify_fault(data) == FaultCode.RFID_READ_FAILED

def test_flow_sensor_invalid():
    data = {
        "validation_status": "invalid",
        "error_code": "Invalid flow reading"
    }
    assert classify_fault(data) == FaultCode.FLOW_SENSOR_INVALID

def test_rfid_failure():
    data = {
        "sensor_type": "RFID",
        "device_status": "FAULT"
    }
    assert classify_fault(data) == FaultCode.RFID_READ_FAILED

def test_unknown_fault():
    data = {
        "unknown_field": "unknown"
    }
    assert classify_fault(data) == FaultCode.UNKNOWN_FAULT
