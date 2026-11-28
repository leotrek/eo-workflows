"""Create a runnable independent synthetic starting point in a new directory."""

import argparse
import shutil
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("destination", type=Path)
args = parser.parse_args()
source = Path(__file__).resolve().parents[2] / "examples/reference-workflow"
if args.destination.exists():
    parser.error("destination must not exist")
shutil.copytree(
    source,
    args.destination,
    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "output"),
)
print(
    "Copied executable scaffold. Rename IDs, implement your algorithm, update contracts and own all dependencies locally."
)
