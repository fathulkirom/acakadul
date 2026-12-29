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
        "accent": (0.40, 0.16, 0.055, 1), "accessory": "apron",
    },
}


def command_args() -> tuple[Path, list[str]]:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    output = Path(argv[0]).expanduser().resolve() if argv else Path("local-assets/created/EP002/stickman-v01").resolve()
    selected = list(ROLES)
    if "--roles" in argv:
        index = argv.index("--roles")
        selected = [role.strip().lower() for role in argv[index + 1].split(",") if role.strip()]
        unknown = sorted(set(selected) - set(ROLES))
        if unknown:
            raise ValueError(f"Unknown role(s): {', '.join(unknown)}; choose from {', '.join(ROLES)}")
    return output, selected


def material(name: str, color, roughness=0.58, metallic=0.0, profile="generic"):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = color
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if profile in {"skin", "cloth", "hair", "rubber"}:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.name = f"{profile.title()} micro surface"
        noise.inputs["Scale"].default_value = {"skin": 64.0, "cloth": 190.0, "hair": 145.0, "rubber": 105.0}[profile]
        noise.inputs["Detail"].default_value = 2.2
        noise.inputs["Roughness"].default_value = 0.72
        texcoord = nodes.new("ShaderNodeTexCoord")
        links.new(texcoord.outputs["Generated"], noise.inputs["Vector"])
        bump = nodes.new("ShaderNodeBump")
        bump.name = f"{profile.title()} micro relief"
        # Generated coordinates restart at every independently rigged mesh.
        # Strong bump made those object boundaries read as jagged seams in
        # close-ups. Keep the tactile response subtle until more body surfaces
        # can share continuous texture domains.
        bump.inputs["Strength"].default_value = {"skin": 0.025, "cloth": 0.035, "hair": 0.03, "rubber": 0.02}[profile]
        bump.inputs["Distance"].default_value = {"skin": 0.0012, "cloth": 0.001, "hair": 0.001, "rubber": 0.0008}[profile]
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        roughness_range = nodes.new("ShaderNodeMapRange")
        roughness_range.inputs["From Min"].default_value = 0.0
        roughness_range.inputs["From Max"].default_value = 1.0
        roughness_range.inputs["To Min"].default_value = max(0.22, roughness - 0.06)
        roughness_range.inputs["To Max"].default_value = min(0.94, roughness + 0.07)
        links.new(noise.outputs["Fac"], roughness_range.inputs["Value"])
        links.new(roughness_range.outputs["Result"], bsdf.inputs["Roughness"])
        if profile == "skin" and "Subsurface Weight" in bsdf.inputs:
            bsdf.inputs["Subsurface Weight"].default_value = 0.045
            bsdf.inputs["Subsurface Radius"].default_value = (0.72, 0.38, 0.22)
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
    verts = [(center.x, center.y, center.z + rz)]
    ring_ids = []
    for i in range(1, rings):
        phi = math.pi * i / rings
        z = rz * math.cos(phi)
        rr = math.sin(phi)
        ids = []
        for j in range(segments):
            theta = 2 * math.pi * j / segments
            ids.append(len(verts))
            verts.append((center.x + rx * rr * math.cos(theta),
                          center.y + ry * rr * math.sin(theta),
                          center.z + z))
        ring_ids.append(ids)
    bottom = len(verts)
    verts.append((center.x, center.y, center.z - rz))
    faces = []
    first = ring_ids[0]
    for j in range(segments):
        faces.append((0, first[j], first[(j + 1) % segments]))
    for current, nxt in zip(ring_ids, ring_ids[1:]):
        for j in range(segments):
            nj = (j + 1) % segments
            faces.append((current[j], nxt[j], nxt[nj], current[nj]))
    last = ring_ids[-1]
    for j in range(segments):
        faces.append((bottom, last[(j + 1) % segments], last[j]))
    return new_mesh_object(name, verts, faces, coll, mat, bone, rig)


def dome_mesh(name, center, radii, coll, mat, bone, rig, segments=32, rings=8):
    center = Vector(center)
    rx, ry, rz = radii
    verts = [(center.x, center.y, center.z + rz)]
    ring_ids = []
    for i in range(1, rings + 1):
        phi = (math.pi / 2) * i / rings
        z = rz * math.cos(phi)
        rr = math.sin(phi)
        ids = []
        for j in range(segments):
            theta = 2 * math.pi * j / segments
            ids.append(len(verts))
            verts.append((center.x + rx * rr * math.cos(theta),
                          center.y + ry * rr * math.sin(theta), center.z + z))
        ring_ids.append(ids)
    faces = []
    first = ring_ids[0]
    for j in range(segments):
        faces.append((0, first[j], first[(j + 1) % segments]))
    for current, nxt in zip(ring_ids, ring_ids[1:]):
        for j in range(segments):
            nj = (j + 1) % segments
            faces.append((current[j], nxt[j], nxt[nj], current[nj]))
    return new_mesh_object(name, verts, faces, coll, mat, bone, rig)


def ellipsoid_cap_mesh(name, center, radii, minimum_z, surface_scale, coll, mat, bone, rig,
                       segments=40, rings=12):
    """Create a crown cap that follows the head surface instead of hovering."""
    center = Vector(center)
    rx, ry, rz = radii
    theta_max = math.acos(max(-1.0, min(1.0, (minimum_z - center.z) / rz)))
    verts = [(center.x, center.y, center.z + rz * surface_scale)]
    ring_ids = []
    for i in range(1, rings + 1):
        theta = theta_max * i / rings
        radial = math.sin(theta) * surface_scale
        z = center.z + rz * math.cos(theta) * surface_scale
        ids = []
        for j in range(segments):
            angle = 2 * math.pi * j / segments
            ids.append(len(verts))
            verts.append((center.x + rx * radial * math.cos(angle),
                          center.y + ry * radial * math.sin(angle), z))
        ring_ids.append(ids)
    faces = []
    first = ring_ids[0]
    for j in range(segments):
        faces.append((0, first[j], first[(j + 1) % segments]))
    for current, nxt in zip(ring_ids, ring_ids[1:]):
        for j in range(segments):
            nj = (j + 1) % segments
            faces.append((current[j], nxt[j], nxt[nj], current[nj]))
    return new_mesh_object(name, verts, faces, coll, mat, bone, rig)


def torus_mesh(name, center, major_radius, tube_radius, coll, mat, bone, rig,
               axis=(0, 0, 1), major_segments=32, minor_segments=10):
    center = Vector(center)
    axis = Vector(axis).normalized()
    rotation = Vector((0, 0, 1)).rotation_difference(axis)
    verts, faces = [], []
    for i in range(major_segments):
        u = 2 * math.pi * i / major_segments
        for j in range(minor_segments):
            v = 2 * math.pi * j / minor_segments
            point = Vector(((major_radius + tube_radius * math.cos(v)) * math.cos(u),
                            (major_radius + tube_radius * math.cos(v)) * math.sin(u),
                            tube_radius * math.sin(v)))
            verts.append(tuple(center + rotation @ point))
    for i in range(major_segments):
        for j in range(minor_segments):
            a = i * minor_segments + j
            b = ((i + 1) % major_segments) * minor_segments + j
            c = ((i + 1) % major_segments) * minor_segments + (j + 1) % minor_segments
            d = i * minor_segments + (j + 1) % minor_segments
            faces.append((a, b, c, d))
    return new_mesh_object(name, verts, faces, coll, mat, bone, rig)


def rounded_box_mesh(name, center, dimensions, coll, mat, bone, rig, bevel=0.01):
    center = Vector(center)
    hx, hy, hz = (value * 0.5 for value in dimensions)
    verts = [tuple(center + Vector((sx * hx, sy * hy, sz * hz)))
             for sx, sy, sz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                                (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    obj = new_mesh_object(name, verts, faces, coll, mat, bone, rig, smooth=False)
    if bevel > 0:
        modifier = obj.modifiers.new("Soft tailored edge", "BEVEL")
        modifier.width = bevel
        modifier.segments = 3
        obj.modifiers.new("Tailoring normals", "WEIGHTED_NORMAL")
    return obj


def add_bone(edit_bones, name, head, tail, parent=None, deform=True):
    bone = edit_bones.new(name)
    bone.head = head
    bone.tail = tail
    bone.use_deform = deform
    if parent:
        bone.parent = edit_bones[parent]
        # Preserve anatomical pivots under IK. Parent-only hierarchy lets a
        # child joint drift from its parent tail by a few millimeters in bent
        # poses; connect bones whose authored endpoints already coincide.
        if (edit_bones[parent].tail - bone.head).length <= 1e-5:
            bone.use_connect = True
    return bone


def bone_specs():
    specs = {}
    specs["root"] = ((0, 0, 0), (0, 0, .18), None, False)
    specs["pelvis"] = ((0, 0, .82), (0, 0, .94), "root", True)
    specs["spine"] = ((0, 0, .90), (0, 0, 1.28), "pelvis", True)
    specs["neck"] = ((0, 0, 1.26), (0, 0, 1.39), "spine", True)
    specs["head_ctrl"] = ((0, 0, 1.39), (0, 0, 1.58), "neck", False)
    specs["head"] = ((0, 0, 1.39), (0, 0, 1.70), "head_ctrl", True)
    # Put the facial control pivot at the mouth line's center so subtle z-axis
    # rotations shape the line without pulling it away from the face surface.
    specs["mouth"] = ((0, -.137, 1.49), (.04, -.137, 1.49), "head", True)
    for side, sign in (("L", 1), ("R", -1)):
        eye_x = sign * .055
        specs[f"gaze.{side}"] = ((eye_x, -.14, 1.565), (eye_x, -.14, 1.60), "head", True)
        specs[f"pupil.{side}"] = ((eye_x, -.156, 1.565), (eye_x, -.174, 1.565), f"gaze.{side}", True)
        specs[f"brow.{side}"] = ((eye_x - .045, -.145, 1.615), (eye_x + .045, -.145, 1.615), "head", True)
        shoulder = (sign * .15, 0, 1.25)
        elbow = (sign * .355, -.015, 1.015)
        wrist = (sign * .355, -.035, .765)
        palm = (sign * .355, -.105, .735)
        specs[f"upper_arm.{side}"] = (shoulder, elbow, "spine", True)
        specs[f"forearm.{side}"] = (elbow, wrist, f"upper_arm.{side}", True)
        specs[f"hand.{side}"] = (wrist, palm, f"forearm.{side}", True)
        # Three rounded fingers plus an opposing thumb; all share the master hierarchy.
        for digit, dx, reach in (("index", -.045, .072), ("middle", -.015, .078),
                                 ("ring", .018, .070), ("pinky", .047, .058)):
            a = (sign * .355 + dx, -.10, .735)
            b = (sign * .355 + dx, -.10 - reach, .725)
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
    rig["control_notes"] = "hand_ik.L/R, foot_ik.L/R, elbow_pole.L/R, knee_pole.L/R, head_ctrl, gaze.L/R, pupil.L/R, brow.L/R, mouth"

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
    skin = material(f"{spec['display']} | matte warm skin", spec["skin"], .64, profile="skin")
    torso = material(f"{spec['display']} | role color", spec["torso"], .62, profile="cloth")
    pants = material(f"{spec['display']} | lower body color", spec["pants"], .68, profile="cloth")
    hair = material(f"{spec['display']} | head accessory", spec["hair"], .72, profile="hair")
    accent = material(f"{spec['display']} | role accent", spec["accent"], .48, profile="cloth")
    eye_white = material(f"{spec['display']} | eye white", (.91, .90, .84, 1), .38)
    pupil = material(f"{spec['display']} | pupil and expression", (.025, .018, .014, 1), .48)
    shoe = material(f"{spec['display']} | shoe", (.045, .042, .038, 1), .8, profile="rubber")
    rig, specs = create_rig(role, spec, coll)

    # Volumetric capsules follow the full-body armature; all limbs remain round and smooth.
    capsule_mesh(f"{spec['display']} | torso capsule", (0, 0, .89), (0, 0, 1.27), .115, coll, torso, "spine", rig)
    sphere_mesh(f"{spec['display']} | pelvis joint", (0, 0, .86), (.125, .102, .090), coll, torso, "pelvis", rig)
    capsule_mesh(f"{spec['display']} | neck", (0, 0, 1.25), (0, 0, 1.40), .058, coll, skin, "neck", rig)
    sphere_mesh(f"{spec['display']} | head volume", (0, 0, 1.55), (.16, .15, .17), coll, skin, "head", rig, 32, 20)
    for side, sign in (("L", 1), ("R", -1)):
        upper_start, elbow = specs[f"upper_arm.{side}"][:2]
        shoulder = Vector(upper_start)
        elbow_point = Vector(elbow)
        shoulder_bridge_start = shoulder.lerp(elbow_point, -.42)
        sleeve_end = shoulder.lerp(elbow_point, .42 if role != "suami" else .53)
        # The shoulder ball and proximal sleeve deliberately overlap the torso
        # well inside its volume. This leaves a continuous silhouette when the
        # arm rotates and prevents a detached cap at the deltoid.
        # Keep the hidden shoulder bridge inside the sleeve profile. The older
        # 78 mm cap was fused topologically but still read as a separate ball
        # in close-up renders. A 60 mm bridge lets the sleeve define the seam.
        sphere_mesh(f"{spec['display']} | shoulder joint {side}", upper_start, (.060, .060, .060),
                    coll, torso, f"upper_arm.{side}", rig, 32, 20)
        capsule_mesh(f"{spec['display']} | short sleeve {side}", shoulder_bridge_start, sleeve_end, .066,
                     coll, torso, f"upper_arm.{side}", rig, 32, 10)
        if role == "suami":
            torus_mesh(f"{spec['display']} | sleeve cuff seam {side}", sleeve_end, .061, .0025,
                       coll, accent, f"upper_arm.{side}", rig, axis=elbow_point - shoulder)
            capsule_mesh(f"{spec['display']} | upper arm {side}", sleeve_end, elbow, .047,
                         coll, skin, f"upper_arm.{side}", rig, 28, 9)
        else:
            capsule_mesh(f"{spec['display']} | upper arm {side}", sleeve_end, elbow, .052,
                         coll, skin, f"upper_arm.{side}", rig, 28, 9)
        # A larger, smooth elbow cap hides the intersecting end rings of the
        # upper-arm and forearm capsules instead of letting either jagged edge
        # peek through during a bend.
        # Match the joint cap to the upper-arm profile. A larger cap looked like
        # a ball socket even after the three source volumes were remeshed into
        # one connected shell.
        elbow_radius = .047 if role == "suami" else .052
        sphere_mesh(f"{spec['display']} | elbow {side}", elbow,
                    (elbow_radius, elbow_radius, elbow_radius), coll, skin,
                    f"forearm.{side}", rig, 32, 20)
        capsule_mesh(f"{spec['display']} | forearm {side}", specs[f"forearm.{side}"][0], specs[f"forearm.{side}"][1], .046, coll, skin, f"forearm.{side}", rig)
        fuse_elbow_limb(spec, side, coll, rig)
        sphere_mesh(f"{spec['display']} | palm {side}", (sign * .355, -.10, .735), (.050, .042, .038), coll, skin, f"hand.{side}", rig)
        for digit, dx, radius in (("index", -.045, .011), ("middle", -.015, .011),
                                  ("ring", .018, .010), ("pinky", .047, .009)):
            reach = {"index": .072, "middle": .078, "ring": .070, "pinky": .058}[digit]
            capsule_mesh(f"{spec['display']} | {digit} finger {side}",
                         specs[f"finger_{digit}.{side}"][0], specs[f"finger_{digit}.{side}"][1], radius,
                         coll, skin, f"finger_{digit}.{side}", rig, 14, 4)
        capsule_mesh(f"{spec['display']} | thumb {side}", specs[f"finger_thumb.{side}"][0], specs[f"finger_thumb.{side}"][1], .014,
                     coll, skin, f"finger_thumb.{side}", rig, 14, 4)
        capsule_mesh(f"{spec['display']} | thigh {side}", specs[f"thigh.{side}"][0], specs[f"thigh.{side}"][1], .060, coll, pants, f"thigh.{side}", rig)
        # Keep the joint filler inside both limb envelopes. The previous 64 mm
        # cap still left a ring-like contour after fusion; this smaller volume
        # only fills the inner bend and lets the thigh/shin profiles define the
        # visible silhouette instead of a round mechanical hinge.
        sphere_mesh(f"{spec['display']} | knee {side}", specs[f"thigh.{side}"][1], (.040, .040, .040),
                    coll, pants, f"shin.{side}", rig, 32, 20)
        capsule_mesh(f"{spec['display']} | shin {side}", specs[f"shin.{side}"][0], specs[f"shin.{side}"][1], .060, coll, pants, f"shin.{side}", rig)
        fuse_knee_limb(spec, side, coll, rig)
        if role == "suami":
            center_x = sign * .14
            sphere_mesh(f"{spec['display']} | sandal foot {side}", (center_x, -.085, .092),
                        (.055, .142, .043), coll, skin, f"foot.{side}", rig, 24, 14)
            sphere_mesh(f"{spec['display']} | sandal sole {side}", (center_x, -.105, .035),
                        (.078, .168, .028), coll, shoe, f"foot.{side}", rig, 28, 14)
            for index, y in enumerate((-.105, -.19), 1):
                capsule_mesh(f"{spec['display']} | sandal strap {index} {side}",
                             (center_x - .060, y, .132), (center_x + .060, y, .132), .011,
                             coll, shoe, f"foot.{side}", rig, 16, 4)
        else:
            capsule_mesh(f"{spec['display']} | shoe {side}", specs[f"foot.{side}"][0], specs[f"foot.{side}"][1], .070, coll, shoe, f"foot.{side}", rig)

        # Eyes are independently weighted to gaze controls. Expression strokes use their own bones.
        eye_x = sign * .055
        sphere_mesh(f"{spec['display']} | eye white {side}", (eye_x, -.139, 1.565), (.027, .017, .027), coll, eye_white, f"gaze.{side}", rig, 20, 12)
        sphere_mesh(f"{spec['display']} | pupil {side}", (eye_x, -.156, 1.565), (.012, .009, .014), coll, pupil, f"pupil.{side}", rig, 16, 10)
        capsule_mesh(f"{spec['display']} | brow {side}", specs[f"brow.{side}"][0], specs[f"brow.{side}"][1], .009,
                     coll, hair, f"brow.{side}", rig, 16, 4)

        # Keep the ear volumes on every role. Hair and the courier helmet may
        # partially cover them, but the shared base head remains complete.
        sphere_mesh(f"{spec['display']} | ear {side}", (sign * .151, -.005, 1.55),
                    (.026, .030, .040), coll, skin, "head", rig, 20, 12)

    sphere_mesh(f"{spec['display']} | nose bridge", (0, -.149, 1.548), (.012, .016, .022),
                coll, skin, "head", rig, 18, 12)

    # Keep the line embedded just into the ellipsoid surface so it cannot float
    # when the head control rotates.
    capsule_mesh(f"{spec['display']} | mouth line", (-.035, -.137, 1.49), (.035, -.137, 1.49), .006,
                 coll, pupil, "head", rig, 18, 3)
    # The dark cavity stays embedded in the face at rest and emerges only when
    # the mouth control moves forward for open-mouth reactions.
    sphere_mesh(f"{spec['display']} | mouth cavity", (0, -.104, 1.477), (.012, .006, .012),
                coll, pupil, "mouth", rig, 20, 12)
    # Head silhouette and simple role accessories; still a minimal stickman face/body.
    if spec["accessory"] == "hair_short":
        ellipsoid_cap_mesh(f"{spec['display']} | short hair cap", (0, 0, 1.55), (.16, .15, .17),
                           1.62, 1.025, coll, hair, "head", rig)
    elif spec["accessory"] == "hair_ponytail":
        ellipsoid_cap_mesh(f"{spec['display']} | hair cap", (0, 0, 1.55), (.16, .15, .17),
                           1.62, 1.025, coll, hair, "head", rig)
        sphere_mesh(f"{spec['display']} | ponytail", (0, .17, 1.51), (.075, .085, .11), coll, hair, "head", rig)
        for sign in (-1, 1):
            capsule_mesh(f"{spec['display']} | side hair {sign}", (sign * .12, .02, 1.62), (sign * .14, .03, 1.48), .035,
                         coll, hair, "head", rig, 16, 5)
    elif spec["accessory"] == "helmet":
        ellipsoid_cap_mesh(f"{spec['display']} | courier helmet shell", (0, 0, 1.55), (.16, .15, .17),
                           1.62, 1.03, coll, hair, "head", rig)
        capsule_mesh(f"{spec['display']} | helmet brim", (-.17, -.10, 1.645), (.17, -.10, 1.645), .022, coll, hair, "head", rig, 24, 5)
    elif spec["accessory"] == "apron":
        # A tapered, soft-edged fabric bib and stitched pocket make the warung
        # role readable at full-body scale without a box-shaped silhouette.
        # Use a curved grid, not one six-point ngon. A single chord bridged
        # the center behind the torso even though the edge vertices followed
        # its contour, making the bib disappear in front view.
        row_widths = [(1.245, .070), (1.180, .080), (1.100, .090),
                      (1.020, .095), (.945, .100)]
        columns = 9
        front, back = [], []
        for z, half_width in row_widths:
            for column in range(columns):
                x = -half_width + 2 * half_width * column / (columns - 1)
                surface_y = -math.sqrt(max(.115 * .115 - x * x, .001))
                front.append((x, surface_y - .020, z))
                back.append((x, surface_y + .002, z))
        panel_faces = []
        row_count = len(row_widths)
        for row in range(row_count - 1):
            for column in range(columns - 1):
                a = row * columns + column
                b = a + 1
                c = a + columns + 1
                d = a + columns
                panel_faces.append((a, b, c, d))
                panel_faces.append((a + row_count * columns, d + row_count * columns,
                                    c + row_count * columns, b + row_count * columns))
        for column in range(columns - 1):
            panel_faces.append((column, column + 1, column + 1 + row_count * columns,
                                column + row_count * columns))
            tail = (row_count - 1) * columns + column
            panel_faces.append((tail, tail + row_count * columns,
                                tail + 1 + row_count * columns, tail + 1))
        for row in range(row_count - 1):
            left = row * columns
            right = left + columns - 1
            panel_faces.append((left, left + columns, left + columns + row_count * columns,
                                left + row_count * columns))
            panel_faces.append((right, right + row_count * columns,
                                right + columns + row_count * columns, right + columns))
        panel_faces = [tuple(reversed(face)) for face in panel_faces]
        panel_vertices = front + back
        apron = new_mesh_object(f"{spec['display']} | apron bib", panel_vertices, panel_faces,
                                coll, accent, "spine", rig, smooth=False)
        apron_bevel = apron.modifiers.new("Soft fabric edge", "BEVEL")
        apron_bevel.width = .010
        apron_bevel.segments = 4
        apron.modifiers.new("Fabric normals", "WEIGHTED_NORMAL")
        # A two-segment tie follows the same torso contour and remains seated
        # against the bib during every spine action.
        tie_left = (-.095, -math.sqrt(.115 * .115 - .095 * .095) - .012, .965)
        tie_mid = (0, -.115 - .012, .965)
        tie_right = (.095, -math.sqrt(.115 * .115 - .095 * .095) - .012, .965)
        for index, (start, end) in enumerate(((tie_left, tie_mid), (tie_mid, tie_right)), 1):
            capsule_mesh(f"{spec['display']} | apron waist tie {index}", start, end, .014,
                         coll, accent, "spine", rig, 20, 4)
        rounded_box_mesh(f"{spec['display']} | apron pocket", (0, -.130, 1.015),
                         (.060, .014, .045), coll, hair, "spine", rig, bevel=.010)

    if role == "kurir":
        for z in (1.08, 1.18):
            capsule_mesh(f"{spec['display']} | reflective strip {z:.2f}", (-.10, -.108, z), (.10, -.108, z), .012,
                         coll, accent, "spine", rig, 20, 4)
        capsule_mesh(f"{spec['display']} | delivery crossbody strap", (-.12, -.085, 1.22), (.10, -.085, 1.02), .018,
                     coll, hair, "spine", rig, 20, 4)
    if role == "suami":
        torus_mesh(f"{spec['display']} | crew-neck collar seam", (0, 0, 1.322), .062, .007,
                   coll, accent, "neck", rig, axis=(0, 0, 1), major_segments=36, minor_segments=10)
        rounded_box_mesh(f"{spec['display']} | chest pocket", (-.057, -.116, 1.153),
                         (.062, .014, .076), coll, accent, "spine", rig, bevel=.008)
        capsule_mesh(f"{spec['display']} | pocket stitch", (-.079, -.125, 1.184), (-.035, -.125, 1.184), .0025,
                     coll, torso, "spine", rig, 12, 3)
        capsule_mesh(f"{spec['display']} | shirt hem stitch", (-.085, -.108, .965), (.085, -.108, .965), .0025,
                     coll, accent, "spine", rig, 14, 3)
        capsule_mesh(f"{spec['display']} | shirt placket", (0, -.111, 1.18), (0, -.111, 1.25), .006,
                     coll, accent, "spine", rig, 14, 3)

    fuse_shoulder_garment(spec, coll, rig)

    # Blender Action keys give the identical master skeleton reusable blocking poses.
    build_actions(rig)
    rig["role_variant"] = role
    rig["base_skeleton_bones"] = len(rig.data.bones)
    return coll, rig


def fuse_shoulder_garment(spec, coll, rig):
    """Remesh torso, shoulder caps and sleeves into one continuous garment.

    The old independently shaded capsules intersected at the shoulder. Their
    per-object generated bump coordinates created visible scalloped seams even
    though a surface intersection test reported contact. A single remeshed
    torso/sleeve shell removes that intersection boundary. Smooth shoulder
    weights let the arm rotate without pulling the whole shoulder as a rigid
    cap.
    """
    display = spec["display"]
    suffixes = ("torso capsule", "shoulder joint L", "shoulder joint R",
                "short sleeve L", "short sleeve R")
    parts = []
    for suffix in suffixes:
        name = f"{display} | {suffix}"
        obj = bpy.data.objects.get(name)
        if obj is None:
            raise RuntimeError(f"Missing shoulder garment input: {name}")
        parts.append(obj)
    main = parts[0]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = main
    bpy.ops.object.join()
    main.name = f"{display} | torso capsule"
    remesh = main.modifiers.new("Fuse shoulder garment shell", "REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = .006
    remesh.use_smooth_shade = True
    bpy.context.view_layer.objects.active = main
    while main.modifiers.find(remesh.name) > 0:
        bpy.ops.object.modifier_move_up(modifier=remesh.name)
    bpy.ops.object.modifier_apply(modifier=remesh.name)
    for polygon in main.data.polygons:
        polygon.use_smooth = True

    # Reassign normalized weights in the armature coordinate space. The blend
    # spans 9 cm along the upper-arm axis and fades outside a 13.5 cm radius.
    for group in list(main.vertex_groups):
        main.vertex_groups.remove(group)
    groups = {name: main.vertex_groups.new(name=name)
              for name in ("spine", "upper_arm.L", "upper_arm.R")}

    def segment_projection(point, start, end):
        axis = end - start
        fraction = max(0.0, min(1.0, (point - start).dot(axis) / max(axis.length_squared, 1e-10)))
        closest = start + axis * fraction
        return (point - start).dot(axis.normalized()), (point - closest).length

    specs = bone_specs()
    for vertex in main.data.vertices:
        point = vertex.co
        candidates = {}
        for side in ("L", "R"):
            start, end = (Vector(value) for value in specs[f"upper_arm.{side}"][:2])
            projection, radial_distance = segment_projection(point, start, end)
            u = max(0.0, min(1.0, (projection + .090) / .180))
            blend = u * u * (3.0 - 2.0 * u)
            candidates[side] = blend * math.exp(-radial_distance / .030) if radial_distance <= .135 else 0.0
        maximum = max(candidates.values(), default=0.0)
        total_arm = sum(candidates.values())
        arm_weight = min(.999, maximum)
        spine_weight = 1.0 - arm_weight
        groups["spine"].add([vertex.index], spine_weight, "REPLACE")
        if total_arm > 0.0:
            groups["upper_arm.L"].add([vertex.index], arm_weight * candidates["L"] / total_arm, "REPLACE")
            groups["upper_arm.R"].add([vertex.index], arm_weight * candidates["R"] / total_arm, "REPLACE")
    main["fused_components"] = json.dumps(list(suffixes), ensure_ascii=False)
    main["joint_surface_strategy"] = "single voxel-remeshed torso and sleeves; blended spine/arm weights"


def fuse_knee_limb(spec, side, coll, rig):
    """Fuse each thigh, knee cap and shin into one continuous weighted shell.

    The previous parts overlapped but left a scalloped intersection ring at
    the knee. A shared mesh removes the visible shell boundary; a short smooth
    thigh/shin weight transition keeps the knee bend deformable.
    """
    display = spec["display"]
    suffixes = (f"thigh {side}", f"knee {side}", f"shin {side}")
    parts = []
    for suffix in suffixes:
        name = f"{display} | {suffix}"
        obj = bpy.data.objects.get(name)
        if obj is None:
            raise RuntimeError(f"Missing knee limb input: {name}")
        parts.append(obj)
    main = parts[0]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = main
    bpy.ops.object.join()
    main.name = f"{display} | thigh {side}"
    remesh = main.modifiers.new("Fuse knee limb shell", "REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = .006
    remesh.use_smooth_shade = True
    bpy.context.view_layer.objects.active = main
    while main.modifiers.find(remesh.name) > 0:
        bpy.ops.object.modifier_move_up(modifier=remesh.name)
    bpy.ops.object.modifier_apply(modifier=remesh.name)
    for polygon in main.data.polygons:
        polygon.use_smooth = True

    for group in list(main.vertex_groups):
        main.vertex_groups.remove(group)
    thigh = main.vertex_groups.new(name=f"thigh.{side}")
    shin = main.vertex_groups.new(name=f"shin.{side}")
    knee_z = Vector(bone_specs()[f"thigh.{side}"][1]).z
    half_blend = .035
    for vertex in main.data.vertices:
        u = max(0.0, min(1.0, (vertex.co.z - (knee_z - half_blend)) / (2.0 * half_blend)))
        thigh_weight = u * u * (3.0 - 2.0 * u)
        thigh.add([vertex.index], thigh_weight, "REPLACE")
        shin.add([vertex.index], 1.0 - thigh_weight, "REPLACE")
    main["fused_components"] = json.dumps(list(suffixes), ensure_ascii=False)
    main["joint_surface_strategy"] = "single voxel-remeshed thigh/knee/shin shell; 70 mm smooth thigh/shin weight blend"


def fuse_elbow_limb(spec, side, coll, rig):
    """Fuse upper arm, elbow and forearm into a continuous skin shell."""
    display = spec["display"]
    suffixes = (f"upper arm {side}", f"elbow {side}", f"forearm {side}")
    parts = []
    for suffix in suffixes:
        name = f"{display} | {suffix}"
        obj = bpy.data.objects.get(name)
        if obj is None:
            raise RuntimeError(f"Missing elbow limb input: {name}")
        parts.append(obj)
    main = parts[0]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = main
    bpy.ops.object.join()
    main.name = f"{display} | upper arm {side}"
    remesh = main.modifiers.new("Fuse elbow limb shell", "REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = .006
    remesh.use_smooth_shade = True
    bpy.context.view_layer.objects.active = main
    while main.modifiers.find(remesh.name) > 0:
        bpy.ops.object.modifier_move_up(modifier=remesh.name)
    bpy.ops.object.modifier_apply(modifier=remesh.name)
    for polygon in main.data.polygons:
        polygon.use_smooth = True

    for group in list(main.vertex_groups):
        main.vertex_groups.remove(group)
    upper = main.vertex_groups.new(name=f"upper_arm.{side}")
    forearm = main.vertex_groups.new(name=f"forearm.{side}")
    specs = bone_specs()
    shoulder = Vector(specs[f"upper_arm.{side}"][0])
    elbow = Vector(specs[f"upper_arm.{side}"][1])
    wrist = Vector(specs[f"forearm.{side}"][1])
    axis = (wrist - shoulder).normalized()
    half_blend = .040
    for vertex in main.data.vertices:
        projection = (vertex.co - elbow).dot(axis)
        u = max(0.0, min(1.0, (projection + half_blend) / (2.0 * half_blend)))
        forearm_weight = u * u * (3.0 - 2.0 * u)
        upper.add([vertex.index], 1.0 - forearm_weight, "REPLACE")
        forearm.add([vertex.index], forearm_weight, "REPLACE")
    main["fused_components"] = json.dumps(list(suffixes), ensure_ascii=False)
    main["joint_surface_strategy"] = "single voxel-remeshed upper-arm/elbow/forearm shell; 80 mm smooth upper-arm/forearm weight blend"


def set_bone_translation(rig, bone_name, armature_space_delta):
    """Apply a translation expressed in character axes to a pose bone.

    PoseBone.location is stored in the bone's rolled local basis, not in
    armature XYZ. The pelvis bone's local Z points sideways in this rig, so
    writing (0, 0, -0.1) directly moved the hips sideways instead of down.
    Convert authored character-axis offsets into the bone's channel basis.
    """
    pb = rig.pose.bones[bone_name]
    delta = Vector(armature_space_delta)
    channel_basis = pb.bone.matrix_local.to_3x3()
    pb.location = channel_basis.inverted() @ delta


def set_delta(rig, bone_name, delta):
    set_bone_translation(rig, bone_name, delta)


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
    existing_actions = set(bpy.data.actions)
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
            "finger_pinky.L": {"rotation": (.30, 0.0, 0.0)},
            "finger_index.R": {"rotation": (.32, 0.0, 0.0)},
            "finger_middle.R": {"rotation": (.38, 0.0, 0.0)},
            "finger_ring.R": {"rotation": (.34, 0.0, 0.0)},
            "finger_pinky.R": {"rotation": (.30, 0.0, 0.0)},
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
            "hand_ik.L": {"target": (.05, -.38, .88)}, "hand_ik.R": {"target": (-.05, -.38, .88)},
        },
        "Look Left": {
            "pupil.L": {"target": (.067, -.156, 1.565)},
            "pupil.R": {"target": (-.043, -.156, 1.565)},
            "head_ctrl": {"rotation": (0.0, 0.0, .04)},
        },
        "Look Right": {
            "pupil.L": {"target": (.043, -.156, 1.565)},
            "pupil.R": {"target": (-.067, -.156, 1.565)},
            "head_ctrl": {"rotation": (0.0, 0.0, -.04)},
        },
        "Expression Surprised": {
            "brow.L": {"rotation": (0.16, 0.0, 0.0)},
            "brow.R": {"rotation": (-0.16, 0.0, 0.0)},
            "gaze.L": {"scale": (1.38, 1.38, 1.38)},
            "gaze.R": {"scale": (1.38, 1.38, 1.38)},
            "mouth": {"target": (0.0, -.178, 1.47)},
            "hand_ik.L": {"target": (.38, -.06, 1.47)},
            "hand_ik.R": {"target": (-.38, -.06, 1.47)},
        },
        "Expression Concerned": {
            "brow.L": {"rotation": (-0.14, 0.0, 0.0)},
            "brow.R": {"rotation": (0.14, 0.0, 0.0)},
            "mouth": {"target": (0.0, -.174, 1.47)},
            "head_ctrl": {"rotation": (0.08, 0.0, 0.0)},
        },
        "Expression Neutral": {},
        "Expression Happy": {
            "brow.L": {"rotation": (0.10, 0.0, 0.0)},
            "brow.R": {"rotation": (-0.10, 0.0, 0.0)},
            "mouth": {"target": (0.0, -.17, 1.47)},
            "head_ctrl": {"rotation": (-.06, 0.0, 0.0)},
            "spine": {"rotation": (-.04, 0.0, 0.0)},
            "hand_ik.L": {"target": (.43, -.10, 1.02)},
            "hand_ik.R": {"target": (-.43, -.10, 1.02)},
        },
        "Expression Confused": {
            "brow.L": {"rotation": (0.18, 0.0, 0.0)},
            "brow.R": {"rotation": (-0.02, 0.0, 0.0)},
            "pupil.L": {"target": (.067, -.156, 1.565)},
            "pupil.R": {"target": (-.043, -.156, 1.565)},
            "head_ctrl": {"rotation": (0.0, 0.0, .14)},
            "hand_ik.L": {"target": (.12, -.18, 1.20)},
        },
        "Expression Annoyed": {
            "brow.L": {"rotation": (-.18, 0.0, 0.0)},
            "brow.R": {"rotation": (.18, 0.0, 0.0)},
            "gaze.L": {"scale": (1.0, 1.0, .78)},
            "gaze.R": {"scale": (1.0, 1.0, .78)},
            "hand_ik.L": {"target": (.13, -.20, 1.02)},
            "hand_ik.R": {"target": (-.13, -.20, 1.02)},
            "head_ctrl": {"rotation": (.10, 0.0, 0.0)},
        },
        "Expression Embarrassed": {
            "brow.L": {"rotation": (-.08, 0.0, 0.0)},
            "brow.R": {"rotation": (.08, 0.0, 0.0)},
            "pupil.L": {"target": (.055, -.156, 1.548)},
            "pupil.R": {"target": (-.055, -.156, 1.548)},
            "head_ctrl": {"rotation": (.19, 0.0, 0.0)},
            "spine": {"rotation": (.10, 0.0, 0.0)},
            "hand_ik.L": {"target": (.14, -.18, 1.02)},
            "hand_ik.R": {"target": (-.14, -.18, 1.02)},
        },
        "Expression Proud": {
            "brow.L": {"rotation": (.07, 0.0, 0.0)},
            "brow.R": {"rotation": (-.07, 0.0, 0.0)},
            "head_ctrl": {"rotation": (-.14, 0.0, 0.0)},
            "spine": {"rotation": (-.08, 0.0, 0.0)},
            "mouth": {"target": (0.0, -.168, 1.47)},
            "hand_ik.L": {"target": (.13, -.12, .84)},
            "hand_ik.R": {"target": (-.13, -.12, .84)},
        },
        "Expression Suspicious": {
            "brow.L": {"rotation": (.18, 0.0, 0.0)},
            "brow.R": {"rotation": (-.14, 0.0, 0.0)},
            "pupil.L": {"target": (.067, -.156, 1.565)},
            "pupil.R": {"target": (-.043, -.156, 1.565)},
            "head_ctrl": {"rotation": (0.0, 0.0, -.13)},
            "hand_ik.L": {"target": (.13, -.12, .84)},
            "hand_ik.R": {"target": (-.13, -.12, .84)},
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
                            set_bone_translation(rig, bone, delta["location"])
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

    def build_timed_action(name, keyframes):
        action = bpy.data.actions.new(f"Stickman Master | {name} | Performance")
        action.use_fake_user = True
        slot = action.slots.new(id_type="OBJECT", name=rig.name)
        rig.animation_data_create()
        rig.animation_data.action = action
        rig.animation_data.action_slot = slot
        for frame, pose in keyframes:
            clear_pose(rig)
            rig.location = pose.get("object_location", (0, 0, 0))
            rig.rotation_euler = pose.get("object_rotation", (0, 0, 0))
            for bone_name, delta in pose.get("bones", {}).items():
                pb = rig.pose.bones[bone_name]
                if "target" in delta:
                    set_control_target(rig, bone_name, delta["target"])
                if "location" in delta:
                    set_bone_translation(rig, bone_name, delta["location"])
                if "rotation" in delta:
                    pb.rotation_euler = delta["rotation"]
                if "scale" in delta:
                    pb.scale = delta["scale"]
            key_bones(rig, frame, [pb.name for pb in rig.pose.bones])
            rig.keyframe_insert(data_path="location", frame=frame, group="Character root")
            rig.keyframe_insert(data_path="rotation_euler", frame=frame, group="Character root")
        action.frame_start = keyframes[0][0]
        action.frame_end = keyframes[-1][0]
        rig.animation_data.action = None
        rig.location = (0, 0, 0)
        rig.rotation_euler = (0, 0, 0)
        actions[name] = action.name

    seated = {
        "object_location": (0.0, .12, 0.0),
        "bones": {
            "pelvis": {"location": (0.0, 0.0, -.24)},
            "foot_ik.L": {"target": (.14, -.36, .07)},
            "foot_ik.R": {"target": (-.14, -.36, .07)},
            "hand_ik.L": {"target": (.20, -.24, .66)},
            "hand_ik.R": {"target": (-.20, -.24, .66)},
            "spine": {"rotation": (.08, 0.0, 0.0)},
            "head_ctrl": {"rotation": (-.04, 0.0, 0.0)},
        }
    }
    build_timed_action("Sit On Sofa", [
        (1, {"object_location": (0.0, -.24, 0.0)}),
        (8, {"object_location": (0.0, -.05, 0.0), "bones": {
            "pelvis": {"location": (0.0, 0.0, -.11)},
            "foot_ik.L": {"target": (.14, -.28, .08)},
            "foot_ik.R": {"target": (-.14, -.28, .08)},
            "hand_ik.L": {"target": (.20, -.20, .72)},
            "hand_ik.R": {"target": (-.20, -.20, .72)},
            "spine": {"rotation": (.16, 0.0, 0.0)},
        }}),
        (16, seated),
        (24, seated),
    ])
    build_timed_action("Lie Down", [
        (1, seated),
        (10, {"object_location": (0.0, .22, .03), "bones": {
            "pelvis": {"location": (0.0, 0.0, -.12)},
            "foot_ik.L": {"target": (.14, -.30, .06)},
            "foot_ik.R": {"target": (-.14, -.30, .06)},
            "hand_ik.L": {"target": (.17, -.26, .97)},
            "hand_ik.R": {"target": (-.17, -.26, .97)},
            "spine": {"rotation": (.13, 0.0, 0.0)},
        }}),
        (24, {"object_location": (-.10, .54, .17), "object_rotation": (-.35, 0.0, -.35),
              "bones": {"pelvis": {"location": (0.0, 0.0, -.16)},
                        "hand_ik.L": {"target": (.15, -.22, .82)},
                        "hand_ik.R": {"target": (-.15, -.22, .82)},
                        "foot_ik.L": {"target": (.14, -.08, .05)},
                        "foot_ik.R": {"target": (-.14, -.08, .05)},
                        "head_ctrl": {"rotation": (0.08, 0.0, 0.0)}}}),
        (36, {"object_location": (-.40, .54, .40), "object_rotation": (-.95, 0.0, -.95),
              "bones": {"pelvis": {"location": (0.0, 0.0, -.18)},
                        "hand_ik.L": {"target": (.16, -.05, .90)},
                        "hand_ik.R": {"target": (-.16, -.05, .90)},
                        "foot_ik.L": {"target": (.14, -.02, .01)},
                        "foot_ik.R": {"target": (-.14, -.02, .01)},
                        "head_ctrl": {"rotation": (0.04, 0.0, 0.0)}}}),
        (48, {"object_location": (-.82, .54, .66), "object_rotation": (-math.pi / 2, 0.0, -math.pi / 2),
              "bones": {"pelvis": {"location": (0.0, 0.0, -.18)},
                        "hand_ik.L": {"target": (.18, -.05, .94)},
                        "hand_ik.R": {"target": (-.18, -.05, .94)},
                        "foot_ik.L": {"target": (.14, -.02, -.08)},
                        "foot_ik.R": {"target": (-.14, -.02, -.08)},
                        "head_ctrl": {"rotation": (0.0, 0.0, 0.0)}}}),
    ])

    walk = bpy.data.actions.new("Stickman Master | Walk Cycle")
    walk.use_fake_user = True
    walk_slot = walk.slots.new(id_type="OBJECT", name=rig.name)
    rig.animation_data_create()
    rig.animation_data.action = walk
    rig.animation_data.action_slot = walk_slot
    for frame, phase in ((1, 0.0), (8, 1.0), (16, 0.0), (24, -1.0), (32, 0.0)):
        clear_pose(rig)
        phase_radians = 2 * math.pi * (frame - 1) / 32
        for side, sign in (("L", 1), ("R", -1)):
            arm = rig.pose.bones[f"upper_arm.{side}"]
            arm.rotation_euler.x = -.40 * math.sin(phase_radians) * sign
        # Keep the pelvis and root planted during the support phase. A larger
        # pelvis yaw and root bounce rotated the sole across the floor even
        # while the IK target was stationary, which the contact audit exposed.
        rig.pose.bones["pelvis"].rotation_euler.z = 0.0
        rig.pose.bones["spine"].rotation_euler.x = .035 * math.cos(phase_radians) + .02
        rig.pose.bones["head_ctrl"].rotation_euler.x = -.012 * math.cos(phase_radians)
        key_bones(rig, frame, ["upper_arm.L", "upper_arm.R", "pelvis", "spine", "head_ctrl"])
    # Lift vertically before each forward/back step and land vertically after
    # the swing. Horizontal travel only happens while the sole clears the floor.
    # Spread each foot's airborne travel across more frames. The old 350 mm
    # swing in three frames produced a sharp foot pop even though planted
    # samples showed zero slide. This 32-frame loop keeps the same path and
    # landing targets while giving lift, swing, and settle time to read.
    walk_foot_targets = {
        1:  ((.14, .10, .105), (-.14, -.10, .105)),
        3:  ((.14, .10, .155), (-.14, -.10, .105)),
        5:  ((.14, .04, .205), (-.14, -.10, .105)),
        8:  ((.14, -.08, .205), (-.14, -.10, .105)),
        10: ((.14, -.25, .205), (-.14, -.10, .105)),
        12: ((.14, -.10, .205), (-.14, -.10, .105)),
        14: ((.14, .05, .155), (-.14, -.10, .105)),
        16: ((.14, .10, .105), (-.14, -.10, .105)),
        18: ((.14, .10, .105), (-.14, -.10, .155)),
        20: ((.14, .10, .105), (-.14, -.04, .205)),
        23: ((.14, .10, .105), (-.14, .12, .205)),
        25: ((.14, .10, .105), (-.14, .25, .205)),
        28: ((.14, .10, .105), (-.14, .10, .205)),
        30: ((.14, .10, .105), (-.14, -.05, .155)),
        32: ((.14, .10, .105), (-.14, -.10, .105)),
    }
    for frame, (left_target, right_target) in walk_foot_targets.items():
        set_control_target(rig, "foot_ik.L", left_target)
        set_control_target(rig, "foot_ik.R", right_target)
        key_bones(rig, frame, ["foot_ik.L", "foot_ik.R"])
    walk.frame_start, walk.frame_end = 1, 32
    rig.animation_data.action = None
    actions["Walk Cycle"] = walk.name

    # Subtle breathing and eyelid motion keep the neutral character alive in holds.
    build_timed_action("Idle Stand", [
        (1, {}),
        (18, {"bones": {"spine": {"rotation": (.014, 0.0, 0.0)},
                         "pelvis": {"location": (.008, 0.0, 0.0)}}}),
        (36, {"bones": {"spine": {"rotation": (0.0, 0.0, 0.0)},
                         "pelvis": {"location": (0.0, 0.0, 0.0)}}}),
        (51, {"bones": {"spine": {"rotation": (-.010, 0.0, 0.0)},
                         "gaze.L": {"scale": (1.0, 1.0, .08)},
                         "gaze.R": {"scale": (1.0, 1.0, .08)}}}),
        (54, {"bones": {"spine": {"rotation": (-.010, 0.0, 0.0)},
                         "gaze.L": {"scale": (1.0, 1.0, 1.0)},
                         "gaze.R": {"scale": (1.0, 1.0, 1.0)}}}),
        (72, {}),
    ])

    phone_hold = {"bones": {
        "hand_ik.L": {"target": (.08, -.22, 1.03)}, "hand_ik.R": {"target": (-.08, -.22, 1.03)},
        "pupil.L": {"target": (.067, -.156, 1.553)}, "pupil.R": {"target": (-.043, -.156, 1.553)},
        "finger_index.L": {"rotation": (.32, 0.0, 0.0)}, "finger_middle.L": {"rotation": (.38, 0.0, 0.0)},
        "finger_ring.L": {"rotation": (.34, 0.0, 0.0)}, "finger_pinky.L": {"rotation": (.30, 0.0, 0.0)},
        "finger_index.R": {"rotation": (.32, 0.0, 0.0)}, "finger_middle.R": {"rotation": (.38, 0.0, 0.0)},
        "finger_ring.R": {"rotation": (.34, 0.0, 0.0)}, "finger_pinky.R": {"rotation": (.30, 0.0, 0.0)},
        "finger_thumb.L": {"rotation": (0.0, 0.0, -.28)}, "finger_thumb.R": {"rotation": (0.0, 0.0, .28)},
        "head_ctrl": {"rotation": (.045, 0.0, 0.0)},
    }}
    phone_tap = json.loads(json.dumps(phone_hold))
    phone_tap["bones"]["finger_index.L"]["rotation"] = (.62, 0.0, 0.0)
    build_timed_action("Hold Phone", [(1, phone_hold), (12, phone_hold), (16, phone_tap),
                                       (18, phone_hold), (32, phone_hold), (40, phone_tap),
                                       (42, phone_hold), (48, phone_hold)])

    box_low = {"bones": {
        "pelvis": {"location": (0.0, 0.0, -.12)},
        "foot_ik.L": {"target": (.14, -.18, .07)}, "foot_ik.R": {"target": (-.14, -.18, .07)},
        # Keep the carried carton in the hands' actual reachable envelope.
        # The earlier 0.36 m target was below the arm chain by roughly 0.4 m.
        "hand_ik.L": {"target": (.17, -.27, .67)}, "hand_ik.R": {"target": (-.17, -.27, .67)},
        "spine": {"rotation": (.10, 0.0, 0.0)}, "head_ctrl": {"rotation": (.08, 0.0, 0.0)},
    }}
    box_lift = {"bones": {
        "pelvis": {"location": (0.0, 0.0, -.04)},
        "hand_ik.L": {"target": (.17, -.27, .77)}, "hand_ik.R": {"target": (-.17, -.27, .77)},
        "spine": {"rotation": (.025, 0.0, 0.0)}, "head_ctrl": {"rotation": (.025, 0.0, 0.0)},
    }}
    build_timed_action("Carry Box", [(1, {}), (6, box_low), (12, box_low),
                                      (18, box_lift), (24, box_lift)])

    parcel_touch = {"bones": {
        "spine": {"rotation": (.14, 0.0, 0.0)}, "head_ctrl": {"rotation": (.10, 0.0, 0.0)},
        "hand_ik.L": {"target": (.18, -.34, .82)}, "hand_ik.R": {"target": (-.18, -.34, .82)},
    }}
    parcel_peel = {"bones": {
        "spine": {"rotation": (.16, 0.0, 0.0)}, "head_ctrl": {"rotation": (.12, 0.0, 0.0)},
        "hand_ik.L": {"target": (.20, -.32, .83)}, "hand_ik.R": {"target": (-.26, -.42, .86)},
        "finger_index.R": {"rotation": (.44, 0.0, 0.0)},
    }}
    parcel_open = {"bones": {
        "spine": {"rotation": (.08, 0.0, 0.0)}, "head_ctrl": {"rotation": (.08, 0.0, 0.0)},
        "hand_ik.L": {"target": (.24, -.38, .85)}, "hand_ik.R": {"target": (-.24, -.38, .85)},
    }}
    build_timed_action("Open Parcel", [(1, parcel_touch), (8, parcel_touch),
                                        (16, parcel_peel), (24, parcel_peel),
                                        (36, parcel_open), (48, parcel_open)])

    # Keep the elbow pole out of the hand target's reach plane. The earlier
    # default pole sat almost on the hand target at frame 11 and made Blender's
    # two-bone IK solver switch elbow branches mid-reach (a 96 degree pop).
    door_elbow_pole = (.32, .06, 1.12)
    door_rest = {"object_location": (1.20, 0.0, 0.0), "bones": {
        "hand_ik.L": {"target": (.18, -.12, .78)},
        "elbow_pole.L": {"target": door_elbow_pole},
    }}
    door_reach = {"object_location": (1.20, 0.0, 0.0), "bones": {
        "pelvis": {"location": (.015, 0.0, 0.0)}, "spine": {"rotation": (.05, 0.0, -.05)},
        "hand_ik.L": {"target": (.52, -.36, 1.05)},
        "elbow_pole.L": {"target": door_elbow_pole},
        "head_ctrl": {"rotation": (.02, 0.0, -.05)},
    }}
    door_turn = {"object_location": (1.20, 0.0, 0.0), "bones": {
        "pelvis": {"location": (.015, 0.0, 0.0)}, "spine": {"rotation": (.05, 0.0, -.05)},
        "hand_ik.L": {"target": (.43, -.30, 1.10)},
        "elbow_pole.L": {"target": door_elbow_pole},
        "head_ctrl": {"rotation": (.02, 0.0, -.05)},
    }}
    door_open = {"object_location": (1.20, 0.0, 0.0), "bones": {
        "pelvis": {"location": (.015, 0.0, 0.0)}, "spine": {"rotation": (.05, 0.0, -.05)},
        "hand_ik.L": {"target": (.48, -.24, 1.15)},
        "elbow_pole.L": {"target": door_elbow_pole},
        "head_ctrl": {"rotation": (.02, 0.0, -.05)},
    }}
    door_anticipation = {"object_location": (1.20, 0.0, 0.0), "bones": {
        "spine": {"rotation": (.025, 0.0, -.025)},
        "hand_ik.L": {"target": (.18, -.12, .78)},
        "elbow_pole.L": {"target": door_elbow_pole},
        "head_ctrl": {"rotation": (.015, 0.0, -.025)},
    }}
    build_timed_action("Open Door", [(1, door_rest), (8, door_anticipation),
                                      (24, door_reach), (34, door_turn), (44, door_open)])

    kitchen_reach = {"bones": {
        "spine": {"rotation": (.08, 0.0, 0.0)}, "head_ctrl": {"rotation": (.07, 0.0, 0.0)},
        "hand_ik.L": {"target": (.25, -.40, .86)}, "hand_ik.R": {"target": (-.25, -.40, .86)},
    }}
    kitchen_wash = {"bones": {
        "spine": {"rotation": (.10, 0.0, 0.0)}, "head_ctrl": {"rotation": (.09, 0.0, 0.0)},
        "hand_ik.L": {"target": (.20, -.40, .84)}, "hand_ik.R": {"target": (-.20, -.38, .84)},
        "forearm.L": {"rotation": (.10, 0.0, 0.0)}, "forearm.R": {"rotation": (-.12, 0.0, 0.0)},
    }}
    build_timed_action("Kitchen Activity", [(1, {}), (8, kitchen_reach),
                                             (16, kitchen_wash), (24, kitchen_reach)])

    handoff_pose = {"bones": {
        "spine": {"rotation": (.04, 0.0, 0.0)}, "head_ctrl": {"rotation": (.03, 0.0, 0.0)},
        "hand_ik.L": {"target": (.05, -.38, .88)}, "hand_ik.R": {"target": (-.05, -.38, .88)},
    }}
    # Allow a readable reach and release. The original 7-frame move displaced
    # finger tips by >12 cm/frame even though the hand target looked modest.
    handoff_rest = {"bones": {
        "hand_ik.L": {"target": (.355, -.035, .765)},
        "hand_ik.R": {"target": (-.355, -.035, .765)},
    }}
    build_timed_action("Handoff Transaction", [
        (1, handoff_rest), (10, handoff_rest), (22, handoff_pose),
        (34, handoff_pose), (46, handoff_rest), (54, handoff_rest),
    ])
    blink = {"bones": {
        "gaze.L": {"scale": (1.0, 1.0, .08)}, "gaze.R": {"scale": (1.0, 1.0, .08)},
    }}
    build_timed_action("Blink", [(1, {}), (10, {}), (11, blink), (13, blink), (15, {}), (28, {})])
    rig["actions"] = json.dumps(actions, sort_keys=True)
    # Timed performances replace their one-frame static seeds above. Keep only
    # the 22 clips in the role's public action map to avoid ambiguous duplicates.
    mapped_actions = {bpy.data.actions.get(name) for name in actions.values()}
    for action in (set(bpy.data.actions) - existing_actions) - mapped_actions:
        if action is not None:
            bpy.data.actions.remove(action)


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
    out, selected_roles = command_args()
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
        if role not in selected_roles:
            continue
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
    print(f"STICKMAN_MASTER_CREATED roles={','.join(selected_roles)} variants={len(reports)} path={out / 'stickman_master.blend'}")


if __name__ == "__main__":
    main()
