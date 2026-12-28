#!/usr/bin/env python3
"""Create the shared volumetric EP002 stickman rig and four role variants.

Run with Blender 5.x:
  blender -b --python tools/create_ep002_stickman_master.py -- <output-dir>
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


ROLES = {
    "suami": {
        "display": "Suami", "height": 1.72, "width": 1.0,
        "skin": (0.48, 0.245, 0.12, 1), "torso": (0.10, 0.20, 0.28, 1),
        "pants": (0.075, 0.105, 0.14, 1), "hair": (0.055, 0.032, 0.02, 1),
        "accent": (0.82, 0.43, 0.10, 1), "accessory": "hair_short",
    },
    "istri": {
        "display": "Istri", "height": 1.60, "width": 0.96,
        "skin": (0.58, 0.32, 0.18, 1), "torso": (0.52, 0.12, 0.24, 1),
        "pants": (0.17, 0.11, 0.22, 1), "hair": (0.045, 0.025, 0.018, 1),
        "accent": (0.95, 0.56, 0.28, 1), "accessory": "hair_ponytail",
    },
    "kurir": {
        "display": "Kurir", "height": 1.76, "width": 1.04,
        "skin": (0.48, 0.245, 0.12, 1), "torso": (0.04, 0.23, 0.39, 1),
        "pants": (0.10, 0.15, 0.19, 1), "hair": (0.93, 0.54, 0.06, 1),
        "accent": (0.72, 0.90, 0.30, 1), "accessory": "helmet",
    },
    "penjaga_warung": {
        "display": "Penjaga Warung", "height": 1.68, "width": 1.03,
        "skin": (0.52, 0.28, 0.14, 1), "torso": (0.04, 0.31, 0.28, 1),
        "pants": (0.14, 0.17, 0.16, 1), "hair": (0.045, 0.027, 0.018, 1),
        "accent": (0.66, 0.38, 0.19, 1), "accessory": "apron",
    },
}


def output_arg() -> Path:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if argv:
        return Path(argv[0]).expanduser().resolve()
    return Path("local-assets/created/EP002/stickman-v01").resolve()


def material(name: str, color, roughness=0.58, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = color
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def new_mesh_object(name, verts, faces, coll, mat, bone, rig, smooth=True):
    mesh = bpy.data.meshes.new(name + " | geometry")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    obj.parent = rig
    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True
    group = obj.vertex_groups.new(name=bone)
    if mesh.vertices:
        group.add([v.index for v in mesh.vertices], 1.0, "REPLACE")
    mod = obj.modifiers.new("Stickman master skin", "ARMATURE")
    mod.object = rig
    return obj


def capsule_mesh(name, start, end, radius, coll, mat, bone, rig, segments=20, cap_steps=6):
    start, end = Vector(start), Vector(end)
    axis = end - start
    length = axis.length
    if length < 1e-5:
        return sphere_mesh(name, start, (radius, radius, radius), coll, mat, bone, rig, segments, 12)
    direction = axis.normalized()
    quat = Vector((0, 0, 1)).rotation_difference(direction)
    profiles = []
    # Start pole and hemisphere rings.
    profiles.append((-radius, 0.0))
    for i in range(1, cap_steps + 1):
        angle = -math.pi / 2 + i * (math.pi / 2 / cap_steps)
        profiles.append((radius * math.sin(angle), radius * math.cos(angle)))
    profiles.append((length, radius))
    for i in range(1, cap_steps):
        angle = i * (math.pi / 2 / cap_steps)
        profiles.append((length + radius * math.sin(angle), radius * math.cos(angle)))
    profiles.append((length + radius, 0.0))

    verts = []
    pole_start = start + direction * profiles[0][0]
    verts.append(tuple(pole_start))
    rings = []
    for axial, ring_radius in profiles[1:-1]:
        ring_ids = []
        center = start + direction * axial
        for j in range(segments):
            angle = 2 * math.pi * j / segments
            local = Vector((ring_radius * math.cos(angle), ring_radius * math.sin(angle), 0))
            point = center + quat @ local
            ring_ids.append(len(verts))
            verts.append(tuple(point))
        rings.append(ring_ids)
    pole_end = len(verts)
    verts.append(tuple(end + direction * radius))

    faces = []
    first = rings[0]
    for j in range(segments):
        faces.append((0, first[(j + 1) % segments], first[j]))
    for a, b in zip(rings, rings[1:]):
        for j in range(segments):
            nj = (j + 1) % segments
            faces.append((a[j], a[nj], b[nj], b[j]))
    last = rings[-1]
    for j in range(segments):
        faces.append((last[j], last[(j + 1) % segments], pole_end))
    return new_mesh_object(name, verts, faces, coll, mat, bone, rig)


def sphere_mesh(name, center, radii, coll, mat, bone, rig, segments=24, rings=16):
    center = Vector(center)
    rx, ry, rz = radii
    verts, faces = [], []
    for i in range(rings + 1):
        phi = math.pi * i / rings
        z = rz * math.cos(phi)
        rr = math.sin(phi)
        for j in range(segments):
            theta = 2 * math.pi * j / segments
            verts.append((center.x + rx * rr * math.cos(theta),
                          center.y + ry * rr * math.sin(theta),
                          center.z + z))
    for i in range(rings):
        for j in range(segments):
            a = i * segments + j
            b = i * segments + (j + 1) % segments
            c = (i + 1) * segments + (j + 1) % segments
            d = (i + 1) * segments + j
            faces.append((a, b, c, d))
    return new_mesh_object(name, verts, faces, coll, mat, bone, rig)


def dome_mesh(name, center, radii, coll, mat, bone, rig, segments=32, rings=8):
    center = Vector(center)
    rx, ry, rz = radii
    verts, faces = [], []
    for i in range(rings + 1):
        phi = (math.pi / 2) * i / rings
        z = rz * math.cos(phi)
        rr = math.sin(phi)
        for j in range(segments):
            theta = 2 * math.pi * j / segments
            verts.append((center.x + rx * rr * math.cos(theta),
                          center.y + ry * rr * math.sin(theta), center.z + z))
    for i in range(rings):
        for j in range(segments):
            a = i * segments + j
            b = i * segments + (j + 1) % segments
            c = (i + 1) * segments + (j + 1) % segments
            d = (i + 1) * segments + j
            faces.append((a, b, c, d))
    return new_mesh_object(name, verts, faces, coll, mat, bone, rig)


def add_bone(edit_bones, name, head, tail, parent=None, deform=True):
    bone = edit_bones.new(name)
    bone.head = head
    bone.tail = tail
    bone.use_deform = deform
    if parent:
        bone.parent = edit_bones[parent]
    return bone


def bone_specs():
    specs = {}
    specs["root"] = ((0, 0, 0), (0, 0, .18), None, False)
    specs["pelvis"] = ((0, 0, .82), (0, 0, .94), "root", True)
    specs["spine"] = ((0, 0, .90), (0, 0, 1.28), "pelvis", True)
    specs["neck"] = ((0, 0, 1.26), (0, 0, 1.39), "spine", True)
    specs["head_ctrl"] = ((0, 0, 1.39), (0, 0, 1.58), "neck", False)
    specs["head"] = ((0, 0, 1.39), (0, 0, 1.70), "head_ctrl", True)
    specs["mouth"] = ((0, -.15, 1.48), (0, -.15, 1.50), "head", True)
    for side, sign in (("L", 1), ("R", -1)):
        eye_x = sign * .055
        specs[f"gaze.{side}"] = ((eye_x, -.14, 1.565), (eye_x, -.14, 1.60), "head", True)
        specs[f"brow.{side}"] = ((eye_x - .045, -.145, 1.615), (eye_x + .045, -.145, 1.615), "head", True)
        shoulder = (sign * .235, 0, 1.25)
        elbow = (sign * .355, -.015, 1.015)
        wrist = (sign * .355, -.035, .765)
        palm = (sign * .355, -.105, .735)
        specs[f"upper_arm.{side}"] = (shoulder, elbow, "spine", True)
        specs[f"forearm.{side}"] = (elbow, wrist, f"upper_arm.{side}", True)
        specs[f"hand.{side}"] = (wrist, palm, f"forearm.{side}", True)
        # Three rounded fingers plus an opposing thumb; all share the master hierarchy.
        for digit, dx in (("index", -.032), ("middle", 0), ("ring", .032)):
            a = (sign * .355 + dx, -.10, .735)
            b = (sign * .355 + dx, -.165, .725)
            specs[f"finger_{digit}.{side}"] = (a, b, f"hand.{side}", True)
        specs[f"finger_thumb.{side}"] = ((sign * .375, -.085, .75), (sign * .415, -.14, .72), f"hand.{side}", True)
        specs[f"hand_ik.{side}"] = (wrist, (wrist[0], wrist[1], wrist[2] + .12), "root", False)
        specs[f"elbow_pole.{side}"] = ((sign * .52, -.27, 1.00), (sign * .52, -.27, 1.12), "root", False)

        hip = (sign * .12, 0, .86)
        knee = (sign * .14, -.005, .48)
        ankle = (sign * .14, -.015, .105)
        toe = (sign * .14, -.19, .075)
        specs[f"thigh.{side}"] = (hip, knee, "pelvis", True)
        specs[f"shin.{side}"] = (knee, ankle, f"thigh.{side}", True)
        specs[f"foot.{side}"] = (ankle, toe, f"shin.{side}", True)
        specs[f"foot_ik.{side}"] = (ankle, (ankle[0], ankle[1], ankle[2] + .12), "root", False)
        specs[f"knee_pole.{side}"] = ((sign * .18, -.25, .44), (sign * .18, -.25, .56), "root", False)
    return specs


def create_rig(role, spec, collection):
    arm_data = bpy.data.armatures.new(f"{spec['display']} | ACAKADUL Stickman Master Rig")
    rig = bpy.data.objects.new(f"RIG | {spec['display']} | Stickman Master", arm_data)
    collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    edit_bones = arm_data.edit_bones
    for old in list(edit_bones):
        edit_bones.remove(old)
    specs = bone_specs()
    # Parent-first ordering is explicit and deterministic.
    pending = list(specs.items())
    while pending:
        progressed = False
        for entry in pending[:]:
            name, (head, tail, parent, deform) = entry
            if parent is None or parent in edit_bones:
                bone = add_bone(edit_bones, name, head, tail, parent, deform)
                if name.startswith("hand_ik") or name.startswith("foot_ik"):
                    bone.use_deform = False
                if name.startswith("elbow_pole") or name.startswith("knee_pole"):
                    bone.use_deform = False
                pending.remove(entry)
                progressed = True
        if not progressed:
            raise RuntimeError("Unable to resolve stickman bone hierarchy")
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front = True
    rig.data.display_type = "STICK"
    rig.scale = (spec["width"], spec["width"], spec["height"] / 1.72)
    rig["rig_family"] = "ACAKADUL_EP002_STICKMAN_MASTER_01"
    rig["control_notes"] = "hand_ik.L/R, foot_ik.L/R, elbow_pole.L/R, knee_pole.L/R, head_ctrl, gaze.L/R, brow.L/R, mouth"

    for side in ("L", "R"):
        arm_ik = rig.pose.bones[f"forearm.{side}"].constraints.new("IK")
        arm_ik.name = f"Hand IK | {side}"
        arm_ik.target = rig
        arm_ik.subtarget = f"hand_ik.{side}"
        arm_ik.pole_target = rig
        arm_ik.pole_subtarget = f"elbow_pole.{side}"
        arm_ik.chain_count = 2
        arm_ik.use_stretch = False
        leg_ik = rig.pose.bones[f"shin.{side}"].constraints.new("IK")
        leg_ik.name = f"Foot IK | {side}"
        leg_ik.target = rig
        leg_ik.subtarget = f"foot_ik.{side}"
        leg_ik.pole_target = rig
        leg_ik.pole_subtarget = f"knee_pole.{side}"
        leg_ik.chain_count = 2
        leg_ik.use_stretch = False
    return rig, specs


def make_role(role, spec):
    coll = bpy.data.collections.new(f"CHAR | {spec['display']} | Volumetric Stickman")
    bpy.context.scene.collection.children.link(coll)
    skin = material(f"{spec['display']} | matte warm skin", spec["skin"], .64)
    torso = material(f"{spec['display']} | role color", spec["torso"], .62)
    pants = material(f"{spec['display']} | lower body color", spec["pants"], .68)
    hair = material(f"{spec['display']} | head accessory", spec["hair"], .72)
    accent = material(f"{spec['display']} | role accent", spec["accent"], .48)
    eye_white = material(f"{spec['display']} | eye white", (.91, .90, .84, 1), .38)
    pupil = material(f"{spec['display']} | pupil and expression", (.025, .018, .014, 1), .48)
    shoe = material(f"{spec['display']} | shoe", (.045, .042, .038, 1), .8)
    rig, specs = create_rig(role, spec, coll)

    # Volumetric capsules follow the full-body armature; all limbs remain round and smooth.
    capsule_mesh(f"{spec['display']} | torso capsule", (0, 0, .89), (0, 0, 1.27), .115, coll, torso, "spine", rig)
    sphere_mesh(f"{spec['display']} | pelvis joint", (0, 0, .86), (.145, .115, .12), coll, torso, "pelvis", rig)
    capsule_mesh(f"{spec['display']} | neck", (0, 0, 1.25), (0, 0, 1.40), .058, coll, skin, "neck", rig)
    sphere_mesh(f"{spec['display']} | head volume", (0, 0, 1.55), (.16, .15, .17), coll, skin, "head", rig, 32, 20)
    for side, sign in (("L", 1), ("R", -1)):
        capsule_mesh(f"{spec['display']} | upper arm {side}", specs[f"upper_arm.{side}"][0], specs[f"upper_arm.{side}"][1], .052, coll, skin, f"upper_arm.{side}", rig)
        sphere_mesh(f"{spec['display']} | elbow {side}", specs[f"upper_arm.{side}"][1], (.061, .061, .061), coll, skin, f"forearm.{side}", rig, 20, 12)
        capsule_mesh(f"{spec['display']} | forearm {side}", specs[f"forearm.{side}"][0], specs[f"forearm.{side}"][1], .046, coll, skin, f"forearm.{side}", rig)
        sphere_mesh(f"{spec['display']} | palm {side}", (sign * .355, -.10, .735), (.055, .045, .045), coll, skin, f"hand.{side}", rig)
        for digit, dx in (("index", -.032), ("middle", 0), ("ring", .032)):
            capsule_mesh(f"{spec['display']} | {digit} finger {side}",
                         specs[f"finger_{digit}.{side}"][0], specs[f"finger_{digit}.{side}"][1], .012,
                         coll, skin, f"finger_{digit}.{side}", rig, 14, 4)
        capsule_mesh(f"{spec['display']} | thumb {side}", specs[f"finger_thumb.{side}"][0], specs[f"finger_thumb.{side}"][1], .014,
                     coll, skin, f"finger_thumb.{side}", rig, 14, 4)
        capsule_mesh(f"{spec['display']} | thigh {side}", specs[f"thigh.{side}"][0], specs[f"thigh.{side}"][1], .073, coll, pants, f"thigh.{side}", rig)
        sphere_mesh(f"{spec['display']} | knee {side}", specs[f"thigh.{side}"][1], (.077, .074, .074), coll, pants, f"shin.{side}", rig, 20, 12)
        capsule_mesh(f"{spec['display']} | shin {side}", specs[f"shin.{side}"][0], specs[f"shin.{side}"][1], .060, coll, pants, f"shin.{side}", rig)
        capsule_mesh(f"{spec['display']} | shoe {side}", specs[f"foot.{side}"][0], specs[f"foot.{side}"][1], .070, coll, shoe, f"foot.{side}", rig)

        # Eyes are independently weighted to gaze controls. Expression strokes use their own bones.
        eye_x = sign * .055
        sphere_mesh(f"{spec['display']} | eye white {side}", (eye_x, -.139, 1.565), (.027, .017, .027), coll, eye_white, f"gaze.{side}", rig, 20, 12)
        sphere_mesh(f"{spec['display']} | pupil {side}", (eye_x, -.156, 1.565), (.012, .009, .014), coll, pupil, f"gaze.{side}", rig, 16, 10)
        capsule_mesh(f"{spec['display']} | brow {side}", specs[f"brow.{side}"][0], specs[f"brow.{side}"][1], .009,
                     coll, hair, f"brow.{side}", rig, 16, 4)

    capsule_mesh(f"{spec['display']} | mouth line", (-.035, -.151, 1.49), (.035, -.151, 1.49), .006,
                 coll, pupil, "mouth", rig, 18, 3)
    # Head silhouette and simple role accessories; still a minimal stickman face/body.
    if spec["accessory"] == "hair_short":
        dome_mesh(f"{spec['display']} | short hair cap", (0, .005, 1.635), (.164, .15, .11), coll, hair, "head", rig)
    elif spec["accessory"] == "hair_ponytail":
        dome_mesh(f"{spec['display']} | hair cap", (0, .01, 1.63), (.17, .16, .12), coll, hair, "head", rig)
        sphere_mesh(f"{spec['display']} | ponytail", (0, .17, 1.51), (.075, .085, .11), coll, hair, "head", rig)
        for sign in (-1, 1):
            capsule_mesh(f"{spec['display']} | side hair {sign}", (sign * .12, .02, 1.62), (sign * .14, .03, 1.48), .035,
                         coll, hair, "head", rig, 16, 5)
    elif spec["accessory"] == "helmet":
        dome_mesh(f"{spec['display']} | courier helmet shell", (0, .01, 1.65), (.19, .17, .12), coll, hair, "head", rig)
        capsule_mesh(f"{spec['display']} | helmet brim", (-.17, -.10, 1.645), (.17, -.10, 1.645), .022, coll, hair, "head", rig, 24, 5)
    elif spec["accessory"] == "apron":
        capsule_mesh(f"{spec['display']} | apron panel", (0, -.105, .88), (0, -.105, 1.18), .095, coll, accent, "spine", rig, 24, 6)
        capsule_mesh(f"{spec['display']} | apron strap", (-.09, -.105, 1.18), (.09, -.105, 1.18), .018, coll, accent, "spine", rig, 20, 4)

    if role == "kurir":
        for z in (1.08, 1.18):
            capsule_mesh(f"{spec['display']} | reflective strip {z:.2f}", (-.10, -.108, z), (.10, -.108, z), .012,
                         coll, accent, "spine", rig, 20, 4)
        capsule_mesh(f"{spec['display']} | delivery crossbody strap", (-.12, -.085, 1.22), (.10, -.085, 1.02), .018,
                     coll, hair, "spine", rig, 20, 4)
    if role == "suami":
        capsule_mesh(f"{spec['display']} | shirt placket", (0, -.111, 1.12), (0, -.111, 1.23), .008,
                     coll, accent, "spine", rig, 14, 3)

    # Blender Action keys give the identical master skeleton reusable blocking poses.
    build_actions(rig)
    rig["role_variant"] = role
    rig["base_skeleton_bones"] = len(rig.data.bones)
    return coll, rig


def set_delta(rig, bone_name, delta):
    pb = rig.pose.bones[bone_name]
    pb.location = delta


def set_control_target(rig, bone_name, position):
    pb = rig.pose.bones[bone_name]
    matrix = pb.matrix.copy()
    matrix.translation = Vector(position)
    pb.matrix = matrix


def clear_pose(rig):
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0, 0, 0)
        pb.scale = (1, 1, 1)


def key_bones(rig, frame, names):
    for name in names:
        pb = rig.pose.bones[name]
        pb.keyframe_insert(data_path="location", frame=frame, group=name)
        pb.keyframe_insert(data_path="rotation_euler", frame=frame, group=name)
        pb.keyframe_insert(data_path="scale", frame=frame, group=name)


def build_actions(rig):
    actions = {}
    # Static blocking poses are saved as one-frame actions for repeatable preview generation.
    definitions = {
        "Idle Stand": {},
        "Sit On Sofa": {
            "pelvis": {"location": (0.0, 0.0, -.24)},
            "foot_ik.L": {"target": (.14, -.35, 0.0)}, "foot_ik.R": {"target": (-.14, -.35, 0.0)},
            "hand_ik.L": {"target": (.08, -.22, 1.03)}, "hand_ik.R": {"target": (-.08, -.22, 1.03)},
        },
        "Lie Down": {"_object": {"rotation": (-1.52, 0.0, 0.0), "location": (0.0, 0.0, .12)}},
        "Hold Phone": {
            "hand_ik.L": {"target": (.08, -.22, 1.03)}, "hand_ik.R": {"target": (-.08, -.22, 1.03)},
            "brow.L": {"rotation": (0.0, 0.0, -.06)}, "brow.R": {"rotation": (0.0, 0.0, .06)},
            "finger_index.L": {"rotation": (.32, 0.0, 0.0)},
            "finger_middle.L": {"rotation": (.38, 0.0, 0.0)},
            "finger_ring.L": {"rotation": (.34, 0.0, 0.0)},
            "finger_index.R": {"rotation": (.32, 0.0, 0.0)},
            "finger_middle.R": {"rotation": (.38, 0.0, 0.0)},
            "finger_ring.R": {"rotation": (.34, 0.0, 0.0)},
            "finger_thumb.L": {"rotation": (0.0, 0.0, -.28)},
            "finger_thumb.R": {"rotation": (0.0, 0.0, .28)},
        },
        "Carry Box": {
            "hand_ik.L": {"target": (.17, -.27, .80)}, "hand_ik.R": {"target": (-.17, -.27, .80)},
        },
        "Open Parcel": {
            "hand_ik.L": {"target": (.18, -.28, .68)}, "hand_ik.R": {"target": (-.10, -.38, .88)},
            "head_ctrl": {"rotation": (.045, 0.0, 0.0)},
        },
        "Open Door": {
            "hand_ik.L": {"target": (.40, -.16, 1.05)},
            "head_ctrl": {"rotation": (0.0, 0.0, .04)},
        },
        "Kitchen Activity": {
            "hand_ik.L": {"target": (.24, -.28, .86)}, "hand_ik.R": {"target": (-.24, -.28, .86)},
            "head_ctrl": {"rotation": (.06, 0.0, 0.0)},
        },
        "Handoff Transaction": {
            "hand_ik.L": {"target": (.15, -.30, .88)}, "hand_ik.R": {"target": (-.05, -.35, .92)},
        },
        "Look Left": {
            "gaze.L": {"target": (.073, -.14, 1.565)},
            "gaze.R": {"target": (-.037, -.14, 1.565)},
            "head_ctrl": {"rotation": (0.0, 0.0, .04)},
        },
        "Look Right": {
            "gaze.L": {"target": (.037, -.14, 1.565)},
            "gaze.R": {"target": (-.073, -.14, 1.565)},
            "head_ctrl": {"rotation": (0.0, 0.0, -.04)},
        },
        "Expression Surprised": {
            "brow.L": {"rotation": (0.0, 0.0, 0.18)},
            "brow.R": {"rotation": (0.0, 0.0, -0.18)},
            "gaze.L": {"scale": (1.22, 1.22, 1.22)},
            "gaze.R": {"scale": (1.22, 1.22, 1.22)},
            "mouth": {"target": (0.0, -.151, 1.47)},
        },
        "Expression Concerned": {
            "brow.L": {"rotation": (0.0, 0.0, -0.18)},
            "brow.R": {"rotation": (0.0, 0.0, 0.18)},
            "mouth": {"target": (0.0, -.151, 1.482)},
        },
    }
    for name, pose in definitions.items():
        action = bpy.data.actions.new(f"Stickman Master | {name}")
        action.use_fake_user = True
        slot = action.slots.new(id_type="OBJECT", name=rig.name)
        rig.animation_data_create()
        rig.animation_data.action = action
        rig.animation_data.action_slot = slot
        clear_pose(rig)
        if "_object" in pose:
            rig.location = pose["_object"]["location"]
            rig.rotation_euler = pose["_object"]["rotation"]
            rig.keyframe_insert(data_path="location", frame=1, group="Object Transform")
            rig.keyframe_insert(data_path="rotation_euler", frame=1, group="Object Transform")
        else:
            for bone, delta in pose.items():
                if bone in rig.pose.bones:
                    if isinstance(delta, dict):
                        if "target" in delta:
                            set_control_target(rig, bone, delta["target"])
                        elif "location" in delta:
                            rig.pose.bones[bone].location = delta["location"]
                        if "rotation" in delta:
                            rig.pose.bones[bone].rotation_euler = delta["rotation"]
                        if "scale" in delta:
                            rig.pose.bones[bone].scale = delta["scale"]
                    else:
                        set_delta(rig, bone, delta)
        frame = 1
        if "_object" not in pose:
            key_bones(rig, frame, [pb.name for pb in rig.pose.bones if pb.name in pose] or ["root"])
        action.frame_start = action.frame_end = frame
        rig.animation_data.action = None
        rig.location = (0, 0, 0)
        rig.rotation_euler = (0, 0, 0)
        actions[name] = action.name

    walk = bpy.data.actions.new("Stickman Master | Walk Cycle")
    walk.use_fake_user = True
    walk_slot = walk.slots.new(id_type="OBJECT", name=rig.name)
    rig.animation_data_create()
    rig.animation_data.action = walk
    rig.animation_data.action_slot = walk_slot
    for frame, phase in ((1, 0.0), (7, 1.0), (13, 0.0), (19, -1.0), (25, 0.0)):
        clear_pose(rig)
        for side, sign in (("L", 1), ("R", -1)):
            # IK feet step forward/back while alternating lift. The arm swing stays subtle.
            foot = rig.pose.bones[f"foot_ik.{side}"]
            set_control_target(rig, f"foot_ik.{side}",
                               (sign * .14, -.10 - .16 * phase * sign, .105 + (.055 if phase * sign > 0 else 0.0)))
            arm = rig.pose.bones[f"upper_arm.{side}"]
            arm.rotation_euler.x = .16 * phase * sign
        root = rig.pose.bones["root"]
        root.location.z = .025 if frame in (7, 19) else 0.0
        key_bones(rig, frame, ["foot_ik.L", "foot_ik.R", "upper_arm.L", "upper_arm.R", "root"])
    walk.frame_start, walk.frame_end = 1, 25
    rig.animation_data.action = None
    actions["Walk Cycle"] = walk.name
    rig["actions"] = json.dumps(actions, sort_keys=True)


def stage_scene():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 900
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 48
        scene.eevee.use_raytracing = True
    scene.view_settings.view_transform = "AgX"
    world = bpy.data.worlds.new("EP002 stickman studio world")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (.16, .19, .22, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = .42

    floor_mat = material("Studio cyclorama | warm gray", (.22, .25, .28, 1), .82)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.035))
    floor = bpy.context.object
    floor.name = "Stickman studio | floor"
    floor.data.materials.append(floor_mat)
    floor.modifiers.new("Soft edge", "BEVEL").width = .02

    def area(name, loc, energy, size, color, target):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = energy
        data.shape = "DISK"
        data.size = size
        data.color = color
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        obj.location = loc
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    area("Key | softbox", (3, -4, 5), 600, 4.0, (1.0, .82, .67), (0, 0, .9))
    area("Fill | window bounce", (-3, -2, 3), 420, 3.0, (.67, .78, 1.0), (0, 0, 1.0))
    area("Rim | warm practical", (0, 2.5, 3.3), 520, 2.4, (1.0, .67, .38), (0, 0, 1.1))
    scene.camera = create_camera("Stickman studio camera", (3.0, -5.5, 2.15), (0, 0, .95), 55)
    return scene


def create_camera(name, location, target, focal_length=50):
    data = bpy.data.cameras.new(name)
    data.lens = focal_length
    cam = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = location
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    return cam


def main():
    out = output_arg()
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.armatures, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.actions):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)

    stage_scene()
    reports = []
    for role, spec in ROLES.items():
        coll, rig = make_role(role, spec)
        reports.append({
            "role": role,
            "display_name": spec["display"],
            "collection": coll.name,
            "rig_name": rig.name,
            "rig_family": rig["rig_family"],
            "height_m": spec["height"],
            "bone_count": len(rig.data.bones),
            "bone_names": sorted(b.name for b in rig.data.bones),
            "ik_hand_constraints": sum(1 for b in rig.pose.bones if any(c.type == "IK" and c.name.startswith("Hand IK") for c in b.constraints)),
            "ik_foot_constraints": sum(1 for b in rig.pose.bones if any(c.type == "IK" and c.name.startswith("Foot IK") for c in b.constraints)),
            "actions": json.loads(rig["actions"]),
            "volumetric_mesh_object_count": sum(1 for o in coll.objects if o.type == "MESH"),
        })

    bpy.ops.wm.save_as_mainfile(filepath=str(out / "stickman_master.blend"))
    (out / "stickman-rig-report.json").write_text(json.dumps({
        "schema_version": "1.0",
        "rig_family": "ACAKADUL_EP002_STICKMAN_MASTER_01",
        "engine": "Blender 5.3.1",
        "volumetric_geometry": True,
        "shared_skeleton_contract": sorted(reports[0]["bone_names"]),
        "variant_count": len(reports),
        "variants": reports,
        "validation_note": "Initial procedural geometry and armature build; pose deformation and integration previews must be inspected before acceptance.",
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"STICKMAN_MASTER_CREATED variants={len(reports)} path={out / 'stickman_master.blend'}")


if __name__ == "__main__":
    main()
