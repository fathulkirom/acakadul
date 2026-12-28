#!/usr/bin/env python3
"""Validate the EP002 stickman master rig and re-import all exported GLBs in Blender."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import bpy


def output_dir():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return Path(args[0]).expanduser().resolve() if args else Path("local-assets/created/EP002/stickman-v01").resolve()


def selected_roles():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    roles = ["suami", "istri", "kurir", "penjaga_warung"]
    if "--roles" in args:
        index = args.index("--roles")
        roles = [role.strip().lower() for role in args[index + 1].split(",") if role.strip()]
    unknown = sorted(set(roles) - {"suami", "istri", "kurir", "penjaga_warung"})
    if unknown:
        raise ValueError(f"Unknown role(s): {', '.join(unknown)}")
    return roles


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def master_validation(path, roles):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    result = []
    expected_controls = {"root", "pelvis", "spine", "head_ctrl", "head", "gaze.L", "gaze.R", "pupil.L", "pupil.R",
                         "brow.L", "brow.R", "hand_ik.L", "hand_ik.R", "foot_ik.L", "foot_ik.R",
                         "elbow_pole.L", "elbow_pole.R", "knee_pole.L", "knee_pole.R",
                         "finger_pinky.L", "finger_pinky.R"}
    expected_actions = {"Idle Stand", "Walk Cycle", "Sit On Sofa", "Lie Down", "Hold Phone",
                        "Carry Box", "Open Parcel", "Open Door", "Kitchen Activity", "Handoff Transaction", "Look Left", "Look Right",
                        "Expression Surprised", "Expression Concerned"}
    for role in roles:
        collection = next(c for c in bpy.data.collections if c.name.startswith("CHAR | ") and role.replace("_", " ").title() in c.name)
        rig = next(o for o in collection.objects if o.type == "ARMATURE")
        names = set(rig.data.bones.keys())
        actions = json.loads(rig["actions"])
        walk_action = bpy.data.actions.get(actions.get("Walk Cycle", ""))
        sit_action = bpy.data.actions.get(actions.get("Sit On Sofa", ""))
        lie_action = bpy.data.actions.get(actions.get("Lie Down", ""))
        performance_minimums = {"Idle Stand": 60, "Hold Phone": 40, "Carry Box": 20,
                                "Open Parcel": 40, "Open Door": 20,
                                "Kitchen Activity": 20, "Handoff Transaction": 20}
        interaction_actions_timed = all(
            bpy.data.actions.get(actions.get(name, "")) is not None and
            bpy.data.actions[actions[name]].frame_range[1] - bpy.data.actions[actions[name]].frame_range[0] >= minimum
            for name, minimum in performance_minimums.items())
        meshes = [o for o in collection.objects if o.type == "MESH"]
        unskinned = []
        missing_groups = []
        for mesh in meshes:
            if mesh.parent != rig or not any(mod.type == "ARMATURE" and mod.object == rig for mod in mesh.modifiers):
                unskinned.append(mesh.name)
            if not mesh.vertex_groups:
                missing_groups.append(mesh.name)
        ik = [c for p in rig.pose.bones for c in p.constraints if c.type == "IK"]
        checks = {
            "bone_count": len(rig.data.bones),
            "bone_names": sorted(names),
            "required_controls_present": expected_controls <= names,
            "required_actions_declared": expected_actions <= set(actions),
            "actions_nonempty": all((bpy.data.actions.get(actions[name]) is not None and not bpy.data.actions.get(actions[name]).is_empty) for name in expected_actions),
            "walk_cycle_has_multiple_phases": bool(walk_action and walk_action.frame_range[1] - walk_action.frame_range[0] >= 12),
            "sit_and_lie_are_timed_sequences": bool(sit_action and lie_action and
                sit_action.frame_range[1] - sit_action.frame_range[0] >= 20 and
                lie_action.frame_range[1] - lie_action.frame_range[0] >= 40),
            "interaction_actions_timed": interaction_actions_timed,
            "ik_constraint_count": len(ik),
            "four_ik_chains": len(ik) == 4,
            "mesh_object_count": len(meshes),
            "all_meshes_skinned_and_parented": not unskinned,
            "all_meshes_have_weights": not missing_groups,
            "height_scale": list(rig.scale),
        }
        check_pass = (checks["required_controls_present"] and checks["required_actions_declared"] and
                      checks["actions_nonempty"] and checks["walk_cycle_has_multiple_phases"] and
                      checks["sit_and_lie_are_timed_sequences"] and checks["interaction_actions_timed"] and checks["four_ik_chains"] and
                      checks["all_meshes_skinned_and_parented"] and checks["all_meshes_have_weights"])
        result.append({"role": role, "blend": {"status": "PASS" if check_pass else "FAIL", "checks": checks,
                                                   "unskinned_meshes": unskinned, "unweighted_meshes": missing_groups,
                                                   "actions": actions}})
    return result


def glb_validation(path, role):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    actions = [a.name for a in bpy.data.actions if not a.is_empty]
    rig = rigs[0] if rigs else None
    checks = {
        "reimported": True,
        "armature_count": len(rigs),
        "bone_count": len(rig.data.bones) if rig else 0,
        "mesh_count": len(meshes),
        "action_count": len(actions),
        "required_bones_present": bool(rig and {"hand_ik.L", "hand_ik.R", "foot_ik.L", "foot_ik.R",
                                                 "head", "pupil.L", "pupil.R"} <= set(rig.data.bones.keys())),
        "animation_names": actions,
    }
    passed = checks["armature_count"] == 1 and checks["bone_count"] >= 30 and checks["mesh_count"] >= 30 and checks["action_count"] >= 10 and checks["required_bones_present"]
    return {"role": role, "glb": {"status": "PASS" if passed else "FAIL", "checks": checks}}


def main():
    out = output_dir()
    roles = selected_roles()
    master_path = out / "stickman_master.blend"
    characters = master_validation(master_path, roles)
    for character in characters:
        path = out / f"{character['role']}.glb"
        if not path.is_file():
            character["glb"] = {"status": "FAIL", "checks": {"reimported": False, "reason": "missing GLB"}}
        else:
            character["glb"] = glb_validation(path, character["role"])["glb"]
        for kind in ("blend", "glb"):
            item_path = master_path if kind == "blend" else out / f"{character['role']}.glb"
            character[kind]["path"] = str(item_path.relative_to(Path(__file__).resolve().parents[1]))
            character[kind]["bytes"] = item_path.stat().st_size
            character[kind]["sha256"] = sha256(item_path)
    bone_sets = [set(x["blend"]["checks"]["bone_names"]) for x in characters]
    shared_skeleton = all(names == bone_sets[0] for names in bone_sets[1:])
    passed = shared_skeleton and all(x["blend"]["status"] == "PASS" and x["glb"]["status"] == "PASS" for x in characters)
    report = {
        "schema_version": "1.0",
        "rig_family": "ACAKADUL_EP002_STICKMAN_MASTER_01",
        "blender_version": bpy.app.version_string,
        "status": "PASS" if passed else "FAIL",
        "native_master_reopened": True,
        "glb_reimports": len(characters),
        "shared_skeleton": shared_skeleton,
        "characters": characters,
        "limits": ["Blender native IK constraints are preserved in .blend; glTF/GLB exports retain skeleton and baked actions but do not encode Blender IK constraints.",
                   "Visual/acting acceptance remains owner review; these technical checks do not replace it."],
    }
    (out / "stickman-validation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"STICKMAN_VALIDATION status={report['status']} roles={len(characters)}")
    if not passed:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
