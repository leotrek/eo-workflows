# Workflow Contracts

workflow.schema.json validates name, version, domain, inputs, outputs, components and connections. The CLI additionally resolves local component manifests, checks unique IDs, port references, matching formats, required input bindings and topological component order. Outputs must name an existing source port. Component references stay within the workflow directory. Configuration is local and declarative; the reference runner is intentionally fixed to its three stages.
