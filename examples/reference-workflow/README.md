# Synthetic reference workflow

Run the installation, local execution and Docker commands in ../../README.md. Each stage also runs with `python components/STAGE/main.py --input INPUT --output OUTPUT --config configs/default.yaml` from this directory.

Stages: prepare generates a deterministic three-band float32 GeoTIFF (EPSG:32633, 10 m pixels, nodata -9999); process calculates (band3-band1)/(band3+band1), masking zero denominators; export thresholds the index into a uint8 GeoTIFF (nodata 255). CRS, affine transform, extent and valid-pixel masks are preserved. Configuration controls size (2–2048) and threshold. No network, weights, credentials or GPU are used.

Preparation expects input/input-manifest.json with an empty artifacts list. Subsequent stages consume exactly one named GeoTIFF (image or index), with verified size/checksum and a local relative path. To run stages independently, copy the preceding output-manifest.json to input-manifest.json beside its output-artifacts directory. The runner performs that handoff automatically. Every stage emits a manifest and result; the runner emits final relative paths and benchmark.json. Run pytest tests and component-local tests independently.

Timing and byte reduction describe synthetic local processing only. Peak memory and energy are unmeasured. This is not a scientific wildfire detector. AMD64/ARM64 image targets depend on available wheels; actual hardware tests are required for compatibility claims.
