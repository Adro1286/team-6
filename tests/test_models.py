from datetime import datetime, timezone
from uuid import UUID
from fault_handling.models import (
    Fault,
    Severity,
    FaultSource,
    RetryStatus,
    FaultStatus
)
from fault_handling.codes import FaultCode

def test_fault_creation():
    fault = Fault()

    assert isinstance(fault.fault_id, str)
    assert fault.fault_code == FaultCode.UNKNOWN_FAULT
    assert fault.severity == Severity.WARNING
    assert fault.fault_source == FaultSource.PROCESSING
    assert fault.message == ""
    assert isinstance(fault.timestamp, datetime)

def test_fault_id_is_valid_uuid():
    fault = Fault()
    UUID(fault.fault_id)

def test_fault_default_values():
    fault = Fault()

    assert fault.retryable is False
    assert fault.retry_count == 0
    assert fault.max_retries == 0
    assert fault.retry_status == RetryStatus.NOT_REQUIRED
    assert fault.recommended_action == "LOG"
    assert fault.status == FaultStatus.ACTIVE
    assert fault.context == {}

def test_fault_custom_values():
    fault = Fault(
        fault_code=FaultCode.FLOW_SENSOR_INVALID,
        severity=Severity.FAULT,
        fault_source=FaultSource.SENSOR,
        message="Invalid flow sensor reading",
        station_id="STATION_01",
        device_id="DEVICE_01",
        sensor_type="FLOW",
        retryable=True
    )

    assert fault.fault_code == FaultCode.FLOW_SENSOR_INVALID
    assert fault.severity == Severity.FAULT
    assert fault.fault_source == FaultSource.SENSOR
    assert fault.message == "Invalid flow sensor reading"
    assert fault.station_id == "STATION_01"
    assert fault.device_id == "DEVICE_01"
    assert fault.sensor_type == "FLOW"
    assert fault.retryable is True

def test_fault_ids_are_unique():
    fault1 = Fault()
    fault2 = Fault()

    assert fault1.fault_id != fault2.fault_id

def test_fault_context_is_independent():
    fault1 = Fault()
    fault2 = Fault()
    fault1.context["error"] = "Sensor failure"

    assert fault2.context == {}

def test_fault_timestamp_is_timezone_aware():
    fault = Fault()

    assert fault.timestamp.tzinfo is not None
    assert fault.timestamp.utcoffset() == timezone.utc.utcoffset(
        fault.timestamp
    )
