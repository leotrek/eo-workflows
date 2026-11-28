import argparse
import json
import platform
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from eo_workflows.core.metrics import Benchmark, reduction_percentage
from eo_workflows.core.validation import validate_workflow

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=ROOT / "configs/default.yaml")
    args = parser.parse_args()
    validate_workflow(ROOT / "workflow.yaml")
    if args.input.resolve().is_relative_to(
        args.output.resolve()
    ) or args.output.resolve().is_relative_to(args.input.resolve()):
        parser.error("input and output must be disjoint")
    args.output.mkdir(parents=True, exist_ok=True)
    if any(args.output.iterdir()):
        parser.error("output directory must be empty to avoid stale products")
    current = args.input.resolve()
    started = time.perf_counter()
    results = {}
    for stage in ("prepare", "process", "export"):
        output = args.output.resolve() / stage
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "components" / stage / "main.py"),
                "--input",
                str(current),
                "--output",
                str(output),
                "--config",
                str(args.config.resolve()),
            ],
            check=True,
        )
        results[stage] = json.loads((output / "execution-result.json").read_text())
        (output / "input-manifest.json").write_text((output / "output-manifest.json").read_text())
        current = output
    input_bytes = results["prepare"]["output_bytes"]
    output_bytes = results["export"]["output_bytes"]
    benchmark = Benchmark(
        workflow_id="synthetic-reference",
        workflow_version="0.1.0",
        components={s: "0.1.0" for s in results},
        dataset="deterministic synthetic multispectral raster",
        input_bytes=input_bytes,
        output_bytes=output_bytes,
        intermediate_bytes=results["process"]["output_bytes"],
        hardware={"architecture": platform.machine()},
        cpu=platform.processor() or "unknown",
        operating_system=platform.platform(),
        environment="local subprocess",
        execution_time_ms=(time.perf_counter() - started) * 1000,
        component_latency_ms={s: r["execution_time_ms"] for s, r in results.items()},
        reduction_percentage=reduction_percentage(input_bytes, output_bytes),
        methodology="perf_counter wall time including stage subprocess startup and synthetic preparation; payload bytes exclude manifests; memory and energy unmeasured",
        timestamp=datetime.now(UTC),
    )
    (args.output / "benchmark.json").write_text(benchmark.model_dump_json(indent=2))
    (args.output / "output-manifest.json").write_text(
        json.dumps(
            {
                "schema_version": "1.0",
                "artifacts": [
                    {**a, "path": "export/" + a["path"]} for a in results["export"]["outputs"]
                ],
            },
            indent=2,
        )
    )
    final = {
        **results["export"],
        "component_id": "synthetic-reference",
        "execution_time_ms": benchmark.execution_time_ms,
        "input_bytes": input_bytes,
        "outputs": json.loads((args.output / "output-manifest.json").read_text())["artifacts"],
    }
    (args.output / "execution-result.json").write_text(json.dumps(final, indent=2))


if __name__ == "__main__":
    main()
