# Contributing

Choose an unassigned complete contribution from docs/roadmap.md and discuss scope on its issue. Thematic milestones can advance simultaneously. No issue depends on another issue or workflow. Keep primary edits inside the assigned contribution directory.

Start from templates/workflow and the executable examples/reference-workflow. Provide input preparation, processing, inference where applicable, postprocessing, local dependency pins, configs, component contracts, run.py, workflow.yaml, Dockerfile, optional compose.yaml, synthetic fixtures, independent tests, examples and README. Declare unsupported architectures and GPU requirements; default to CPU.

Document one standalone command and separate component commands. Use /input/input-manifest.json, /input/input-artifacts, /config/config.yaml and /output/{output-manifest.json,execution-result.json,output-artifacts}. Allow path overrides. Inputs are read-only; output paths remain relative. Exit codes: 0 success, 1 failure, 2 invalid inputs, 3 missing dependencies, 4 unsupported hardware, 5 explicitly supported partial results. Emit JSON logs, close resources and never require interaction or output uploads.

Validate input/output contracts and checksums. Preserve CRS, transform, nodata, timestamps and provenance where applicable. Include malformed inputs, empty scenes, all-nodata, invalid CRS, boundary geometries and deterministic end-to-end tests as appropriate. Standard tests use synthetic data and run offline without credentials, GPUs or sibling repositories. Hardware tests must be optional.

Provide non-root OCI images, read-only input mounts and writable outputs without privileged execution or host networking. Separate acquisition from offline inference; never download weights implicitly. Record dependency and image versions and third-party notices.

Benchmark end-to-end and stage latency, payload sizes and available resources. Describe clock, repetitions, warmup, hardware, software and measurement boundaries. Null unknown metrics; distinguish estimates. Energy requires units, instrumentation and boundaries. Empty input reduction is null. Local timing does not measure sensing-to-delivery or downlink improvement.

Track code, dataset, architecture, weights and image licenses separately in LICENSES.md. Verify artifact checksums and redistribution permission. Avoid large committed artifacts. No model is approved by its mention in an issue.

Before a pull request, run your independent tests and foundation checks where shared contracts change; document installation, all commands, configuration, contracts, licensing, measured benchmarks and limitations. Include test evidence and synthetic-vs-real evaluation distinctions. CI automatically discovers runnable contributions; no central workflow edit is required. Complex end-to-end contributions are not good first issues.
