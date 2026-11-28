# Repository instructions

Implement only the authorized scope. Keep eo-workflows independent of every other LeoTrek repository, SDK and unfinished contribution. No Git submodules. Never copy proprietary code or configuration. Each workflow owns dependencies, configuration, inputs, outputs, containers, fixtures, tests and documentation. Prefer limited adapter duplication over coupling contributions.

Keep the base package free of geospatial and ML frameworks. Reference dependencies are optional. Use portable file-based contracts, read-only inputs, designated output directories and noninteractive execution. Processing must work offline after artifacts are acquired. Validate geospatial metadata, nodata and checksums. Unknown metrics remain null; never fabricate benchmarks or real-world accuracy.

Run pytest, Ruff format/check, mypy and package builds for foundation changes. Discover contributions automatically; isolate their dependencies. Never implement distributed scheduling, satellite networking, proprietary adapters or production orchestration. Never publish images automatically. Preserve third-party license provenance. Do not modify other contribution directories without a concrete foundation reason.
