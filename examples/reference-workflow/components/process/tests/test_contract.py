from pathlib import Path

from eo_workflows.core.contracts import Component
from eo_workflows.core.validation import read_document


def test_component_contract():
    path = Path(__file__).parents[1] / "component.yaml"
    assert Component.model_validate(read_document(path)).id == "process"
