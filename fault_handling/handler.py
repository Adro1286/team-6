from collections.abc import Mapping
from typing import Any
from .adapters import adapt_input
from .classifier import classify_fault
from .parameters import extract_parameters
from .models import Fault

def handle_input(
    data: Mapping[str, Any],
    source: str,
    transmission_result: Mapping[str, Any] | None = None
) -> list[Fault]:
    #main entry point for the fault handling framework
    #normalize incoming data
    records = adapt_input(data, source, transmission_result)
    faults = []

    #process each record
    for record in records:
        fault_code = classify_fault(record)
        parameters = extract_parameters(record)
        message = (
            record.get("message")
            or record.get("error_code")
            or f"Fault detected: {fault_code.value}"
        )
        #preserve team
        parameters["context"]["team_source"] = record.get("source")

        fault = Fault(
            fault_code=fault_code,
            message=str(message),
            **parameters
        )
        faults.append(fault)
    return faults
