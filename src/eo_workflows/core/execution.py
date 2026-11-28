from typing import Literal

from pydantic import Field

from .artifacts import Artifact
from .contracts import Nonnegative, Versioned


class ExecutionResult(Versioned):
    component_id: str
    status: Literal[
        "success",
        "failed",
        "invalid_inputs",
        "missing_dependencies",
        "unsupported_hardware",
        "partial",
    ]
    execution_time_ms: Nonnegative
    input_bytes: int = Field(ge=0)
    output_bytes: int = Field(ge=0)
    peak_memory_bytes: int | None = Field(default=None, ge=0)
    outputs: list[Artifact] = []
    warnings: list[str] = []
    errors: list[str] = []
