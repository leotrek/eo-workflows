"""Idempotently publish the eight complete contributions; never close or assign issues."""

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def gh(*args):
    return subprocess.check_output(["gh", *args], cwd=ROOT, text=True).strip()


def api(endpoint, *args):
    return json.loads(gh("api", endpoint, *args))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--repo", required=True, help="Explicit owner/repository; no inferred destination"
    )
    parser.add_argument(
        "--publish", action="store_true", help="Create missing labels/milestones/issues"
    )
    args = parser.parse_args()
    gh("auth", "status")
    repository = json.loads(
        gh("repo", "view", args.repo, "--json", "nameWithOwner,hasIssuesEnabled,url")
    )
    if not repository["hasIssuesEnabled"]:
        parser.error("GitHub issues must already be enabled")
    specs = json.loads((ROOT / "docs/contribution-issues/manifest.json").read_text())
    existing = json.loads(
        gh(
            "issue",
            "list",
            "-R",
            args.repo,
            "--state",
            "all",
            "--limit",
            "1000",
            "--json",
            "number,title,state,url",
        )
    )
    labels = {x["name"] for x in api(f"repos/{args.repo}/labels?per_page=100")}
    milestones = {
        x["title"]: x["number"] for x in api(f"repos/{args.repo}/milestones?state=all&per_page=100")
    }
    all_labels = set(
        "workflow benchmark reference-application wildfire active-fire-detection segmentation burned-area-mapping thermal-anomaly multisensor fire-perimeter forecasting earth-observation geospatial preprocessing inference postprocessing containerization onnx docker arm64 amd64 edge-computing space-computing performance data-reduction energy-efficiency beginner intermediate advanced enhancement documentation testing".split()
    ) | {"help wanted", "good first issue"}
    published = []
    for spec in specs:
        matches = [x for x in existing if x["title"] == spec["title"]]
        if len(matches) > 1:
            parser.error(
                f"Duplicate existing issues for {spec['title']}; maintainer review required"
            )
        if matches and matches[0]["state"] != "OPEN":
            parser.error(
                f"Existing closed contribution {matches[0]['url']}; maintainer review required"
            )
        text = (ROOT / spec["draft"]).read_text()
        for heading in [
            "Background and motivation",
            "Objective",
            "Implementation location",
            "Technical requirements",
            "Execution requirements",
            "Testing requirements",
            "Acceptance criteria",
            "Documentation requirements",
            "Expected deliverables",
            "Independence requirements",
            "Out of scope",
            "References",
        ]:
            if heading not in text:
                parser.error(f"Missing {heading}: {spec['draft']}")
        if "good first issue" in spec["labels"]:
            parser.error("Complex contributions must not be classified as good first issues")
    # No writes until all drafts and existing exact matches pass inspection.
    if args.publish:
        for label in sorted(all_labels - labels):
            gh(
                "label",
                "create",
                label,
                "-R",
                args.repo,
                "--color",
                "276B83",
                "--description",
                "EO independent contribution taxonomy",
            )
        for title in sorted({s["milestone"] for s in specs} - milestones.keys()):
            item = api(
                f"repos/{args.repo}/milestones",
                "-f",
                f"title={title}",
                "-f",
                "description=Independent thematic contributions; may progress simultaneously.",
            )
            milestones[title] = item["number"]
    for spec in specs:
        match = next((x for x in existing if x["title"] == spec["title"]), None)
        if not match and args.publish:
            url = gh(
                "issue",
                "create",
                "-R",
                args.repo,
                "--title",
                spec["title"],
                "--body-file",
                str(ROOT / spec["draft"]),
                "--milestone",
                spec["milestone"],
                *sum([["--label", label] for label in spec["labels"]], []),
            )
            match = json.loads(gh("issue", "view", url, "--json", "number,url,state,title"))
        if match:
            if args.publish:
                # Reconcile only the complete matching issue; never close or assign contributors.
                gh(
                    "issue",
                    "edit",
                    str(match["number"]),
                    "-R",
                    args.repo,
                    "--body-file",
                    str(ROOT / spec["draft"]),
                    "--milestone",
                    spec["milestone"],
                    "--add-label",
                    ",".join(spec["labels"]),
                )
            published.append({**spec, **match})
        else:
            print(f"Ready: {spec['title']} -> {spec['directory']}")
    if args.publish:
        (ROOT / "docs/contribution-issues/published.json").write_text(
            json.dumps(published, indent=2) + "\n"
        )
        lines = [
            "# Independent contribution roadmap",
            "",
            "All milestones are thematic and may progress simultaneously. No issue depends on another contribution.",
            "",
        ]
        for record in published:
            lines.append(
                f"- [#{record['number']}: {record['title']}]({record['url']}) — `{record['directory']}/` — {record['milestone']}"
            )
            path = ROOT / record["directory"] / "README.md"
            path.write_text(
                f"# {record['title'].removeprefix('Implement ')}\n\nReserved for independent community implementation.\n\nContribution: [#{record['number']}]({record['url']})\n\nOwn all inputs, processing, outputs, dependencies, containers, tests, examples and documentation here. No dependency on another contribution or LeoTrek repository is permitted.\n"
            )
        (ROOT / "docs/roadmap.md").write_text("\n".join(lines) + "\n")
        for record in published:
            state = json.loads(
                gh(
                    "issue",
                    "view",
                    str(record["number"]),
                    "-R",
                    args.repo,
                    "--json",
                    "state,labels,milestone,url",
                )
            )
            if (
                state["state"] != "OPEN"
                or state["milestone"]["title"] != record["milestone"]
                or not set(record["labels"]) <= {x["name"] for x in state["labels"]}
            ):
                raise SystemExit(f"Published issue verification failed: {record['url']}")
        print(f"Verified {len(published)} open contributions in {repository['url']}")
    else:
        print(
            "Dry run only. Inspect overlaps and associated PRs before --publish; existing issues are never closed."
        )


if __name__ == "__main__":
    main()
