"""Discovery must support independent workflow and top-level benchmark directories."""

import importlib.util
from pathlib import Path


def test_complete_contributions_only(tmp_path):
    spec = importlib.util.spec_from_file_location("contributions", Path("scripts/contributions.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = tmp_path
    complete = [tmp_path / "workflows/wildfire/example", tmp_path / "benchmarks/e2e-performance"]
    for path in complete:
        path.mkdir(parents=True)
        (path / "run.py").write_text("")
        (path / "requirements.txt").write_text("")
    reserved = tmp_path / "workflows/wildfire/reserved"
    reserved.mkdir()
    (reserved / "README.md").write_text("Reserved")
    assert module.discover() == sorted(complete)


def test_ci_yaml_parses():
    import yaml

    for path in Path(".github").rglob("*.yml"):
        assert isinstance(yaml.safe_load(path.read_text()), dict)
