#!/usr/bin/env python3
"""Build an isolated stickman fixture for the active EP002 Blender renderer.

This test adapter writes only below local-assets/created/EP002. It leaves the
source environment, production renderer, production timeline and EP001 intact.
Run from Blender 5.x with the source environment .blend opened:

  blender -b <environment.blend> --python tools/prepare_ep002_stickman_engine_compat_test.py -- <stickman-master-dir> <production-timeline.json>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
ROLES = {
    "SUAMI": "suami",
    "ISTRI": "istri",
    "KURIR": "kurir",
    "PENJAGA WARUNG": "penjaga_warung",
}
ACTION_ADAPTER = {
    "Sit down": "Sit On Sofa",
    "Hold phone": "Hold Phone",
    "Worried expression": "Expression Concerned",
    "Kitchen activity": "Kitchen Activity",
    "Handoff transaction": "Handoff Transaction",
    "Pick up and carry": "Carry Box",
    "Secondary motion": "Idle Stand",
    "Open door": "Open Door",
    "Surprised expression": "Expression Surprised",
}
ENGINE_WALK_LABEL = "Walk cycle"
TEST_CAMERA_NAME = "STICKMAN ENGINE TEST | four-role medium"
DOOR_CAMERA_NAME = "STICKMAN ENGINE TEST | two-role medium"


def arguments():
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(values) != 2:
        raise SystemExit("expected stickman master directory and production timeline after --")
    return Path(values[0]).expanduser().resolve(), Path(values[1]).expanduser().resolve()


def append_role(master: Path, role: str, cast_name: str):
    collection_name = f"CHAR | {role.replace('_', ' ').title()} | Volumetric Stickman"
    with bpy.data.libraries.load(str(master), link=False) as (source, target):
        if collection_name not in source.collections:
            raise RuntimeError(f"stickman collection missing: {collection_name}")
        target.collections = [collection_name]
        target.actions = list(source.actions)
    collection = bpy.data.collections.get(collection_name)
    if collection is None:
        raise RuntimeError(f"stickman collection failed to append: {collection_name}")
    bpy.context.scene.collection.children.link(collection)
    rig = next(obj for obj in collection.objects if obj.type == "ARMATURE")
    native_actions = json.loads(rig["actions"])
    rig["cast_name"] = cast_name
    rig.animation_data_create()
    rig.animation_data.action = None
    return collection, rig, native_actions


def alias_actions(rig, cast_name: str, native_actions: dict, labels: set[str]):
    created = {}
    for engine_label in sorted(labels):
        if engine_label == ENGINE_WALK_LABEL:
            continue  # render_ep002_video.py supplies its in-place walk pose
        source_label = ACTION_ADAPTER.get(engine_label)
        if source_label is None:
            raise RuntimeError(f"no EP002 stickman action adapter for {engine_label!r}")
        source_name = native_actions.get(source_label)
        source_action = bpy.data.actions.get(source_name or "")
        if source_action is None:
            raise RuntimeError(f"native action missing: role={rig.get('role_variant')} label={source_label}")
        alias_name = f"{cast_name} | {engine_label}"
        existing = bpy.data.actions.get(alias_name)
        if existing:
            bpy.data.actions.remove(existing)
        alias = source_action.copy()
        alias.name = alias_name
        alias.use_fake_user = True
        created[engine_label] = alias_name
    return created


def build_test_timeline(out: Path):
    phone_pose = {
        "thigh.L": [1.0, 0.0, 0.0], "thigh.R": [1.0, 0.0, 0.0],
        "shin.L": [-1.25, 0.0, 0.0], "shin.R": [-1.25, 0.0, 0.0],
        "upper_arm.R": [-0.2, -0.5, -0.1], "forearm.R": [-0.8, -0.5, 0.0],
    }
    shots = [
        {"id": "STICKMAN-ENGINE-PHONE", "title": "Stickman phone and pose override",
         "frame_start": 0, "frame_end": 1, "camera": "EP002 | 04 Phone screen insert",
         "actions": {"SUAMI": "Hold phone"}, "pose_overrides": {"SUAMI": phone_pose},
         "prop_follow": [{"object": "Phone | hand follow control", "rig": "SUAMI",
                          "bone": "hand.R", "evaluated_mesh": "SUAMI | brown house shirt hand R",
                          "offset": [0.0, -0.12, 0.02]}]},
        {"id": "STICKMAN-ENGINE-DOOR", "title": "Stickman door action and courier walk",
         "frame_start": 1, "frame_end": 2, "camera": DOOR_CAMERA_NAME,
         "actions": {"SUAMI": "Open door", "KURIR": ENGINE_WALK_LABEL},
         # The source blockout parks the courier several metres from the
         # living-room cast. Bring it beside Suami for this isolated rig
         # playback check, then frame both actors with a dedicated camera.
         "character_offsets": {"SUAMI": [0.0, 0.0, 0.0], "KURIR": [0.9, 3.1, 0.0]},
         "hide_prefixes": ["ISTRI |", "PENJAGA WARUNG |"], "show_prefixes": [], "pose_overrides": {}},
        {"id": "STICKMAN-ENGINE-HANDOFF", "title": "Stickman multi-cast handoff",
         "frame_start": 2, "frame_end": 3, "camera": TEST_CAMERA_NAME,
         "actions": {"SUAMI": "Handoff transaction", "ISTRI": "Handoff transaction",
                      "PENJAGA WARUNG": "Handoff transaction"},
         "character_offsets": {"SUAMI": [-1.0, 0.0, 0.0], "ISTRI": [0.0, 0.0, 0.0],
                               "PENJAGA WARUNG": [1.0, 0.0, 0.0]},
         "hide_prefixes": ["KURIR |"], "show_prefixes": [], "pose_overrides": {}},
        {"id": "STICKMAN-ENGINE-KITCHEN", "title": "Stickman kitchen action",
         "frame_start": 3, "frame_end": 4, "camera": TEST_CAMERA_NAME,
         "actions": {"ISTRI": "Kitchen activity"},
         "character_offsets": {"ISTRI": [0.0, 0.0, 0.0]},
         "hide_prefixes": ["SUAMI |", "KURIR |", "PENJAGA WARUNG |"],
         "show_prefixes": [], "pose_overrides": {}},
    ]
    timeline = {
        "schema_version": "1.0", "project": "EP002 stickman isolated engine test",
        "video": {"resolution": [540, 960], "fps": 24, "frame_range": "zero-based half-open", "frame_count": 4},
        "audio": {"duration_seconds": 1.0}, "shots": shots,
    }
    path = out / "engine-test-timeline.json"
    path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return timeline, path


def create_test_camera(scene):
    data = bpy.data.cameras.new(TEST_CAMERA_NAME)
    # The test output is portrait (540 x 960). A portrait sensor with a 52 mm
    # lens crops the two outer actors in the three-role handoff sample. Use a
    # wider lens so the isolated compatibility fixture evaluates all cast
    # roots in frame; this does not change any production camera.
    data.lens = 28
    data.dof.use_dof = False
    camera = bpy.data.objects.new(TEST_CAMERA_NAME, data)
    scene.collection.objects.link(camera)
    camera.location = (0.0, -6.0, 2.15)
    target = Vector((0.0, -0.7, 0.92))
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    door_data = bpy.data.cameras.new(DOOR_CAMERA_NAME)
    door_data.lens = 28
    door_data.dof.use_dof = False
    door_camera = bpy.data.objects.new(DOOR_CAMERA_NAME, door_data)
    scene.collection.objects.link(door_camera)
    door_camera.location = (0.45, -5.85, 2.15)
    door_target = Vector((0.45, -0.55, 0.92))
    door_camera.rotation_euler = (door_target - door_camera.location).to_track_quat("-Z", "Y").to_euler()
    return camera


def main():
    master_dir, production_timeline_path = arguments()
    source_environment = str(bpy.data.filepath)
    master = master_dir / "stickman_master.blend"
    if not master.is_file() or not production_timeline_path.is_file():
        raise FileNotFoundError(master if not master.is_file() else production_timeline_path)
    production_timeline = json.loads(production_timeline_path.read_text(encoding="utf-8"))
    labels_by_role = {role: set() for role in ROLES}
    for shot in production_timeline.get("shots", []):
        for cast_name, label in shot.get("actions", {}).items():
            if cast_name not in labels_by_role:
                raise RuntimeError(f"unknown active engine cast name: {cast_name}")
            labels_by_role[cast_name].add(label)
    missing_alias_rules = sorted({label for labels in labels_by_role.values() for label in labels
                                  if label != ENGINE_WALK_LABEL and label not in ACTION_ADAPTER})
    if missing_alias_rules:
        raise RuntimeError(f"active timeline uses unsupported labels: {missing_alias_rules}")

    prefix_by_role = {"SUAMI": "SUAMI |", "ISTRI": "ISTRI |", "KURIR": "KURIR |",
                      "PENJAGA WARUNG": "PENJAGA WARUNG |"}
    roots = {}
    for obj in bpy.data.objects:
        if obj.type == "EMPTY" and obj.get("cast_name"):
            key = obj["cast_name"].split(" |", 1)[0]
            if key in ROLES:
                roots[key] = obj
    if set(roots) != set(ROLES):
        raise RuntimeError(f"environment cast roots differ: expected={sorted(ROLES)} actual={sorted(roots)}")

    for obj in list(bpy.data.objects):
        if obj.type != "EMPTY" and obj.name.startswith(tuple(prefix_by_role.values())):
            bpy.data.objects.remove(obj, do_unlink=True)

    role_records = {}
    for cast_name, role in ROLES.items():
        collection, rig, native_actions = append_role(master, role, f"{cast_name} | Stickman")
        root = roots[cast_name]
        root["cast_name"] = f"{cast_name} | Stickman"
        rig.parent = root
        rig.matrix_parent_inverse = Matrix.Identity(4)
        rig.location = (0.0, 0.0, 0.0)
        renamed = {}
        for obj in collection.objects:
            if obj.type != "MESH":
                continue
            local_name = obj.name.split(" | ", 1)[-1]
            if cast_name == "SUAMI" and local_name == "palm R":
                obj.name = "SUAMI | brown house shirt hand R"
            elif cast_name == "SUAMI" and local_name in {"upper arm R", "elbow R", "forearm R"}:
                obj.name = f"SUAMI | brown house shirt {local_name}"
            else:
                obj.name = f"{cast_name} | Stickman | {local_name}"
            renamed[local_name] = obj.name
        aliases = alias_actions(rig, root["cast_name"], native_actions, labels_by_role[cast_name])
        role_records[cast_name] = {"role_variant": role, "cast_name": rig["cast_name"],
                                  "root_object": root.name, "mesh_count": len(renamed),
                                  "engine_action_aliases": aliases,
                                  "missing_native_bones_for_pose_overrides": []}

    scene = bpy.context.scene
    create_test_camera(scene)
    cameras = {obj.name for obj in bpy.data.objects if obj.type == "CAMERA"}
    all_bones = {role: {bone.name for bone in next(obj for obj in bpy.data.objects
                 if obj.type == "ARMATURE" and obj.get("cast_name", "").split(" |", 1)[0] == role).data.bones}
                 for role in ROLES}
    out = master_dir / "engine-compatibility"
    out.mkdir(parents=True, exist_ok=True)
    test_timeline, test_timeline_path = build_test_timeline(out)
    for shot in test_timeline["shots"]:
        if shot["camera"] not in cameras:
            raise RuntimeError(f"test camera missing: {shot['camera']}")
        for cast_name, label in shot.get("actions", {}).items():
            if cast_name not in all_bones:
                raise RuntimeError(f"test rig missing: {cast_name}")
            if label != ENGINE_WALK_LABEL:
                expected = f"{cast_name} | Stickman | {label}"
                if bpy.data.actions.get(expected) is None:
                    raise RuntimeError(f"engine action lookup unresolved: {expected}")
        for cast_name, overrides in shot.get("pose_overrides", {}).items():
            missing = sorted(set(overrides) - all_bones[cast_name])
            if missing:
                raise RuntimeError(f"pose override bones missing for {cast_name}: {missing}")
        for follow in shot.get("prop_follow", []):
            if bpy.data.objects.get(follow["object"]) is None:
                raise RuntimeError(f"prop-follow object missing: {follow['object']}")
            if bpy.data.objects.get(follow["evaluated_mesh"]) is None:
                raise RuntimeError(f"prop-follow mesh missing: {follow['evaluated_mesh']}")

    test_blend = out / "stickman-active-engine-test.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(test_blend))
    bpy.ops.wm.open_mainfile(filepath=str(test_blend))
    missing_persisted_aliases = sorted(
        alias_name
        for record in role_records.values()
        for alias_name in record["engine_action_aliases"].values()
        if bpy.data.actions.get(alias_name) is None
    )
    if missing_persisted_aliases:
        raise RuntimeError(f"engine action aliases did not survive save/reopen: {missing_persisted_aliases}")
    report = {
        "schema_version": "1.0", "status": "TEST_FIXTURE_PREPARED",
        "test_only": True, "production_engine_source_modified": False,
        "source_environment": source_environment,
        "stickman_master": str(master),
        "active_production_timeline_read_only": str(production_timeline_path),
        "renderer_contract": {
            "format_consumed": "Blender .blend objects and actions; active renderer does not import GLB",
            "rig_lookup": "ARMATURE custom property cast_name, prefix before | must match timeline cast key",
            "action_lookup": "<rig.cast_name> | <timeline action label>",
            "ep002_test_adapter": "test-only cast_name and action aliases; stickman bones and mesh remain unchanged",
        },
        "production_action_labels_checked": {role: sorted(labels) for role, labels in labels_by_role.items()},
        "test_timeline": str(test_timeline_path), "test_blend": str(test_blend),
        "roles": role_records,
        "preflight": {"all_test_cameras_present": True, "all_test_action_lookups_resolved": True,
                      "all_test_pose_override_bones_present": True, "phone_prop_follow_resolves": True,
                      "all_action_aliases_survive_save_and_reopen": True},
        "engine_playback": "PENDING_RENDER_TEST",
    }
    (out / "engine-compatibility-preflight.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"STICKMAN_ENGINE_TEST_FIXTURE roles={len(role_records)} timeline_actions={sum(map(len, labels_by_role.values()))} path={test_blend}")


if __name__ == "__main__":
    main()
