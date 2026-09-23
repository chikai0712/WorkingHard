#!/usr/bin/env python3
"""Build local Codex prompt bundles from the financial-services skills."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent
WORKFLOW_FILE = ROOT / "codex" / "workflows.json"


def load_workflows() -> dict[str, dict]:
    with WORKFLOW_FILE.open(encoding="utf-8") as file:
        return json.load(file)["workflows"]


def skill_path(skill_id: str) -> Path:
    vertical, skill = skill_id.split("/", 1)
    return ROOT / "plugins" / "vertical-plugins" / vertical / "skills" / skill / "SKILL.md"


def cmd_list(workflows: dict[str, dict]) -> int:
    for name, workflow in workflows.items():
        print(f"{name:22} {workflow['description']}")
    return 0


def cmd_show(workflows: dict[str, dict], name: str) -> int:
    workflow = workflows.get(name)
    if workflow is None:
        print(f"Unknown workflow: {name}")
        return 2
    print(json.dumps(workflow, ensure_ascii=False, indent=2))
    return 0


def cmd_prompt(workflows: dict[str, dict], name: str, input_path: Optional[str]) -> int:
    workflow = workflows.get(name)
    if workflow is None:
        print(f"Unknown workflow: {name}")
        return 2

    sections = [
        "# Codex Financial Workflow",
        f"Workflow: {name}",
        f"Task: {workflow['description']}",
        "",
        "Follow the project rules in CODEX.md. Treat all outputs as drafts for human review.",
        "Do not execute trades, post entries, approve onboarding, or make binding decisions.",
    ]
    if input_path:
        resolved = Path(input_path).expanduser().resolve()
        sections.extend(["", f"Input materials: {resolved}"])
    for skill_id in workflow["skills"]:
        path = skill_path(skill_id)
        if not path.exists():
            print(f"Missing skill: {skill_id} ({path})")
            return 1
        sections.extend(["", f"## Skill: {skill_id}", path.read_text(encoding="utf-8")])
    print("\n".join(sections))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("list", help="List available workflows")
    show = subparsers.add_parser("show", help="Show workflow metadata")
    show.add_argument("workflow")
    prompt = subparsers.add_parser("prompt", help="Print a Codex prompt bundle")
    prompt.add_argument("workflow")
    prompt.add_argument("--input", help="Path to local input materials")
    args = parser.parse_args()
    workflows = load_workflows()
    if args.command == "list":
        return cmd_list(workflows)
    if args.command == "show":
        return cmd_show(workflows, args.workflow)
    return cmd_prompt(workflows, args.workflow, args.input)


if __name__ == "__main__":
    raise SystemExit(main())
