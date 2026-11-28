class ContractError(ValueError):
    """Invalid file-based execution contract."""


EXIT_CODES = {
    "success": 0,
    "failed": 1,
    "invalid_inputs": 2,
    "missing_dependencies": 3,
    "unsupported_hardware": 4,
    "partial": 5,
}
