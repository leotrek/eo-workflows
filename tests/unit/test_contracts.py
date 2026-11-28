import json
import shutil
from pathlib import Path

import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from eo_workflows.cli import app
from eo_workflows.core.artifacts import Artifact, ArtifactManifest
from eo_workflows.core.exceptions import ContractError
from eo_workflows.core.metrics import reduction_percentage
from eo_workflows.core.validation import contained, validate_artifact_files, validate_workflow

ROOT = Path("examples/reference-workflow")


def test_cli():
    runner = CliRunner()
    assert runner.invoke(app, ["--version"]).exit_code == 0
    for verb in ["validate", "inspect"]:
        for kind, path in [
            ("workflow", ROOT / "workflow.yaml"),
            ("component", ROOT / "components/prepare/component.yaml"),
        ]:
            result = runner.invoke(app, [kind, verb, str(path)])
            assert result.exit_code == 0, result.output
    assert runner.invoke(app, ["artifact", "validate", "/missing"]).exit_code == 2
    assert runner.invoke(app, ["--help"]).exit_code == 0


@pytest.mark.parametrize("path", ["/absolute", "../outside", "a/../../b", "C:\\file"])
def test_paths(path):
    with pytest.raises(ValidationError):
        Artifact(
            id="image",
            type="raster",
            format="geotiff",
            path=path,
            media_type="image/tiff",
            size_bytes=0,
        )


def test_file_validation(tmp_path):
    with pytest.raises(ContractError):
        contained(tmp_path, "../outside")
    (tmp_path / "data").write_bytes(b"abc")
    artifact = Artifact(
        id="data",
        type="data",
        format="json",
        path="data",
        media_type="application/json",
        size_bytes=3,
        sha256="0" * 64,
    )
    with pytest.raises(ContractError):
        validate_artifact_files(ArtifactManifest(artifacts=[artifact]), tmp_path)


def test_reduction():
    assert reduction_percentage(100, 25) == 75
    assert reduction_percentage(0, 20) is None
    assert reduction_percentage(100, 200) == -100
    with pytest.raises(ValueError):
        reduction_percentage(-1, 0)


@pytest.mark.parametrize("change", ["missing", "cycle", "format", "unbound", "duplicate"])
def test_invalid_graph(tmp_path, change):
    shutil.copytree(ROOT / "components", tmp_path / "components")
    doc = json.loads((ROOT / "workflow.yaml").read_text())
    if change == "missing":
        doc["connections"][0]["from"] = "prepare.missing"
    elif change == "cycle":
        doc["connections"][0]["from"] = "export.mask"
    elif change == "format":
        doc["outputs"][0]["format"] = "json"
    elif change == "unbound":
        doc["connections"] = []
    else:
        doc["components"].append(doc["components"][0])
    path = tmp_path / "workflow.yaml"
    path.write_text(json.dumps(doc))
    with pytest.raises(ValueError):
        validate_workflow(path)


def test_malformed_yaml(tmp_path):
    path = tmp_path / "broken.yaml"
    path.write_text("broken: [")
    assert CliRunner().invoke(app, ["component", "validate", str(path)]).exit_code == 2


@pytest.mark.parametrize(
    "status",
    [
        "success",
        "failed",
        "invalid_inputs",
        "missing_dependencies",
        "unsupported_hardware",
        "partial",
    ],
)
def test_result_status(status):
    from eo_workflows.core.execution import ExecutionResult

    result = ExecutionResult(
        component_id="test", status=status, execution_time_ms=0, input_bytes=0, output_bytes=0
    )
    assert result.peak_memory_bytes is None


def test_benchmark_invalid_measurement():
    from datetime import datetime, timezone

    from eo_workflows.core.metrics import Benchmark

    record = dict(
        workflow_id="test",
        workflow_version="1",
        components={},
        dataset="synthetic",
        input_bytes=0,
        output_bytes=10,
        hardware={},
        cpu="unknown",
        operating_system="test",
        environment="test",
        execution_time_ms=1,
        methodology="synthetic",
        timestamp=datetime.now(timezone.utc),
    )
    assert Benchmark(**record).reduction_percentage is None
    with pytest.raises(ValidationError):
        Benchmark(**record, reduction_percentage=0)
    with pytest.raises(ValidationError):
        Benchmark(
            **record,
            energy={
                "value": 1,
                "unit": "W",
                "estimated": False,
                "boundaries": "process",
                "instrumentation": "meter",
            },
        )


def test_json_schemas():
    import jsonschema

    from eo_workflows.core.metadata import MODELS

    for kind, model in MODELS.items():
        name = "execution-result" if kind == "result" else kind
        schema = json.loads((Path("schemas") / f"{name}.schema.json").read_text())
        jsonschema.Draft202012Validator.check_schema(schema)
        assert schema == model.model_json_schema(by_alias=True)


def test_issue_independence():
    records = json.loads(Path("docs/contribution-issues/manifest.json").read_text())
    assert len(records) == 8
    assert len({r["directory"] for r in records}) == 8
    assert len({r["milestone"] for r in records}) == 6
    for record in records:
        draft = Path(record["draft"]).read_text()
        assert record["directory"] in draft
        assert "Must not depend on another open GitHub issue" in draft
        assert "Must not depend on another LeoTrek repository" in draft
        assert "Must not depend on another workflow contribution" in draft
        assert "good first issue" not in record["labels"]
        assert "- [ ]" in draft
