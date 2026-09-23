#!/usr/bin/env python3
"""Validate Codex workflow mappings and referenced local skills."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_FILE = ROOT / "codex" / "workflows.json"


def main() -> int:
    errors: list[str] = []
    for required in (ROOT / "CODEX.md", ROOT / "codex_financial.py", WORKFLOW_FILE):
        if not required.exists():
            errors.append(f"missing required file: {required.relative_to(ROOT)}")

    if errors:
        print("\n".join(errors))
        return 1

    data = json.loads(WORKFLOW_FILE.read_text(encoding="utf-8"))
    workflows = data.get("workflows", {})
    if not workflows:
        errors.append("no workflows defined")

    for name, workflow in workflows.items():
        skills = workflow.get("skills", [])
        if not skills:
            errors.append(f"{name}: no skills")
        for skill_id in skills:
            parts = skill_id.split("/", 1)
            if len(parts) != 2:
                errors.append(f"{name}: invalid skill id {skill_id}")
                continue
            path = ROOT / "plugins" / "vertical-plugins" / parts[0] / "skills" / parts[1] / "SKILL.md"
            if not path.exists():
                errors.append(f"{name}: missing skill {skill_id}")

    if errors:
        print("Codex validation failed:")
        print("\n".join(f"- {error}" for error in errors))
        return 1

    print(f"Codex validation passed: {len(workflows)} workflows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
