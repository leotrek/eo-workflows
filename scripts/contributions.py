"""Discover complete contributions and run each in its own isolated environment."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def discover():
    return sorted(
        [
            p
            for p in list((ROOT / "workflows").glob("*/*")) + list((ROOT / "benchmarks").glob("*"))
            if (p / "run.py").is_file() and (p / "requirements.txt").is_file()
        ]
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base")
    parser.add_argument("--run")
    args = parser.parse_args()
    if args.run:
        path = (ROOT / args.run).resolve()
        if path not in discover():
            parser.error("not a complete discovered contribution")
        with tempfile.TemporaryDirectory(prefix="eo-contribution-") as temp:
            env = Path(temp) / "env"
            subprocess.run([sys.executable, "-m", "venv", str(env)], check=True)
            python = env / "bin/python"
            subprocess.run(
                [
                    str(python),
                    "-m",
                    "pip",
                    "install",
                    str(ROOT),
                    "pytest",
                    "-r",
                    str(path / "requirements.txt"),
                ],
                check=True,
            )
            subprocess.run([str(python), "-m", "pytest", "tests"], cwd=path, check=True)
        return
    changed = None
    if args.base:
        changed = subprocess.check_output(
            ["git", "diff", "--name-only", args.base, "HEAD"], cwd=ROOT, text=True
        ).splitlines()
    foundation = changed is None or any(
        p.startswith(("src/", "schemas/", "scripts/", ".github/", "templates/"))
        or p == "pyproject.toml"
        for p in changed
    )
    paths = [
        str(p.relative_to(ROOT))
        for p in discover()
        if foundation or any(c.startswith(str(p.relative_to(ROOT)) + "/") for c in changed or [])
    ]
    print(json.dumps({"directory": paths}))


if __name__ == "__main__":
    main()
