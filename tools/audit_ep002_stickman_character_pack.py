#!/usr/bin/env python3
"""Audit EP002 stickman geometry connectivity through every saved action frame.

Run inside Blender 5.x:
  blender -b --python tools/audit_ep002_stickman_character_pack.py -- <candidate-dir>
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


ROLES = {"suami", "istri", "kurir", "penjaga_warung"}
MAX_BONE_TRANSLATION_STEP_M_PER_FRAME = 0.12
MAX_BONE_ROTATION_STEP_DEG_PER_FRAME = 45.0


def args():
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(values[0]).expanduser().resolve() if values else Path("local-assets/created/EP002/stickman-master-v01").resolve()
    selected = list(ROLES)
    if "--roles" in values:
        selected = [x.strip().lower() for x in values[values.index("--roles") + 1].split(",") if x.strip()]
    if set(selected) - ROLES:
        raise ValueError(f"Unknown roles: {sorted(set(selected) - ROLES)}")
    return out, selected


def mesh_quality(obj):
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    unseen = set(bm.verts)
    connected_components = 0
    while unseen:
        connected_components += 1
        stack = [unseen.pop()]
        while stack:
            vertex = stack.pop()
            for edge in vertex.link_edges:
                other = edge.other_vert(vertex)
                if other in unseen:
                    unseen.remove(other)
                    stack.append(other)
    degenerate = sum(1 for face in bm.faces if face.calc_area() < 1e-10)
    boundary_edges = sum(1 for edge in bm.edges if edge.is_boundary)
    wire_edges = sum(1 for edge in bm.edges if edge.is_wire)
    nonmanifold_edges = sum(1 for edge in bm.edges if not edge.is_manifold)
    volume = None
    if all(edge.is_manifold for edge in bm.edges) and bm.faces:
        try:
            volume = bm.calc_volume(signed=True)
        except Exception:
            pass
    cap_shell = "hair cap" in obj.name or "helmet shell" in obj.name
    if cap_shell:
        cap_center = Vector((0.0, 0.0, 1.55))
        inverted_faces = sum(1 for face in bm.faces
            if face.normal.dot(face.calc_center_median() - cap_center) <= 0.0)
    else:
        inverted_faces = len(bm.faces) if volume is not None and volume < 0 else 0
    bm.free()
    return {
        "vertices": len(mesh.vertices), "edges": len(mesh.edges), "faces": len(mesh.polygons),
        "connected_components": connected_components,
        "degenerate_faces": degenerate, "boundary_edges": boundary_edges,
        "wire_edges": wire_edges, "nonmanifold_edges": nonmanifold_edges,
        "signed_volume": volume,
        "normal_inverted_faces": inverted_faces,
        "normal_orientation": ("INWARD_OR_MIXED" if inverted_faces else
            "OUTWARD_OPEN_CAP" if cap_shell else
            "OUTWARD" if volume is not None and volume > 0 else "OPEN_OR_NONMANIFOLD"),
    }


def evaluated_geometry(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        matrix = evaluated.matrix_world
        verts = [matrix @ vertex.co for vertex in mesh.vertices]
        faces = [tuple(poly.vertices) for poly in mesh.polygons if len(poly.vertices) >= 3]
    finally:
        evaluated.to_mesh_clear()
    if not verts or not faces:
        return None
    mins = [min(v[i] for v in verts) for i in range(3)]
    maxs = [max(v[i] for v in verts) for i in range(3)]
    tree = BVHTree.FromPolygons(verts, faces, all_triangles=False)
    return {"verts": verts, "tree": tree, "mins": mins, "maxs": maxs}


def aabb_gap(a, b):
    gap = [max(0.0, a["mins"][i] - b["maxs"][i], b["mins"][i] - a["maxs"][i]) for i in range(3)]
    return math.sqrt(sum(x * x for x in gap))


def nearest_surface_distance(a, b):
    best = float("inf")
    nearest_points = None
    for geometry, tree in ((a, b["tree"]), (b, a["tree"])):
        for vertex in geometry["verts"]:
            result = tree.find_nearest(vertex)
            if result and result[3] is not None:
                distance = float(result[3])
                if distance < best:
                    best = distance
                    nearest_points = (tuple(float(x) for x in vertex),
                                      tuple(float(x) for x in result[0]))
                if best <= 1e-5:
                    return best, nearest_points
    return best, nearest_points


def point_inside_closed_mesh(point, geometry):
    """Odd/even ray test for a point against a closed evaluated mesh."""
    direction = Vector((0.873, 0.371, 0.318)).normalized()
    origin = Vector(point) + direction * 1e-6
    crossings = 0
    for _ in range(64):
        location, _normal, face_index, distance = geometry["tree"].ray_cast(origin, direction)
        if location is None or face_index is None or distance is None:
            break
        crossings += 1
        origin = Vector(location) + direction * 1e-5
    return crossings % 2 == 1


def containment_margin(inner, outer):
    """Return an approximate shell margin when one closed part is inside another."""
    sample_step = max(1, len(inner["verts"]) // 32)
    points = inner["verts"][::sample_step]
    if not points or not all(point_inside_closed_mesh(point, outer) for point in points):
        return None
    return nearest_surface_distance(inner, outer)[0]


def sampled_intersection_depth(left, right):
    """Estimate partial overlap depth from closed-mesh vertices inside a partner."""
    deepest = 0.0
    for source, target in ((left, right), (right, left)):
        step = max(1, len(source["verts"]) // 24)
        for point in source["verts"][::step]:
            if not point_inside_closed_mesh(point, target):
                continue
            nearest = target["tree"].find_nearest(point)
            if nearest and nearest[3] is not None:
                deepest = max(deepest, float(nearest[3]))
    return deepest


def audit_rig(rig, objects):
    bones = rig.data.bones
    expected_names = {
        "root", "pelvis", "spine", "neck", "head_ctrl", "head", "mouth",
        "gaze.L", "gaze.R", "pupil.L", "pupil.R", "brow.L", "brow.R",
        "upper_arm.L", "upper_arm.R", "forearm.L", "forearm.R", "hand.L", "hand.R",
        "hand_ik.L", "hand_ik.R", "elbow_pole.L", "elbow_pole.R",
        "finger_index.L", "finger_index.R", "finger_middle.L", "finger_middle.R",
        "finger_ring.L", "finger_ring.R", "finger_pinky.L", "finger_pinky.R",
        "finger_thumb.L", "finger_thumb.R", "thigh.L", "thigh.R", "shin.L", "shin.R",
        "foot.L", "foot.R", "foot_ik.L", "foot_ik.R", "knee_pole.L", "knee_pole.R",
    }
    missing = sorted(expected_names - set(bones.keys()))
    parent_contract = {
        "root": None, "pelvis": "root", "spine": "pelvis", "neck": "spine",
        "head_ctrl": "neck", "head": "head_ctrl", "mouth": "head",
        "gaze.L": "head", "gaze.R": "head", "pupil.L": "gaze.L", "pupil.R": "gaze.R",
        "brow.L": "head", "brow.R": "head",
    }
    for side in ("L", "R"):
        parent_contract.update({
            f"upper_arm.{side}": "spine", f"forearm.{side}": f"upper_arm.{side}",
            f"hand.{side}": f"forearm.{side}", f"hand_ik.{side}": "root",
            f"elbow_pole.{side}": "root", f"thigh.{side}": "pelvis",
            f"shin.{side}": f"thigh.{side}", f"foot.{side}": f"shin.{side}",
            f"foot_ik.{side}": "root", f"knee_pole.{side}": "root",
        })
        for digit in ("index", "middle", "ring", "pinky", "thumb"):
            parent_contract[f"finger_{digit}.{side}"] = f"hand.{side}"
    parent_findings = []
    for child, parent in parent_contract.items():
        if child not in bones or (bones[child].parent.name if bones[child].parent else None) != parent:
            parent_findings.append({"bone": child, "expected_parent": parent,
                                    "actual_parent": bones[child].parent.name if child in bones and bones[child].parent else None})
    pivot_contract = [(f"upper_arm.{s}", f"forearm.{s}") for s in ("L", "R")]
    pivot_contract += [(f"forearm.{s}", f"hand.{s}") for s in ("L", "R")]
    pivot_contract += [(f"thigh.{s}", f"shin.{s}") for s in ("L", "R")]
    pivot_contract += [(f"shin.{s}", f"foot.{s}") for s in ("L", "R")]
    pivot_findings = []
    disconnected_pivot_bones = []
    for parent_name, child_name in pivot_contract:
        if parent_name in bones and child_name in bones:
            distance = (bones[parent_name].tail_local - bones[child_name].head_local).length
            if distance > 1e-4:
                pivot_findings.append({"parent": parent_name, "child": child_name, "distance_m": float(distance)})
            if not bones[child_name].use_connect:
                disconnected_pivot_bones.append({"parent": parent_name, "child": child_name})
    bad_lengths = [bone.name for bone in bones if (bone.tail_local - bone.head_local).length < 1e-5]
    missing_parents = [bone.name for bone in bones if bone.parent and bone.parent.name not in bones]
    roots = [bone.name for bone in bones if bone.parent is None]
    constraints = [c for pose_bone in rig.pose.bones for c in pose_bone.constraints if c.type == "IK"]
    invalid_ik = []
    for constraint in constraints:
        if (constraint.target != rig or constraint.subtarget not in bones
                or constraint.chain_count != 2 or constraint.use_stretch):
            invalid_ik.append(constraint.name)
        if constraint.pole_target != rig or constraint.pole_subtarget not in bones:
            invalid_ik.append(constraint.name + " | pole")
    attachment_findings = []
    weight_findings = []
    material_findings = []
    blended_weight_meshes = {}
    rigid_weight_mesh_count = 0
    for obj in objects:
        if obj.parent != rig or not any(mod.type == "ARMATURE" and mod.object == rig for mod in obj.modifiers):
            attachment_findings.append(obj.name)
        if not obj.vertex_groups:
            weight_findings.append(obj.name)
            continue
        group_by_index = {group.index: group.name for group in obj.vertex_groups}
        if any(name not in bones for name in group_by_index.values()):
            weight_findings.append(obj.name + " | invalid bone group")
        multi_bone_vertices = 0
        for vertex in obj.data.vertices:
            total = sum(item.weight for item in vertex.groups)
            if not math.isfinite(total) or abs(total - 1.0) > 1e-4:
                weight_findings.append(obj.name + f" | vertex {vertex.index} weights={total:.5f}")
                break
            if sum(1 for item in vertex.groups if item.weight > 1e-5) > 1:
                multi_bone_vertices += 1
        if multi_bone_vertices:
            blended_weight_meshes[obj.name] = multi_bone_vertices
        else:
            rigid_weight_mesh_count += 1
        if not obj.data.materials or any(mat is None or not mat.use_nodes for mat in obj.data.materials):
            material_findings.append(obj.name)
    return {
        "bone_count": len(bones), "expected_bone_count": len(expected_names),
        "exact_master_bone_set": not missing and len(bones) == len(expected_names),
        "missing_bones": missing, "parent_hierarchy_findings": parent_findings,
        "joint_pivot_findings": pivot_findings,
        "disconnected_joint_bones": disconnected_pivot_bones,
        "invalid_bone_lengths": bad_lengths,
        "invalid_parent_links": missing_parents, "root_bones": roots,
        "ik_constraint_count": len(constraints), "invalid_ik_constraints": sorted(set(invalid_ik)),
        "mesh_parent_or_armature_modifier_findings": attachment_findings,
        "vertex_weight_findings": weight_findings, "material_findings": material_findings,
        "weight_distribution": {
            "rigid_single_bone_mesh_count": rigid_weight_mesh_count,
            "blended_multi_bone_mesh_count": len(blended_weight_meshes),
            "blended_vertex_count_by_mesh": blended_weight_meshes,
            "normalization_tolerance": 1e-4,
        },
        "rotation_limit_constraints": sum(1 for pb in rig.pose.bones for c in pb.constraints if c.type == "LIMIT_ROTATION"),
        "ik_fk_switch_present": bool(rig.get("ik_fk_switch", False)),
        "ik_fk_switch_property": rig.get("ik_fk_switch"),
        "object_transform_scale_findings": [obj.name for obj in objects
            if any(not math.isfinite(x) or x <= 0 for x in obj.scale)],
        "status": "PASS" if (not missing and len(bones) == len(expected_names) and not bad_lengths
            and not missing_parents and not parent_findings and not pivot_findings and roots == ["root"] and len(constraints) == 4
            and not disconnected_pivot_bones
            and not invalid_ik and not attachment_findings and not weight_findings
            and not material_findings) else "FAIL",
    }


def pair_definitions(display, objects):
    pairs = [
        ("torso capsule", "pelvis joint", "torso-pelvis"),
        ("torso capsule", "neck", "torso-neck"),
        ("neck", "head volume", "neck-head"),
        ("upper arm L", "palm L", "left-wrist-palm"),
        ("upper arm R", "palm R", "right-wrist-palm"),
        ("pelvis joint", "thigh L", "left-hip"),
        ("pelvis joint", "thigh R", "right-hip"),
        ("head volume", "eye white L", "left-eye-head"),
        ("head volume", "eye white R", "right-eye-head"),
        ("eye white L", "pupil L", "left-pupil-eye"),
        ("eye white R", "pupil R", "right-pupil-eye"),
        ("head volume", "nose bridge", "nose-head"),
        ("head volume", "mouth line", "mouth-head"),
        ("head volume", "brow L", "left-brow-head"),
        ("head volume", "brow R", "right-brow-head"),
    ]
    pairs.extend((f"palm {side}", f"{digit} finger {side}", f"{side.lower()}-{digit}-palm")
                 for side in ("L", "R") for digit in ("index", "middle", "ring", "pinky"))
    pairs.extend((f"palm {side}", f"thumb {side}", f"{side.lower()}-thumb-palm") for side in ("L", "R"))
    for side in ("L", "R"):
        foot = f"sandal foot {side}" if f"sandal foot {side}" in objects else f"shoe {side}"
        pairs.append((f"thigh {side}", foot, f"{side.lower()}-leg-ankle"))
        if f"sandal foot {side}" in objects and f"sandal sole {side}" in objects:
            pairs.append((f"sandal foot {side}", f"sandal sole {side}", f"{side.lower()}-sandal-sole"))
            for index in (1, 2):
                pairs.append((f"sandal foot {side}", f"sandal strap {index} {side}",
                              f"{side.lower()}-sandal-strap-{index}"))
    optional_pairs = [
        ("head volume", "short hair cap", "hair-head"),
        ("head volume", "hair cap", "hair-head"),
        ("head volume", "courier helmet shell", "helmet-head"),
        ("courier helmet shell", "helmet brim", "helmet-brim"),
        ("head volume", "ponytail", "ponytail-head"),
        ("head volume", "ear L", "left-ear-head"),
        ("head volume", "ear R", "right-ear-head"),
        ("head volume", "side hair 1", "left-side-hair-head"),
        ("head volume", "side hair -1", "right-side-hair-head"),
        ("neck", "crew-neck collar seam", "collar-neck"),
        ("torso capsule", "chest pocket", "chest-pocket-torso"),
        ("chest pocket", "pocket stitch", "pocket-stitch-pocket"),
        ("torso capsule", "shirt placket", "placket-torso"),
        ("torso capsule", "shirt hem stitch", "hem-torso"),
        ("torso capsule", "apron bib", "apron-torso"),
        ("apron bib", "apron pocket", "apron-pocket-bib"),
        ("torso capsule", "apron waist tie", "apron-tie-torso"),
        ("torso capsule", "reflective strip 1.08", "reflective-strip-low"),
        ("torso capsule", "reflective strip 1.18", "reflective-strip-high"),
        ("torso capsule", "delivery crossbody strap", "delivery-strap-torso"),
    ]
    pairs.extend((left, right, label) for left, right, label in optional_pairs
                 if left in objects and right in objects)
    return pairs


def connection_tolerance(label):
    """Keep joint tolerances tight; allow small offsets only for raised shells."""
    lowered = label.lower()
    if any(token in lowered for token in ("hair", "helmet", "brow", "strap", "stitch", "placket", "reflective", "pocket")):
        return .005
    return .0015


def penetration_tolerance(label):
    """Pair-specific upper bound for authored hidden overlap at a junction."""
    lowered = label.lower()
    if any(token in lowered for token in ("finger", "thumb", "palm")):
        return .045
    if any(token in lowered for token in ("hair", "helmet", "brow", "strap", "stitch", "placket", "reflective", "pocket", "ear", "eye", "pupil", "nose", "mouth", "collar")):
        return .060
    if any(token in lowered for token in ("torso-pelvis", "torso-neck")):
        return .135
    if "neck-head" in lowered:
        return .090
    return .080


def aabb_contact(point, center, dimensions):
    """Return distance outside a prop box and depth inside its surface."""
    delta = [abs(float(point[i]) - float(center[i])) for i in range(3)]
    half = [float(value) * .5 for value in dimensions]
    outside = math.sqrt(sum(max(0.0, delta[i] - half[i]) ** 2 for i in range(3)))
    depth = min((half[i] - delta[i] for i in range(3)), default=0.0) if outside == 0.0 else 0.0
    return outside, max(0.0, depth)


def audit_role(collection, rig, role, scene):
    display = rig.name.split(" | ")[1]
    objects = {obj.name[len(display) + 3:]: obj for obj in collection.objects if obj.type == "MESH" and obj.name.startswith(display + " | ")}
    geometry = {name: mesh_quality(obj) for name, obj in objects.items()}
    required_components = {
        "torso capsule", "pelvis joint", "neck", "head volume", "nose bridge", "mouth line", "mouth cavity",
        "ear L", "ear R", "eye white L", "eye white R", "pupil L", "pupil R", "brow L", "brow R",
        "upper arm L", "upper arm R", "elbow L", "elbow R", "forearm L", "forearm R",
        "palm L", "palm R", "index finger L", "index finger R", "middle finger L", "middle finger R",
        "ring finger L", "ring finger R", "pinky finger L", "pinky finger R", "thumb L", "thumb R",
        "thigh L", "thigh R", "knee L", "knee R", "shin L", "shin R",
    }
    if role == "suami":
        required_components.update({
            f"sandal foot {side}" for side in ("L", "R")
        } | {
            f"sandal sole {side}" for side in ("L", "R")
        } | {
            f"sandal strap {index} {side}" for side in ("L", "R") for index in (1, 2)
        })
    else:
        required_components.update({f"shoe {side}" for side in ("L", "R")})
    if role == "suami":
        required_components.update({"short hair cap"})
    if role == "istri":
        required_components.update({"hair cap", "ponytail", "side hair 1", "side hair -1"})
    elif role == "kurir":
        required_components.update({"courier helmet shell", "helmet brim", "reflective strip 1.08",
                                    "reflective strip 1.18", "delivery crossbody strap"})
    elif role == "penjaga_warung":
        required_components.update({"apron bib", "apron pocket", "apron waist tie 1", "apron waist tie 2"})
    missing_required_components = sorted(required_components - set(objects))
    fused_garment = objects.get("torso capsule")
    required_fused_components = {"torso capsule", "shoulder joint L", "shoulder joint R",
                                 "short sleeve L", "short sleeve R"}
    fused_components = set(json.loads(fused_garment.get("fused_components", "[]"))) if fused_garment else set()
    missing_fused_components = sorted(required_fused_components - fused_components)
    fused_shoulder_status = "PASS" if (fused_garment is not None and not missing_fused_components
        and geometry.get("torso capsule", {}).get("connected_components") == 1
        and fused_garment.get("joint_surface_strategy")) else "FAIL"
    fused_knee_sources = set()
    fused_knee_by_side = {}
    for side in ("L", "R"):
        fused = objects.get(f"thigh {side}")
        declared = set(json.loads(fused.get("fused_components", "[]"))) if fused else set()
        expected = {f"{part} {side}" for part in ("thigh", "knee", "shin")}
        fused_knee_sources.update(declared)
        weight_groups = {group.name for group in fused.vertex_groups} if fused else set()
        thigh_group = fused.vertex_groups.get(f"thigh.{side}") if fused else None
        shin_group = fused.vertex_groups.get(f"shin.{side}") if fused else None
        blended_vertices = 0
        if fused and thigh_group and shin_group:
            thigh_index, shin_index = thigh_group.index, shin_group.index
            for vertex in fused.data.vertices:
                weights = {item.group: item.weight for item in vertex.groups}
                if weights.get(thigh_index, 0.0) > 1e-5 and weights.get(shin_index, 0.0) > 1e-5:
                    blended_vertices += 1
        fused_knee_by_side[side] = {
            "object": fused.name if fused else None,
            "connected_components": geometry.get(f"thigh {side}", {}).get("connected_components"),
            "declared_source_components": sorted(declared),
            "missing_source_components": sorted(expected - declared),
            "weight_groups_present": sorted(weight_groups),
            "blended_vertex_count": blended_vertices,
            "strategy": fused.get("joint_surface_strategy") if fused else None,
        }
    missing_required_components = sorted(required_components - (set(objects) | fused_knee_sources))
    fused_knee_status = "PASS" if all(
        fused_knee_by_side[side]["object"] is not None
        and fused_knee_by_side[side]["connected_components"] == 1
        and not fused_knee_by_side[side]["missing_source_components"]
        and f"thigh.{side}" in fused_knee_by_side[side]["weight_groups_present"]
        and f"shin.{side}" in fused_knee_by_side[side]["weight_groups_present"]
        and fused_knee_by_side[side]["blended_vertex_count"] > 0
        and fused_knee_by_side[side]["strategy"]
        for side in ("L", "R")
    ) else "FAIL"
    fused_elbow_sources = set()
    fused_elbow_by_side = {}
    for side in ("L", "R"):
        fused = objects.get(f"upper arm {side}")
        declared = set(json.loads(fused.get("fused_components", "[]"))) if fused else set()
        expected = {f"{part} {side}" for part in ("upper arm", "elbow", "forearm")}
        fused_elbow_sources.update(declared)
        weight_groups = {group.name for group in fused.vertex_groups} if fused else set()
        upper_group = fused.vertex_groups.get(f"upper_arm.{side}") if fused else None
        forearm_group = fused.vertex_groups.get(f"forearm.{side}") if fused else None
        blended_vertices = 0
        if fused and upper_group and forearm_group:
            upper_index, forearm_index = upper_group.index, forearm_group.index
            for vertex in fused.data.vertices:
                weights = {item.group: item.weight for item in vertex.groups}
                if weights.get(upper_index, 0.0) > 1e-5 and weights.get(forearm_index, 0.0) > 1e-5:
                    blended_vertices += 1
        fused_elbow_by_side[side] = {
            "object": fused.name if fused else None,
            "connected_components": geometry.get(f"upper arm {side}", {}).get("connected_components"),
            "declared_source_components": sorted(declared),
            "missing_source_components": sorted(expected - declared),
            "weight_groups_present": sorted(weight_groups),
            "blended_vertex_count": blended_vertices,
            "strategy": fused.get("joint_surface_strategy") if fused else None,
        }
    missing_required_components = sorted(required_components - (set(objects) | fused_knee_sources | fused_elbow_sources))
    fused_elbow_status = "PASS" if all(
        fused_elbow_by_side[side]["object"] is not None
        and fused_elbow_by_side[side]["connected_components"] == 1
        and not fused_elbow_by_side[side]["missing_source_components"]
        and f"upper_arm.{side}" in fused_elbow_by_side[side]["weight_groups_present"]
        and f"forearm.{side}" in fused_elbow_by_side[side]["weight_groups_present"]
        and fused_elbow_by_side[side]["blended_vertex_count"] > 0
        and fused_elbow_by_side[side]["strategy"]
        for side in ("L", "R")
    ) else "FAIL"
    connection_max = {}
    connection_max_context = {}
    connection_missing = set()
    containment_max = {}
    containment_findings = []
    penetration_max = {}
    penetration_max_context = {}
    penetration_findings = []
    ik_target_max = {}
    ik_target_max_context = {}
    ik_target_findings = []
    action_frames = {}
    action_findings = []
    continuity_findings = []
    contact_samples = {}
    max_bone_step = 0.0
    max_bone_rotation_step_deg = 0.0
    max_bone_step_context = None
    max_bone_rotation_step_context = None
    pivot_pairs = [("upper_arm.L", "forearm.L"), ("upper_arm.R", "forearm.R"),
                   ("forearm.L", "hand.L"), ("forearm.R", "hand.R"),
                   ("thigh.L", "shin.L"), ("thigh.R", "shin.R"),
                   ("shin.L", "foot.L"), ("shin.R", "foot.R"),
                   ("neck", "head_ctrl")]
    pivot_separation_max = {f"{parent}->{child}": 0.0 for parent, child in pivot_pairs}
    pivot_separation_context = {}
    pivot_separation_findings = []
    depsgraph = bpy.context.evaluated_depsgraph_get()
    actions = json.loads(rig["actions"])
    animation = rig.animation_data_create()

    for action_label, action_name in sorted(actions.items()):
        # Every action is an independent clip. Clear sparse channels before
        # evaluating it so a prior clip cannot leak pose state into this one.
        animation.action = None
        for pose_bone in rig.pose.bones:
            pose_bone.matrix_basis = Matrix.Identity(4)
        rig.location = (0.0, 0.0, 0.0)
        rig.rotation_euler = (0.0, 0.0, 0.0)
        bpy.context.view_layer.update()
        action = bpy.data.actions.get(action_name)
        if action is None or action.is_empty:
            action_findings.append({"action": action_label, "error": "missing_or_empty_action"})
            continue
        animation.action = action
        if action.slots:
            animation.action_slot = action.slots[0]
        start, end = [int(round(v)) for v in action.frame_range]
        frames = list(range(start, end + 1))
        action_frames[action_label] = {"start": start, "end": end, "frames_audited": len(frames)}
        previous_pose = None
        for frame in frames:
            scene.frame_set(frame)
            depsgraph.update()
            evaluated = {}
            evaluated_rig = rig.evaluated_get(depsgraph)
            current_pose = {}
            for pose_bone in evaluated_rig.pose.bones:
                point = evaluated_rig.matrix_world @ pose_bone.matrix.translation
                quat = pose_bone.matrix.to_quaternion()
                if not all(math.isfinite(float(v)) for v in (*point, *quat)):
                    continuity_findings.append({"action": action_label, "frame": frame,
                                                "bone": pose_bone.name, "error": "non_finite_transform"})
                current_pose[pose_bone.name] = (point.copy(), quat.copy())
            if action_label in {"Hold Phone", "Carry Box", "Open Parcel", "Open Door",
                                "Kitchen Activity", "Handoff Transaction", "Sit On Sofa", "Lie Down"}:
                hand_points = {}
                for side in ("L", "R"):
                    hand_points[side] = evaluated_rig.matrix_world @ evaluated_rig.pose.bones[
                        f"hand.{side}"
                    ].tail
                if action_label == "Hold Phone":
                    inverse = evaluated_rig.matrix_world.inverted()
                    for side, world_point in hand_points.items():
                        distance, depth = aabb_contact(inverse @ world_point, (0, -.29, 1.08),
                                                       (.108, .022, .18))
                        contact_samples.setdefault(action_label, []).append(
                            {"frame": frame, "part": f"hand.{side}", "distance_m": distance,
                             "penetration_depth_m": depth})
                elif action_label in {"Carry Box", "Open Parcel"}:
                    inverse = evaluated_rig.matrix_world.inverted()
                    for side, world_point in hand_points.items():
                        distance, depth = aabb_contact(inverse @ world_point, (0, -.28, .68),
                                                       (.35, .28, .25))
                        contact_samples.setdefault(action_label, []).append(
                            {"frame": frame, "part": f"hand.{side}", "distance_m": distance,
                             "penetration_depth_m": depth})
                elif action_label == "Open Door":
                    # Match the authored keyframes: reach the handle by frame
                    # 24, then move the door through its opening arc to frame 44.
                    amount = max(0.0, min(1.0, (frame - 24) / 20.0))
                    angle = 1.05 * amount
                    handle_center = Vector((1.55, -.34, 0.0)) + Matrix.Rotation(angle, 4, "Z").to_3x3() @ Vector((.15, -.065, 1.03))
                    for side, world_point in hand_points.items():
                        distance = float((world_point - handle_center).length)
                        contact_samples.setdefault(action_label, []).append(
                            {"frame": frame, "part": f"hand.{side}", "distance_m": distance,
                             "penetration_depth_m": 0.0})
                elif action_label == "Kitchen Activity":
                    for side, world_point in hand_points.items():
                        local = evaluated_rig.matrix_world.inverted() @ world_point
                        outside_x = max(0.0, abs(local.x) - .75)
                        outside_y = max(0.0, abs(local.y + .47) - .35)
                        vertical = abs(local.z - .80)
                        distance = math.sqrt(outside_x ** 2 + outside_y ** 2 + vertical ** 2)
                        contact_samples.setdefault(action_label, []).append(
                            {"frame": frame, "part": f"hand.{side}", "distance_m": distance,
                             "penetration_depth_m": max(0.0, .80 - local.z) if outside_x == 0 and outside_y == 0 else 0.0})
                elif action_label == "Handoff Transaction":
                    stages = (Matrix.Translation(Vector((0.0, -.48, 0.0))) @ Matrix.Rotation(math.pi, 4, "Z"),
                              Matrix.Translation(Vector((0.0, .48, 0.0))))
                    for stage_index, stage in enumerate(stages):
                        for side, world_point in hand_points.items():
                            staged_point = stage @ world_point
                            distance, depth = aabb_contact(staged_point, (0, 0, .88), (.13, .10, .012))
                            contact_samples.setdefault(action_label, []).append(
                                {"frame": frame, "part": f"actor{stage_index + 1}.hand.{side}",
                                 "distance_m": distance, "penetration_depth_m": depth})
                elif action_label in {"Sit On Sofa", "Lie Down"}:
                    pelvis = evaluated_rig.matrix_world @ evaluated_rig.pose.bones["pelvis"].head
                    outside_x = max(0.0, abs(pelvis.x) - 1.15)
                    outside_y = max(0.0, .015 - pelvis.y, pelvis.y - 1.065)
                    distance = math.sqrt(outside_x ** 2 + outside_y ** 2 + (pelvis.z - .61) ** 2)
                    contact_samples.setdefault(action_label, []).append(
                        {"frame": frame, "part": "pelvis", "distance_m": distance,
                         "penetration_depth_m": max(0.0, .61 - pelvis.z) if outside_x == 0 and outside_y == 0 else 0.0})
            # Measure whether each IK chain actually reaches its authored
            # hand/foot control. A named IK constraint can exist and still
            # leave a large residual when the target is outside chain reach.
            for kind, tip_bone, target_bone in (
                ("hand", "forearm", "hand_ik"), ("foot", "shin", "foot_ik")
            ):
                for side in ("L", "R"):
                    effector = evaluated_rig.matrix_world @ evaluated_rig.pose.bones[
                        f"{tip_bone}.{side}"
                    ].tail
                    target = evaluated_rig.matrix_world @ evaluated_rig.pose.bones[
                        f"{target_bone}.{side}"
                    ].head
                    residual = float((effector - target).length)
                    key = f"{kind}.{side}"
                    if residual > ik_target_max.get(key, -1.0):
                        ik_target_max[key] = residual
                        ik_target_max_context[key] = {
                            "action": action_label, "frame": frame,
                            "effector_world_m": [float(v) for v in effector],
                            "target_world_m": [float(v) for v in target],
                        }
                    if residual > 0.010:
                        ik_target_findings.append({
                            "control": key, "action": action_label, "frame": frame,
                            "residual_m": residual, "tolerance_m": 0.010,
                        })
            for parent_name, child_name in pivot_pairs:
                parent_bone = evaluated_rig.pose.bones[parent_name]
                child_bone = evaluated_rig.pose.bones[child_name]
                parent_tail = evaluated_rig.matrix_world @ parent_bone.tail
                child_head = evaluated_rig.matrix_world @ child_bone.head
                separation = float((parent_tail - child_head).length)
                key = f"{parent_name}->{child_name}"
                if separation > pivot_separation_max[key]:
                    pivot_separation_max[key] = separation
                    pivot_separation_context[key] = {"action": action_label, "frame": frame}
                if separation > .0015:
                    pivot_separation_findings.append({"parent": parent_name, "child": child_name,
                        "action": action_label, "frame": frame,
                        "separation_m": separation, "tolerance_m": .0015})
            if previous_pose is not None:
                for bone_name, (point, quat) in current_pose.items():
                    old_point, old_quat = previous_pose[bone_name]
                    step = float((point - old_point).length)
                    angle_rad = float(old_quat.rotation_difference(quat).angle)
                    angle = math.degrees(min(angle_rad, 2 * math.pi - angle_rad))
                    max_bone_step = max(max_bone_step, step)
                    max_bone_rotation_step_deg = max(max_bone_rotation_step_deg, angle)
                    if step >= max_bone_step:
                        max_bone_step_context = {"action": action_label, "frame": frame,
                                                 "bone": bone_name}
                    if angle >= max_bone_rotation_step_deg:
                        max_bone_rotation_step_context = {"action": action_label, "frame": frame,
                                                          "bone": bone_name}
                    if step > MAX_BONE_TRANSLATION_STEP_M_PER_FRAME or angle > MAX_BONE_ROTATION_STEP_DEG_PER_FRAME:
                        continuity_findings.append({"action": action_label, "frame": frame,
                            "bone": bone_name, "translation_step_m": step,
                            "rotation_step_deg": angle, "error": "large_per_frame_pose_jump"})
            previous_pose = current_pose
            for name, obj in objects.items():
                if any(fragment in name for fragment in ("torso capsule", "pelvis joint", "neck", "head volume", "hair cap", "short hair cap", "helmet shell", "helmet brim", "ponytail", "ear", "side hair", "shoulder joint", "upper arm", "short sleeve", "elbow", "forearm", "palm", "finger", "thumb", "thigh", "knee", "shin", "foot", "shoe", "sandal sole", "sandal strap", "sandal foot", "eye white", "pupil", "nose bridge", "mouth line", "brow", "collar seam", "pocket", "placket", "hem stitch", "apron", "reflective strip", "crossbody strap")):
                    evaluated[name] = evaluated_geometry(obj, depsgraph)
            for left, right, label in pair_definitions(display, objects):
                a = evaluated.get(left)
                b = evaluated.get(right)
                if a is None or b is None:
                    connection_missing.add(label)
                    continue
                # AABB overlap alone hid real gaps in the previous validator.
                # Confirm triangle-surface intersection, otherwise measure the
                # nearest surface distance even when broad-phase boxes overlap.
                if a["tree"].overlap(b["tree"]):
                    gap = 0.0
                    nearest_points = None
                    relation = "SURFACE_INTERSECTION"
                    if geometry[left]["boundary_edges"] == 0 and geometry[right]["boundary_edges"] == 0:
                        penetration = sampled_intersection_depth(a, b)
                        if penetration > penetration_max.get(label, -1.0):
                            penetration_max[label] = penetration
                            penetration_max_context[label] = {"action": action_label, "frame": frame}
                else:
                    gap, nearest_points = nearest_surface_distance(a, b)
                    relation = "SEPARATED"
                    if (gap <= .025 and geometry[left]["boundary_edges"] == 0
                            and geometry[right]["boundary_edges"] == 0):
                        margin = containment_margin(a, b)
                        if margin is None:
                            margin = containment_margin(b, a)
                        if margin is not None:
                            relation = "CONTAINED_OVERLAP"
                            containment_max[label] = max(containment_max.get(label, 0.0), margin)
                            gap = 0.0
                            nearest_points = None
                            if margin > .015:
                                containment_findings.append({"connection": label,
                                    "overlap_margin_m": margin, "limit_m": .015,
                                    "action": action_label, "frame": frame})
                if gap > connection_max.get(label, -1.0):
                    connection_max[label] = gap
                    connection_max_context[label] = {"action": action_label, "frame": frame,
                        "nearest_surface_points_world_m": nearest_points,
                        "relation_at_maximum": relation}

    # Expression labels must resolve to different control poses, not merely
    # exist as named actions. This remains a technical distinction check; the
    # visual sheet is still required for aesthetic approval.
    expression_labels = ["Expression Neutral", "Expression Happy", "Expression Confused",
                         "Expression Surprised", "Expression Annoyed", "Expression Embarrassed",
                         "Expression Proud", "Expression Suspicious"]
    expression_signatures = {}
    signature_bones = ["head_ctrl", "brow.L", "brow.R", "gaze.L", "gaze.R",
                       "pupil.L", "pupil.R", "mouth", "spine", "hand_ik.L", "hand_ik.R"]
    for label in expression_labels:
        action = bpy.data.actions.get(actions.get(label, ""))
        if not action:
            continue
        animation.action = action
        if action.slots:
            animation.action_slot = action.slots[0]
        scene.frame_set(int(round(action.frame_range[0])))
        depsgraph.update()
        evaluated_rig = rig.evaluated_get(depsgraph)
        signature = []
        for bone_name in signature_bones:
            pose_bone = evaluated_rig.pose.bones[bone_name]
            signature.extend(float(x) for x in pose_bone.matrix.translation)
            signature.extend(float(x) for x in pose_bone.matrix.to_quaternion())
            signature.extend(float(x) for x in pose_bone.scale)
        expression_signatures[label] = signature
    expression_distances = {}
    labels_present = sorted(expression_signatures)
    for index, left in enumerate(labels_present):
        for right in labels_present[index + 1:]:
            distance = math.sqrt(sum((a - b) ** 2 for a, b in zip(expression_signatures[left], expression_signatures[right])))
            expression_distances[f"{left} <> {right}"] = distance

    foot_objects = {}
    for side in ("L", "R"):
        foot_name = f"sandal sole {side}" if f"sandal sole {side}" in objects else f"shoe {side}"
        if foot_name in objects:
            foot_objects[side] = objects[foot_name]
    def foot_geometry(frame, action_name):
        action = bpy.data.actions.get(actions.get(action_name, ""))
        animation.action = action
        if action and action.slots:
            animation.action_slot = action.slots[0]
        scene.frame_set(frame)
        depsgraph.update()
        samples = {}
        for side, obj in foot_objects.items():
            evaluated = obj.evaluated_get(depsgraph)
            mesh = evaluated.to_mesh()
            try:
                points = [evaluated.matrix_world @ v.co for v in mesh.vertices]
            finally:
                evaluated.to_mesh_clear()
            if points:
                samples[side] = {"min_z": min(p.z for p in points),
                                 "center_xy": (sum(p.x for p in points) / len(points),
                                               sum(p.y for p in points) / len(points))}
        return samples

    stand_samples = foot_geometry(1, "Idle Stand")
    floor_contact = {side: {"clearance_m": value["min_z"],
                            "within_ground_tolerance": -.003 <= value["min_z"] <= .015}
                     for side, value in stand_samples.items()}
    walk_contact = {side: {"contact_frames": 0, "max_horizontal_sliding_m_per_frame": 0.0,
                           "previous_center": None, "previous_frame": None, "per_frame_samples": []}
                    for side in foot_objects}
    for frame in range(1, 26):
        samples = foot_geometry(frame, "Walk Cycle")
        for side, value in samples.items():
            state = walk_contact[side]
            state["per_frame_samples"].append({"frame": frame, "clearance_m": value["min_z"],
                                               "center_xy_m": value["center_xy"]})
            if value["min_z"] <= .01:
                state["contact_frames"] += 1
                if state["previous_center"] is not None:
                    dx = value["center_xy"][0] - state["previous_center"][0]
                    dy = value["center_xy"][1] - state["previous_center"][1]
                    delta = math.hypot(dx, dy) / max(1, frame - state["previous_frame"])
                    state["max_horizontal_sliding_m_per_frame"] = max(state["max_horizontal_sliding_m_per_frame"], delta)
                state["previous_center"] = value["center_xy"]
                state["previous_frame"] = frame
            else:
                state["previous_center"] = None
                state["previous_frame"] = None
    for state in walk_contact.values():
        state.pop("previous_center", None)
        state.pop("previous_frame", None)

    max_gap = max(connection_max.values(), default=0.0)
    contact_limits = {"Hold Phone": .050, "Carry Box": .045, "Open Parcel": .045,
                      "Open Door": .110, "Kitchen Activity": .100,
                      "Handoff Transaction": .060, "Sit On Sofa": .100, "Lie Down": .100}
    interaction_contacts = {}
    contact_findings = []
    for label, tolerance in contact_limits.items():
        observations = contact_samples.get(label, [])
        minimum = min((item["distance_m"] for item in observations), default=float("inf"))
        penetration = max((item["penetration_depth_m"] for item in observations), default=0.0)
        within = [item for item in observations if item["distance_m"] <= tolerance]
        result = {"status": "PASS" if within else "FAIL", "sample_count": len(observations),
                  "contact_sample_count": len(within), "minimum_distance_m": minimum,
                  "contact_tolerance_m": tolerance, "maximum_penetration_depth_m": penetration,
                  "closest_context": min(observations, key=lambda item: item["distance_m"]) if observations else None}
        if penetration > .080:
            result["status"] = "FAIL"
            result["penetration_limit_m"] = .080
        if result["status"] != "PASS":
            contact_findings.append({"action": label, **result})
        interaction_contacts[label] = result
    interaction_contact_status = "PASS" if not contact_findings else "FAIL"
    # Joint surfaces must remain effectively closed through motion. A small
    # allowance is kept for raised hair/accessory and garment detail shells.
    joint_tolerances = {name: connection_tolerance(name) for name in connection_max}
    gap_findings = [{"connection": name, "max_surface_gap_m": value,
                     "tolerance_m": joint_tolerances[name],
                     **connection_max_context.get(name, {})}
                    for name, value in sorted(connection_max.items())
                    if value > joint_tolerances[name]]
    penetration_findings = [{"connection": name, "sampled_overlap_depth_m": value,
                             "tolerance_m": penetration_tolerance(name),
                             **penetration_max_context.get(name, {})}
                            for name, value in sorted(penetration_max.items())
                            if value > penetration_tolerance(name)]
    mesh_findings = [{"object": name, **check} for name, check in geometry.items()
                     if check["degenerate_faces"]
                     or check["connected_components"] != 1
                     or check["boundary_edges"] != (40 if ("hair cap" in name or "helmet shell" in name) else 0)
                     or check["nonmanifold_edges"] != (40 if ("hair cap" in name or "helmet shell" in name) else 0)
                     or check["wire_edges"]
                     or check["normal_inverted_faces"]
                     or (check["signed_volume"] is not None and check["signed_volume"] < 0)]
    rig_integrity = audit_rig(rig, list(objects.values()))
    required_action_labels = {
        "Idle Stand", "Walk Cycle", "Sit On Sofa", "Lie Down", "Hold Phone", "Carry Box",
        "Open Parcel", "Open Door", "Kitchen Activity", "Handoff Transaction", "Look Left", "Look Right",
        "Expression Neutral", "Expression Happy", "Expression Confused", "Expression Surprised",
        "Expression Annoyed", "Expression Embarrassed", "Expression Proud", "Expression Suspicious", "Blink",
    }
    missing_actions = sorted(required_action_labels - set(action_frames))
    return {
        "role": role,
        "mesh_object_count": len(objects),
        "mesh_geometry": geometry,
        "mesh_integrity_findings": mesh_findings,
        "required_components": sorted(required_components),
        "missing_required_components": missing_required_components,
        "fused_shoulder_garment": {
            "status": fused_shoulder_status,
            "object": fused_garment.name if fused_garment else None,
            "connected_components": geometry.get("torso capsule", {}).get("connected_components"),
            "declared_source_components": sorted(fused_components),
            "missing_source_components": missing_fused_components,
            "strategy": fused_garment.get("joint_surface_strategy") if fused_garment else None,
        },
        "fused_knee_limbs": {
            "status": fused_knee_status,
            "by_side": fused_knee_by_side,
        },
        "fused_elbow_limbs": {
            "status": fused_elbow_status,
            "by_side": fused_elbow_by_side,
        },
        "missing_connection_components": sorted(connection_missing),
        "joint_connections": connection_max,
        "joint_connection_max_context": connection_max_context,
        "joint_connection_tolerances_m": joint_tolerances,
        "joint_gap_findings": gap_findings,
        "ik_target_residuals_m": ik_target_max,
        "ik_target_max_context": ik_target_max_context,
        "ik_target_findings": ik_target_findings,
        "contained_joint_overlap_margin_m": containment_max,
        "excessive_penetration_findings": containment_findings,
        "sampled_intersection_penetration_depth_m": penetration_max,
        "sampled_intersection_penetration_context": penetration_max_context,
        "sampled_intersection_penetration_findings": penetration_findings,
        "max_joint_surface_gap_m": max_gap,
        "actions": action_frames,
        "action_findings": action_findings,
        "missing_required_actions": missing_actions,
        "rig_integrity": rig_integrity,
        "rigging_limits": {
            "rotation_limit_constraint_count": rig_integrity["rotation_limit_constraints"],
            "rotation_limits_present": rig_integrity["rotation_limit_constraints"] > 0,
            "ik_fk_switch_present": rig_integrity["ik_fk_switch_present"],
            "ik_fk_switch_property": rig_integrity["ik_fk_switch_property"],
            "mesh_weighting": rig_integrity["weight_distribution"],
        },
        "temporal_continuity": {
            "max_bone_translation_m_per_frame": max_bone_step,
            "max_bone_translation_context": max_bone_step_context,
            "max_bone_rotation_deg_per_frame": max_bone_rotation_step_deg,
            "max_bone_rotation_context": max_bone_rotation_step_context,
            "limits": {
                "translation_m_per_frame": MAX_BONE_TRANSLATION_STEP_M_PER_FRAME,
                "rotation_deg_per_frame": MAX_BONE_ROTATION_STEP_DEG_PER_FRAME,
            },
            "findings": continuity_findings,
        },
        "animated_joint_pivots": {
            "max_separation_m": pivot_separation_max,
            "max_separation_context": pivot_separation_context,
            "findings": pivot_separation_findings,
            "tolerance_m": .0015,
        },
        "expression_pose_distinctness": {
            "required_states": expression_labels, "states_audited": sorted(expression_signatures),
            "pairwise_control_distances": expression_distances,
            "distinct_state_count": len({tuple(round(x, 6) for x in value) for value in expression_signatures.values()}),
        },
        "floor_and_walk_contact": {
            "stand_feet": floor_contact, "walk_feet": walk_contact,
            "limits": {"stand_clearance_range_m": [-.003, .015], "walk_contact_clearance_m": .01,
                       "walk_slide_limit_m_per_frame": .005},
        },
        "interaction_contacts": {
            "status": interaction_contact_status,
            "method": "per-frame hand/pelvis contact proxy distances to phone, parcel, door handle, counter, payment card and sofa fixture boxes",
            "actions": interaction_contacts,
            "findings": contact_findings,
        },
        "frames_audited": sum(item["frames_audited"] for item in action_frames.values()),
        "geometry_status": "PASS" if fused_shoulder_status == "PASS" and fused_knee_status == "PASS" and fused_elbow_status == "PASS" and not mesh_findings and not gap_findings and not containment_findings and not penetration_findings and not connection_missing
            and not missing_required_components and not pivot_separation_findings
            and rig_integrity["status"] == "PASS" else "FAIL",
        "animation_status": "PASS" if (interaction_contact_status == "PASS" and not action_findings and not missing_actions and not continuity_findings
            and not gap_findings and not containment_findings and not penetration_findings and not connection_missing
            and not ik_target_findings
            and not pivot_separation_findings
            and len(expression_signatures) == len(expression_labels)
            and len({tuple(round(x, 6) for x in value) for value in expression_signatures.values()}) == len(expression_labels)
            and all(v["within_ground_tolerance"] for v in floor_contact.values())
            and all(v["contact_frames"] > 0 and v["max_horizontal_sliding_m_per_frame"] <= .005 for v in walk_contact.values())) else "FAIL",
    }


def main():
    out, selected = args()
    bpy.ops.wm.open_mainfile(filepath=str(out / "stickman_master.blend"))
    scene = bpy.context.scene
    report = {
        "schema_version": "1.0", "rig_family": "ACAKADUL_EP002_STICKMAN_MASTER_01",
        "blender_version": bpy.app.version_string, "method": "evaluated mesh surface/AABB connection audit at every integer frame of each action",
        "roles": [],
    }
    for role in selected:
        collection = next(c for c in bpy.data.collections if c.name.startswith("CHAR | ") and role.replace("_", " ").title() in c.name)
        rig = next(o for o in collection.objects if o.type == "ARMATURE")
        result = audit_role(collection, rig, role, scene)
        report["roles"].append(result)
        print(f"CHARACTER_AUDIT role={role} geometry={result['geometry_status']} animation={result['animation_status']} frames={result['frames_audited']} max_gap_m={result['max_joint_surface_gap_m']:.6f} mesh_findings={len(result['mesh_integrity_findings'])} gap_findings={len(result['joint_gap_findings'])}")
    report["technical_status"] = "PASS" if all(x["geometry_status"] == "PASS" and x["animation_status"] == "PASS" for x in report["roles"]) else "FAIL"
    path = out / "character-pack-audit.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"CHARACTER_PACK_AUDIT status={report['technical_status']} report={path}")
    if report["technical_status"] != "PASS":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
