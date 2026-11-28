# Background and motivation

EO intelligence must turn large imagery into useful compact products on ordinary computers and resource-constrained edge devices. This complete contribution can begin immediately using the implemented foundation contracts and public algorithms; its milestone is thematic, not a dependency.

## Objective

Accept independently supplied optical or multispectral satellite imagery and produce compact geolocated active-fire alerts.

## Implementation location

`workflows/wildfire/active-fire-detection/`. Primarily modify this directory. Expected structure: `run.py`, `workflow.yaml`, `requirements.txt`, `Dockerfile`, optional `compose.yaml`, `configs/default.yaml`, `configs/edge.yaml`, `components/*/{main.py,component.yaml,requirements.txt,Dockerfile,README.md,tests/}`, `examples/`, `tests/fixtures/`, `tests/test_components.py`, `tests/test_end_to_end.py`, `benchmarks/`, `README.md`, `LICENSES.md`, and `models/metadata.yaml` when models apply. Adapt stage names to the algorithm; do not create meaningless inference stages.

## Technical requirements

Inputs: GeoTIFF optical/multispectral scenes with band, sensor and acquisition metadata; JSON configuration.

Outputs: Wildfire alert JSON; GeoJSON detection features; execution results; standardized benchmark JSON.

- Select an independently available satellite detection model or established spectral/contextual algorithm; verify sensor suitability, model availability and licensing before selection.
- Validate imagery, sensor metadata, acquisition timestamps, CRS, bands, nodata and valid observations.
- Implement band selection, radiometric scaling/normalization and configurable detection thresholds.
- Generate wildfire presence detections, geolocated features and confidence scores only where justified by the method.
- Preserve timestamps and provenance; document image-level detection spatial precision and avoid inventing exact perimeters.
- Generate compact alert JSON and GeoJSON plus execution metadata and benchmark results.
- Measure end-to-end processing latency, input/output bytes and data volume reduction.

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

- [ ] Select an independently available satellite detection model or established spectral/contextual algorithm; verify sensor suitability, model availability and licensing before selection.
- [ ] Validate imagery, sensor metadata, acquisition timestamps, CRS, bands, nodata and valid observations.
- [ ] Implement band selection, radiometric scaling/normalization and configurable detection thresholds.
- [ ] Generate wildfire presence detections, geolocated features and confidence scores only where justified by the method.
- [ ] Preserve timestamps and provenance; document image-level detection spatial precision and avoid inventing exact perimeters.
- [ ] Generate compact alert JSON and GeoJSON plus execution metadata and benchmark results.
- [ ] Measure end-to-end processing latency, input/output bytes and data volume reduction.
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
- Contributor must primarily modify `workflows/wildfire/active-fire-detection/`; limited adapter duplication is acceptable.
- Public third-party algorithms/models are selected and verified within this contribution; no unfinished shared model, tiling, polygonization, fusion or benchmark task is a prerequisite.

## Out of scope

Production emergency alerts, segmentation model development, full perimeter reconstruction and forecasting. No satellite scheduling, distributed task placement, SLO orchestration, satellite communication, split computing, constellation simulation, proprietary integrations or production execution runtime. No contributor assignment is implied.

## References

- https://firms.modaps.eosdis.nasa.gov/
- https://rasterio.readthedocs.io/en/stable/topics/features.html

Official/scientific references were checked during foundation preparation (2026-11-28). These establish methods/APIs, not endorsement or a verified pretrained-weight license. Verify chosen artifacts and scientific suitability independently. See repository `docs/workflow-contracts.md`, `docs/component-contracts.md`, `docs/benchmarking.md` and `examples/reference-workflow/` for implemented contracts.
