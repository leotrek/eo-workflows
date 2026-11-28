"""Deterministic synthetic demonstration, not a wildfire detector."""

import argparse
import hashlib
import json
import os
import time
from pathlib import Path

from eo_workflows.core.artifacts import Artifact, ArtifactManifest
from eo_workflows.core.execution import ExecutionResult
from eo_workflows.core.validation import contained, read_document, validate_artifact_files


def execute(stage, argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path(os.getenv("EO_INPUT", "/input")))
    parser.add_argument("--output", type=Path, default=Path(os.getenv("EO_OUTPUT", "/output")))
    parser.add_argument(
        "--config", type=Path, default=Path(os.getenv("EO_CONFIG", "/config/config.yaml"))
    )
    args = parser.parse_args(argv)
    unsafe = args.output.resolve().is_relative_to(
        args.input.resolve()
    ) or args.input.resolve().is_relative_to(args.output.resolve())
    if unsafe or (args.output.exists() and any(args.output.iterdir())):
        print(
            json.dumps(
                {
                    "component_id": stage,
                    "status": "invalid_inputs",
                    "errors": ["input/output must be disjoint and output must be empty"],
                }
            ),
            flush=True,
        )
        return 2
    start = time.perf_counter()
    args.output.mkdir(parents=True, exist_ok=True)
    status, errors, artifacts, input_bytes = "success", [], [], 0
    code = 0
    try:
        manifest = ArtifactManifest.model_validate(
            read_document(args.input / "input-manifest.json")
        )
        validate_artifact_files(manifest, args.input)
        config = read_document(args.config)
        if not isinstance(config, dict):
            raise ValueError("configuration must be a mapping")
        input_bytes = sum(a.size_bytes for a in manifest.artifacts)
        import numpy as np
        import rasterio
        from rasterio.transform import from_origin

        target = args.output / "output-artifacts"
        target.mkdir(exist_ok=True)
        if stage == "prepare":
            if manifest.artifacts:
                raise ValueError("preparation expects an empty manifest")
            size = int(config.get("size", 32))
            if not 2 <= size <= 2048:
                raise ValueError("size must be between 2 and 2048")
            y, x = np.mgrid[:size, :size]
            data = np.stack([(x + 1) / size, (y + 1) / size, (x + y + 1) / (2 * size)]).astype(
                "float32"
            )
            profile = dict(
                driver="GTiff",
                width=size,
                height=size,
                count=3,
                dtype="float32",
                crs="EPSG:32633",
                transform=from_origin(500000, 5300000, 10, 10),
                nodata=-9999,
            )
            filename, identifier = "synthetic.tif", "image"
        else:
            expected = "image" if stage == "process" else "index"
            if (
                len(manifest.artifacts) != 1
                or manifest.artifacts[0].id != expected
                or manifest.artifacts[0].format != "geotiff"
            ):
                raise ValueError(f"expected one geotiff artifact named {expected}")
            with rasterio.open(contained(args.input, manifest.artifacts[0].path)) as src:
                if src.crs is None or src.count != (3 if stage == "process" else 1):
                    raise ValueError("invalid raster CRS or band count")
                profile = src.profile.copy()
                source = src.read(masked=True)
                if stage == "process":
                    denominator = source[2] + source[0]
                    data = (
                        np.ma.divide(source[2] - source[0], np.ma.masked_equal(denominator, 0))[
                            None, ...
                        ]
                        .filled(-9999)
                        .astype("float32")
                    )
                    filename, identifier = "index.tif", "index"
                    profile.update(count=1, dtype="float32", nodata=-9999)
                else:
                    threshold = float(config.get("threshold", 0.15))
                    if not np.isfinite(threshold):
                        raise ValueError("threshold must be finite")
                    data = (source > threshold).astype("uint8").filled(255)
                    filename, identifier = "mask.tif", "mask"
                    profile.update(count=1, dtype="uint8", nodata=255)
        path = target / filename
        with rasterio.open(path, "w", **profile) as dst:
            dst.write(data)
        with rasterio.open(path) as src:
            artifact = Artifact(
                id=identifier,
                type="raster",
                format="geotiff",
                path=f"output-artifacts/{filename}",
                media_type="image/tiff",
                size_bytes=path.stat().st_size,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                crs=str(src.crs),
                bbox=tuple(src.bounds),
                raster_dimensions=(src.width, src.height),
                bands=[f"band-{i + 1}" for i in range(src.count)],
                spatial_resolution=src.res,
                nodata=src.nodata,
                acquisition_timestamp=manifest.artifacts[0].acquisition_timestamp
                if manifest.artifacts
                else None,
                sensor=manifest.artifacts[0].sensor if manifest.artifacts else "synthetic",
            )
        artifacts = [artifact]
        (args.output / "output-manifest.json").write_text(
            ArtifactManifest(artifacts=artifacts).model_dump_json(indent=2)
        )
    except ImportError as error:
        status, code, errors = "missing_dependencies", 3, [str(error)]
    except (ValueError, OSError, TypeError, KeyError) as error:
        status, code, errors = "invalid_inputs", 2, [str(error)]
    except Exception as error:
        status, code, errors = "failed", 1, [str(error)]
    result = ExecutionResult(
        component_id=stage,
        status=status,
        execution_time_ms=(time.perf_counter() - start) * 1000,
        input_bytes=input_bytes,
        output_bytes=sum(a.size_bytes for a in artifacts),
        outputs=artifacts,
        errors=errors,
    )
    (args.output / "execution-result.json").write_text(result.model_dump_json(indent=2))
    print(json.dumps({"component_id": stage, "status": status, "errors": errors}), flush=True)
    return code
