# Workflow template

Copy the relevant executable reference files from examples/reference-workflow into your assigned directory. Rename IDs, declare local dependencies, and replace synthetic behavior. Keep all inputs, outputs, configuration, containers, tests and documentation local. Validate against schemas/workflow.schema.json. Never depend on another contribution. Include LICENSES.md and measured benchmarks with explicit boundaries.

From the repository root, generate a complete executable starting point in a new directory:

```bash
python templates/workflow/create.py /tmp/my-independent-workflow
```

Install its requirements plus the lightweight foundation contract package. Copy and adapt its component metadata and tests rather than importing another workflow. The copied Dockerfiles initially use the foundation repository build context; change their COPY paths/build context when moving into a contribution directory and document the result.
