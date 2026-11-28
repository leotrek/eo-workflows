from datetime import datetime

from pydantic import Field, model_validator

from .contracts import Contract, Identifier, Nonnegative, Versioned


def reduction_percentage(input_bytes: int, output_bytes: int) -> float | None:
    if input_bytes < 0 or output_bytes < 0:
        raise ValueError("byte counts must be nonnegative")
    return None if input_bytes == 0 else (1 - output_bytes / input_bytes) * 100


class Energy(Contract):
    value: Nonnegative
    unit: str
    estimated: bool
    boundaries: str
    instrumentation: str


class Benchmark(Versioned):
    workflow_id: Identifier
    workflow_version: str
    components: dict[str, str]
    dataset: str
    input_bytes: int = Field(ge=0)
    output_bytes: int = Field(ge=0)
    intermediate_bytes: int | None = Field(default=None, ge=0)
    hardware: dict[str, object]
    cpu: str
    gpu: str | None = None
    operating_system: str
    container_runtime: str | None = None
    environment: str
    execution_time_ms: Nonnegative
    component_latency_ms: dict[str, Nonnegative] = {}
    model_loading_ms: Nonnegative | None = None
    preprocessing_ms: Nonnegative | None = None
    inference_ms: Nonnegative | None = None
    postprocessing_ms: Nonnegative | None = None
    container_startup_ms: Nonnegative | None = None
    throughput: Nonnegative | None = None
    throughput_unit: str | None = None
    peak_memory_bytes: int | None = Field(default=None, ge=0)
    cpu_utilization_percent: float | None = Field(default=None, ge=0, le=100)
    gpu_utilization_percent: float | None = Field(default=None, ge=0, le=100)
    power: Energy | None = None
    energy: Energy | None = None
    reduction_percentage: float | None = Field(default=None, allow_inf_nan=False)
    methodology: str
    timestamp: datetime
    latency_boundary: str = "local workflow execution; excludes acquisition and delivery"

    @model_validator(mode="after")
    def reduction(self) -> "Benchmark":
        expected = reduction_percentage(self.input_bytes, self.output_bytes)
        if self.reduction_percentage is not None:
            if expected is None or abs(expected - self.reduction_percentage) > 1e-6:
                raise ValueError("inconsistent data volume reduction")
        if self.energy and self.energy.unit not in ("J", "Wh"):
            raise ValueError("energy requires J or Wh")
        if self.power and self.power.unit != "W":
            raise ValueError("power requires W")
        return self
