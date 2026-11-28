# Architecture

The lightweight foundation contains metadata, artifact, execution and benchmark models. Workflow manifests describe logical data dependencies only. Components run as independent processes; the reference runner executes its three known stages sequentially. There is no general orchestration engine, scheduler, placement policy or satellite interface. Standard formats provide interoperability. Contribution-local adapters may be duplicated to maintain independence.
