#!/usr/bin/env python3
"""Layered technical/export validator for the EP002 stickman character pack.

Run geometry/frame audit first:
  blender -b --python tools/audit_ep002_stickman_character_pack.py -- <candidate-dir>
Then run this validator in a fresh Blender process. Visual review is never
inferred from a successful script run; owner approval is recorded separately.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from array import array
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
ROLES = ["suami", "istri", "kurir", "penjaga_warung"]
EXPORT_BOUNDS_TOLERANCE_M = .002
EXPORT_SURFACE_TOLERANCE_M = .002
EXPORT_SURFACE_SAMPLE_COUNT = 32
REQUIRED_ACTIONS = {
    "Idle Stand", "Walk Cycle", "Sit On Sofa", "Lie Down", "Hold Phone", "Carry Box",
    "Open Parcel", "Open Door", "Kitchen Activity", "Handoff Transaction", "Look Left", "Look Right",
    "Expression Neutral", "Expression Happy", "Expression Confused", "Expression Surprised",
    "Expression Annoyed", "Expression Embarrassed", "Expression Proud", "Expression Suspicious", "Blink",
}


def arguments():
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return Path(values[0]).expanduser().resolve() if values else Path("local-assets/created/EP002/stickman-master-v02").resolve()


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_role(role):
    collection = next(c for c in bpy.data.collections if c.name.startswith("CHAR | ")
                      and role.replace("_", " ").title() in c.name)
    rig = next(o for o in collection.objects if o.type == "ARMATURE")
    meshes = [o for o in collection.objects if o.type == "MESH"]
    return collection, rig, meshes


def mesh_world_data(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        points = [evaluated.matrix_world @ vertex.co for vertex in mesh.vertices]
        faces = [tuple(poly.vertices) for poly in mesh.polygons if len(poly.vertices) >= 3]
    finally:
        evaluated.to_mesh_clear()
    if not points:
        return None
    return {
        "bounds": [[min(float(point[axis]) for point in points) for axis in range(3)],
                   [max(float(point[axis]) for point in points) for axis in range(3)]],
        "points": [tuple(float(v) for v in point) for point in points],
        "faces": faces,
    }


def even_surface_samples(points, count=EXPORT_SURFACE_SAMPLE_COUNT):
    if not points:
        return array("f")
    if len(points) <= count:
        indexes = range(len(points))
    else:
        indexes = sorted({round(i * (len(points) - 1) / (count - 1)) for i in range(count)})
    return array("f", (float(value) for index in indexes for value in points[index]))


def reset_rig_pose(rig, animation):
    animation.action = None
    for pose_bone in rig.pose.bones:
        pose_bone.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


def sampled_action_mesh_bounds(rig, meshes, action_map):
    scene = bpy.context.scene
    depsgraph = bpy.context.evaluated_depsgraph_get()
    animation = rig.animation_data_create()
    snapshots = []
    for label, action_name in sorted(action_map.items()):
        reset_rig_pose(rig, animation)
        action = bpy.data.actions.get(action_name)
        if action is None or action.is_empty:
            continue
        animation.action = action
        if action.slots:
            animation.action_slot = action.slots[0]
        start, end = [int(round(value)) for value in action.frame_range]
        # Export parity is frame-complete. Sampling only endpoints and a
        # midpoint missed transient detachments and bad baked IK poses.
        frames = list(range(start, end + 1))
        for frame in frames:
            scene.frame_set(frame)
            depsgraph.update()
            bounds = {}
            surface_samples = {}
            for obj in meshes:
                data = mesh_world_data(obj, depsgraph)
                if data is None:
                    bounds[obj.name] = None
                    surface_samples[obj.name] = []
                else:
                    bounds[obj.name] = data["bounds"]
                    surface_samples[obj.name] = even_surface_samples(data["points"])
            snapshots.append({"action": label, "frame": frame, "bounds": bounds,
                              "surface_samples": surface_samples})
    return snapshots


def native_role_check(role):
    collection, rig, meshes = find_role(role)
    bones = set(rig.data.bones.keys())
    action_map = json.loads(rig.get("actions", "{}"))
    actions = {label: bpy.data.actions.get(name) for label, name in action_map.items()}
    broken = []
    for obj in meshes:
        if obj.parent != rig or not any(mod.type == "ARMATURE" and mod.object == rig for mod in obj.modifiers):
            broken.append({"object": obj.name, "reason": "missing rig parent/modifier"})
        if not obj.data.vertices or not obj.data.polygons:
            broken.append({"object": obj.name, "reason": "empty mesh"})
        if not obj.vertex_groups:
            broken.append({"object": obj.name, "reason": "no deform weights"})
        for group in obj.vertex_groups:
            if group.name not in bones:
                broken.append({"object": obj.name, "reason": "weight group has no bone", "group": group.name})
    checks = {
        "bone_count": len(bones), "bone_names": sorted(bones),
        "action_labels": sorted(action_map), "missing_actions": sorted(REQUIRED_ACTIONS - set(action_map)),
        "empty_actions": sorted(label for label in REQUIRED_ACTIONS
            if label in actions and (actions[label] is None or actions[label].is_empty)),
        "mesh_count": len(meshes), "mesh_material_slots": sum(len(o.data.materials) for o in meshes),
        "native_object_or_mesh_findings": broken,
        "render_engine": bpy.context.scene.render.engine,
    }
    passed = (len(bones) == 43 and not checks["missing_actions"] and not checks["empty_actions"]
              and len(action_map) == 22 and len(meshes) > 0
              and checks["mesh_material_slots"] >= len(meshes) and not broken)
    return {"role": role, "status": "PASS" if passed else "FAIL", "checks": checks,
            "actions": action_map, "expected_mesh_names": sorted(o.name for o in meshes),
            "expected_material_names": sorted({m.name for o in meshes for m in o.data.materials if m}),
            "sampled_mesh_bounds": sampled_action_mesh_bounds(rig, meshes, action_map)}


def glb_role_check(path, role, expected):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    rig = rigs[0] if len(rigs) == 1 else None
    all_meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    helper_shapes = ({pose_bone.custom_shape for pose_bone in rig.pose.bones
                      if pose_bone.custom_shape is not None} if rig else set())
    meshes = [obj for obj in all_meshes if obj not in helper_shapes]
    bone_names = sorted(rig.data.bones.keys()) if rig else []
    action_names = sorted(a.name for a in bpy.data.actions if not a.is_empty)
    material_names = sorted(m.name for m in bpy.data.materials)
    empty_meshes = [o.name for o in meshes if not o.data.vertices or not o.data.polygons]
    unskinned = [o.name for o in meshes if not any(mod.type == "ARMATURE" for mod in o.modifiers)]
    bad_bbox = []
    for obj in meshes:
        if any(not math.isfinite(float(v)) for corner in obj.bound_box for v in corner):
            bad_bbox.append(obj.name)
    missing_actions = sorted(set(expected["actions"].values()) - set(action_names))
    missing_materials = sorted(set(expected["expected_material_names"]) - set(material_names))
    missing_mesh_names = [name for name in expected["expected_mesh_names"]
                          if not any(name in obj.name for obj in meshes)]
    imported_by_name = {name: next((obj for obj in meshes if name in obj.name), None)
                        for name in expected["expected_mesh_names"]}
    animation = rig.animation_data_create() if rig else None
    depsgraph = bpy.context.evaluated_depsgraph_get()
    snapshot_errors = []
    max_bbox_delta = 0.0
    max_surface_delta = 0.0
    compared_object_samples = 0
    compared_surface_samples = 0
    for native_snapshot in expected.get("sampled_mesh_bounds", []):
        reset_rig_pose(rig, animation)
        action = bpy.data.actions.get(expected["actions"].get(native_snapshot["action"], ""))
        if action is None:
            continue
        animation.action = action
        if action.slots:
            animation.action_slot = action.slots[0]
        bpy.context.scene.frame_set(native_snapshot["frame"])
        depsgraph.update()
        for native_name, native_bounds in native_snapshot["bounds"].items():
            obj = imported_by_name.get(native_name)
            exported_data = mesh_world_data(obj, depsgraph) if obj else None
            exported_bounds = exported_data["bounds"] if exported_data else None
            if exported_bounds is None or native_bounds is None:
                snapshot_errors.append({"action": native_snapshot["action"],
                    "frame": native_snapshot["frame"], "mesh": native_name,
                    "error": "missing_exported_or_native_bounds"})
                continue
            delta = max(abs(native_bounds[side][axis] - exported_bounds[side][axis])
                        for side in range(2) for axis in range(3))
            max_bbox_delta = max(max_bbox_delta, delta)
            compared_object_samples += 1
            if delta > EXPORT_BOUNDS_TOLERANCE_M:
                snapshot_errors.append({"action": native_snapshot["action"],
                    "frame": native_snapshot["frame"], "mesh": native_name,
                    "max_world_bbox_delta_m": delta,
                    "tolerance_m": EXPORT_BOUNDS_TOLERANCE_M})
            native_points = native_snapshot.get("surface_samples", {}).get(native_name, [])
            if len(native_points) < 3 or len(native_points) % 3 or not exported_data["faces"]:
                snapshot_errors.append({"action": native_snapshot["action"],
                    "frame": native_snapshot["frame"], "mesh": native_name,
                    "error": "missing_native_or_exported_surface_samples"})
                continue
            tree = BVHTree.FromPolygons(exported_data["points"], exported_data["faces"], all_triangles=False)
            distances = []
            native_point_count = len(native_points) // 3
            for index in range(native_point_count):
                point = Vector(native_points[index * 3:index * 3 + 3])
                nearest = tree.find_nearest(point)
                if nearest is None or nearest[3] is None or not math.isfinite(float(nearest[3])):
                    continue
                distances.append(float(nearest[3]))
            if len(distances) != native_point_count:
                snapshot_errors.append({"action": native_snapshot["action"],
                    "frame": native_snapshot["frame"], "mesh": native_name,
                    "error": "incomplete_surface_distance_samples",
                    "expected": native_point_count, "actual": len(distances)})
                continue
            surface_delta = max(distances, default=0.0)
            max_surface_delta = max(max_surface_delta, surface_delta)
            compared_surface_samples += len(distances)
            if surface_delta > EXPORT_SURFACE_TOLERANCE_M:
                snapshot_errors.append({"action": native_snapshot["action"],
                    "frame": native_snapshot["frame"], "mesh": native_name,
                    "max_sampled_surface_delta_m": surface_delta,
                    "tolerance_m": EXPORT_SURFACE_TOLERANCE_M,
                    "sample_count": len(distances)})
    checks = {
        "reimported": True, "armature_count": len(rigs), "bone_count": len(bone_names),
        "bone_names_match_native": bone_names == expected["checks"]["bone_names"],
        "mesh_count": len(meshes), "native_mesh_count": expected["checks"]["mesh_count"],
        "missing_native_meshes": missing_mesh_names,
        "action_count": len(action_names), "missing_native_actions": missing_actions,
        "material_count": len(material_names), "missing_native_materials": missing_materials,
        "empty_meshes": empty_meshes, "meshes_without_armature": unskinned,
        "non_finite_mesh_bounds": bad_bbox,
        "bone_shape_helper_objects": sorted(obj.name for obj in helper_shapes),
        "master_export_pose_samples": len(expected.get("sampled_mesh_bounds", [])),
        "compared_mesh_pose_samples": compared_object_samples,
        "all_action_frames_compared": compared_object_samples == sum(
            len(snapshot["bounds"]) for snapshot in expected.get("sampled_mesh_bounds", [])),
        "export_bounds_tolerance_m": EXPORT_BOUNDS_TOLERANCE_M,
        "max_mesh_world_bbox_delta_m": max_bbox_delta,
        "surface_sample_points_per_mesh_frame": EXPORT_SURFACE_SAMPLE_COUNT,
        "compared_surface_samples": compared_surface_samples,
        "all_action_frame_surfaces_compared": compared_surface_samples == sum(
            sum(len(points) // 3 for points in snapshot.get("surface_samples", {}).values())
            for snapshot in expected.get("sampled_mesh_bounds", [])),
        "export_surface_tolerance_m": EXPORT_SURFACE_TOLERANCE_M,
        "max_sampled_surface_delta_m": max_surface_delta,
        "master_export_pose_findings": snapshot_errors,
        "animation_names": action_names,
    }
    passed = (len(rigs) == 1 and checks["bone_names_match_native"] and len(action_names) == 22
              and len(meshes) == expected["checks"]["mesh_count"]
              and checks["all_action_frames_compared"] and checks["all_action_frame_surfaces_compared"]
              and not missing_actions and not missing_materials and not missing_mesh_names
              and not empty_meshes and not bad_bbox and not snapshot_errors)
    return {"role": role, "status": "PASS" if passed else "FAIL", "checks": checks}


def main():
    out = arguments()
    audit_path = out / "character-pack-audit.json"
    evidence_path = out / "character-visual-evidence.json"
    if not audit_path.is_file():
        raise SystemExit(f"Deep all-frame audit is missing: {audit_path}")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    bpy.ops.wm.open_mainfile(filepath=str(out / "stickman_master.blend"))
    native = {role: native_role_check(role) for role in ROLES}
    exports = {}
    for role in ROLES:
        native_data = native[role]
        glb = out / f"{role}.glb"
        exports[role] = glb_role_check(glb, role, native_data) if glb.is_file() else {
            "role": role, "status": "FAIL", "checks": {"reimported": False, "reason": "GLB missing"}}
    audit_roles = {item["role"]: item for item in audit.get("roles", [])}
    technical_pass = (all(native[role]["status"] == "PASS" for role in ROLES)
                      and all(audit_roles.get(role, {}).get("geometry_status") == "PASS" for role in ROLES))
    animation_pass = (all(audit_roles.get(role, {}).get("animation_status") == "PASS" for role in ROLES)
                      and all(audit_roles.get(role, {}).get("frames_audited", 0) >= 365 for role in ROLES))
    export_pass = all(exports[role]["status"] == "PASS" for role in ROLES)
    visual_status = "REVIEW_REQUIRED"
    if evidence_path.is_file():
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        required_visual_actions = {
            "Idle Stand", "Walk Cycle", "Sit On Sofa", "Lie Down", "Hold Phone", "Carry Box",
            "Open Parcel", "Open Door", "Kitchen Activity", "Handoff Transaction", "Look Left",
            "Look Right", "Expression Surprised", "Expression Concerned",
        }
        required_expression_labels = {
            "Expression Neutral", "Expression Happy", "Expression Confused", "Expression Surprised",
            "Expression Annoyed", "Expression Embarrassed", "Expression Proud",
            "Expression Suspicious", "Blink",
        }
        evidence_complete = all(
            role in evidence.get("characters", {})
            and evidence["characters"][role].get("all_actions_count") == 22
            and evidence["characters"][role].get("all_actions_frames", 0) > 0
            and len(evidence["characters"][role].get("expressions", [])) == 9
            and len(evidence["characters"][role].get("joint_closeups", [])) == 19
            and len(evidence["characters"][role].get("video_segments", [])) == 22
            and required_visual_actions <= {
                item.get("action") for item in evidence["characters"][role].get("video_segments", [])
            }
            and {item.get("label") for item in evidence["characters"][role].get("expressions", [])}
                == required_expression_labels
            and (ROOT / evidence["characters"][role].get("all_actions_preview", "")).is_file()
            and all((ROOT / item.get("path", "")).is_file()
                    for item in evidence["characters"][role].get("joint_closeups", []))
            and all((ROOT / item.get("path", "")).is_file()
                    for item in evidence["characters"][role].get("expressions", []))
            for role in ROLES
        )
        if not evidence_complete:
            visual_status = "EVIDENCE_INCOMPLETE"
    # A four-frame isolated fixture is useful technical evidence, but it is
    # not production-scene integration and must not satisfy the release gate.
    engine_compat_path = out / "engine-compatibility/engine-playback-validation.json"
    engine_fixture_status = "NOT_RUN"
    if engine_compat_path.is_file():
        engine_compat = json.loads(engine_compat_path.read_text(encoding="utf-8"))
        if (engine_compat.get("status") == "TEST_FIXTURE_RENDERED"
                and engine_compat.get("production_engine_source_modified") is False
                and engine_compat.get("production_integration_status") == "NOT_VERIFIED"):
            engine_fixture_status = "TEST_FIXTURE_RENDERED"
    production_engine_playback_status = "NOT_VERIFIED"
    production_ready = (technical_pass and animation_pass and export_pass
                        and visual_status == "VISUAL_PASS"
                        and production_engine_playback_status == "PASS")
    native_report = {role: {key: value for key, value in data.items()
                            if key != "sampled_mesh_bounds"}
                     for role, data in native.items()}
    report = {
        "schema_version": "2.0", "rig_family": "ACAKADUL_EP002_STICKMAN_MASTER_01",
        "blender_version": bpy.app.version_string,
        "statuses": {
            "TECHNICAL_PASS": technical_pass,
            "ANIMATION_PASS": animation_pass,
            "EXPORT_PASS": export_pass,
            "VISUAL_PASS": visual_status,
            "PRODUCTION_READY": production_ready,
        },
        "release_gates": {
            "ENGINE_FIXTURE_STATUS": engine_fixture_status,
            "ENGINE_PLAYBACK_STATUS": production_engine_playback_status,
            "ENGINE_PLAYBACK_EVIDENCE": (str(engine_compat_path.relative_to(Path(__file__).resolve().parents[1]))
                                         if engine_fixture_status == "TEST_FIXTURE_RENDERED" else None),
            "PRODUCTION_READY_BLOCKERS": [
                reason for condition, reason in (
                    (visual_status != "VISUAL_PASS", "Owner visual approval is not recorded."),
                    (production_engine_playback_status != "PASS", "Production-scene playback and interaction review are not verified."),
                ) if condition
            ],
        },
        "native_roles": native_report, "glb_reimport_roles": exports,
        "all_frame_audit_report": str(audit_path.relative_to(Path(__file__).resolve().parents[1])),
        "visual_evidence_report": str(evidence_path.relative_to(Path(__file__).resolve().parents[1])) if evidence_path.is_file() else None,
        "limits": [
            "GLB preserves the 43 bone skeleton and bakes the 22 actions. Blender IK constraints remain in the .blend rig; glTF stores baked motion.",
            "Visual appeal, pose readability, contact quality and perspective require owner review; scripts do not grant VISUAL_PASS.",
            "The current renderer consumes .blend objects/actions and does not import GLB directly. Four isolated fixture frames were rendered; production-scene integration and visual review remain unverified.",
        ],
    }
    path = out / "stickman-validation.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("STICKMAN_VALIDATION " + " ".join(f"{key}={value}" for key, value in report["statuses"].items()))
    if not technical_pass or not animation_pass or not export_pass:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
