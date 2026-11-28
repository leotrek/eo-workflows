# Contribution publication

The eight detailed Markdown drafts and manifest define complete contributions with disjoint directories. Verify foundation tests, schemas, CLI, reference workflow, container execution and remote foundation availability before publication.

```bash
python scripts/publish_contribution_issues.py --repo leotrek/eo-workflows
python scripts/publish_contribution_issues.py --repo leotrek/eo-workflows --publish
```

The first command is read-only. Review all existing issues and associated pull requests for overlapping scope before publishing. The publisher checks authentication, repository access, issue enablement and draft completeness, inspects labels/milestones/issues, reuses exact titles and refuses duplicate or closed matching contributions. It creates only missing labels and thematic milestones, never assigns contributors or closes issues, records actual URLs and updates the roadmap and reserved READMEs. Re-running reconciles matching issue bodies and taxonomy without duplicates. Non-exact overlapping issues require maintainer consolidation before using --publish; no automatic closures occur.

The verified target is `leotrek/eo-workflows`. The manifest specifies all issue labels and six simultaneous thematic milestones. All eight issues are published; `published.json` records verified actual URLs and assignments. Re-running the read-only command matched all eight existing issues without creating duplicates.
