"""Export public JSON Schemas from the canonical Pydantic contracts."""

import argparse
import json
from pathlib import Path

from eo_workflows.core.metadata import MODELS

parser = argparse.ArgumentParser()
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
for kind, model in MODELS.items():
    name = "execution-result" if kind == "result" else kind
    path = Path("schemas") / f"{name}.schema.json"
    content = json.dumps(model.model_json_schema(by_alias=True), indent=2) + "\n"
    if args.check:
        if not path.exists() or path.read_text() != content:
            raise SystemExit(f"Schema drift: {path}")
    else:
        path.parent.mkdir(exist_ok=True)
        path.write_text(content)
