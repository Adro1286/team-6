from .codes import FaultCode
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional, Any
from uuid import uuid4

#severity levels
class Severity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    FAULT = "FAULT"
    CRITICAL = "CRITICAL"

#sources
class FaultSource(str, Enum):
    SENSOR = "SENSOR"
    EQUIPMENT = "EQUIPMENT"
    PROCESSING = "PROCESSING"
    API = "API"
    COMMUNICATION = "COMMUNICATION"
    DATA = "DATA"
    CLOUD = "CLOUD"

#retry status
class RetryStatus(str, Enum):
    NOT_REQUIRED = "NOT_REQUIRED"
    PENDING = "PENDING"
    RETRYING = "RETRYING"
    SUCCEEDED = "SUCCEEDED"
    EXHAUSTED = "EXHAUSTED"
    NOT_PERMITTED = "NOT_PERMITTED"

#status
class FaultStatus(str, Enum):
    ACTIVE = "ACTIVE"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"
    ESCALATED = "ESCALATED"

#fault object
@dataclass
class Fault:
    #unique id for logging
    fault_id: str = field(default_factory=lambda: str(uuid4()))
    fault_code: FaultCode = FaultCode.UNKNOWN_FAULT
    severity: Severity = Severity.WARNING
    fault_source: FaultSource = FaultSource.PROCESSING
    #description
    message: str = ""
    #time
    timestamp: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    #device info
    station_id: Optional[str] = None
    device_id: Optional[str] = None
    component_type: Optional[str] = None
    sensor_type: Optional[str] = None
    #system info
    cycle_id: Optional[str] = None
    event_id: Optional[str] = None
    record_id: Optional[str] = None
    request_id: Optional[str] = None
    #processing info
    stage: Optional[str] = None
    current_state: Optional[str] = None
    error_code: Optional[str] = None
    #retry ifo
    retryable: bool = False
    retry_count: int = 0
    max_retries: int = 0
    retry_status: RetryStatus = RetryStatus.NOT_REQUIRED
    #response
    recommended_action: str = "LOG"
    status: FaultStatus = FaultStatus.ACTIVE
    #extra info
    context: dict[str, Any] = field(default_factory=dict)
