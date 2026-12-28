"""Render and validate stand-alone EP002 character review checkpoints in Blender."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
CHAR_DIR = Path(os.environ.get("EP002_CHAR_OUT", str(ROOT / "local-assets/created/EP002/characters"))).expanduser()
REVIEW_DIR = CHAR_DIR / "checkpoints"
REVIEW_DIR.mkdir(parents=True, exist_ok=True)
PACK_REPORT = CHAR_DIR / "character-pack-report.json"
report = json.loads(PACK_REPORT.read_text())

scene = bpy.context.scene
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 800
scene.render.resolution_y = 1000
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"


def plain_material(name: str, color: tuple[float, float, float], roughness: float = 0.8) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color, 1.0)
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    return mat


def add_studio() -> tuple[bpy.types.Object, list[bpy.types.Object]]:
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.025))
    floor = bpy.context.object
    floor.name = "REVIEW ONLY | neutral floor"
    floor.data.materials.append(plain_material("REVIEW ONLY | warm neutral", (0.115, 0.135, 0.15), 0.88))
    cam_data = bpy.data.cameras.new("REVIEW ONLY | camera")
    camera = bpy.data.objects.new("REVIEW ONLY | camera", cam_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    lights = []
    for name, location, energy, color, size in (
        ("REVIEW ONLY | key", (-3.4, -4.4, 4.8), 460, (1.0, 0.82, 0.67), 3.4),
        ("REVIEW ONLY | fill", (3.8, -2.6, 3.1), 260, (0.72, 0.82, 1.0), 3.0),
        ("REVIEW ONLY | rim", (0.6, 2.8, 4.0), 360, (1.0, 0.93, 0.82), 2.6),
    ):
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.color, data.shape, data.size = energy, color, "DISK", size
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        obj.location = location
        obj.rotation_euler = (Vector((0, 0, 0.92)) - obj.location).to_track_quat("-Z", "Y").to_euler()
        lights.append(obj)
    scene.world.color = (0.055, 0.065, 0.075)
    return floor, [camera, *lights]


floor, studio = add_studio()


def append_character(path: Path) -> list[bpy.types.Object]:
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = list(src.objects)
        dst.actions = list(src.actions)
    imported = [obj for obj in dst.objects if obj is not None]
    for obj in imported:
        scene.collection.objects.link(obj)
    return [obj for obj in bpy.data.objects if obj not in before and obj.name not in {x.name for x in studio} and obj is not floor]


def aim_camera(camera: bpy.types.Object, location: tuple[float, float, float], target: tuple[float, float, float], scale: float) -> None:
    camera.location = location
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = scale


def load_texture_material(name: str, image_path: Path) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    image_node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    image_node.image = bpy.data.images.load(str(image_path), check_existing=True)
    emission = mat.node_tree.nodes.new("ShaderNodeEmission")
    output = mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
    mat.node_tree.links.new(image_node.outputs["Color"], emission.inputs["Color"])
    mat.node_tree.links.new(emission.outputs["Emission"], output.inputs["Surface"])
    return mat


def sheet(character_dir: Path, label: str, images: list[tuple[str, Path]], out_path: Path) -> None:
    # Review contact sheets are temporary, isolated Blender geometry.
    for obj in list(bpy.data.objects):
        if obj is not floor and obj not in studio:
            bpy.data.objects.remove(obj, do_unlink=True)
    floor.hide_render = True
    for obj in studio:
        obj.hide_render = True
    cols = 5
    tile_w, tile_h, gap = 2.75, 3.45, 0.12
    total_w = cols * tile_w + (cols - 1) * gap
    center_x = total_w / 2 - tile_w / 2
    for col, (view, preview) in enumerate(images):
        x = col * (tile_w + gap) - center_x
        bpy.ops.mesh.primitive_plane_add(size=2, location=(x, 0, 0))
        card = bpy.context.object
        card.name = f"REVIEW ONLY | {label} | {view}"
        card.rotation_euler.x = math.radians(90)
        card.scale = (tile_w / 2, tile_h / 2, 1)
        card.data.materials.append(load_texture_material(card.name + " material", preview))
        curve = bpy.data.curves.new(card.name + " label", "FONT")
        curve.body = view.replace("_", " ").upper()
        curve.size = 0.16
        obj = bpy.data.objects.new(card.name + " label", curve)
        scene.collection.objects.link(obj)
        obj.location = (x - tile_w * 0.45, -0.035, -tile_h * 0.46)
        obj.rotation_euler.x = math.radians(90)
        label_mat = bpy.data.materials.new(card.name + " label material")
        label_mat.use_nodes = True
        label_mat.node_tree.nodes.clear()
        emission = label_mat.node_tree.nodes.new("ShaderNodeEmission")
        emission.inputs["Color"].default_value = (0.95, 0.95, 0.92, 1)
        output = label_mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
        label_mat.node_tree.links.new(emission.outputs["Emission"], output.inputs["Surface"])
        curve.materials.append(label_mat)
    camera = scene.camera
    camera.location = (0, -20, 0)
    camera.rotation_euler = (math.radians(90), 0, 0)
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = total_w + 0.35
    scene.render.resolution_x, scene.render.resolution_y = 2500, 760
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)
    for obj in list(bpy.data.objects):
        if obj is not floor and obj not in studio:
            bpy.data.objects.remove(obj, do_unlink=True)
    floor.hide_render = False
    for obj in studio:
        obj.hide_render = False


for character in report["characters"]:
    role = character["role"]
    display = character["display_name"]
    source_path = ROOT / character["blend_path"]
    imported = append_character(source_path)
    meshes = [obj for obj in imported if obj.type == "MESH"]
    rigs = [obj for obj in imported if obj.type == "ARMATURE"]
    if len(rigs) != 1 or not meshes:
        raise RuntimeError(f"Character source failed geometry/rig check: {role}")
    rig = rigs[0]
    if len(rig.data.bones) < 64:
        raise RuntimeError(f"Character rig is missing expected body/hand bones: {role}")
    rig_bones = len(rig.data.bones)
    required_controls = {
        "body": any("root" in bone.name.lower() for bone in rig.data.bones),
        "hands": all(rig.data.bones.get(name) is not None for name in ("hand.L", "hand.R", "finger.L.1", "finger.R.1")),
        "face": all(rig.data.bones.get(name) is not None for name in ("head", "jaw", "eye.L", "eye.R", "brow.L", "brow.R")),
    }
    result_dir = REVIEW_DIR / role
    result_dir.mkdir(parents=True, exist_ok=True)
    previews = []
    camera = scene.camera
    views = [
        ("front", (0, -5.2, 1.0), (0, 0, 0.96), 2.25),
        ("side", (5.2, 0, 1.0), (0, 0, 0.96), 2.25),
        ("back", (0, 5.2, 1.0), (0, 0, 0.96), 2.25),
        ("face_closeup", (0, -3.0, 1.72), (0, 0, 1.70), 0.66),
    ]
    rig.animation_data.action = None
    for view, location, target, scale in views:
        scene.frame_set(1)
        aim_camera(camera, location, target, scale)
        preview = result_dir / f"{view}.png"
        scene.render.resolution_x, scene.render.resolution_y = (800, 1000) if view != "face_closeup" else (1000, 800)
        scene.render.resolution_percentage = 100
        scene.render.filepath = str(preview)
        bpy.ops.render.render(write_still=True)
        previews.append((view, preview))
    action_name = display + " | Hold Phone"
    action = bpy.data.actions.get(action_name)
    pose_path = result_dir / "pose_test_phone_grip.png"
    if action:
        rig.animation_data_create()
        rig.animation_data.action = action
        scene.frame_set(10)
    else:
        raise RuntimeError(f"Missing hand pose action {action_name}")
    hand = rig.pose.bones.get("hand.R")
    hand_world = rig.matrix_world @ hand.matrix if hand else None
    phone_location = hand_world.translation if hand_world else Vector((0.34, -0.20, 1.40))
    bpy.ops.mesh.primitive_cube_add(size=1, location=phone_location)
    phone = bpy.context.object
    phone.name = "REVIEW ONLY | unbranded smartphone for grip check"
    phone.dimensions = (0.070, 0.018, 0.135)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    phone_mat = plain_material("REVIEW ONLY | phone black glass", (0.018, 0.022, 0.027), 0.18)
    phone.data.materials.append(phone_mat)
    phone_bevel = phone.modifiers.new("Rounded phone body", "BEVEL")
    phone_bevel.width, phone_bevel.segments = 0.008, 4
    phone.modifiers.new("Phone weighted normals", "WEIGHTED_NORMAL")
    aim_camera(camera, (2.7, -5.1, 1.45), (0, 0, 0.95), 2.6)
    scene.render.resolution_x, scene.render.resolution_y = 800, 1000
    scene.render.filepath = str(pose_path)
    bpy.ops.render.render(write_still=True)
    previews.append(("pose_test", pose_path))
    contact = result_dir / "contact-sheet.png"
    sheet(result_dir, display, previews, contact)
    character["checkpoint"] = {
        "status": "PASS_RENDERED; owner visual review pending",
        "views": {name: str(path.relative_to(ROOT)) for name, path in previews},
        "contact_sheet": str(contact.relative_to(ROOT)),
        "rig_bones": rig_bones,
        "required_controls": required_controls,
        "pose_action": action_name,
    }
    print(f"CHARACTER_CHECKPOINT {role} bones={rig_bones} mesh_objects={len(meshes)}", flush=True)
    for data in list(bpy.data.meshes):
        if data.users == 0:
            bpy.data.meshes.remove(data)
    for data in list(bpy.data.armatures):
        if data.users == 0:
            bpy.data.armatures.remove(data)
    for data in list(bpy.data.materials):
        if data.users == 0:
            bpy.data.materials.remove(data)
    for data in list(bpy.data.actions):
        if data.users == 0 and data.name.startswith(display + " |"):
            bpy.data.actions.remove(data)

PACK_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
print(f"CHARACTER_CHECKPOINTS_DONE {PACK_REPORT}")
