# Development

Install .[dev,reference]. Run python -m pytest, ruff check ., ruff format --check ., mypy, python scripts/export_schemas.py --check and python -m build. Python 3.11–3.13 is the reference compatibility range; the base remains Python >=3.11. All tests are offline after dependencies are installed. Optional hardware testing belongs to contribution-specific markers.
