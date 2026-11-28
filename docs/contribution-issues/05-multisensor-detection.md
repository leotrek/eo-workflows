# Background and motivation

EO intelligence must turn large imagery into useful compact products on ordinary computers and resource-constrained edge devices. This complete contribution can begin immediately using the implemented foundation contracts and public algorithms; its milestone is thematic, not a dependency.

## Objective

Combine independently supplied optical and thermal observations into fused wildfire intelligence.

## Implementation location

`workflows/wildfire/multisensor-detection/`. Primarily modify this directory. Expected structure: `run.py`, `workflow.yaml`, `requirements.txt`, `Dockerfile`, optional `compose.yaml`, `configs/default.yaml`, `configs/edge.yaml`, `components/*/{main.py,component.yaml,requirements.txt,Dockerfile,README.md,tests/}`, `examples/`, `tests/fixtures/`, `tests/test_components.py`, `tests/test_end_to_end.py`, `benchmarks/`, `README.md`, `LICENSES.md`, and `models/metadata.yaml` when models apply. Adapt stage names to the algorithm; do not create meaningless inference stages.

## Technical requirements

Inputs: Optical and thermal GeoTIFF scenes plus sensor, CRS, band and acquisition metadata; optional local model artifacts.

Outputs: Fused detection GeoTIFF; confidence/agreement map; GeoJSON; compact alerts; sensor provenance JSON; benchmarks.

- Validate sensor metadata, timestamps, spatial coverage and radiometric units.
- Implement spatial alignment, sensor-specific preprocessing and temporal matching with configurable maximum observation time difference.
- Document differing spatial resolutions and resampling effects; preserve both acquisition timestamps and provenance.
- Implement optical and thermal detection methods locally using established algorithms or independently available licensed artifacts.
- Implement justified feature-level or decision-level fusion, with documented missing/invalid-observation behavior.
- Produce fused detections, confidence/agreement maps, GeoJSON and compact alerts.
- Compare fused outputs against optical-only and thermal-only baselines within this same contribution.
- Measure latency, peak memory and data volume with identical evaluation boundaries.

Recommended libraries: NumPy, Rasterio/GDAL, Shapely and PyProj as applicable; PySTAC Client only for optional acquisition. PyTorch or ONNX Runtime is optional and contribution-local; CPU execution must remain available. Pin dependencies locally and declare all sensor, band, threshold, tile, resource and algorithm configuration. Validate geospatial metadata and fail clearly for invalid files, unsupported bands/units, missing artifacts, checksum mismatches and unsupported hardware. Do not invent confidence or scientific validity. Unknown resources remain null.

## Execution requirements

- One documented noninteractive local command: `python run.py --input ./input --output ./output --config configs/default.yaml`.
- Independently executable components where technically appropriate, without a workflow engine.
- Complete CPU OCI container and stage containers where appropriate; non-root, no privilege/host networking, read-only inputs, writable outputs. AMD64 and ARM64 where dependencies permit; document unsupported targets.
- Offline processing after inputs and weights are supplied. Separate optional acquisition with explicit network declaration; never download weights during inference.
- Use implemented workflow/component/artifact/execution/benchmark contracts. Default `/input/input-manifest.json`, `/input/input-artifacts/`, `/config/config.yaml`, `/output/output-manifest.json`, `/output/execution-result.json`, `/output/output-artifacts/`; support path overrides.
- Relative artifact paths, explicit size/checksum validation, structured JSON logs, cleanup and standard exits (0 success, 1 failed, 2 invalid input, 3 missing dependency, 4 unsupported hardware, 5 explicitly supported partial).

## Testing requirements

Use locally generated deterministic synthetic imagery/masks/models and mocked acquisition. Standard tests must run offline without credentials, GPUs, external datasets or other repositories. Include component tests, input/output contract validation, end-to-end tests, invalid inputs, missing bands/files, nodata/all-invalid scenes, empty outputs and geospatial preservation. Include timestamps/provenance and algorithm-specific boundaries. Container smoke tests must use read-only inputs. Hardware tests are optional and marked; real-data scientific evaluation is separate. Synthetic tests demonstrate correctness and reproducibility, not real wildfire accuracy.

## Acceptance criteria

- [ ] Validate sensor metadata, timestamps, spatial coverage and radiometric units.
- [ ] Implement spatial alignment, sensor-specific preprocessing and temporal matching with configurable maximum observation time difference.
- [ ] Document differing spatial resolutions and resampling effects; preserve both acquisition timestamps and provenance.
- [ ] Implement optical and thermal detection methods locally using established algorithms or independently available licensed artifacts.
- [ ] Implement justified feature-level or decision-level fusion, with documented missing/invalid-observation behavior.
- [ ] Produce fused detections, confidence/agreement maps, GeoJSON and compact alerts.
- [ ] Compare fused outputs against optical-only and thermal-only baselines within this same contribution.
- [ ] Measure latency, peak memory and data volume with identical evaluation boundaries.
- [ ] Clean independent environment installs only local declared dependencies and the published foundation contract package or documented local checkout.
- [ ] Local one-command example completes and each appropriate stage runs independently.
- [ ] CPU container builds and smoke execution produces validated manifests/results offline.
- [ ] Independent synthetic component/end-to-end/invalid-input tests pass.
- [ ] CRS, transform, nodata, timestamps and provenance are preserved or documented transformations are tested.
- [ ] Standardized benchmark records contain measured values only; unknown quantities are null.
- [ ] Reduction is `(1-output_bytes/input_bytes)*100`, null for empty input; expanded output is allowed to be negative.
- [ ] Local timing is distinguished from sensing-to-delivery latency; energy includes units, instrumentation and boundaries.
- [ ] Code/dataset/architecture/weight/image licenses and artifact checksums are documented independently.
- [ ] Documentation covers installation, commands, configuration, contracts and known scientific/hardware limitations.

## Documentation requirements

Provide fresh-environment installation, complete execution and component examples, offline acquisition instructions, all configuration fields, input/output formats and geospatial assumptions, container mounts, hardware support, error codes, benchmark methodology and limitations. Record algorithm/model provenance and license verification; do not claim a pretrained model exists until verified. Include reproducible synthetic examples and distinguish synthetic results from real-world evaluation.

## Expected deliverables

All implementation, local pinned dependencies, configurations, complete/stage containers, workflow/component metadata, artifact manifests, execution results, independent tests/fixtures, examples, documentation, LICENSES.md and measured benchmark records inside the assigned directory. Provide no fabricated cross-device results.

## Independence requirements

- Must not depend on another open GitHub issue.
- Must not depend on another LeoTrek repository, including eo-toolkit, eo-models, leoflow or orbitald, or mandatory LeoTrek SDKs/submodules.
- Must not depend on another workflow contribution, including preprocessing, detection, segmentation, thermal, perimeter or forecasting implementations elsewhere here.
- Must be independently installable, executable and testable; own input preparation, processing/inference, postprocessing, configuration, containers, tests and examples.
- Contributor must primarily modify `workflows/wildfire/multisensor-detection/`; limited adapter duplication is acceptable.
- Public third-party algorithms/models are selected and verified within this contribution; no unfinished shared model, tiling, polygonization, fusion or benchmark task is a prerequisite.

## Out of scope

Calling other workflow implementations, distributed fusion, proprietary multisensor adapters and operational validation claims. No satellite scheduling, distributed task placement, SLO orchestration, satellite communication, split computing, constellation simulation, proprietary integrations or production execution runtime. No contributor assignment is implied.

## References

- https://firms.modaps.eosdis.nasa.gov/
- https://rasterio.readthedocs.io/en/stable/topics/reproject.html

Official/scientific references were checked during foundation preparation (2026-11-28). These establish methods/APIs, not endorsement or a verified pretrained-weight license. Verify chosen artifacts and scientific suitability independently. See repository `docs/workflow-contracts.md`, `docs/component-contracts.md`, `docs/benchmarking.md` and `examples/reference-workflow/` for implemented contracts.
