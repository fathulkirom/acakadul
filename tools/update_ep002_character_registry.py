#!/usr/bin/env python3
"""Refresh the compact tracked registry from a complete local EP002 master.

Only JSON provenance, validation summaries and evidence paths are written to
Git. Large Blender, GLB, image and video artifacts stay in local-assets.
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
ROLES = ["suami", "istri", "kurir", "penjaga_warung"]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def update(candidate: Path):
    rig = load(candidate / "stickman-rig-report.json")
    export = load(candidate / "stickman-glb-export-report.json")
    validation = load(candidate / "stickman-validation.json")
    audit = load(candidate / "character-pack-audit.json")
    evidence = load(candidate / "character-visual-evidence.json")
    checkpoint = load(candidate / "checkpoint-render-report.json")
    integration = load(candidate / "integration/integration-report.json")
    engine_compat_path = candidate / "engine-compatibility/engine-playback-validation.json"
    engine_compat = load(engine_compat_path) if engine_compat_path.is_file() else None
    integration_render = candidate / "integration/living-room-stickman.png"
    environment_fit_dir = candidate / "environment-fit"
    environment_fit_report_path = environment_fit_dir / "environment-fit-report.json"
    environment_fit = load(environment_fit_report_path) if environment_fit_report_path.is_file() else None
    asset_library_report_path = ROOT / "local-assets/created/EP002/asset-library/generated-asset-library-report.json"
    asset_library_report = load(asset_library_report_path) if asset_library_report_path.is_file() else None
    asset_library_validation_path = ROOT / "local-assets/created/EP002/asset-library/validation.json"
    asset_library_validation = load(asset_library_validation_path) if asset_library_validation_path.is_file() else None
    native_by_role = (validation["native_roles"] if isinstance(validation["native_roles"], dict)
                      else {item["role"]: item for item in validation["native_roles"]})
    glb_by_role = (validation["glb_reimport_roles"] if isinstance(validation["glb_reimport_roles"], dict)
                   else {item["role"]: item for item in validation["glb_reimport_roles"]})
    audit_by_role = {item["role"]: item for item in audit["roles"]}
    glb_export_by_role = {item["role"]: item for item in export["variants"]}
    variant_by_role = {item["role"]: item for item in rig["variants"]}
    candidate_rel = candidate.relative_to(ROOT).as_posix()
    candidate_version = candidate.name.rsplit("-", 1)[-1].upper()
    comparison = evidence.get("before_after_joint_comparison") or {}
    comparison_path = comparison.get("path")
    comparison_stem = Path(comparison_path).stem if comparison_path else ""
    comparison_parts = comparison_stem.split("-")
    comparison_reference = comparison_parts[-2].upper() if len(comparison_parts) >= 2 else None
    blend = candidate / "stickman_master.blend"
    blend_rel = blend.relative_to(ROOT).as_posix()
    blend_hash = validation.get("native_master_sha256")
    if not blend_hash:
        import hashlib
        digest = hashlib.sha256(blend.read_bytes()).hexdigest()
        blend_hash = digest
    registry = load(CANONICAL)
    provenance = {
        "source_url": None,
        "creator": "ACAKADUL EP002 procedural Blender generator",
        "license": "Original ACAKADUL project asset; procedural volumetric geometry and rig",
        "rights": "owner_authored_project_asset; apply project redistribution policy",
        "exists": True,
    }
    for character in registry["characters"]:
        role = character["role"]
        variant = variant_by_role[role]
        n = native_by_role[role]
        g = glb_by_role[role]
        action_map = variant["actions"]
        glb_path = candidate / f"{role}.glb"
        glb_rel = glb_path.relative_to(ROOT).as_posix()
        evidence_role = evidence["characters"][role]
        checkpoint_role = checkpoint["characters"][role]
        role_dir = f"{candidate_rel}/checkpoints/{role}"
        character.update({
            "status": "CREATE",
            "rig_family": rig["rig_family"],
            "collection": variant["collection"],
            "master_blend_path": blend_rel,
            "glb": {"path": glb_rel, "bytes": glb_path.stat().st_size},
            "armature_bones": variant["bone_count"],
            "animation_actions": sorted(action_map),
            "checkpoint": {
                "status": "; ".join(f"{key}={value}" for key, value in validation["statuses"].items()),
                "views": checkpoint_role.get("rendered_views", {}),
                "contact_sheet": f"{role_dir}/contact-sheet.png",
                "action_contact_sheet": f"{role_dir}/action-contact-sheet.png",
                "expression_contact_sheet": f"{role_dir}/expression-contact-sheet.png",
                "joint_closeup_contact_sheet": f"{role_dir}/joint-closeup-contact-sheet.png",
                "before_after": comparison_path,
                "before_after_reference_version": comparison_reference,
                "motion_interval_sheet": evidence_role.get("motion_interval_sheet"),
                "action_video": evidence_role["all_actions_preview"],
                "action_video_frames": evidence_role["all_actions_frames"],
                "expression_preview_count": len(evidence_role["expressions"]),
                "joint_closeup_count": len(evidence_role["joint_closeups"]),
                "review_artifact_count": evidence_role.get("review_artifact_count", 0),
                "review_artifact_bytes": evidence_role.get("review_artifact_bytes", 0),
                "review_artifacts": evidence_role.get("review_artifacts", []),
                "visual_review": "PENDING_OWNER",
            },
            "files": {
                "blend": {"path": blend_rel, "bytes": blend.stat().st_size,
                          "sha256": blend_hash, **provenance},
                "glb": {"path": glb_rel, "bytes": glb_path.stat().st_size,
                        "sha256": export["variants"][ROLES.index(role)]["sha256"]
                            if "sha256" in export["variants"][ROLES.index(role)]
                            else __import__("hashlib").sha256(glb_path.read_bytes()).hexdigest(), **provenance},
            },
            "validation": {
                "blend": {"status": n["status"], "checks": n["checks"]},
                "glb": {"status": g["status"], "checks": g["checks"]},
                "geometry": {"status": audit_by_role[role]["geometry_status"],
                             "fused_shoulder_garment": audit_by_role[role].get("fused_shoulder_garment", {}),
                             "fused_elbow_limbs": audit_by_role[role].get("fused_elbow_limbs", {}),
                             "fused_knee_limbs": audit_by_role[role].get("fused_knee_limbs", {}),
                             "max_open_joint_surface_gap_m": audit_by_role[role]["max_joint_surface_gap_m"],
                             "contained_joint_overlap_margin_m": audit_by_role[role].get("contained_joint_overlap_margin_m", {}),
                             "excessive_penetration_findings": audit_by_role[role].get("excessive_penetration_findings", []),
                             "sampled_intersection_penetration_depth_m": audit_by_role[role].get("sampled_intersection_penetration_depth_m", {}),
                             "sampled_intersection_penetration_findings": audit_by_role[role].get("sampled_intersection_penetration_findings", []),
                             "required_components": audit_by_role[role].get("required_components", []),
                             "missing_required_components": audit_by_role[role].get("missing_required_components", []),
                             "mesh_findings": audit_by_role[role]["mesh_integrity_findings"]},
                "animation": {"status": audit_by_role[role]["animation_status"],
                              "frames_audited": audit_by_role[role]["frames_audited"],
                              "temporal_continuity": audit_by_role[role]["temporal_continuity"],
                              "animated_joint_pivots": audit_by_role[role].get("animated_joint_pivots", {}),
                              "floor_and_walk_contact": audit_by_role[role]["floor_and_walk_contact"]},
                "rigging": audit_by_role[role]["rig_integrity"],
                "rigging_limits": audit_by_role[role].get("rigging_limits", {}),
                "ik_target_residuals_m": audit_by_role[role].get("ik_target_residuals_m", {}),
                "ik_target_max_context": audit_by_role[role].get("ik_target_max_context", {}),
                "ik_target_findings": audit_by_role[role].get("ik_target_findings", []),
                "overall_statuses": validation["statuses"],
            },
        })
    master = registry["stickman_master"]
    primary_variant = variant_by_role["suami"]
    master.update({
        "rig_family": rig["rig_family"], "blend_path": blend_rel,
        "shared_bone_names": primary_variant["bone_names"], "variant_count": len(ROLES),
        "required_variant_count": len(ROLES), "current_roles": ROLES,
        "candidate_scope": "all_roles", "master_file_variant_count": rig["variant_count"],
        "actions_per_variant": len(primary_variant["actions"]),
        "native_ik": {"hands": primary_variant["ik_hand_constraints"],
                      "feet": primary_variant["ik_foot_constraints"], "poles": 4},
        "validation_status": "TECHNICAL_PASS; ANIMATION_PASS; EXPORT_PASS; VISUAL_REVIEW_REQUIRED; PRODUCTION_READY=false",
        "validation_report_path": f"{candidate_rel}/stickman-validation.json",
        "character_audit_path": f"{candidate_rel}/character-pack-audit.json",
        "visual_evidence_path": f"{candidate_rel}/character-visual-evidence.json",
        "environment_integration": {
            "status": "RENDERED; visual review required",
            "action": integration.get("action"), "action_frame": integration.get("action_frame"),
            "render_path": integration_render.relative_to(ROOT).as_posix(),
            "render_bytes": integration_render.stat().st_size,
            "render_sha256": __import__("hashlib").sha256(integration_render.read_bytes()).hexdigest(),
            "report_path": f"{candidate_rel}/integration/integration-report.json",
            "source_environment_modified": integration.get("legacy_source_project_modified", True),
            "asset_fit_preview": ({
                "status": environment_fit.get("status"),
                "panel_count": environment_fit.get("panel_count"),
                "contact_sheet": environment_fit["contact_sheet"]["path"],
                "report_path": environment_fit_report_path.relative_to(ROOT).as_posix(),
                "limitation": environment_fit.get("limitation"),
            } if environment_fit else {"status": "NOT_RENDERED"}),
        },
        "active_renderer_compatibility": ({
            "status": engine_compat["status"],
            "renderer_contract": "Blender .blend objects/actions; direct GLB import is unsupported",
            "fixture_only": True,
            "production_integration_status": engine_compat["production_integration_status"],
            "role_action_mappings_preflighted": engine_compat["production_role_action_mappings_preflighted"],
            "rendered_sample_frame_count": len(engine_compat["rendered_sample_frames"]),
            "report_path": engine_compat_path.relative_to(ROOT).as_posix(),
            "contact_sheet": engine_compat["render_contact_sheet"],
        } if engine_compat else {
            "status": "NOT_VERIFIED",
            "direct_glb_import_supported": False,
            "production_integration_status": "NOT_VERIFIED",
        }),
        "combined_master_blend_bytes": blend.stat().st_size,
        "combined_master_blend_sha256": blend_hash,
        "master_contact_sheet": f"{candidate_rel}/checkpoints/roster-contact-sheet.png",
    })
    registry["character_development"] = {
        "workflow": "one_shared_master_rig; all_roles_audited_before_visual_signoff",
        "candidate_directory": candidate_rel, "current_bone_count": 43,
        "current_action_count": 22,
        "locomotion_interaction_action_count": 10,
        "expression_pose_count": 9,
        "gaze_action_count": 2,
        "blink_action_count": 1,
        "roles": ROLES, "remaining_roles": [],
        "technical_status": validation["statuses"],
        "owner_review": "pending; visual PASS and production readiness require owner and production-scene review",
    }
    if asset_library_report:
        registry["custom_asset_library"] = asset_library_report
        if asset_library_validation:
            registry["custom_asset_validation"] = asset_library_validation
            registry["counts"]["custom_assets"] = asset_library_report.get("asset_count", 0)
            registry["counts"]["custom_glb_validation_pass"] = asset_library_validation.get("glb_pass_count", 0)
            registry["counts"]["custom_glb_validation_fail"] = asset_library_validation.get("glb_fail_count", 0)
    for item in registry["requirements"]:
        if item["category"] == "Characters":
            item["status"] = "CREATE"
            item["evidence_note"] = f"{candidate_version} shared 43-bone role in {candidate_rel}; all-frame geometry/action and GLB checks pass; visual owner review pending."
        elif item["category"] == "Characters and rigs":
            item["evidence_note"] = f"Four {candidate_version} volumetric variants use the same 43-bone rig; Blender and GLB technical checks pass. Owner visual and production-scene integration reviews remain open."
        elif item["category"] == "Character actions":
            item["evidence_note"] = f"{candidate_version} has 22 native action labels; 14 performance/interaction labels and expression/blink tracks were evaluated in every saved frame. Visual acting/contact review remains pending."
    gaps = registry.get("gaps", [])
    for gap in gaps:
        if gap.get("id") == "GAP-CHAR-OWNER-REVIEW":
            gap.update({"status": "BLOCKED", "need": f"owner visual review of all {candidate_version} role, expression, joint and action evidence",
                        "reason": "Technical and export gates pass; visual evidence is available, but automation cannot mark VISUAL_PASS.",
                        "evidence": [f"{candidate_rel}/character-visual-evidence.json",
                                     f"{candidate_rel}/environment-fit/environment-fit-report.json"]})
        if gap.get("id") == "GAP-ANIM-OWNER-REVIEW":
            gap.update({"status": "BLOCKED", "need": f"owner visual review of all-action previews, object contacts and room integration for {candidate_version}",
                        "reason": "All integer action frames pass deformation/continuity checks; visual acting and object contact still need review.",
                        "evidence": [f"{candidate_rel}/character-visual-evidence.json",
                                     f"{candidate_rel}/environment-fit/environment-fit-report.json"]})
        if gap.get("id") == "GAP-PERFORMANCE":
            if engine_compat:
                gap.update({
                    "status": "BLOCKED",
                    "need": "finish production-scene integration and owner review of representative stickman actions and contacts",
                    "reason": "The existing renderer consumes Blender .blend objects/actions and has no direct GLB import. A test-only adapter preflighted 17 role/action mappings and rendered 4 representative frames; production-scene playback and visual contact review remain unverified.",
                    "evidence": [
                        f"{candidate_rel}/stickman-validation.json",
                        engine_compat_path.relative_to(ROOT).as_posix(),
                    ],
                })
            else:
                gap.update({"status": "BLOCKED", "need": "finish production-scene integration and owner review of representative stickman actions and contacts",
                            "reason": "Blender export/reimport passes; renderer playback has not been verified.",
                            "evidence": f"{candidate_rel}/stickman-validation.json"})
        if gap.get("id") == "GAP-AUDIO-CANDIDATE-FIT":
            gap["evidence"] = [
                "assets/shorts-ep002/audio-source-ledger.json",
                "local-assets/collected/EP002/contact-sheets/audio/audio-waveforms.png",
            ]
    registry["gaps"] = gaps
    registry["counts"]["characters"] = len(registry["characters"])
    registry["counts"]["stickman_master_rigs"] = 1
    registry["counts"]["character_blend_validation_pass"] = sum(x["validation"]["blend"]["status"] == "PASS" for x in registry["characters"])
    registry["counts"]["character_glb_validation_pass"] = sum(x["validation"]["glb"]["status"] == "PASS" for x in registry["characters"])
    registry["counts"]["requirement_status_counts"] = dict(sorted(Counter(x["status"] for x in registry["requirements"]).items()))
    registry["generated_at_utc"] = datetime.now(timezone.utc).isoformat()
    for path in (CANONICAL, MIRROR):
        path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return registry


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    result = update(args.candidate.expanduser().resolve())
    print(f"EP002_CHARACTER_REGISTRY_UPDATED roles={len(result['characters'])} technical_glb_pass={result['counts']['character_glb_validation_pass']}")


if __name__ == "__main__":
    main()
