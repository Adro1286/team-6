from typing import Any, Mapping
from .codes import FaultCode

def classify_fault(data: Mapping[str, Any]) -> FaultCode:
    #check incoming data
    if not isinstance(data, Mapping):
        return FaultCode.UNKNOWN_FAULT

    # --------------------------------------------------
    # Team 3
    # --------------------------------------------------
    incoming_code = data.get("fault_code")
    if incoming_code is not None:
        try:
            return FaultCode(incoming_code)
        except (ValueError, TypeError):
            pass

    # --------------------------------------------------
    # Team 1
    # --------------------------------------------------
    validation_status = str(
        data.get("validation_status", "")
    ).lower()

    error_code = str(
        data.get("error_code", "")
    ).lower()

    if validation_status == "invalid" and "flow" in error_code:
        return FaultCode.FLOW_SENSOR_INVALID

    # --------------------------------------------------
    # RFID
    # --------------------------------------------------
    sensor_type = str(
        data.get("sensor_type", "")
    ).upper()

    device_status = str(
        data.get("device_status", "")
    ).upper()

    if sensor_type == "RFID" and device_status == "FAULT":
        return FaultCode.RFID_READ_FAILED

    # To Do: Team 2 
    # which equipment statuses should map to which fault codes.

    # TODO: Team 4 

    # TODO: Team 7 
    # how ingestion failures should be classified.

    return FaultCode.UNKNOWN_FAULT
