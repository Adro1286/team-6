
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

    if not isinstance(data, Mapping):
        raise TypeError("Input data must be a mapping.")

    if not source:
        raise ValueError("Source must be provided.")

    # Normalize incoming data
    records = adapt_input(data, source, transmission_result)

    if not records:
        return []

    faults: list[Fault] = []

    for record in records:

        if not isinstance(record, Mapping):
            continue

        # Identify fault code
        fault_code = classify_fault(record)

        # Retrieve fault definition
        definition = get_fault_definition(fault_code)

        # Extract parameters
        parameters = extract_parameters(record)

        # Ensure context exists
        parameters.setdefault("context", {})

        # Preserve original source
        parameters["context"]["team_source"] = record.get("source", source)

        # Determine message
        message = (
            record.get("message")
            or record.get("error_code")
            or definition.description
        )

        # Create standardized fault object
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
