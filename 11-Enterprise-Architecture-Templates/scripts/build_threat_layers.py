#!/usr/bin/env python3
"""Build ATT&CK Navigator layers for the online-gaming (slots) and payment threat profile.

Profiles:
  - Online gaming / slots : APT41 (G0096) + Winnti Group (G0044), plus campaigns attributed to APT41
  - Payment / casino      : APT38 (G0082), plus campaigns attributed to APT38
  - Combined              : techniques shared by both profiles are highlighted first

Usage:
  curl -LO https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/enterprise-attack/enterprise-attack.json
  python3 scripts/build_threat_layers.py enterprise-attack.json 04-security-governance-mitre/mitre-attack/

Layer content derived from MITRE ATT&CK(R), (c) The MITRE Corporation, used under the ATT&CK Terms of Use.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Set

NAVIGATOR_VERSION = "5.1.0"
LAYER_FORMAT = "4.5"

PROFILES = {
    "gaming": {"groups": ["G0096", "G0044"], "label": "Online gaming / slots (APT41 + Winnti)"},
    "payment": {"groups": ["G0082"], "label": "Payment / casino (APT38)"},
}

COLOR_GAMING = "#f4a261"
COLOR_PAYMENT = "#4ea8de"
COLOR_BOTH = "#e63946"


def ext_id(obj: dict) -> str | None:
    for ref in obj.get("external_references", []):
        if ref.get("source_name") == "mitre-attack":
            return ref.get("external_id")
    return None


def live(obj: dict) -> bool:
    return not obj.get("revoked") and not obj.get("x_mitre_deprecated")


def clean(text: str, limit: int = 220) -> str:
    text = re.sub(r"\(Citation:[^)]*\)", "", text or "")
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def load(bundle_path: Path):
    objects = json.loads(bundle_path.read_text(encoding="utf-8"))["objects"]
    by_id = {o["id"]: o for o in objects}
    version = next((o.get("x_mitre_version") for o in objects if o["type"] == "x-mitre-collection"), "unknown")
    return objects, by_id, version


def collect(objects, by_id, group_ids: List[str]) -> Dict[str, dict]:
    """technique_id -> {name, tactics, sources:set, notes:list}"""
    groups = {o["id"]: o for o in objects if o["type"] == "intrusion-set" and live(o) and ext_id(o) in group_ids}
    sources = dict(groups)
    # campaigns attributed to these groups
    for rel in objects:
        if rel["type"] == "relationship" and rel["relationship_type"] == "attributed-to" and live(rel):
            if rel["target_ref"] in groups and rel["source_ref"] in by_id and live(by_id[rel["source_ref"]]):
                sources[rel["source_ref"]] = by_id[rel["source_ref"]]

    result: Dict[str, dict] = {}
    for rel in objects:
        if rel["type"] != "relationship" or rel["relationship_type"] != "uses" or not live(rel):
            continue
        if rel["source_ref"] not in sources:
            continue
        tech = by_id.get(rel["target_ref"])
        if not tech or tech["type"] != "attack-pattern" or not live(tech):
            continue
        tid = ext_id(tech)
        src = sources[rel["source_ref"]]
        src_label = f"{ext_id(src)} {src['name']}"
        entry = result.setdefault(
            tid,
            {
                "name": tech["name"],
                "tactics": [p["phase_name"] for p in tech.get("kill_chain_phases", [])],
                "sources": set(),
                "notes": [],
            },
        )
        entry["sources"].add(src_label)
        if rel.get("description"):
            entry["notes"].append(f"[{src_label}] {clean(rel['description'])}")
    return result


def technique_entries(techs: Dict[str, dict], color_for, score_for, comment_prefix_for) -> List[dict]:
    entries: List[dict] = []
    parents_with_subs: Set[str] = {t.split(".")[0] for t in techs if "." in t}
    for tid in sorted(techs, key=lambda t: [int(x) if x.isdigit() else x for x in re.split(r"[T.]", t) if x]):
        info = techs[tid]
        for tactic in info["tactics"]:
            entries.append(
                {
                    "techniqueID": tid,
                    "tactic": tactic,
                    "score": score_for(tid),
                    "color": color_for(tid),
                    "comment": (comment_prefix_for(tid) + " | ".join(info["notes"][:2]))[:600],
                    "enabled": True,
                    "metadata": [{"name": "source", "value": ", ".join(sorted(info["sources"]))}],
                    "showSubtechniques": tid in parents_with_subs,
                }
            )
    # Expand parents that have annotated sub-techniques even if the parent itself is not mapped
    for parent in sorted(parents_with_subs - set(techs)):
        entries.append({"techniqueID": parent, "showSubtechniques": True})
    return entries


def base_layer(name: str, description: str, attack_version: str) -> dict:
    return {
        "name": name,
        "versions": {"attack": attack_version.split(".")[0], "navigator": NAVIGATOR_VERSION, "layer": LAYER_FORMAT},
        "domain": "enterprise-attack",
        "description": description,
        "sorting": 3,  # descending score
        "layout": {
            "layout": "side",
            "aggregateFunction": "max",
            "showID": True,
            "showName": True,
            "showAggregateScores": True,
            "countUnscored": False,
            "expandedSubtechniques": "annotated",
        },
        "hideDisabled": False,
        "selectTechniquesAcrossTactics": True,
        "selectSubtechniquesWithParent": False,
        "selectVisibleTechniques": False,
        "metadata": [
            {"name": "attack_data_version", "value": attack_version},
            {"name": "generator", "value": "scripts/build_threat_layers.py"},
            {"name": "attribution", "value": "MITRE ATT&CK(R), (c) The MITRE Corporation"},
        ],
    }


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    objects, by_id, version = load(Path(sys.argv[1]))
    out_dir = Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)

    gaming = collect(objects, by_id, PROFILES["gaming"]["groups"])
    payment = collect(objects, by_id, PROFILES["payment"]["groups"])

    # Single-profile layers
    for key, techs, color in (("gaming", gaming, COLOR_GAMING), ("payment", payment, COLOR_PAYMENT)):
        layer = base_layer(
            f"Threat profile: {PROFILES[key]['label']} (ATT&CK v{version})",
            f"Techniques used by {PROFILES[key]['label']} and their attributed campaigns. "
            "Score 1 = used by the profile. Comments quote ATT&CK procedure notes.",
            version,
        )
        layer["techniques"] = technique_entries(techs, lambda t: color, lambda t: 1, lambda t: "")
        layer["legendItems"] = [{"label": PROFILES[key]["label"], "color": color}]
        (out_dir / f"threat-profile-{key}-layer.json").write_text(
            json.dumps(layer, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    # Combined layer: shared techniques first (score 2), then single-profile (score 1)
    combined: Dict[str, dict] = {}
    for tid, info in list(gaming.items()) + list(payment.items()):
        merged = combined.setdefault(tid, {"name": info["name"], "tactics": info["tactics"], "sources": set(), "notes": []})
        merged["sources"] |= info["sources"]
        merged["notes"] += info["notes"]

    def membership(tid: str) -> str:
        return "both" if tid in gaming and tid in payment else ("gaming" if tid in gaming else "payment")

    colors = {"both": COLOR_BOTH, "gaming": COLOR_GAMING, "payment": COLOR_PAYMENT}
    prefixes = {"both": "[SHARED: gaming + payment] ", "gaming": "[GAMING] ", "payment": "[PAYMENT] "}
    layer = base_layer(
        f"Threat profile: Online gaming (slots) + Payment (ATT&CK v{version})",
        "Combined APT41 + Winnti (online gaming) and APT38 (payment / casino). "
        "Score 2 (red) = used by both profiles -> defend first; score 1 = single profile.",
        version,
    )
    layer["techniques"] = technique_entries(
        combined,
        lambda t: colors[membership(t)],
        lambda t: 2 if membership(t) == "both" else 1,
        lambda t: prefixes[membership(t)],
    )
    layer["legendItems"] = [
        {"label": "Shared by gaming + payment threats (defend first)", "color": COLOR_BOTH},
        {"label": "Online gaming / slots: APT41 + Winnti", "color": COLOR_GAMING},
        {"label": "Payment / casino: APT38", "color": COLOR_PAYMENT},
    ]
    (out_dir / "threat-profile-gaming-payment-combined-layer.json").write_text(
        json.dumps(layer, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    shared = sorted(t for t in combined if membership(t) == "both")
    print(f"ATT&CK {version}: gaming={len(gaming)} payment={len(payment)} combined={len(combined)} shared={len(shared)}")
    for t in shared:
        print(f"  {t} {combined[t]['name']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
