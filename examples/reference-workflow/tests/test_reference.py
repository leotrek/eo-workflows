import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import rasterio

from eo_workflows.core.artifacts import ArtifactManifest
from eo_workflows.core.execution import ExecutionResult
from eo_workflows.core.metrics import Benchmark
from eo_workflows.core.validation import validate_artifact_files

ROOT = Path(__file__).resolve().parents[1]


def call(stage, source, output, config=None):
    return subprocess.run(
        [
            sys.executable,
            str(ROOT / "components" / stage / "main.py"),
            "--input",
            str(source),
            "--output",
            str(output),
            "--config",
            str(config or ROOT / "configs/default.yaml"),
        ],
        capture_output=True,
        text=True,
    )


@pytest.fixture
def prepared(tmp_path):
    source = tmp_path / "input"
    source.mkdir()
    (source / "input-manifest.json").write_text('{"artifacts":[]}')
    output = tmp_path / "prepare"
    assert call("prepare", source, output).returncode == 0
    (output / "input-manifest.json").write_text((output / "output-manifest.json").read_text())
    return output


def test_independent_components(prepared, tmp_path):
    processed = tmp_path / "process"
    assert call("process", prepared, processed).returncode == 0
    (processed / "input-manifest.json").write_text((processed / "output-manifest.json").read_text())
    exported = tmp_path / "export"
    assert call("export", processed, exported).returncode == 0
    for directory in (prepared, processed, exported):
        manifest = ArtifactManifest.model_validate_json(
            (directory / "output-manifest.json").read_text()
        )
        validate_artifact_files(manifest, directory)
        result = ExecutionResult.model_validate_json(
            (directory / "execution-result.json").read_text()
        )
        assert result.status == "success"
    with (
        rasterio.open(prepared / "output-artifacts/synthetic.tif") as original,
        rasterio.open(exported / "output-artifacts/mask.tif") as final,
    ):
        assert original.crs == final.crs
        assert original.transform == final.transform
        assert original.bounds == final.bounds
        assert final.nodata == 255
        assert set(np.unique(final.read(1))) <= {0, 1}


def test_invalid_input(tmp_path):
    result = call("process", tmp_path / "missing", tmp_path / "output")
    assert result.returncode == 2
    assert (
        ExecutionResult.model_validate_json(
            (tmp_path / "output/execution-result.json").read_text()
        ).status
        == "invalid_inputs"
    )


def test_corrupt_artifact(prepared, tmp_path):
    (prepared / "output-artifacts/synthetic.tif").write_bytes(b"broken")
    assert call("process", prepared, tmp_path / "out").returncode == 2


def test_nodata(prepared, tmp_path):
    import hashlib

    path = prepared / "output-artifacts/synthetic.tif"
    with rasterio.open(path, "r+") as dst:
        data = dst.read()
        data[:, 0, 0] = dst.nodata
        dst.write(data)
    doc = json.loads((prepared / "input-manifest.json").read_text())
    doc["artifacts"][0].update(
        size_bytes=path.stat().st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest()
    )
    (prepared / "input-manifest.json").write_text(json.dumps(doc))
    processed = tmp_path / "processed"
    assert call("process", prepared, processed).returncode == 0
    with rasterio.open(processed / "output-artifacts/index.tif") as src:
        assert src.read(1, masked=True).mask[0, 0]


def test_end_to_end(tmp_path):
    output = tmp_path / "output"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "run.py"),
            "--input",
            str(ROOT / "input"),
            "--output",
            str(output),
        ],
        check=True,
    )
    benchmark = Benchmark.model_validate_json((output / "benchmark.json").read_text())
    assert benchmark.execution_time_ms > 0
    assert benchmark.peak_memory_bytes is None
    final = ArtifactManifest.model_validate_json((output / "output-manifest.json").read_text())
    validate_artifact_files(final, output)
    ExecutionResult.model_validate_json((output / "execution-result.json").read_text())
    repeated = subprocess.run(
        [
            sys.executable,
            str(ROOT / "run.py"),
            "--input",
            str(ROOT / "input"),
            "--output",
            str(output),
        ],
        capture_output=True,
    )
    assert repeated.returncode == 2


def test_no_writes_when_paths_overlap(prepared):
    before = {p.relative_to(prepared): p.read_bytes() for p in prepared.rglob("*") if p.is_file()}
    assert call("process", prepared, prepared).returncode == 2
    after = {p.relative_to(prepared): p.read_bytes() for p in prepared.rglob("*") if p.is_file()}
    assert before == after


def test_timestamp_preservation(prepared, tmp_path):
    doc = json.loads((prepared / "input-manifest.json").read_text())
    doc["artifacts"][0]["acquisition_timestamp"] = "2020-01-01T00:00:00Z"
    doc["artifacts"][0]["sensor"] = "synthetic-test"
    (prepared / "input-manifest.json").write_text(json.dumps(doc))
    output = tmp_path / "timestamped"
    assert call("process", prepared, output).returncode == 0
    result = ArtifactManifest.model_validate_json((output / "output-manifest.json").read_text())
    assert result.artifacts[0].sensor == "synthetic-test"
    assert result.artifacts[0].acquisition_timestamp.year == 2020
