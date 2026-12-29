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


def selected_roles():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--roles" not in args:
        return None
    index = args.index("--roles")
    return {role.strip().lower() for role in args[index + 1].split(",") if role.strip()}


def motion_preview_enabled():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return "--motion" in args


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
    rig = next((obj for obj in collection.objects if obj.type == "ARMATURE"), None)
    if rig:
        body.parent = rig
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
    if rig:
        screen.parent = rig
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

    sofa = cube("Action test | sofa seat", (0, .54, .49), (2.30, 1.05, .24), (.20, .24, .29), .07)
    back = cube("Action test | sofa back", (0, 1.00, .93), (2.30, .20, .92), (.17, .21, .26), .07)
    arm_l = cube("Action test | sofa arm L", (1.18, .52, .70), (.18, 1.0, .42), (.16, .20, .24), .06)
    arm_r = cube("Action test | sofa arm R", (-1.18, .52, .70), (.18, 1.0, .42), (.16, .20, .24), .06)
    legs = [cube(f"Action test | sofa leg {sx:+d}{sy:+d}", (sx * 1.04, .72 + sy * .28, .18), (.085, .085, .36), (.20, .12, .065), .012)
            for sx in (-1, 1) for sy in (-1, 1)]
    box = cube("Action test | parcel box", (0, -.28, .68), (.35, .28, .25), (.39, .22, .11), .018)
    tape = cube("Action test | parcel tape", (0, -.425, .68), (.045, .01, .25), (.79, .59, .29), .004)
    tape.parent = box
    tape.location = (0, -.145, 0)
    flap_front = cube("Action test | parcel flap front", (0, -.35, .815), (.35, .14, .018), (.39, .22, .11), .006)
    flap_back = cube("Action test | parcel flap back", (0, -.21, .815), (.35, .14, .018), (.39, .22, .11), .006)
    for flap, offset in ((flap_front, -.07), (flap_back, .07)):
        flap.parent = box
        flap.location = (0, 0, .135)
        for vertex in flap.data.vertices:
            vertex.co.y += offset
    door = cube("Action test | door panel", (1.20, -.34, 1.03), (1.0, .09, 2.06), (.27, .15, .075), .018)
    handle = cube("Action test | door handle", (.85, -.405, 1.03), (.10, .035, .025), (.72, .49, .16), .01)
    hinge = bpy.data.objects.new("Action test | door hinge pivot", None)
    scene.collection.objects.link(hinge)
    hinge.location = (1.55, -.34, 0.0)
    door.parent = hinge
    door.location = (.50, 0.0, 1.03)
    handle.parent = door
    handle.location = (-.35, -.065, 0.0)
    counter = cube("Action test | kitchen counter", (0, -.47, .73), (1.5, .70, .14), (.30, .22, .13), .035)
    handoff_counter = cube("Action test | handoff counter", (0, 0, .43), (1.20, .60, .86), (.28, .19, .12), .035)
    payment_card = cube("Action test | generic payment card", (0, 0, .88), (.13, .10, .012), (.12, .32, .20), .008)
    for obj in (sofa, back, arm_l, arm_r, *legs, box, tape, flap_front, flap_back, door, handle, counter,
                handoff_counter, payment_card):
        obj.hide_render = True
    return {"sofa": [sofa, back, arm_l, arm_r, *legs], "box": [box, tape],
            "flaps": [flap_front, flap_back], "door": [door, handle],
            "door_hinge": hinge, "kitchen": [counter],
            "handoff_counter": [handoff_counter], "payment_card": [payment_card]}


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
        "pose": camera(scene, "Checkpoint | pose", (3.6, -5.2, 2.0), (.30, .32, .92), 55),
        "door": camera(scene, "Checkpoint | door interaction", (1.60, -5.2, 2.0), (1.60, .32, .92), 55),
        "handoff": camera(scene, "Checkpoint | handoff interaction", (2.6, -6.5, 2.1), (0, 0, .94), 48),
    }
    report = {"schema_version": "1.0", "rig_family": "ACAKADUL_EP002_STICKMAN_MASTER_01", "characters": {}}
    role_filter = selected_roles()
    role_names = {"Suami": "suami", "Istri": "istri", "Kurir": "kurir", "Penjaga Warung": "penjaga_warung"}
    all_collections = [c for c in bpy.data.collections if c.name.startswith("CHAR | ") and
                       (role_filter is None or role_names.get(c.name.split(" | ")[1], "") in role_filter)]
    every_character_collection = [c for c in bpy.data.collections if c.name.startswith("CHAR | ")]
    if not all_collections:
        raise SystemExit("No requested role collections found in the stickman master")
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
        for other in every_character_collection:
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

    # Every requested role gets its own action and motion checkpoint.
    for collection in all_collections:
        role = collection.name.split(" | ")[1].lower().replace(" ", "_")
        role_out = out / "checkpoints" / role
        for other in every_character_collection:
            other.hide_render = other != collection
        rig = next(o for o in collection.objects if o.type == "ARMATURE")
        phone, screen = make_phone(collection)
        pose_names = [
        ("stand", "Idle Stand", 1, False),
        ("walk", "Walk Cycle", 7, False),
        ("sit", "Sit On Sofa", 16, False),
        ("lie_down", "Lie Down", 48, False),
        ("hold_phone", "Hold Phone", 1, True),
        ("carry_box", "Carry Box", 24, False),
        ("open_parcel", "Open Parcel", 48, False),
        ("handoff_transaction", "Handoff Transaction", 24, False),
        ("open_door", "Open Door", 24, False),
        ("kitchen_activity", "Kitchen Activity", 24, False),
        ("look_left", "Look Left", 1, False),
        ("look_right", "Look Right", 1, False),
        ("surprised", "Expression Surprised", 1, False),
        ("concerned", "Expression Concerned", 1, False),
        ]
        action_dir = role_out / "actions"
        action_dir.mkdir(parents=True, exist_ok=True)
        action_paths = {}
        for slug, action_name, frame, show_phone in pose_names:
            for other in every_character_collection:
                other.hide_render = other != collection
                other_rig = next((item for item in other.objects if item.type == "ARMATURE"), None)
                if other_rig:
                    other_rig.delta_location = (0.0, 0.0, 0.0)
                    other_rig.delta_rotation_euler = (0.0, 0.0, 0.0)
            set_action(rig, action_name, frame)
            phone.hide_render = not show_phone
            screen.hide_render = not show_phone
            for obj in action_props["sofa"]:
                obj.hide_render = slug not in ("sit", "lie_down")
            for obj in action_props["box"]:
                obj.hide_render = slug not in ("carry_box", "open_parcel")
            for obj in action_props["door"]:
                obj.hide_render = slug != "open_door"
            action_props["door_hinge"].rotation_euler.z = 1.05 if slug == "open_door" else 0.0
            for obj in action_props["kitchen"]:
                obj.hide_render = slug != "kitchen_activity"
            for obj in action_props["flaps"]:
                obj.hide_render = slug != "open_parcel"
                obj.rotation_euler.x = (-1.12 if obj == action_props["flaps"][0] else 1.12) if slug == "open_parcel" else 0.0
            if slug == "handoff_transaction":
                partner_by_role = {
                    "suami": "kurir", "istri": "kurir",
                    "kurir": "penjaga_warung", "penjaga_warung": "kurir",
                }
                partner_role = partner_by_role[role]
                partner_collection = next(
                    item for item in every_character_collection
                    if role_names.get(item.name.split(" | ")[1], "") == partner_role
                )
                partner_rig = next(item for item in partner_collection.objects if item.type == "ARMATURE")
                partner_collection.hide_render = False
                set_action(partner_rig, "Handoff Transaction", frame)
                rig.delta_location = (0.0, -.48, 0.0)
                rig.delta_rotation_euler.z = 3.141592653589793
                partner_rig.delta_location = (0.0, .48, 0.0)
                partner_rig.delta_rotation_euler.z = 0.0
            for obj in action_props["handoff_counter"]:
                obj.hide_render = slug != "handoff_transaction"
            for obj in action_props["payment_card"]:
                obj.hide_render = slug != "handoff_transaction"
            path = action_dir / f"{slug}.png"
            preview_camera = (cameras["door"] if slug == "open_door" else
                              cameras["handoff"] if slug == "handoff_transaction" else cameras["pose"])
            render_one(scene, preview_camera, path, 512, 768, 40)
            action_paths[slug] = path.relative_to(ROOT).as_posix()
        report["characters"][role]["action_preview"] = action_paths

        if motion_preview_enabled():
            motion_dir = role_out / "motion"
            motion_dir.mkdir(parents=True, exist_ok=True)
            sequences = {
                "walk_cycle": ("Walk Cycle", [1, 4, 7, 10, 13, 16, 19, 22, 25], False, False),
                "sit_transition": ("Sit On Sofa", [1, 4, 8, 12, 16, 20, 24], False, True),
                "lie_transition": ("Lie Down", [1, 8, 16, 24, 32, 40, 48], False, True),
                "idle_breathing": ("Idle Stand", [1, 18, 36, 54, 72], False, False),
                "phone_interaction": ("Hold Phone", [1, 10, 16, 18, 32, 48], True, False),
                "carry_box_lift": ("Carry Box", [1, 6, 12, 18, 24], False, False),
                "open_parcel_sequence": ("Open Parcel", [1, 8, 16, 24, 36, 48], False, False),
                "door_interaction": ("Open Door", [1, 8, 16, 24], False, False),
                "kitchen_interaction": ("Kitchen Activity", [1, 8, 16, 24], False, False),
                "handoff_interaction": ("Handoff Transaction", [1, 8, 16, 24], False, False),
            }
            motion_report = {}
            for slug, (action_name, frames, show_phone, show_sofa) in sequences.items():
                for other in every_character_collection:
                    other.hide_render = other != collection
                    other_rig = next((item for item in other.objects if item.type == "ARMATURE"), None)
                    if other_rig:
                        other_rig.delta_location = (0.0, 0.0, 0.0)
                        other_rig.delta_rotation_euler = (0.0, 0.0, 0.0)
                sequence_dir = motion_dir / slug
                sequence_dir.mkdir(parents=True, exist_ok=True)
                set_action(rig, action_name, frames[0])
                phone.hide_render = not show_phone
                screen.hide_render = not show_phone
                for obj in action_props["sofa"]:
                    obj.hide_render = not show_sofa
                for obj in action_props["box"]:
                    obj.hide_render = slug not in ("carry_box_lift", "open_parcel_sequence")
                for obj in action_props["door"]:
                    obj.hide_render = slug != "door_interaction"
                action_props["door_hinge"].rotation_euler.z = 0.0
                for obj in action_props["kitchen"]:
                    obj.hide_render = slug != "kitchen_interaction"
                for obj in action_props["flaps"]:
                    obj.hide_render = slug != "open_parcel_sequence"
                    obj.rotation_euler.x = 0.0
                for obj in action_props["handoff_counter"]:
                    obj.hide_render = slug != "handoff_interaction"
                for obj in action_props["payment_card"]:
                    obj.hide_render = slug != "handoff_interaction"
                if slug == "handoff_interaction":
                    partner_by_role = {
                        "suami": "kurir", "istri": "kurir",
                        "kurir": "penjaga_warung", "penjaga_warung": "kurir",
                    }
                    partner_role = partner_by_role[role]
                    partner_collection = next(
                        item for item in every_character_collection
                        if role_names.get(item.name.split(" | ")[1], "") == partner_role
                    )
                    partner_rig = next(item for item in partner_collection.objects if item.type == "ARMATURE")
                    partner_collection.hide_render = False
                    set_action(partner_rig, "Handoff Transaction", frames[0])
                    rig.delta_location = (0.0, -.48, 0.0)
                    rig.delta_rotation_euler.z = 3.141592653589793
                    partner_rig.delta_location = (0.0, .48, 0.0)
                frame_paths = []
                for frame in frames:
                    scene.frame_set(frame)
                    bpy.context.view_layer.update()
                    if slug == "carry_box_lift":
                        box = action_props["box"][0]
                        lift = max(0.0, min(1.0, (frame - 6) / 12.0))
                        box.location.z = .31 + .37 * lift
                    elif slug == "open_parcel_sequence":
                        action_props["box"][0].location.z = .68
                        open_amount = max(0.0, min(1.0, (frame - 24) / 12.0))
                        action_props["flaps"][0].rotation_euler.x = -1.12 * open_amount
                        action_props["flaps"][1].rotation_euler.x = 1.12 * open_amount
                    elif slug == "door_interaction":
                        open_amount = max(0.0, min(1.0, (frame - 6) / 18.0))
                        action_props["door_hinge"].rotation_euler.z = 1.05 * open_amount
                    path = sequence_dir / f"frame_{frame:03d}.png"
                    preview_camera = (cameras["door"] if slug == "door_interaction" else
                                      cameras["handoff"] if slug == "handoff_interaction" else cameras["pose"])
                    render_one(scene, preview_camera, path, 512, 768, 36)
                    frame_paths.append(path.relative_to(ROOT).as_posix())
                motion_report[slug] = {
                    "action": action_name,
                    "frames": frames,
                    "renders": frame_paths,
                    "status": "RENDERED; visual motion review pending",
                }
            report["characters"][role]["motion_preview"] = motion_report
        phone.hide_render = True
        screen.hide_render = True

    (out / "checkpoint-render-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    action_count = sum(len(row.get("action_preview", {})) for row in report["characters"].values())
    motion_count = sum(len(row.get("motion_preview", {})) for row in report["characters"].values())
    print(f"STICKMAN_CHECKPOINTS_RENDERED roles={len(all_collections)} action_poses={action_count} motion_sequences={motion_count}")


if __name__ == "__main__":
    main()
