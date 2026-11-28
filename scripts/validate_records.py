"""Validate checked-in metadata and optionally a generated output tree."""

import argparse
from pathlib import Path

from eo_workflows.core.metadata import MODELS
from eo_workflows.core.validation import read_document, validate_workflow

parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path)
args = parser.parse_args()
for root in [Path("examples"), Path("workflows"), Path("benchmarks")]:
    for path in root.rglob("workflow.yaml"):
        validate_workflow(path)
    for path in root.rglob("component.yaml"):
        MODELS["component"].model_validate(read_document(path))
    for path in root.rglob("*manifest.json"):
        MODELS["artifact-manifest"].model_validate(read_document(path))
if args.output:
    for pattern, kind in [
        ("*manifest.json", "artifact-manifest"),
        ("execution-result.json", "result"),
        ("benchmark.json", "benchmark"),
    ]:
        for path in args.output.rglob(pattern):
            MODELS[kind].model_validate(read_document(path))
print("All discovered metadata records valid")
