#!/usr/bin/env python3
"""Refresh EP002's tracked character registry from a validated local candidate.

Usage:
  python3 tools/update_ep002_character_registry.py \
    local-assets/created/EP002/stickman-suami-v10 --role suami

Only compact provenance/validation metadata is written to Git. Blend, GLB and
render outputs stay in ignored local-assets storage.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "assets/shorts-ep002/ASSET_REGISTRY.json"
MIRROR = ROOT / "production/SHORTS/EP002/assets/asset-registry.json"
ROLES = {"suami", "istri", "kurir", "penjaga_warung"}


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def update(role: str, candidate: Path) -> dict:
    rig_report = read_json(candidate / "stickman-rig-report.json")
    export_report = read_json(candidate / "stickman-glb-export-report.json")
    validation_report = read_json(candidate / "stickman-validation.json")
    checkpoint_report = read_json(candidate / "checkpoint-render-report.json")

    variant = next(row for row in rig_report["variants"] if row["role"] == role)
    glb_export = next(row for row in export_report["variants"] if row["role"] == role)
    validation = next(row for row in validation_report["characters"] if row["role"] == role)
    checkpoint = checkpoint_report["characters"][role]
    blend_path = candidate / "stickman_master.blend"
    glb_path = candidate / glb_export["path"]

    registry = read_json(CANONICAL)
    character = next(row for row in registry["characters"] if row["role"] == role)
    relative_blend = blend_path.relative_to(ROOT).as_posix()
    relative_glb = glb_path.relative_to(ROOT).as_posix()
    provenance = {
        "source_url": None,
        "creator": "ACAKADUL EP002 procedural Blender scripts",
        "license": "Original ACAKADUL project asset; procedural volumetric geometry and rig",
        "rights": "owner_authored_project_asset; apply project redistribution policy",
        "exists": True,
    }

    character.update({
        "status": "CREATE",
        "rig_family": rig_report["rig_family"],
        "collection": variant["collection"],
        "master_blend_path": relative_blend,
        "glb": {"path": relative_glb, "bytes": glb_path.stat().st_size},
        "armature_bones": variant["bone_count"],
        "animation_actions": sorted(variant["actions"].keys()),
        "checkpoint": {
            "status": "TECHNICAL_PASS; owner visual/acting review pending",
            "views": checkpoint["rendered_views"],
            "contact_sheet": f"{candidate.relative_to(ROOT).as_posix()}/checkpoints/{role}/contact-sheet.png",
            "master_action_contact_sheet": f"{candidate.relative_to(ROOT).as_posix()}/checkpoints/master_actions/contact-sheet.png",
            "motion_contact_sheets": {
                name: f"{candidate.relative_to(ROOT).as_posix()}/checkpoints/motion/{name}-contact-sheet.png"
                for name in checkpoint_report.get("motion_preview", {})
            },
            "motion_preview_count": len(checkpoint_report.get("motion_preview", {})),
        },
        "files": {
            "blend": {"path": relative_blend, "bytes": blend_path.stat().st_size,
                      "sha256": validation["blend"]["sha256"], **provenance},
            "glb": {"path": relative_glb, "bytes": glb_path.stat().st_size,
                    "sha256": validation["glb"]["sha256"], **provenance},
        },
        "validation": validation,
    })
    character["role_identity"] = variant.get("role_identity", character.get("role_identity", {}))

    # Old role exports remain intact, but candidates on a different contract are
    # not counted as members of the current shared master until regenerated.
    current_bones = set(variant["bone_names"])
    current_roles = []
    for row in registry["characters"]:
        if row["role"] == role:
            current_roles.append(role)
            row.pop("migration_status", None)
        elif set(row.get("validation", {}).get("blend", {}).get("checks", {}).get("bone_names", [])) == current_bones:
            current_roles.append(row["role"])
            row.pop("migration_status", None)
        else:
            row["status"] = "MODIFY"
            row["migration_status"] = "V01 candidate retained; rebuild on the current 43-bone Suami contract after the preceding role checkpoint."
            row.setdefault("checkpoint", {})["status"] = "OLD CANDIDATE; shared-contract migration pending"

    # The rig is a current single-role source until the remaining variants use
    # the same contract. Keep that distinction explicit in the manifest.
    master = registry["stickman_master"]
    master.update({
        "rig_family": rig_report["rig_family"],
        "blend_path": relative_blend,
        "shared_bone_names": variant["bone_names"],
        "variant_count": len(current_roles),
        "required_variant_count": 4,
        "current_roles": current_roles,
        "candidate_scope": role,
        "master_file_variant_count": 1,
        "actions_per_variant": len(variant["actions"]),
        "native_ik": {"hands": variant["ik_hand_constraints"],
                      "feet": variant["ik_foot_constraints"], "poles": 4},
        "gaze_controls": 2,
        "pupil_controls": 2,
        "validation_status": "ROLE_CANDIDATES_PASS; COMBINED_MASTER_PENDING" if len(current_roles) < 4 else "ALL_ROLE_CONTRACTS_PASS; COMBINED_MASTER_PENDING",
        "master_action_contact_sheet": f"{candidate.relative_to(ROOT).as_posix()}/checkpoints/master_actions/contact-sheet.png",
    })

    for requirement in registry["requirements"]:
        if requirement["category"] == "Characters":
            requirement_role = requirement["requirement"].lower().replace(" ", "_")
            if requirement_role == role:
                requirement["status"] = "CREATE"
                requirement["evidence_note"] = (
                    f"Current candidate from {candidate.relative_to(ROOT).as_posix()}; "
                    "43-bone native rig, 14 actions and animated GLB validation PASS; owner visual review pending."
                )
            elif requirement_role in current_roles:
                requirement["status"] = "CREATE"
                requirement["evidence_note"] = "Role uses the current shared 43-bone contract and passed native/GLB validation."
            elif requirement_role in ROLES:
                requirement["status"] = "MODIFY"
                requirement["evidence_note"] = (
                    "Earlier 39-bone candidate remains archived in local storage; rebuild on the current "
                    "43-bone shared contract in the sequential role queue."
                )
        elif requirement["category"] == "Characters and rigs":
            requirement["evidence_note"] = (
                f"Current {role.title()} candidate uses the 43-bone contract and passes native/GLB checks. "
                "Remaining role exports are queued for sequential migration and validation."
            )

    remaining_roles = sorted(ROLES - set(current_roles))
    registry["character_development"] = {
        "workflow": "finish_one_role_checkpoint_before_developing_the_next",
        "current_role": role,
        "candidate_directory": candidate.relative_to(ROOT).as_posix(),
        "current_bone_count": variant["bone_count"],
        "current_action_count": len(variant["actions"]),
        "current_motion_sequence_count": len(checkpoint_report.get("motion_preview", {})),
        "remaining_roles": remaining_roles,
        "owner_review_roles": current_roles,
        "owner_review": "pending; technical PASS does not imply visual approval",
    }

    gaps = registry.get("gaps", [])
    for gap in gaps:
        if gap.get("id") == "GAP-CHAR-OWNER-REVIEW":
            gap.update({
                "status": "BLOCKED",
                "need": f"owner visual review of current role checkpoints: {', '.join(current_roles)}",
                "reason": "Native rigs and GLBs pass for the listed role checkpoints, and their contact sheets are rendered. Technical PASS does not imply visual sign-off.",
            })
    gaps = [gap for gap in gaps if gap.get("id") != "GAP-CHAR-REBUILD"]
    if remaining_roles:
        gaps.append({
            "id": "GAP-CHAR-REBUILD",
            "category": "Characters and rigs",
            "status": "MODIFY",
            "need": f"migrate {', '.join(remaining_roles)} to the current 43-bone shared contract",
            "reason": "Earlier candidates remain available in local storage, but do not contain the current pupil controls and timed interaction actions.",
        })
    registry["gaps"] = gaps

    counts = registry["counts"]
    counts["characters"] = len(registry["characters"])
    counts["stickman_master_rigs"] = 1
    counts["character_blend_validation_pass"] = sum(
        row.get("armature_bones") == variant["bone_count"] and row.get("validation", {}).get("blend", {}).get("status") == "PASS"
        for row in registry["characters"]
    )
    counts["character_glb_validation_pass"] = sum(
        row.get("armature_bones") == variant["bone_count"] and row.get("validation", {}).get("glb", {}).get("status") == "PASS"
        for row in registry["characters"]
    )
    counts["requirement_status_counts"] = dict(sorted(Counter(row["status"] for row in registry["requirements"]).items()))
    registry["generated_at_utc"] = datetime.now(timezone.utc).isoformat()

    for path in (CANONICAL, MIRROR):
        path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return registry


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--role", choices=sorted(ROLES), required=True)
    args = parser.parse_args()
    candidate = args.candidate.expanduser().resolve()
    registry = update(args.role, candidate)
    print(f"EP002_CHARACTER_REGISTRY_UPDATED role={args.role} current_roles={len(registry['stickman_master']['current_roles'])} requirements={registry['counts']['deduplicated_requirements']}")


if __name__ == "__main__":
    main()
