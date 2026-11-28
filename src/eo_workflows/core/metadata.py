from pydantic import BaseModel

from .artifacts import Artifact, ArtifactManifest
from .contracts import Component, Workflow
from .execution import ExecutionResult
from .metrics import Benchmark

MODELS: dict[str, type[BaseModel]] = {
    "workflow": Workflow,
    "component": Component,
    "artifact": Artifact,
    "artifact-manifest": ArtifactManifest,
    "result": ExecutionResult,
    "benchmark": Benchmark,
}
