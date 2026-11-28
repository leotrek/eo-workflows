# Foundation implementation and verification

Status: foundation published to `leotrek/eo-workflows`; all eight independent contribution issues are published and verified open. Actual links and assigned directories are recorded in docs/roadmap.md and docs/contribution-issues/published.json. Repository visibility is unchanged.

## Structure and decisions

- `src/eo_workflows/core/`: lightweight Pydantic workflow, component, artifact, manifest, execution result and benchmark contracts; local file validation; checksum and path containment; data reduction calculation.
- `src/eo_workflows/cli.py`: validation and workflow/component inspection; version/help; invalid-document exit 2.
- `schemas/`: generated JSON Schema with drift checks. Runtime validation additionally checks cross-file graph semantics and artifact bytes.
- `examples/reference-workflow/`: deterministic synthetic multispectral GeoTIFF preparation, numerical index processing and georeferenced mask export. Each component runs independently and has metadata, dependencies, Dockerfile and tests. The fixed sequential runner is a demonstration rather than a general orchestration engine.
- `templates/`: executable workflow copier, component metadata and benchmark configuration/methodology scaffolds.
- `workflows/wildfire/`: seven README-only reservations; `benchmarks/e2e-performance/`: independent benchmark reservation. No actual wildfire contribution is implemented.
- `.github/`: CPU CI, metadata validation, reference OCI smoke tests and changed-contribution discovery with isolated environments. Future workflow/benchmark directories are discovered automatically; no central CI edits are required.
- `docs/contribution-issues/`: eight detailed contribution specifications, taxonomy/milestone manifest, independence audit, publication records and an idempotent publisher. The roadmap and all reserved READMEs link actual issues.

## Verified checks

On Python 3.13/macOS ARM64: 34 offline deterministic tests passed; Ruff lint/format and strict mypy passed. Public schemas passed JSON Schema structural validation and model drift checks. Every CLI metadata validation command succeeded against generated reference products. The synthetic end-to-end workflow and separate components ran successfully, including nodata/CRS/affine preservation, timestamp propagation, checksums, invalid input handling and read-only input protection. A copied workflow template ran independently from `/tmp`.

The complete ARM64 reference container and all three component images built successfully and executed independently with network disabled, read-only input/config mounts, a read-only root filesystem, temporary /tmp and UID/GID 10001. Generated container manifests and results passed validation. AMD64 container build and execution also passed on GitHub Actions.

Source and wheel distributions built using isolated Hatchling environments. A clean wheel installation verified that NumPy, Rasterio, PyTorch and ONNX Runtime are absent from the base dependency environment. The base CLI returned version 0.1.0.

GitHub authentication, access and issue enablement were verified for `leotrek/eo-workflows`. No issues or pull requests existed before publication. All eight issue bodies exactly match their reviewed specifications; all are OPEN with expected labels/milestones and no assignees. There are 39 total labels (including existing defaults) and six thematic milestones. A second read-only publisher run reused all eight matching titles; no duplicates were created.

GitHub Actions passed foundation tests/lint/type checks/schema drift/builds on Python 3.11 and 3.13, public contract validation, and AMD64 OCI smoke execution. The initial CI YAML parsing failure was corrected and covered by a regression test. Verified successful runs:

- Foundation: https://github.com/leotrek/eo-workflows/actions/runs/46132575441
- Contracts: https://github.com/leotrek/eo-workflows/actions/runs/46132575411
- OCI: https://github.com/leotrek/eo-workflows/actions/runs/46132575400

## Execution contract

Components consume read-only local manifests/artifacts and optional local configuration; generate relative-path output manifests and structured results; emit JSON logs; close raster handles; require no interaction or uploads. Defaults are `/input`, `/config/config.yaml`, `/output`, with command and environment overrides. Unsafe overlapping paths or nonempty outputs are rejected without overwriting existing data. Unsupported-hardware and partial-result statuses are represented in the public schema; the portable synthetic stages do not need hardware-specific branches or partial execution.

## Independence and scientific boundaries

No other LeoTrek repository or SDK is imported or required. No submodules exist. The base package has only Pydantic, PyYAML and Typer dependencies. Each drafted contribution owns its execution path and disjoint directory. Perimeter mapping accepts independently supplied masks; multisensor fusion owns both baselines; benchmarking owns its synthetic workload; forecasting owns temporal fixtures. Public model selection and license verification occur within each contribution, with no asserted pretrained active-fire model availability.

No synthetic result establishes wildfire accuracy, operational forecasts, satellite delivery latency, downlink improvements or flight qualification. Memory, utilization and energy remain null in reference benchmarks when unmeasured. Reference raster dependencies are pinned for Python 3.11–3.13; Python 3.14 installation was not supported by the pinned wheels. Apache-2.0 follows the existing repository and inspected sibling licenses; no separate approved licensing policy was located in those inspected files.
