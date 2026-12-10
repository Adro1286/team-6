from dataclasses import dataclass
from .codes import FaultCode
from .models import Severity, FaultSource


@dataclass(frozen=True)
class FaultDefinition:
    severity: Severity
    fault_source: FaultSource
    retryable: bool
    max_retries: int
    recommended_action: str
    description: str

FAULT_REGISTRY = {

    FaultCode.FLOW_SENSOR_INVALID: FaultDefinition(
        severity=Severity.FAULT,
        fault_source=FaultSource.SENSOR,
        retryable=False,
        max_retries=0,
        recommended_action="INSPECT_SENSOR",
        description="Flow sensor returned an invalid reading."
    ),

    FaultCode.RFID_READ_FAILED: FaultDefinition(
        severity=Severity.WARNING,
        fault_source=FaultSource.SENSOR,
        retryable=True,
        max_retries=3,
        recommended_action="RETRY_READ",
        description="RFID reader failed to identify a tag."
    ),

    FaultCode.PROBE_POSITION_TIMEOUT: FaultDefinition(
        severity=Severity.FAULT,
        fault_source=FaultSource.EQUIPMENT,
        retryable=True,
        max_retries=2,
        recommended_action="CHECK_PROBE_POSITION",
        description="Probe failed to reach its required position."
    ),

    FaultCode.TANK_LEVEL_HIGH: FaultDefinition(
        severity=Severity.CRITICAL,
        fault_source=FaultSource.EQUIPMENT,
        retryable=False,
        max_retries=0,
        recommended_action="INSPECT_TANK",
        description="Tank level exceeded its permitted threshold."
    ),

    FaultCode.CLOUD_CONNECTION_LOST: FaultDefinition(
        severity=Severity.FAULT,
        fault_source=FaultSource.COMMUNICATION,
        retryable=True,
        max_retries=3,
        recommended_action="RETRY_CONNECTION",
        description="Connection to the cloud service was lost."
    ),

    FaultCode.EVENT_UPLOAD_FAILED: FaultDefinition(
        severity=Severity.FAULT,
        fault_source=FaultSource.API,
        retryable=True,
        max_retries=3,
        recommended_action="RETRY_UPLOAD",
        description="Event upload was unsuccessful."
    ),

    FaultCode.UNKNOWN_FAULT: FaultDefinition(
        severity=Severity.WARNING,
        fault_source=FaultSource.PROCESSING,
        retryable=False,
        max_retries=0,
        recommended_action="LOG",
        description="An unclassified fault was detected."
    )
}

def get_fault_definition(fault_code: FaultCode) -> FaultDefinition:
    return FAULT_REGISTRY.get(
        fault_code,
        FAULT_REGISTRY[FaultCode.UNKNOWN_FAULT]
    )

#test
