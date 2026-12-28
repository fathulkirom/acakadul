"""Create stand-alone EP002 character source assets with local MPFB core data.

This script writes character-only .blend and .glb files under ignored
local-assets/created/EP002/characters/. It never opens or edits a production
project, set, shot timeline, or video.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

from bl_ext.blender_org.mpfb.services import HumanService, TargetService

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("EP002_CHAR_OUT", str(ROOT / "local-assets/created/EP002/characters"))).expanduser()
OUT.mkdir(parents=True, exist_ok=True)
REPORT = OUT / "character-pack-report.json"

CAST = {
    "suami": {
        "display": "Suami", "gender": 0.88, "age": 0.56, "weight": 0.57, "muscle": 0.42,
        "skin": (0.105, 0.038, 0.015), "shirt": (0.22, 0.14, 0.075),
        "pants": (0.065, 0.08, 0.085), "outfit_asset": "male_casualsuit01", "hair_asset": "short01", "role_detail": "soft worn cotton shirt",
    },
    "istri": {
        "display": "Istri", "gender": 0.12, "age": 0.50, "weight": 0.51, "muscle": 0.39,
        "skin": (0.14, 0.053, 0.021), "shirt": (0.32, 0.065, 0.085),
        "pants": (0.055, 0.16, 0.13), "outfit_asset": "female_casualsuit02", "hair_asset": "ponytail01", "role_detail": "plain cotton home tee and shorts",
    },
    "kurir": {
        "display": "Kurir", "gender": 0.88, "age": 0.33, "weight": 0.44, "muscle": 0.50,
        "skin": (0.095, 0.033, 0.012), "shirt": (0.025, 0.075, 0.17),
        "pants": (0.045, 0.06, 0.075), "outfit_asset": "male_worksuit01", "hair_asset": "short04", "role_detail": "unbranded delivery uniform",
    },
    "penjaga_warung": {
        "display": "Penjaga Warung", "gender": 0.88, "age": 0.63, "weight": 0.60, "muscle": 0.40,
        "skin": (0.13, 0.048, 0.017), "shirt": (0.035, 0.14, 0.11),
        "pants": (0.085, 0.10, 0.095), "outfit_asset": "male_casualsuit01", "hair_asset": "short02", "role_detail": "plain cotton shirt and apron",
    },
}

BONE_MAP = {
    "mixamorig:Root": "motion_root", "mixamorig:Hips": "root",
    "mixamorig:Spine": "spine", "mixamorig:Spine1": "spine.001",
    "mixamorig:Spine2": "spine.002", "mixamorig:Neck": "neck",
    "mixamorig:Head": "head", "mixamorig:Jaw": "jaw",
    "mixamorig:LeftArm": "upper_arm.L", "mixamorig:LeftForeArm": "forearm.L",
    "mixamorig:LeftHand": "hand.L", "mixamorig:RightArm": "upper_arm.R",
    "mixamorig:RightForeArm": "forearm.R", "mixamorig:RightHand": "hand.R",
    "mixamorig:LeftUpLeg": "thigh.L", "mixamorig:LeftLeg": "shin.L",
    "mixamorig:LeftFoot": "foot.L", "mixamorig:LeftToeBase": "toe.L",
    "mixamorig:RightUpLeg": "thigh.R", "mixamorig:RightLeg": "shin.R",
    "mixamorig:RightFoot": "foot.R", "mixamorig:RightToeBase": "toe.R",
    "mixamorig:LeftEye": "eye.L", "mixamorig:RightEye": "eye.R",
    "mixamorig:LeftHandIndex1": "finger.L.1", "mixamorig:LeftHandMiddle1": "finger.L.2",
    "mixamorig:LeftHandRing1": "finger.L.3", "mixamorig:LeftHandPinky1": "finger.L.4",
    "mixamorig:LeftHandThumb1": "finger.L.5", "mixamorig:RightHandIndex1": "finger.R.1",
    "mixamorig:RightHandMiddle1": "finger.R.2", "mixamorig:RightHandRing1": "finger.R.3",
    "mixamorig:RightHandPinky1": "finger.R.4", "mixamorig:RightHandThumb1": "finger.R.5",
}


def material(name: str, color: tuple[float, float, float], roughness: float, *, skin: bool = False) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    if skin:
        shader.inputs["Subsurface Weight"].default_value = 0.055
        shader.inputs["Subsurface Radius"].default_value = (1.0, 0.48, 0.28)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 185.0 if skin else 220.0
    noise.inputs["Detail"].default_value = 2.0
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.018 if skin else 0.045
    bump.inputs["Distance"].default_value = 0.0012 if skin else 0.0018
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return mat


def add_weighted(obj: bpy.types.Object, rig: bpy.types.Object, bone: str) -> None:
    if obj.type != "MESH":
        obj.parent = rig
        obj.parent_type = "BONE"
        obj.parent_bone = bone
        obj.matrix_parent_inverse = rig.matrix_world.inverted_safe()
        return
    group = obj.vertex_groups.new(name=bone)
    group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    modifier = obj.modifiers.new("Character armature", "ARMATURE")
    modifier.object = rig
    obj.parent = rig
    obj.matrix_parent_inverse = rig.matrix_world.inverted_safe()


def create_surface_shell(body: bpy.types.Object, rig: bpy.types.Object, name: str, mat: bpy.types.Material, predicate, thickness: float = 0.009) -> bpy.types.Object:
    body.data.update()
    selected = [poly for poly in body.data.polygons if predicate(poly.center)]
    if not selected:
        raise RuntimeError(f"No body surface for garment {name}")
    source_ids = sorted({index for poly in selected for index in poly.vertices})
    remap = {source_id: index for index, source_id in enumerate(source_ids)}
    coords = []
    for source_id in source_ids:
        vertex = body.data.vertices[source_id]
        normal = vertex.normal.normalized() if vertex.normal.length else Vector((0, 0, 1))
        coords.append(tuple(vertex.co + normal * 0.008))
    faces = [tuple(remap[index] for index in poly.vertices) for poly in selected]
    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata(coords, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    group_names = {group.index: group.name for group in body.vertex_groups}
    weights: dict[str, list[tuple[int, float]]] = {}
    for new_index, source_id in enumerate(source_ids):
        for assignment in body.data.vertices[source_id].groups:
            bone_name = group_names.get(assignment.group)
            if bone_name:
                weights.setdefault(BONE_MAP.get(bone_name, bone_name), []).append((new_index, assignment.weight))
    for group_name, entries in weights.items():
        group = obj.vertex_groups.new(name=group_name)
        for vertex_id, weight in entries:
            group.add([vertex_id], weight, "REPLACE")
    modifier = obj.modifiers.new("Character armature", "ARMATURE")
    modifier.object = rig
    obj.parent = rig
    obj.matrix_parent_inverse = rig.matrix_world.inverted_safe()
    solid = obj.modifiers.new("Fabric thickness", "SOLIDIFY")
    solid.thickness = thickness
    for poly in mesh.polygons:
        poly.use_smooth = True
    return obj


def weighted_uv_sphere(name: str, location, scale, mat, rig, bone: str) -> bpy.types.Object:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=28, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.data.materials.append(mat)
    for face in obj.data.polygons:
        face.use_smooth = True
    add_weighted(obj, rig, bone)
    return obj


def horizontal_garment(name: str, rings: list[tuple[float, float, float, float]], mat: bpy.types.Material,
                       rig: bpy.types.Object, bone: str, segments: int = 72) -> bpy.types.Object:
    """Smooth tailored tube around the torso or skirt, with a real surface shell."""
    vertices: list[tuple[float, float, float]] = []
    faces: list[tuple[int, ...]] = []
    for z, radius_x, radius_y, center_y in rings:
        for i in range(segments):
            angle = 2 * math.pi * i / segments
            vertices.append((radius_x * math.cos(angle), center_y + radius_y * math.sin(angle), z))
    for ring in range(len(rings) - 1):
        for i in range(segments):
            a = ring * segments + i
            b = ring * segments + (i + 1) % segments
            faces.append((a, b, b + segments, a + segments))
    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for face in mesh.polygons:
        face.use_smooth = True
    add_weighted(obj, rig, bone)
    sub = obj.modifiers.new("Tailored fabric smoothing", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 2
    solid = obj.modifiers.new("Fabric thickness", "SOLIDIFY")
    solid.thickness = 0.008
    return obj


def body_segment_garment(name: str, start: Vector, end: Vector, start_radius: float, end_radius: float,
                         mat: bpy.types.Material, rig: bpy.types.Object, bone: str, segments: int = 40) -> bpy.types.Object:
    axis = (end - start).normalized()
    helper = Vector((0, 1, 0))
    if abs(axis.dot(helper)) > 0.96:
        helper = Vector((1, 0, 0))
    side = axis.cross(helper).normalized()
    depth = axis.cross(side).normalized()
    vertices: list[tuple[float, float, float]] = []
    for center, radius in ((start, start_radius), (start.lerp(end, 0.45), start_radius * 0.96), (end, end_radius)):
        for i in range(segments):
            angle = 2 * math.pi * i / segments
            co = center + radius * (side * math.cos(angle) + depth * math.sin(angle))
            vertices.append(tuple(co))
    faces = []
    for ring in range(2):
        for i in range(segments):
            a = ring * segments + i
            b = ring * segments + (i + 1) % segments
            faces.append((a, b, b + segments, a + segments))
    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for face in mesh.polygons:
        face.use_smooth = True
    add_weighted(obj, rig, bone)
    sub = obj.modifiers.new("Sleeve or trouser smoothing", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 2
    solid = obj.modifiers.new("Fabric thickness", "SOLIDIFY")
    solid.thickness = 0.008
    return obj


def make_tailored_clothes(body: bpy.types.Object, rig: bpy.types.Object, prefix: str, shirt_mat: bpy.types.Material,
                          lower_mat: bpy.types.Material, *, skirt: bool = False) -> list[str]:
    horizontal_garment(prefix + " fitted shirt torso",
                       [(.90, .21, .14, -.025), (.97, .225, .15, -.025), (1.10, .22, .15, -.025),
                        (1.28, .235, .15, -.025), (1.40, .26, .14, -.025), (1.47, .18, .115, -.025),
                        (1.50, .115, .085, -.025)], shirt_mat, rig, "spine")
    for side in ("L", "R"):
        upper = rig.data.bones.get("upper_arm." + side)
        if upper:
            shoulder = Vector(upper.head_local)
            elbow = Vector(upper.head_local).lerp(Vector(upper.tail_local), .58)
            body_segment_garment(prefix + " short sleeve " + side, shoulder, elbow, .078, .064,
                                 shirt_mat, rig, "upper_arm." + side)
        if not skirt:
            thigh = rig.data.bones.get("thigh." + side)
            shin = rig.data.bones.get("shin." + side)
            if thigh and shin:
                hip, knee, ankle = Vector(thigh.head_local), Vector(thigh.tail_local), Vector(shin.tail_local)
                thigh_axis, shin_axis = (knee - hip).normalized(), (ankle - knee).normalized()
                body_segment_garment(prefix + " trousers " + side, hip, knee + thigh_axis * .04,
                                     .125, .105, lower_mat, rig, "thigh." + side)
                body_segment_garment(prefix + " trouser lower " + side, knee - shin_axis * .04, ankle,
                                     .102, .080, lower_mat, rig, "shin." + side)
    if skirt:
        horizontal_garment(prefix + " flowing house dress skirt",
                           [(1.00, .205, .115, 0), (.87, .235, .135, 0), (.69, .30, .17, 0), (.48, .37, .205, 0)],
                           lower_mat, rig, "root")
    return [shirt_mat.name, lower_mat.name]


def make_face(rig: bpy.types.Object, prefix: str, skin: tuple[float, float, float]) -> list[str]:
    ivory = material(prefix + " eye whites", (0.66, 0.55, 0.42), 0.24)
    iris = material(prefix + " dark brown irises", (0.105, 0.043, 0.019), 0.24)
    pupil = material(prefix + " pupils", (0.012, 0.008, 0.006), 0.18)
    brow = material(prefix + " brows", (0.035, 0.018, 0.010), 0.56)
    # MPFB's native head mesh supplies eyelids, nose, lips, ears and facial morphs.
    for sign, side in ((-1, "L"), (1, "R")):
        x = sign * 0.035
        weighted_uv_sphere(prefix + " sclera " + side, (x, -0.197, 1.771), (0.011, 0.006, 0.0055), ivory, rig, f"eye.{side}")
        weighted_uv_sphere(prefix + " iris " + side, (x, -0.202, 1.771), (0.0048, 0.0025, 0.0048), iris, rig, f"eye.{side}")
        weighted_uv_sphere(prefix + " pupil " + side, (x, -0.204, 1.771), (0.0022, 0.0015, 0.0025), pupil, rig, f"eye.{side}")
        curve = bpy.data.curves.new(prefix + " brow " + side, "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.0045
        curve.bevel_resolution = 4
        line = curve.splines.new("BEZIER")
        line.bezier_points.add(2)
        for point, co in zip(line.bezier_points, ((sign*.064, -.195, 1.800), (sign*.038, -.204, 1.807), (sign*.012, -.195, 1.800))):
            point.co = co
            point.handle_left_type = "AUTO"
            point.handle_right_type = "AUTO"
        obj = bpy.data.objects.new(prefix + " brow " + side, curve)
        bpy.context.collection.objects.link(obj)
        curve.materials.append(brow)
        obj.parent = rig
        obj.matrix_parent_inverse = rig.matrix_world.inverted_safe()
        obj.parent_type = "BONE"
        obj.parent_bone = f"brow.{side}"
    return [ivory.name, iris.name, pupil.name, brow.name]


def make_hair(body: bpy.types.Object, rig: bpy.types.Object, prefix: str, style: str) -> str:
    hair = material(prefix + " natural black hair", (0.025, 0.013, 0.009), 0.48)
    # Build a clean scalp cap instead of copying helper-hair faces out of the
    # base mesh, which can contain thin disconnected strands.
    vertices: list[tuple[float, float, float]] = [(0.0, -0.065, 1.91)]
    faces: list[tuple[int, ...]] = []
    segments, rings = 64, 14
    center_z, radius_x, radius_y, radius_z = 1.76, 0.13, 0.15, 0.15
    for ring in range(1, rings + 1):
        theta = 1.42 * ring / rings
        for segment in range(segments):
            phi = 2 * math.pi * segment / segments
            vertices.append((radius_x * math.sin(theta) * math.cos(phi),
                             -0.065 + radius_y * math.sin(theta) * math.sin(phi),
                             center_z + radius_z * math.cos(theta)))
    for segment in range(segments):
        faces.append((0, 1 + segment, 1 + (segment + 1) % segments))
    for ring in range(rings - 1):
        base_a, base_b = 1 + ring * segments, 1 + (ring + 1) * segments
        for segment in range(segments):
            nxt = (segment + 1) % segments
            faces.append((base_a + segment, base_b + segment, base_b + nxt, base_a + nxt))
    mesh = bpy.data.meshes.new(prefix + " fitted hair cap mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(hair)
    mesh.update()
    cap = bpy.data.objects.new(prefix + " fitted hair cap", mesh)
    bpy.context.collection.objects.link(cap)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    add_weighted(cap, rig, "head")
    cap.modifiers.new("Soft hairline thickness", "SOLIDIFY").thickness = 0.006
    smooth = cap.modifiers.new("Scalp cap smoothing", "SUBSURF")
    smooth.levels, smooth.render_levels = 1, 2
    if style == "tied":
        weighted_uv_sphere(prefix + " tied hair bundle", (0, 0.090, 1.755), (0.055, 0.068, 0.060), hair, rig, "head")
        weighted_uv_sphere(prefix + " hair tie", (0, 0.140, 1.755), (0.014, 0.013, 0.016), material(prefix + " hair tie material", (0.10, 0.035, 0.022), 0.6), rig, "head")
    return hair.name


def make_shirt_details(body: bpy.types.Object, rig: bpy.types.Object, prefix: str, color: tuple[float, float, float], *, apron: bool = False, label: str | None = None) -> None:
    detail = material(prefix + " darker cloth details", tuple(channel * 0.68 for channel in color), 0.72)
    button = material(prefix + " shirt buttons", (0.64, 0.53, 0.37), 0.4)
    for index, z in enumerate((1.34, 1.26, 1.18), 1):
        weighted_uv_sphere(prefix + f" shirt button {index}", (0.0, -0.218, z), (0.004, 0.0025, 0.004), button, rig, "spine")
    # Subtle pocket flap follows the front chest plane with softened edges.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.12, -0.214, 1.305))
    pocket = bpy.context.object
    pocket.name = prefix + " shirt pocket flap"
    pocket.dimensions = (0.075, 0.010, 0.035)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    pocket.data.materials.append(detail)
    bevel = pocket.modifiers.new("Rounded pocket edge", "BEVEL")
    bevel.width, bevel.segments = 0.007, 3
    pocket.modifiers.new("Pocket weighted normals", "WEIGHTED_NORMAL")
    add_weighted(pocket, rig, "spine")
    if apron:
        apron_mat = material(prefix + " apron", (0.30, 0.16, 0.075), 0.78)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.225, 0.96))
        apron_obj = bpy.context.object
        apron_obj.name = prefix + " tailored apron front"
        apron_obj.dimensions = (0.30, 0.018, 0.43)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        apron_obj.data.materials.append(apron_mat)
        bevel = apron_obj.modifiers.new("Soft apron corners", "BEVEL")
        bevel.width, bevel.segments = 0.022, 3
        add_weighted(apron_obj, rig, "root")
    if label:
        # A generic unbranded fabric patch, no third-party logos or marks.
        patch = material(prefix + " uniform patch", (0.82, 0.83, 0.79), 0.7)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.125, -0.221, 1.31))
        badge = bpy.context.object
        badge.name = prefix + " generic courier patch"
        badge.dimensions = (0.11, 0.008, 0.055)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        badge.data.materials.append(patch)
        bevel = badge.modifiers.new("Rounded patch edge", "BEVEL")
        bevel.width, bevel.segments = 0.008, 3
        add_weighted(badge, rig, "spine")
        text_curve = bpy.data.curves.new(prefix + " patch text", "FONT")
        text_curve.body = label
        text_curve.size = 0.019
        text_curve.extrude = 0.0003
        text_curve.materials.append(detail)
        text_obj = bpy.data.objects.new(prefix + " patch letters", text_curve)
        bpy.context.collection.objects.link(text_obj)
        text_obj.location = (-0.163, -0.231, 1.305)
        text_obj.rotation_euler = (math.radians(90), 0, 0)
        text_obj.parent = rig
        text_obj.matrix_parent_inverse = rig.matrix_world.inverted_safe()


def make_skirt(body: bpy.types.Object, rig: bpy.types.Object, prefix: str, cloth: bpy.types.Material) -> None:
    horizontal_garment(prefix + " flowing skirt",
                       [(1.02, .18, .105, 0), (.92, .21, .125, 0), (.76, .27, .16, 0), (.52, .34, .195, 0), (.43, .35, .20, 0)],
                       cloth, rig, "root")


def make_sandals(rig: bpy.types.Object, prefix: str) -> list[str]:
    sole_mat = material(prefix + " sandal sole", (0.16, 0.10, 0.065), 0.82)
    strap_mat = material(prefix + " sandal slide bands", (0.095, 0.055, 0.032), 0.6)
    for side in ("L", "R"):
        foot = rig.data.bones.get(f"foot.{side}")
        x = foot.head_local.x if foot else (0.12 if side == "L" else -0.12)
        y = (foot.head_local.y + foot.tail_local.y) * 0.5 if foot else -0.02
        weighted_uv_sphere(prefix + " sandal sole " + side, (x, y, 0.034), (0.078, 0.145, 0.022), sole_mat, rig, f"foot.{side}")
        weighted_uv_sphere(prefix + " sandal slide band " + side, (x, y, 0.084), (0.072, 0.047, 0.025), strap_mat, rig, f"foot.{side}")
    return [sole_mat.name, strap_mat.name]


def make_work_shoes(rig: bpy.types.Object, prefix: str) -> list[str]:
    upper = material(prefix + " matte work shoe upper", (0.045, 0.052, 0.060), 0.74)
    sole = material(prefix + " work shoe rubber sole", (0.018, 0.021, 0.024), 0.89)
    for side in ("L", "R"):
        foot = rig.data.bones.get(f"foot.{side}")
        x = foot.head_local.x if foot else (0.12 if side == "L" else -0.12)
        y = (foot.head_local.y + foot.tail_local.y) * 0.5 if foot else -0.02
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 0.027))
        outsole = bpy.context.object
        outsole.name = prefix + " work shoe rubber sole " + side
        outsole.dimensions = (0.155, 0.280, 0.045)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        outsole.data.materials.append(sole)
        bevel = outsole.modifiers.new("Rounded rubber outsole", "BEVEL")
        bevel.width, bevel.segments = 0.022, 4
        outsole.modifiers.new("Sole weighted normals", "WEIGHTED_NORMAL")
        add_weighted(outsole, rig, f"foot.{side}")
        weighted_uv_sphere(prefix + " work shoe upper " + side, (x, y - 0.006, 0.090),
                           (0.076, 0.137, 0.066), upper, rig, f"foot.{side}")
    return [upper.name, sole.name]


def make_story_apron(rig: bpy.types.Object, prefix: str) -> str:
    apron_mat = material(prefix + " plain shop apron", (0.20, 0.095, 0.035), 0.86)
    apron_vertices = []
    apron_faces = []
    rows = ((1.27, 0.125), (1.18, 0.145), (0.78, 0.175))
    columns = 16
    for z, half_width in rows:
        for column in range(columns + 1):
            u = column / columns * 2.0 - 1.0
            x = half_width * u
            y = -0.218 + 0.027 * abs(u) ** 2
            apron_vertices.append((x, y, z))
    for row in range(len(rows) - 1):
        for column in range(columns):
            a = row * (columns + 1) + column
            apron_faces.append((a, a + 1, a + columns + 2, a + columns + 1))
    apron_mesh = bpy.data.meshes.new(prefix + " softly curved apron mesh")
    apron_mesh.from_pydata(apron_vertices, [], apron_faces)
    apron_mesh.materials.append(apron_mat)
    apron_mesh.update()
    apron = bpy.data.objects.new(prefix + " softly curved apron bib", apron_mesh)
    bpy.context.collection.objects.link(apron)
    apron.modifiers.new("Apron cloth thickness", "SOLIDIFY").thickness = 0.009
    bevel = apron.modifiers.new("Rounded cloth hem", "BEVEL")
    bevel.width, bevel.segments = 0.012, 3
    apron.modifiers.new("Apron weighted normals", "WEIGHTED_NORMAL")
    add_weighted(apron, rig, "spine")

    strap_mat = material(prefix + " apron shoulder straps", (0.16, 0.073, 0.028), 0.83)
    for side, sign in (("L", -1.0), ("R", 1.0)):
        strap_mesh = bpy.data.meshes.new(prefix + " apron strap " + side + " mesh")
        strap_mesh.from_pydata(
            [(sign * 0.105, -0.205, 1.235), (sign * 0.145, -0.195, 1.245),
             (sign * 0.085, -0.166, 1.385), (sign * 0.050, -0.171, 1.385)],
            [], [(0, 1, 2, 3)],
        )
        strap_mesh.materials.append(strap_mat)
        strap = bpy.data.objects.new(prefix + " apron shoulder strap " + side, strap_mesh)
        bpy.context.collection.objects.link(strap)
        strap.modifiers.new("Strap cloth thickness", "SOLIDIFY").thickness = 0.007
        strap.modifiers.new("Strap soft edge", "BEVEL").width = 0.006
        add_weighted(strap, rig, "spine")

    pocket = material(prefix + " apron pocket", (0.12, 0.052, 0.022), 0.88)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.229, 1.08))
    pocket_obj = bpy.context.object
    pocket_obj.name = prefix + " apron pocket"
    pocket_obj.dimensions = (0.15, 0.009, 0.105)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    pocket_obj.data.materials.append(pocket)
    pocket_obj.modifiers.new("Pocket rounded edge", "BEVEL").width = 0.012
    add_weighted(pocket_obj, rig, "spine")
    return [apron_mat.name, strap_mat.name, pocket.name]


def make_courier_patch(rig: bpy.types.Object, prefix: str) -> str:
    patch_mat = material(prefix + " generic delivery patch", (0.78, 0.78, 0.72), 0.86)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.15, -0.215, 1.31))
    patch = bpy.context.object
    patch.name = prefix + " unbranded courier patch"
    patch.dimensions = (0.11, 0.009, 0.055)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    patch.data.materials.append(patch_mat)
    patch.modifiers.new("Patch soft edge", "BEVEL").width = 0.008
    add_weighted(patch, rig, "spine")
    return patch_mat.name


def create_actions(rig: bpy.types.Object, prefix: str) -> list[str]:
    clips = {
        "Walk Cycle": [(1, {"thigh.L": (.28, 0, 0), "thigh.R": (-.28, 0, 0), "upper_arm.L": (-.19, 0, 0), "upper_arm.R": (.19, 0, 0)}),
                        (13, {"thigh.L": (-.28, 0, 0), "thigh.R": (.28, 0, 0), "upper_arm.L": (.19, 0, 0), "upper_arm.R": (-.19, 0, 0)}),
                        (25, {"thigh.L": (.28, 0, 0), "thigh.R": (-.28, 0, 0), "upper_arm.L": (-.19, 0, 0), "upper_arm.R": (.19, 0, 0)})],
        "Sit Down": [(1, {}), (12, {"spine": (.10, 0, 0), "thigh.L": (.75, 0, 0), "thigh.R": (.75, 0, 0), "shin.L": (-.96, 0, 0), "shin.R": (-.96, 0, 0)})],
        "Stand Up": [(1, {"spine": (.10, 0, 0), "thigh.L": (.75, 0, 0), "thigh.R": (.75, 0, 0), "shin.L": (-.96, 0, 0), "shin.R": (-.96, 0, 0)}), (16, {})],
        "Lie Down": [(1, {"motion_root": (0, 0, 0)}), (10, {"motion_root": (0, math.radians(72), 0), "thigh.L": (.30, 0, 0), "thigh.R": (.30, 0, 0)}), (20, {"motion_root": (0, math.radians(90), 0)})],
        "Hold Phone": [(1, {}), (10, {"upper_arm.R": (1.257, -1.506, 1.839), "forearm.R": (-.486, -2.287, -1.868), "hand.R": (-.659, .546, -.755), "finger.R.1": (-.28, 0, 0), "finger.R.2": (-.24, 0, 0), "finger.R.3": (-.24, 0, 0), "finger.R.4": (-.20, 0, 0), "finger.R.5": (.16, 0, 0), "head": (.05, 0, 0)})],
        "Pick Up Carry": [(1, {}), (9, {"spine": (.28, 0, 0), "thigh.L": (.17, 0, 0), "thigh.R": (.17, 0, 0)}), (18, {"spine": (-.08, 0, 0), "upper_arm.L": (-.52, 0, .12), "upper_arm.R": (-.52, 0, -.12), "forearm.L": (-.52, 0, 0), "forearm.R": (-.52, 0, 0)})],
        "Open Door": [(1, {}), (12, {"upper_arm.R": (-.62, 0, -.50), "forearm.R": (-.40, 0, 0), "spine": (-.05, 0, 0)})],
        "Handoff Transaction": [(1, {}), (12, {"upper_arm.R": (-.35, 0, -.58), "forearm.R": (-.23, 0, 0), "upper_arm.L": (-.35, 0, .58), "forearm.L": (-.23, 0, 0)})],
        "Kitchen Activity": [(1, {}), (8, {"upper_arm.R": (-.46, 0, -.18), "forearm.R": (-.52, 0, 0), "upper_arm.L": (-.34, 0, .24), "forearm.L": (-.25, 0, 0)}),
                             (16, {"upper_arm.R": (-.28, 0, -.32), "forearm.R": (-.23, 0, 0), "upper_arm.L": (-.46, 0, .08), "forearm.L": (-.46, 0, 0)})],
        "Surprised Expression": [(1, {}), (6, {"jaw": (-.24, 0, 0), "brow.L": (0, 0, -.16), "brow.R": (0, 0, .16), "eye.L": (-.05, 0, 0), "eye.R": (-.05, 0, 0)}), (12, {})],
        "Concerned Expression": [(1, {}), (6, {"jaw": (.055, 0, 0), "brow.L": (0, 0, .13), "brow.R": (0, 0, -.13), "eye.L": (.035, 0, 0), "eye.R": (.035, 0, 0)}), (12, {})],
        "Secondary Motion": [(1, {}), (6, {"head": (.025, 0, .018), "spine": (-.02, 0, 0)}), (12, {"head": (-.02, 0, -.018), "spine": (.02, 0, 0)}), (18, {})],
    }
    def reset_pose() -> None:
        for pose_bone in rig.pose.bones:
            pose_bone.rotation_mode = "XYZ"
            pose_bone.location = (0.0, 0.0, 0.0)
            pose_bone.rotation_euler = (0.0, 0.0, 0.0)
            pose_bone.scale = (1.0, 1.0, 1.0)

    created = []
    for label, keys in clips.items():
        reset_pose()
        action = bpy.data.actions.new(prefix + " | " + label)
        action.use_fake_user = True
        rig.animation_data_create()
        rig.animation_data.action = action
        for frame, rotations in keys:
            for bone_name, angles in rotations.items():
                bone = rig.pose.bones.get(bone_name)
                if bone is None:
                    continue
                bone.rotation_mode = "XYZ"
                bone.rotation_euler = angles
                bone.keyframe_insert(data_path="rotation_euler", frame=frame, group=bone_name)
        rig.animation_data.action = None
        created.append(action.name)
    reset_pose()
    return created


def add_brow_bones(rig: bpy.types.Object) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    head = rig.data.edit_bones.get("head")
    if head:
        for sign, side in ((-1, "L"), (1, "R")):
            bone = rig.data.edit_bones.new(f"brow.{side}")
            bone.head = (sign * 0.060, -0.19, 1.800)
            bone.tail = (sign * 0.030, -0.19, 1.820)
            bone.parent = head
            bone.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.select_set(False)


def build_character(key: str, spec: dict) -> dict:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    collection = bpy.data.collections.new("CHARACTER | " + spec["display"])
    scene.collection.children.link(collection)
    info = TargetService.get_default_macro_info_dict()
    info["race"] = {"african": 0.0, "asian": 1.0, "caucasian": 0.0}
    info["gender"] = spec["gender"]
    info["age"] = spec["age"]
    info["weight"] = spec["weight"]
    info["muscle"] = spec["muscle"]
    body = HumanService.create_human(
        mask_helpers=True, detailed_helpers=True, extra_vertex_groups=False,
        feet_on_ground=True, scale=0.118, macro_detail_dict=info,
    )
    body.name = spec["display"] + " | MPFB body"
    body.data.name = body.name + " mesh"
    rig = HumanService.add_builtin_rig(body, "mixamo_unity", import_weights=True)
    rig.name = spec["display"] + " | Mixamo compatible armature"
    for bone in rig.data.bones:
        bone.name = BONE_MAP.get(bone.name, bone.name)
    for group in body.vertex_groups:
        group.name = BONE_MAP.get(group.name, group.name)
    add_brow_bones(rig)
    body.parent = rig
    body.matrix_parent_inverse = rig.matrix_world.inverted_safe()
    body.data.materials.clear()
    skin = material(spec["display"] + " skin | warm Indonesian tone", spec["skin"], 0.58, skin=True)
    body.data.materials.append(skin)
    for poly in body.data.polygons:
        poly.use_smooth = True
    body["cast_role"] = key
    body["asset_source"] = "MPFB 2 bundled MakeHuman CC0 core assets, styled for ACAKADUL EP002"
    rig["cast_role"] = key
    rig["rig_compatibility"] = "MPFB mixamo_unity rig; 66 bones; Blender-tested"

    assets_root = ROOT / "local-assets/created/EP002/makehuman-system-assets"
    outfit_path = assets_root / "clothes" / spec["outfit_asset"] / (spec["outfit_asset"] + ".mhclo")
    hair_path = assets_root / "hair" / spec["hair_asset"] / (spec["hair_asset"] + ".mhclo")
    eyes_path = assets_root / "eyes/high-poly/high-poly.mhclo"
    eyebrow_path = assets_root / "eyebrows/eyebrow001/eyebrow001.mhclo"
    role_materials = []
    outfit_object = HumanService.add_mhclo_asset(str(outfit_path), body, asset_type="clothes", subdiv_levels=1,
                                                  material_type="MAKESKIN", set_up_rigging=True,
                                                  interpolate_weights=True, import_subrig=True, import_weights=True)
    outfit_name = spec["outfit_asset"]
    outfit_source = "MakeHuman system assets CC0 pack"
    outfit_mesh = outfit_object.name
    if key == "istri":
        # Recolor the source fitted home set with plain local cloth materials,
        # removing the original promotional print while preserving its fit/rig.
        top_mat = material("Istri plain cotton home tee", spec["shirt"], 0.82)
        shorts_mat = material("Istri plain cotton home shorts", spec["pants"], 0.86)
        outfit_object.data.materials.clear()
        outfit_object.data.materials.append(top_mat)
        outfit_object.data.materials.append(shorts_mat)
        for polygon in outfit_object.data.polygons:
            polygon.material_index = 0 if polygon.center.z >= 0.94 else 1
    if key == "kurir":
        role_materials.append(make_courier_patch(rig, spec["display"]))
    if key == "penjaga_warung":
        role_materials.extend(make_story_apron(rig, spec["display"]))
    if key == "kurir":
        shoes_path = assets_root / "clothes" / "shoes03" / "shoes03.mhclo"
        shoes_object = HumanService.add_mhclo_asset(str(shoes_path), body, asset_type="clothes", subdiv_levels=1,
                                                     material_type="MAKESKIN", set_up_rigging=True,
                                                     interpolate_weights=True, import_subrig=True, import_weights=True)
        footwear = "MakeHuman shoes03, CC0-1.0, weighted to the MPFB foot/leg rig"
        role_materials.extend(mat.name for mat in shoes_object.data.materials if mat)
    else:
        role_materials.extend(make_sandals(rig, spec["display"]))
        footwear = "Original modeled rubber house sandals, weighted to foot bones"
    hair_object = HumanService.add_mhclo_asset(str(hair_path), body, asset_type="hair", subdiv_levels=1,
                                                material_type="MAKESKIN", set_up_rigging=True,
                                                interpolate_weights=True, import_subrig=True, import_weights=True)
    eye_object = HumanService.add_mhclo_asset(str(eyes_path), body, asset_type="eyes", subdiv_levels=1,
                                               material_type="MAKESKIN", set_up_rigging=True,
                                               interpolate_weights=True, import_subrig=True, import_weights=True)
    brow_object = HumanService.add_mhclo_asset(str(eyebrow_path), body, asset_type="eyebrows", subdiv_levels=1,
                                                material_type="MAKESKIN", set_up_rigging=True,
                                                interpolate_weights=True, import_subrig=True, import_weights=True)
    consistent_hair = material(spec["display"] + " dark natural brown hair", (0.026, 0.010, 0.005), 0.52)
    hair_object.data.materials.clear()
    hair_object.data.materials.append(consistent_hair)
    hair_material = consistent_hair.name
    face_materials = [eye_object.data.materials[0].name if eye_object.data.materials else "MakeHuman CC0 brown eyes",
                      brow_object.data.materials[0].name if brow_object.data.materials else "MakeHuman CC0 brows"]
    actions = create_actions(rig, spec["display"])

    # Keep only the asset collection in its source file, with origin at the feet.
    for obj in list(scene.objects):
        for old_collection in list(obj.users_collection):
            old_collection.objects.unlink(obj)
        collection.objects.link(obj)
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 64
    file_path = OUT / f"{key}.blend"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(file_path))
    glb_path = OUT / f"{key}.glb"
    bpy.ops.object.select_all(action="DESELECT")
    for obj in collection.objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = rig
    try:
        bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB", use_selection=True,
                                  export_animations=True, export_skins=True, export_apply=False)
        glb_result = {"path": str(glb_path.relative_to(ROOT)), "bytes": glb_path.stat().st_size}
    except Exception as exc:
        glb_result = {"path": None, "error": str(exc)}
    shape_keys = [key_block.name for key_block in body.data.shape_keys.key_blocks] if body.data.shape_keys else []
    report = {
        "role": key,
        "display_name": spec["display"],
        "blend_path": str(file_path.relative_to(ROOT)),
        "glb": glb_result,
        "mesh_vertices": len(body.data.vertices),
        "mesh_faces": len(body.data.polygons),
        "shape_keys": shape_keys,
        "armature_bones": len(rig.data.bones),
        "animation_actions": actions,
        "outfit_asset": {"name": outfit_name, "source": outfit_source,
                         "path": str(outfit_path.relative_to(ROOT)) if outfit_object else None,
                         "license": "CC0-1.0", "mesh": outfit_mesh},
        "footwear": footwear,
        "materials": [skin.name, hair_material, *face_materials, *role_materials],
        "hair_asset": {"name": spec["hair_asset"], "source": "MakeHuman system assets CC0 pack", "path": str(hair_path.relative_to(ROOT)), "license": "CC0-1.0"},
        "face_assets": {"eyes": "MakeHuman high-poly eyes, brown material, CC0-1.0", "eyebrows": "MakeHuman eyebrow001, CC0-1.0"},
        "license": "CC0-1.0 MPFB/MakeHuman graphical assets plus original ACAKADUL clothing/material styling; commercial use, modification, redistribution allowed",
        "generator_note": "Blender 5.3.1 + local MPFB; no network access, AI generator or external character download",
    }
    print(f"CHARACTER_CREATED {key} vertices={report['mesh_vertices']} faces={report['mesh_faces']} bones={report['armature_bones']}", flush=True)
    return report


reports = [build_character(key, spec) for key, spec in CAST.items()]
REPORT.write_text(json.dumps({"schema_version": "1.0", "characters": reports}, ensure_ascii=False, indent=2) + "\n")
print(json.dumps({"characters": len(reports), "report": str(REPORT)}, indent=2))
