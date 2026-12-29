#!/usr/bin/env python3
"""Render full character audit evidence from a local EP002 stickman master.

Writes review-only turnaround/joint/expression images and one low-resolution
all-action MP4 per role. These are character tests, not episode footage.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
PERFORMANCE = [
    "Idle Stand", "Walk Cycle", "Sit On Sofa", "Lie Down", "Hold Phone",
    "Carry Box", "Open Parcel", "Open Door", "Kitchen Activity",
    "Handoff Transaction", "Look Left", "Look Right",
    "Expression Surprised", "Expression Concerned",
]
EXPRESSIONS = [
    "Expression Neutral", "Expression Happy", "Expression Confused",
    "Expression Surprised", "Expression Annoyed", "Expression Embarrassed",
    "Expression Proud", "Expression Suspicious",
]
JOINTS = [
    ("head_face", (0, -.15, 1.55), (0, -.88, 1.55), 72),
    ("neck_shoulders", (0, -.01, 1.29), (0, -.92, 1.27), 62),
    ("ear_left", (.151, -.005, 1.55), (.151, -.78, 1.55), 78),
    ("ear_right", (-.151, -.005, 1.55), (-.151, -.78, 1.55), 78),
    ("shoulder_left", (.15, -.01, 1.25), (.15, -.72, 1.25), 70),
    ("shoulder_right", (-.15, -.01, 1.25), (-.15, -.72, 1.25), 70),
    ("elbow_left", (.355, -.015, 1.015), (.355, -.72, 1.015), 72),
    ("elbow_right", (-.355, -.015, 1.015), (-.355, -.72, 1.015), 72),
    ("wrist_hand_left", (.355, -.10, .735), (.355, -.66, .735), 75),
    ("wrist_hand_right", (-.355, -.10, .735), (-.355, -.66, .735), 75),
    ("palm_fingers_left", (.355, -.15, .735), (.355, -.64, .735), 82),
    ("palm_fingers_right", (-.355, -.15, .735), (-.355, -.64, .735), 82),
    ("hip_pelvis", (0, 0, .86), (0, -.82, .86), 62),
    ("knee_left", (.14, -.005, .48), (.14, -.72, .48), 75),
    ("knee_right", (-.14, -.005, .48), (-.14, -.72, .48), 75),
    ("ankle_foot_left", (.14, -.10, .10), (.14, -.74, .10), 75),
    ("ankle_foot_right", (-.14, -.10, .10), (-.14, -.74, .10), 75),
    ("foot_sole_left", (.14, -.16, .045), (.14, -.74, .045), 82),
    ("foot_sole_right", (-.14, -.16, .045), (-.14, -.74, .045), 82),
]


def args():
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not values:
        raise SystemExit("Usage: blender -b --python render_ep002_stickman_audit_evidence.py -- <master-dir>")
    return Path(values[0]).expanduser().resolve()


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


def create_action_props(scene):
    def cube(name, location, dimensions, color, bevel=.02):
        mat = bpy.data.materials.new(name + " | audit matte")
        mat.diffuse_color = (*color, 1)
        mat.use_nodes = True
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
        mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .7
        bpy.ops.mesh.primitive_cube_add(size=1, location=location)
        obj = bpy.context.object
        obj.name = name
        obj.dimensions = dimensions
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        obj.data.materials.append(mat)
        mod = obj.modifiers.new("Soft edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
        return obj

    sofa = [cube("Audit sofa seat", (0, .54, .49), (2.30, 1.05, .24), (.20, .24, .29), .07),
            cube("Audit sofa back", (0, 1.00, .93), (2.30, .20, .92), (.17, .21, .26), .07)]
    sofa += [cube(f"Audit sofa arm {x}", (x * 1.18, .52, .70), (.18, 1.0, .42), (.16, .20, .24), .06) for x in (-1, 1)]
    sofa += [cube("Audit sofa leg", (x * 1.04, .72 + y * .28, .18), (.085, .085, .36), (.20, .12, .065), .012)
             for x in (-1, 1) for y in (-1, 1)]
    box = cube("Audit parcel carton", (0, -.28, .68), (.35, .28, .25), (.39, .22, .11), .018)
    tape = cube("Audit parcel tape", (0, -.425, .68), (.045, .01, .25), (.79, .59, .29), .004)
    tape.parent = box
    tape.location = (0, -.145, 0)
    flaps = [cube("Audit carton flap front", (0, -.35, .815), (.35, .14, .018), (.39, .22, .11), .006),
             cube("Audit carton flap back", (0, -.21, .815), (.35, .14, .018), (.39, .22, .11), .006)]
    for flap, offset in zip(flaps, (-.07, .07)):
        flap.parent = box
        flap.location = (0, 0, .135)
        for vertex in flap.data.vertices:
            vertex.co.y += offset
    door = cube("Audit door panel", (2.05, -.34, 1.03), (1.0, .09, 2.06), (.27, .15, .075), .018)
    handle = cube("Audit door handle", (1.70, -.405, 1.03), (.10, .035, .025), (.72, .49, .16), .01)
    counter = cube("Audit kitchen counter", (0, -.47, .73), (1.5, .70, .14), (.30, .22, .13), .035)
    handoff_counter = cube("Audit handoff counter", (0, 0, .43), (1.20, .60, .86), (.28, .19, .12), .035)
    cash = cube("Audit generic payment card", (0, 0, .88), (.13, .10, .012), (.12, .32, .20), .008)
    hinge = bpy.data.objects.new("Audit door hinge", None)
    scene.collection.objects.link(hinge)
    hinge.location = (1.55, -.34, 0)
    door.parent = hinge
    door.location = (.50, 0, 1.03)
    handle.parent = door
    handle.location = (-.35, -.065, 0)
    result = {"sofa": sofa, "box": [box, tape], "flaps": flaps,
              "door": [door, handle], "hinge": hinge, "kitchen": [counter],
              "handoff_counter": [handoff_counter], "cash": [cash]}
    for values in result.values():
        if isinstance(values, list):
            for obj in values:
                obj.hide_render = True
    return result


def make_phone(collection, rig):
    mat = bpy.data.materials.new("Audit | graphite phone")
    mat.diffuse_color = (.035, .045, .055, 1)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.035, .045, .055, 1)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .27
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -.29, 1.08))
    phone = bpy.context.object
    phone.name = "Audit unbranded phone"
    phone.dimensions = (.108, .022, .18)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    phone.data.materials.append(mat)
    bevel = phone.modifiers.new("Rounded edge", "BEVEL")
    bevel.width = .008
    bevel.segments = 3
    for coll in list(phone.users_collection):
        coll.objects.unlink(phone)
    collection.objects.link(phone)
    phone.parent = rig
    phone.hide_render = True
    return phone


def assign_action(rig, label, frame):
    # Each preview starts from the rest pose. Without this reset, bones not
    # keyed by a sparse expression action can inherit the previous action.
    rig.animation_data_create()
    rig.animation_data.action = None
    rig.location = (0, 0, 0)
    rig.rotation_euler = (0, 0, 0)
    for pose_bone in rig.pose.bones:
        pose_bone.location = (0, 0, 0)
        pose_bone.rotation_mode = "XYZ"
        pose_bone.rotation_euler = (0, 0, 0)
        pose_bone.scale = (1, 1, 1)
    actions = json.loads(rig["actions"])
    action = bpy.data.actions[actions[label]]
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0] if action.slots else None
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()


def render(scene, path, width, height, samples):
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = samples
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def role_objects():
    return [c for c in bpy.data.collections if c.name.startswith("CHAR | ")]


def setup_action_camera(main_camera, label):
    target = Vector((0.0, 0.0, .90))
    offset = Vector((1.75, -4.25, 1.45))
    lens = 64
    if label in ("Sit On Sofa", "Lie Down"):
        target = Vector((0.0, .48, .83))
        offset = Vector((2.05, -5.2, 1.65))
        lens = 50
    elif label == "Open Door":
        target = Vector((1.48, -.08, .95))
        offset = Vector((2.10, -5.25, 1.55))
        lens = 56
    elif label == "Handoff Transaction":
        target = Vector((0.0, 0.0, .94))
        offset = Vector((2.65, -6.4, 1.75))
        lens = 48
    elif label == "Kitchen Activity":
        target = Vector((0.0, -.35, .83))
        offset = Vector((1.85, -4.6, 1.45))
        lens = 56
    main_camera.location = target + offset
    main_camera.data.lens = lens
    look_at(main_camera, target)


def render_role(out, scene, collection, props, main_camera, evidence):
    display = collection.name.split(" | ")[1]
    role = display.lower().replace(" ", "_")
    folder = out / "checkpoints" / role
    folder.mkdir(parents=True, exist_ok=True)
    rig = next(obj for obj in collection.objects if obj.type == "ARMATURE")
    for other in role_objects():
        other.hide_render = other != collection
        other_rig = next((obj for obj in other.objects if obj.type == "ARMATURE"), None)
        if other_rig:
            other_rig.delta_location = (0.0, 0.0, 0.0)
            other_rig.delta_rotation_euler = (0.0, 0.0, 0.0)
    phone = make_phone(collection, rig)
    scene.camera = main_camera
    segments = []
    frame_index = 1
    frame_dir = folder / "all-actions-frames"
    frame_dir.mkdir(exist_ok=True)
    action_map = json.loads(rig["actions"])
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "AgX"
    scene.render.film_transparent = False
    scene.render.resolution_percentage = 100
    scene.render.resolution_x, scene.render.resolution_y = 320, 480
    scene.render.fps = 12
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 6
    for label in sorted(action_map, key=lambda value: (value not in PERFORMANCE, value)):
        action = bpy.data.actions[action_map[label]]
        start, end = (int(round(x)) for x in action.frame_range)
        segment_start = frame_index
        assign_action(rig, label, start)
        for other in role_objects():
            other.hide_render = other != collection
            other_rig = next((obj for obj in other.objects if obj.type == "ARMATURE"), None)
            if other_rig:
                other_rig.delta_location = (0.0, 0.0, 0.0)
                other_rig.delta_rotation_euler = (0.0, 0.0, 0.0)
        setup_action_camera(main_camera, label)
        if label == "Handoff Transaction":
            partner_by_role = {
                "suami": "kurir", "istri": "kurir",
                "kurir": "penjaga_warung", "penjaga_warung": "kurir",
            }
            partner_role = partner_by_role[role]
            partner_collection = next(
                other for other in role_objects()
                if other.name.split(" | ")[1].lower().replace(" ", "_") == partner_role
            )
            partner_rig = next(obj for obj in partner_collection.objects if obj.type == "ARMATURE")
            partner_collection.hide_render = False
            assign_action(partner_rig, "Handoff Transaction", start)
            rig.delta_location = (0.0, -.48, 0.0)
            rig.delta_rotation_euler.z = math.pi
            partner_rig.delta_location = (0.0, .48, 0.0)
            partner_rig.delta_rotation_euler.z = 0.0
        phone.hide_render = label != "Hold Phone"
        for key in ("sofa", "box", "flaps", "door", "kitchen", "handoff_counter", "cash"):
            for obj in props[key]:
                obj.hide_render = True
        props["hinge"].rotation_euler.z = 0
        if label in ("Sit On Sofa", "Lie Down"):
            for obj in props["sofa"]:
                obj.hide_render = False
        if label in ("Carry Box", "Open Parcel"):
            for obj in props["box"]:
                obj.hide_render = False
            if label == "Open Parcel":
                for obj in props["flaps"]:
                    obj.hide_render = False
        if label == "Open Door":
            for obj in props["door"]:
                obj.hide_render = False
        if label == "Kitchen Activity":
            for obj in props["kitchen"]:
                obj.hide_render = False
        if label == "Handoff Transaction":
            for key in ("handoff_counter", "cash"):
                for obj in props[key]:
                    obj.hide_render = False
        for frame in range(start, end + 1):
            scene.frame_set(frame)
            bpy.context.view_layer.update()
            if label == "Open Door":
                props["hinge"].rotation_euler.z = 1.05 * max(0.0, min(1.0, (frame - 24) / 20.0))
            elif label == "Open Parcel":
                amount = max(0.0, min(1.0, (frame - 24) / 12.0))
                props["flaps"][0].rotation_euler.x = -1.12 * amount
                props["flaps"][1].rotation_euler.x = 1.12 * amount
            path = frame_dir / f"frame_{frame_index:06d}.png"
            render(scene, path, 320, 480, 6)
            frame_index += 1
        segments.append({"action": label, "source_action": action.name, "source_frames": [start, end],
                         "preview_frames": [segment_start, frame_index - 1],
                         "duration_frames": end - start + 1})
    video = folder / "all-actions-preview.mp4"
    command = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i",
               str(frame_dir / "frame_%06d.png"), "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "23", "-pix_fmt", "yuv420p", str(video)]
    subprocess.run(command, check=True)
    for image in frame_dir.glob("*.png"):
        image.unlink()
    frame_dir.rmdir()

    expression_dir = folder / "expressions"
    expression_dir.mkdir(exist_ok=True)
    face_camera = camera(scene, f"Audit face | {display}", (0, -2.35, 1.56), (0, -.015, 1.56), 72)
    scene.camera = face_camera
    expressions = []
    for label in EXPRESSIONS:
        assign_action(rig, label, 1)
        phone.hide_render = True
        path = expression_dir / (label.lower().replace("expression ", "").replace(" ", "-") + ".png")
        render(scene, path, 480, 480, 24)
        expressions.append({"label": label, "path": str(path.relative_to(ROOT))})
    assign_action(rig, "Blink", 12)
    blink_path = expression_dir / "blink.png"
    render(scene, blink_path, 480, 480, 24)
    expressions.append({"label": "Blink", "path": str(blink_path.relative_to(ROOT))})

    joint_dir = folder / "joint-closeups"
    joint_dir.mkdir(exist_ok=True)
    joints = []
    for label, target, location, lens in JOINTS:
        joint_camera = camera(scene, f"Audit joint | {display} | {label}", location, target, lens)
        scene.camera = joint_camera
        assign_action(rig, "Expression Neutral", 1)
        path = joint_dir / f"{label}.png"
        render(scene, path, 480, 480, 20)
        joints.append({"joint": label, "path": str(path.relative_to(ROOT))})

    evidence[role] = {
        "role": role,
        "all_actions_preview": str(video.relative_to(ROOT)),
        "all_actions_count": len(segments),
        "all_actions_frames": frame_index - 1,
        "video_segments": segments,
        "expressions": expressions,
        "joint_closeups": joints,
        "visual_status": "REVIEW_REQUIRED",
    }


def main():
    out = args()
    master = out / "stickman_master.blend"
    bpy.ops.wm.open_mainfile(filepath=str(master))
    scene = bpy.context.scene
    props = create_action_props(scene)
    main_camera = camera(scene, "Audit | full-body action", (3.0, -5.8, 2.35), (.2, 0, .9), 48)
    evidence = {}
    for collection in role_objects():
        render_role(out, scene, collection, props, main_camera, evidence)
    report = {"schema_version": "1.0", "type": "character audit visuals only; not episode production",
              "resolution": [320, 480], "fps": 12, "characters": evidence,
              "owner_visual_review": "PENDING", "production_ready": False}
    (out / "character-visual-evidence.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"CHARACTER_VISUAL_EVIDENCE_RENDERED roles={len(evidence)} action_frames={sum(x['all_actions_frames'] for x in evidence.values())}")


if __name__ == "__main__":
    main()
