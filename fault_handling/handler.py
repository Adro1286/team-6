from collections.abc import Mapping
from typing import Any
from .adapters import adapt_input
from .classifier import classify_fault
from .parameters import extract_parameters
from .models import Fault
from .registry import get_fault_definition


def handle_input(
    data: Mapping[str, Any],
    source: str,
    transmission_result: Mapping[str, Any] | None = None
) -> list[Fault]:
    # main entry point for the fault handling framework
    # normalize incoming data
    records = adapt_input(data, source, transmission_result)
    faults = []
    # process each record
    for record in records:
        # identify fault code
        fault_code = classify_fault(record)
        # retrieve fault information from registry
        definition = get_fault_definition(fault_code)
        # extract fault parameters
        parameters = extract_parameters(record)
        message = (
            record.get("message")
            or record.get("error_code")
            or definition.description
        )
        # preserve team source
        parameters["context"]["team_source"] = record.get("source")
        # create standardized Fault object
        fault = Fault(
            fault_code=fault_code,
            severity=definition.severity,
            fault_source=definition.fault_source,
            retryable=definition.retryable,
            max_retries=definition.max_retries,
            recommended_action=definition.recommended_action,
            message=str(message),
            **parameters
        )
        faults.append(fault)
    return faults
