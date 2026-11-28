from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Identifier = Annotated[str, Field(pattern=r"^[a-z][a-z0-9-]*$")]
Nonnegative = Annotated[float, Field(ge=0, allow_inf_nan=False)]
Format = Literal["geotiff", "cog", "geojson", "json", "csv", "npy", "onnx", "netcdf"]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class Versioned(Contract):
    schema_version: Literal["1.0"] = "1.0"


class Port(Contract):
    name: Identifier
    format: Format
    required: bool = True
    source: str | None = None


class Execution(Contract):
    command: list[str] = Field(min_length=1)
    network_required: bool = False


class Container(Contract):
    image: str
    architectures: list[Literal["amd64", "arm64"]] = Field(min_length=1)


class Resources(Contract):
    cpu_cores: Nonnegative | None = None
    memory_mb: Nonnegative | None = None
    gpu_required: bool = False
    accelerator: str | None = None
    temporary_storage_mb: Nonnegative | None = None


class Component(Versioned):
    id: Identifier
    name: str
    version: str
    category: Literal["acquisition", "preprocessing", "inference", "processing", "postprocessing"]
    description: str
    execution: Execution
    container: Container
    inputs: list[Port] = []
    outputs: list[Port] = Field(min_length=1)
    configuration: dict[str, object] = {}
    supported_formats: list[Format] = []
    resources: Resources = Resources()
    measured_profiles: list[dict[str, object]] = []
    limitations: list[str] = []

    @model_validator(mode="after")
    def unique_ports(self) -> "Component":
        for ports in (self.inputs, self.outputs):
            if len({p.name for p in ports}) != len(ports):
                raise ValueError("duplicate artifact port")
        return self


class ComponentReference(Contract):
    id: Identifier
    manifest: str
    configuration: dict[str, object] = {}


class Connection(Contract):
    source: str = Field(alias="from")
    target: str = Field(alias="to")


class Workflow(Versioned):
    id: Identifier
    name: str
    version: str
    domain: str
    description: str
    inputs: list[Port] = []
    outputs: list[Port] = Field(min_length=1)
    components: list[ComponentReference] = Field(min_length=1)
    connections: list[Connection] = []
    containers: list[Container] = []
    benchmark_references: list[str] = []
    limitations: list[str] = []

    @model_validator(mode="after")
    def unique_names(self) -> "Workflow":
        for names in (
            [c.id for c in self.components],
            [p.name for p in self.inputs],
            [p.name for p in self.outputs],
        ):
            if len(names) != len(set(names)):
                raise ValueError("duplicate workflow identifier")
        if any(c.id == "workflow" for c in self.components):
            raise ValueError("workflow is a reserved identifier")
        return self
