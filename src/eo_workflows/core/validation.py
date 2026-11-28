import hashlib
from pathlib import Path
from typing import Any

import yaml

from .artifacts import ArtifactManifest
from .contracts import Component, Workflow
from .exceptions import ContractError


def read_document(path: Path) -> Any:
    return yaml.safe_load(path.read_text())


def contained(base: Path, relative: str) -> Path:
    target = (base / relative).resolve()
    if not target.is_relative_to(base.resolve()):
        raise ContractError(f"path escapes designated directory: {relative}")
    return target


def validate_artifact_files(manifest: ArtifactManifest, base: Path) -> None:
    for artifact in manifest.artifacts:
        if artifact.path is None:
            raise ContractError("offline execution requires local artifact paths")
        path = contained(base, artifact.path)
        if not path.is_file() or path.stat().st_size != artifact.size_bytes:
            raise ContractError(f"missing artifact or size mismatch: {artifact.id}")
        if artifact.sha256:
            with path.open("rb") as stream:
                checksum = hashlib.file_digest(stream, "sha256").hexdigest()
            if checksum != artifact.sha256:
                raise ContractError(f"checksum mismatch: {artifact.id}")


def validate_workflow(path: Path) -> Workflow:
    workflow = Workflow.model_validate(read_document(path))
    components = {
        ref.id: Component.model_validate(read_document(contained(path.parent, ref.manifest)))
        for ref in workflow.components
    }
    sources = {f"workflow.{p.name}": p.format for p in workflow.inputs}
    targets = {}
    order = {ref.id: i for i, ref in enumerate(workflow.components)}
    for name, component in components.items():
        sources.update({f"{name}.{p.name}": p.format for p in component.outputs})
        targets.update({f"{name}.{p.name}": p.format for p in component.inputs})
    bound = set()
    for edge in workflow.connections:
        if edge.source not in sources or edge.target not in targets:
            raise ContractError(f"unknown artifact connection: {edge.source} -> {edge.target}")
        if sources[edge.source] != targets[edge.target] or edge.target in bound:
            raise ContractError("incompatible formats or duplicate input binding")
        upstream, downstream = edge.source.split(".")[0], edge.target.split(".")[0]
        if upstream != "workflow" and order[upstream] >= order[downstream]:
            raise ContractError("components must be in topological order; cycles are forbidden")
        bound.add(edge.target)
    for name, component in components.items():
        for port in component.inputs:
            if port.required and f"{name}.{port.name}" not in bound:
                raise ContractError(f"unbound required input: {name}.{port.name}")
    for port in workflow.outputs:
        if port.source not in sources or sources[port.source] != port.format:
            raise ContractError(f"invalid workflow output: {port.name}")
    return workflow
