# eo-workflows

Maintained by **LeoTrek AI GmbH**. Independent, containerized Earth Observation applications transform imagery into compact, actionable products across local, edge and experimental space computing environments.

The initial community roadmap covers wildfire intelligence. The contracts also support flood detection, maritime, vegetation and environmental monitoring. Reproducible reference implementations make processing latency, resource use and data volume measurable.

## Architecture and availability

`src/eo_workflows/core/` provides lightweight Pydantic contracts and validation; `schemas/` exposes JSON Schema. `examples/reference-workflow/` is the executable synthetic demonstration. `templates/` provides contribution scaffolding. `workflows/wildfire/` contains seven reserved contribution directories; `benchmarks/e2e-performance/` reserves independent benchmarking. See [roadmap](docs/roadmap.md).

There are no implemented wildfire workflows yet. The reference is a deterministic numerical demonstration, not a validated detection model.

## Install and run

Use Python 3.11–3.13 for the pinned reference raster dependencies. The lightweight base package supports Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev,reference]'
eo-workflows --help
eo-workflows --version
eo-workflows workflow validate examples/reference-workflow/workflow.yaml
python examples/reference-workflow/run.py --input examples/reference-workflow/input --output /tmp/eo-reference-output --config examples/reference-workflow/configs/default.yaml
```

Use a new or empty output directory. All inputs are read-only; artifact paths are relative to their manifest directory. The output includes GeoTIFF products, manifests, execution results and a measured local benchmark.

## Containers

Build from the repository root:

```bash
docker build -f examples/reference-workflow/Dockerfile -t eo-reference:local .
mkdir -p /tmp/eo-container-output
# Ensure the mounted output is writable by container UID 10001.
docker run --rm --network none --read-only --tmpfs /tmp -v "$PWD/examples/reference-workflow/input:/input:ro" -v "$PWD/examples/reference-workflow/configs:/config:ro" -v /tmp/eo-container-output:/output eo-reference:local --input /input --output /output --config /config/default.yaml
```

Separate stage Dockerfiles use the same repository build context. AMD64 and ARM64 are declared targets where dependency wheels permit; CI smoke execution uses AMD64. No flight qualification is implied. No GPU, credentials, cloud service or orchestration platform is required.

## Contribute and license

Choose one complete contribution in the [roadmap](docs/roadmap.md), then follow [CONTRIBUTING.md](CONTRIBUTING.md). Contributions must be independently installable, executable and testable, and primarily modify their assigned directory. No dependency on another contribution or LeoTrek repository is permitted.

Source code is Apache-2.0, consistent with the existing repository license and sibling public EO repositories. Dataset, architecture, model weight and container image licenses require separate review; see [licensing](docs/licensing.md). Do not commit large datasets or weights.
