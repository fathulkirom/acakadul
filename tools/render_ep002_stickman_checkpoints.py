#!/usr/bin/env python3
"""Render per-role stickman checkpoints and the shared master pose sheet."""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "local-assets/created/EP002/stickman-v01"


def output_dir():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return Path(args[0]).expanduser().resolve() if args else DEFAULT


def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def camera(scene, name, location, target, lens):
    data = bpy.data.cameras.new(name)
    data.lens = lens
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    look_at(obj, target)
    return obj


def make_phone(collection):
    body_mat = bpy.data.materials.get("Phone | graphite glass body") or bpy.data.materials.new("Phone | graphite glass body")
    body_mat.diffuse_color = (.035, .045, .055, 1)
    body_mat.use_nodes = True
    body_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.035, .045, .055, 1)
    body_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .26
    screen_mat = bpy.data.materials.get("Phone | generic screen") or bpy.data.materials.new("Phone | generic screen")
    screen_mat.diffuse_color = (.10, .21, .28, 1)
    screen_mat.use_nodes = True
    screen_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.10, .21, .28, 1)
    screen_mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .15
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    body = bpy.context.object
    body.name = "Phone prop | stickman grip test"
    body.dimensions = (.108, .022, .18)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    body.location = (0, -.29, 1.08)
    body.data.materials.append(body_mat)
    bevel = body.modifiers.new("Rounded phone edges", "BEVEL")
    bevel.width = .008
    bevel.segments = 4
    body.modifiers.new("Phone normals", "WEIGHTED_NORMAL")
    for linked in list(body.users_collection):
        linked.objects.unlink(body)
    collection.objects.link(body)
    # A screen inset faces the character's front (-Y).
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -.012, 0))
    screen = bpy.context.object
    screen.name = "Phone screen | generic no-brand UI"
    screen.dimensions = (.091, .003, .155)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    screen.location = (0, -.303, 1.08)
    screen.data.materials.append(screen_mat)
    bevel = screen.modifiers.new("Screen edge", "BEVEL")
    bevel.width = .002
    bevel.segments = 2
    for linked in list(screen.users_collection):
        linked.objects.unlink(screen)
    collection.objects.link(screen)
    return body, screen


def make_action_props(scene):
    def cube(name, location, dimensions, color, bevel_width=.025):
        mat = bpy.data.materials.new(name + " | matte material")
        mat.diffuse_color = (*color, 1)
        mat.use_nodes = True
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
        mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .76
        bpy.ops.mesh.primitive_cube_add(size=1, location=location)
        obj = bpy.context.object
        obj.name = name
        obj.dimensions = dimensions
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        obj.data.materials.append(mat)
        bevel = obj.modifiers.new("Soft furniture edges", "BEVEL")
        bevel.width = bevel_width
        bevel.segments = 4
        obj.modifiers.new("Weighted surface normals", "WEIGHTED_NORMAL")
        return obj

    sofa = cube("Action test | sofa seat", (0, .12, .49), (1.20, 1.05, .24), (.20, .24, .29), .07)
    back = cube("Action test | sofa back", (0, .58, .93), (1.20, .20, .92), (.17, .21, .26), .07)
    arm_l = cube("Action test | sofa arm L", (.64, .10, .70), (.18, 1.0, .42), (.16, .20, .24), .06)
    arm_r = cube("Action test | sofa arm R", (-.64, .10, .70), (.18, 1.0, .42), (.16, .20, .24), .06)
    legs = [cube(f"Action test | sofa leg {sx:+d}{sy:+d}", (sx * .48, .30 + sy * .28, .18), (.085, .085, .36), (.20, .12, .065), .012)
            for sx in (-1, 1) for sy in (-1, 1)]
    box = cube("Action test | parcel box", (0, -.28, .68), (.35, .28, .25), (.39, .22, .11), .018)
    tape = cube("Action test | parcel tape", (0, -.425, .68), (.045, .01, .25), (.79, .59, .29), .004)
    for obj in (sofa, back, arm_l, arm_r, *legs, box, tape):
        obj.hide_render = True
    return {"sofa": [sofa, back, arm_l, arm_r, *legs], "box": [box, tape]}


def set_action(rig, action_name, frame=1):
    reset_pose(rig)
    rig.animation_data_create()
    if not action_name.startswith("Stickman Master | "):
        role_actions = json.loads(rig.get("actions", "{}"))
        action_name = role_actions.get(action_name, f"Stickman Master | {action_name}")
    action = bpy.data.actions.get(action_name)
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0] if action and len(action.slots) else None
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()


def reset_pose(rig):
    rig.animation_data_create()
    rig.animation_data.action = None
    rig.location = (0, 0, 0)
    rig.rotation_euler = (0, 0, 0)
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()


def render_one(scene, camera_obj, path, width=512, height=768, samples=32):
    scene.camera = camera_obj
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = samples
        scene.eevee.use_raytracing = True
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main():
    out = output_dir()
    blend_path = out / "stickman_master.blend"
    if not blend_path.is_file():
        raise SystemExit(f"Missing master blend: {blend_path}")
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    scene = bpy.context.scene
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    # Preview is framed for silhouette and rig contact; production scenes use shot-specific cameras.
    cameras = {
        "front": camera(scene, "Checkpoint | front", (0, -5.6, 1.0), (0, 0, .88), 52),
        "side": camera(scene, "Checkpoint | side", (5.6, 0, 1.0), (0, 0, .88), 52),
        "back": camera(scene, "Checkpoint | back", (0, 5.6, 1.0), (0, 0, .88), 52),
        "face_closeup": camera(scene, "Checkpoint | face", (0, -2.5, 1.56), (0, 0, 1.56), 72),
        "pose": camera(scene, "Checkpoint | pose", (3.6, -5.2, 2.0), (0, 0, .92), 55),
    }
    report = {"schema_version": "1.0", "rig_family": "ACAKADUL_EP002_STICKMAN_MASTER_01", "characters": {}}
    all_collections = [c for c in bpy.data.collections if c.name.startswith("CHAR | ")]
    action_props = make_action_props(scene)

    for collection in all_collections:
        role = collection.name.split(" | ")[1].lower().replace(" ", "_")
        if role == "penjaga_warung":
            folder_key = role
        else:
            folder_key = role
        role_out = out / "checkpoints" / folder_key
        role_out.mkdir(parents=True, exist_ok=True)
        rig = next((o for o in collection.objects if o.type == "ARMATURE"), None)
        if not rig:
            raise SystemExit(f"No rig found in {collection.name}")
        for other in all_collections:
            other.hide_render = other != collection
        phone, screen = make_phone(collection)
        phone.hide_render = True
        screen.hide_render = True
        renders = {}
        for view in ("front", "side", "back", "face_closeup"):
            reset_pose(rig)
            phone.hide_render = True
            screen.hide_render = True
            path = role_out / f"{view}.png"
            render_one(scene, cameras[view], path, 512, 768, 32)
            renders[view] = path.relative_to(ROOT).as_posix()

        for slug, action_label in (("face_surprised", "Expression Surprised"), ("gaze_left", "Look Left")):
            set_action(rig, action_label, 1)
            phone.hide_render = True
            screen.hide_render = True
            path = role_out / f"{slug}.png"
            render_one(scene, cameras["face_closeup"], path, 512, 768, 32)
            renders[slug] = path.relative_to(ROOT).as_posix()

        hold_name = "Hold Phone"
        set_action(rig, hold_name, 1)
        phone.hide_render = False
        screen.hide_render = False
        hold_path = role_out / "pose_test_phone_grip.png"
        render_one(scene, cameras["pose"], hold_path, 512, 768, 40)
        renders["pose_test_phone_grip"] = hold_path.relative_to(ROOT).as_posix()
        report["characters"][folder_key] = {
            "display_name": rig.name.split(" | ")[1],
            "rig": rig.name,
            "rendered_views": renders,
            "action_test": hold_name,
            "status": "RENDERED; visual and IK review pending",
        }
        phone.hide_render = True
        screen.hide_render = True

    # Shared master action sheet: each render is driven by the same named actions on Suami's rig.
    suami_collection = next(c for c in all_collections if "Suami" in c.name)
    for other in all_collections:
        other.hide_render = other != suami_collection
    suami = next(o for o in suami_collection.objects if o.type == "ARMATURE")
    phone, screen = make_phone(suami_collection)
    pose_names = [
        ("stand", "Idle Stand", 1, False),
        ("walk", "Walk Cycle", 7, False),
        ("sit", "Sit On Sofa", 1, False),
        ("lie_down", "Lie Down", 1, False),
        ("hold_phone", "Hold Phone", 1, True),
        ("carry_box", "Carry Box", 1, False),
        ("open_parcel", "Open Parcel", 1, False),
        ("handoff_transaction", "Handoff Transaction", 1, False),
        ("open_door", "Open Door", 1, False),
        ("kitchen_activity", "Kitchen Activity", 1, False),
        ("look_left", "Look Left", 1, False),
        ("look_right", "Look Right", 1, False),
        ("surprised", "Expression Surprised", 1, False),
        ("concerned", "Expression Concerned", 1, False),
    ]
    master_pose_dir = out / "checkpoints" / "master_actions"
    master_pose_dir.mkdir(parents=True, exist_ok=True)
    action_paths = {}
    for slug, action_name, frame, show_phone in pose_names:
        set_action(suami, action_name, frame)
        phone.hide_render = not show_phone
        screen.hide_render = not show_phone
        for obj in action_props["sofa"]:
            obj.hide_render = slug != "sit"
        for obj in action_props["box"]:
            obj.hide_render = slug not in ("carry_box", "open_parcel", "handoff_transaction")
        path = master_pose_dir / f"{slug}.png"
        render_one(scene, cameras["pose"], path, 512, 768, 40)
        action_paths[slug] = path.relative_to(ROOT).as_posix()
    report["master_action_preview"] = action_paths

    (out / "checkpoint-render-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"STICKMAN_CHECKPOINTS_RENDERED roles={len(all_collections)} master_actions={len(action_paths)}")


if __name__ == "__main__":
    main()
