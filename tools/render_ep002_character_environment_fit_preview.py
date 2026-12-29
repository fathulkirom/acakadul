#!/usr/bin/env python3
"""Render an isolated 3D asset-fit review sheet for EP002 stickman actions.

The fixture is built from the saved stickman master plus existing EP002 modular
asset GLBs. It renders still checkpoints only; it does not create a production
scene, timeline, or video.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CANDIDATE = ROOT / "local-assets/created/EP002/stickman-master-v14"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CANDIDATE = Path(ARGS[0]).expanduser().resolve() if ARGS else DEFAULT_CANDIDATE
OUT = CANDIDATE / "environment-fit"
MASTER = CANDIDATE / "stickman_master.blend"
LIBRARY_REPORT = ROOT / "local-assets/created/EP002/asset-library/generated-asset-library-report.json"

PANELS = [
    {"id": "stand-floor", "label": "Stand on floor", "role": "suami", "action": "Idle Stand", "assets": [], "sample_fraction": .5},
    {"id": "walk", "label": "Walk / ground contact", "role": "kurir", "action": "Walk Cycle", "assets": [], "sample_fraction": .30},
    {"id": "sit-sofa", "label": "Sit on sofa", "role": "suami", "action": "Sit On Sofa", "assets": ["sofa_3seat_teak_cotton"], "sample_fraction": .8},
    {"id": "lie-sofa", "label": "Lie on sofa", "role": "suami", "action": "Lie Down", "assets": ["sofa_3seat_teak_cotton"], "sample_fraction": .96},
    {"id": "phone", "label": "Hold smartphone", "role": "suami", "action": "Hold Phone", "assets": ["smartphone_case_glass_detail"], "sample_fraction": .72},
    {"id": "carry-parcel", "label": "Carry parcel", "role": "kurir", "action": "Carry Box", "assets": ["parcel_medium_taped"], "sample_fraction": .92},
    {"id": "open-parcel", "label": "Open parcel", "role": "suami", "action": "Open Parcel", "assets": ["parcel_small_taped", "household_scissors"], "sample_fraction": .45},
    {"id": "open-door", "label": "Open front door", "role": "suami", "action": "Open Door", "assets": ["door_teak_panelled"], "sample_fraction": .95},
    {"id": "handoff", "label": "Handoff / transaction", "role": "kurir", "second_role": "penjaga_warung", "action": "Handoff Transaction", "assets": ["warung_counter_teak_formica", "prop_rp20000"], "sample_fraction": .72},
    {"id": "kitchen", "label": "Kitchen activity", "role": "istri", "action": "Kitchen Activity", "assets": ["kitchen_sink_cabinet", "dish_soap_pump_bottle"], "sample_fraction": .72},
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def create_material(name: str, color: tuple[float, float, float], roughness: float = .8):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1.0)
    material.use_nodes = True
    material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1.0)
    material.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = roughness
    return material


def create_box(name: str, location, dimensions, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    bevel = obj.modifiers.new("Soft fixture edges", "BEVEL")
    bevel.width = .025
    bevel.segments = 3
    obj.modifiers.new("Weighted fixture normals", "WEIGHTED_NORMAL")
    return obj


def import_glb(asset_id: str, library_by_id: dict, scene, position=(0, 0, 0), rotation_z=0.0):
    path = ROOT / library_by_id[asset_id]["glb"]["path"]
    before = set(bpy.data.objects.keys())
    bpy.ops.import_scene.gltf(filepath=str(path))
    imported = [obj for obj in bpy.data.objects if obj.name not in before]
    roots = [obj for obj in imported if obj.type == "EMPTY" and obj.parent is None]
    root = roots[0] if roots else None
    if root:
        root.location = position
        root.rotation_euler[2] = rotation_z
    elif imported:
        for obj in imported:
            obj.location += Vector(position)
            obj.rotation_euler[2] += rotation_z
    return imported, root


def delete_import(imported):
    for obj in imported:
        if bpy.data.objects.get(obj.name):
            bpy.data.objects.remove(obj, do_unlink=True)


def open_action(rig, action_name: str) -> tuple[int, int]:
    mapping = json.loads(rig["actions"])
    actual_name = mapping[action_name]
    action = bpy.data.actions.get(actual_name)
    if action is None:
        raise RuntimeError(f"Action data missing: {action_name} ({actual_name})")
    rig.animation_data_create()
    rig.animation_data.action = action
    if action.slots:
        rig.animation_data.action_slot = action.slots[0]
    start, end = [int(round(value)) for value in action.frame_range]
    return start, end


def set_actor_frame(rig, action_name: str, scene, sample_fraction=.68):
    start, end = open_action(rig, action_name)
    frame = max(start, min(end, round(start + (end - start) * sample_fraction)))
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    return frame


def hand_position(rig, bone_name: str) -> Vector:
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = rig.evaluated_get(depsgraph)
    matrix = evaluated.matrix_world @ evaluated.pose.bones[bone_name].matrix
    return matrix.translation.copy()


def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    scene.render.resolution_x = 720
    scene.render.resolution_y = 540
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - High Contrast"
    scene.view_settings.exposure = -.2
    scene.camera = None
    scene.render.film_transparent = False
    scene.world = bpy.data.worlds.new("EP002 interaction fit | world")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (.18, .21, .24, 1)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .18

    floor_mat = create_material("Fit preview | warm cement floor", (.23, .23, .21), .94)
    wall_mat = create_material("Fit preview | warm plaster wall", (.56, .46, .36), .9)
    floor = create_box("Fit preview | floor", (0, 0, -.07), (6, 5, .14), floor_mat)
    wall = create_box("Fit preview | backdrop wall", (0, 1.15, 1.5), (6, .12, 3), wall_mat)

    camera_data = bpy.data.cameras.new("EP002 interaction fit camera")
    camera_data.lens = 42
    camera_data.dof.use_dof = False
    camera = bpy.data.objects.new(camera_data.name, camera_data)
    scene.collection.objects.link(camera)
    camera.location = (0, -4.5, 2.15)
    camera.rotation_euler = (Vector((0, -.05, .86)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = camera

    for name, location, power, size in (
        ("Fit key softbox", (-3, -4, 5), 900, 2.4),
        ("Fit fill softbox", (3, -2, 3.4), 260, 3.0),
        ("Fit rim softbox", (0, 1.0, 4.5), 620, 2.5),
    ):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = power
        data.shape = "DISK"
        data.size = size
        light = bpy.data.objects.new(name, data)
        scene.collection.objects.link(light)
        light.location = location
        light.rotation_euler = (Vector((0, 0, .9)) - light.location).to_track_quat("-Z", "Y").to_euler()
    return scene, floor, wall


def load_cast(scene):
    roles = {"suami", "istri", "kurir", "penjaga_warung"}
    with bpy.data.libraries.load(str(MASTER), link=False) as (source, target):
        target.collections = [name for name in source.collections
                              if name.startswith("CHAR | ") and any(role.replace("_", " ").title() in name for role in roles)]
        target.actions = list(source.actions)
    rigs = {}
    collections = {}
    for collection in [item for item in bpy.data.collections if item.name.startswith("CHAR | ")]:
        role = next((role for role in roles if role.replace("_", " ").title() in collection.name), None)
        if not role:
            continue
        scene.collection.children.link(collection)
        rigs[role] = next(obj for obj in collection.objects if obj.type == "ARMATURE")
        collections[role] = collection
        collection.hide_render = True
    if set(rigs) != roles:
        raise RuntimeError(f"Character master does not contain all roles: {sorted(rigs)}")
    return rigs, collections


def reset_actors(rigs, collections):
    for role, collection in collections.items():
        collection.hide_render = True
        rig = rigs[role]
        rig.location = (0, 0, 0)
        rig.rotation_euler = (0, 0, 0)
        rig.delta_location = (0, 0, 0)
        rig.delta_rotation_euler = (0, 0, 0)
        rig.animation_data_create()
        rig.animation_data.action = None
        for obj in collection.objects:
            if obj.type == "MESH":
                obj.hide_render = False


def configure_panel(panel, scene, rigs, collections, library_by_id):
    reset_actors(rigs, collections)
    imported_all = []
    role = panel["role"]
    main_rig = rigs[role]
    collections[role].hide_render = False
    frame = set_actor_frame(main_rig, panel["action"], scene, panel.get("sample_fraction", .68))
    if panel["id"] == "walk":
        main_rig.location.x = -.15
    if panel["id"] in {"sit-sofa", "lie-sofa"}:
        imported, sofa = import_glb("sofa_3seat_teak_cotton", library_by_id, scene, (0, .54, 0))
        imported_all.extend(imported)
    elif panel["id"] == "phone":
        point = hand_position(main_rig, "hand.R")
        imported, phone = import_glb("smartphone_case_glass_detail", library_by_id, scene,
                                     (point.x, point.y - .035, point.z - .05))
        imported_all.extend(imported)
    elif panel["id"] == "carry-parcel":
        left = hand_position(main_rig, "hand.L")
        right = hand_position(main_rig, "hand.R")
        point = (left + right) * .5
        imported, parcel = import_glb("parcel_medium_taped", library_by_id, scene,
                                      (point.x, point.y - .04, point.z - .12))
        imported_all.extend(imported)
    elif panel["id"] == "open-parcel":
        imported, parcel = import_glb("parcel_small_taped", library_by_id, scene, (0, -.30, .55))
        imported_all.extend(imported)
        imported, scissors = import_glb("household_scissors", library_by_id, scene, (.25, -.36, .55))
        imported_all.extend(imported)
    elif panel["id"] == "open-door":
        imported, door = import_glb("door_teak_panelled", library_by_id, scene, (2.05, 0, 0))
        imported_all.extend(imported)
    elif panel["id"] == "handoff":
        second_role = panel["second_role"]
        second_rig = rigs[second_role]
        collections[second_role].hide_render = False
        second_frame = set_actor_frame(second_rig, "Handoff Transaction", scene)
        main_rig.delta_location = (-.52, 0, 0)
        main_rig.delta_rotation_euler.z = math.pi / 2
        second_rig.delta_location = (.52, 0, 0)
        second_rig.delta_rotation_euler.z = -math.pi / 2
        imported, counter = import_glb("warung_counter_teak_formica", library_by_id, scene, (0, .23, 0))
        imported_all.extend(imported)
        imported, cash = import_glb("prop_rp20000", library_by_id, scene, (0, -.50, .88))
        imported_all.extend(imported)
        if cash:
            cash.rotation_euler.x = math.radians(28)
        frame = min(frame, second_frame)
    elif panel["id"] == "kitchen":
        imported, sink = import_glb("kitchen_sink_cabinet", library_by_id, scene, (0, -.47, 0))
        imported_all.extend(imported)
        imported, soap = import_glb("dish_soap_pump_bottle", library_by_id, scene, (.38, -.47, .84))
        imported_all.extend(imported)

    scene.frame_set(frame)
    bpy.context.view_layer.update()
    camera = scene.camera
    camera_x = rigs[role].matrix_world.translation.x
    if panel["id"] == "open-door":
        camera_x += .42
    camera.location.x = camera_x
    camera_target = Vector((camera_x, -.05, .86))
    camera.rotation_euler = (camera_target - camera.location).to_track_quat("-Z", "Y").to_euler()
    path = OUT / "panels" / f"{panel['id']}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    return {"id": panel["id"], "label": panel["label"], "role": role,
            "second_role": panel.get("second_role"), "action": panel["action"],
            "frame": frame, "assets": list(dict.fromkeys(panel.get("assets", []))),
            "path": path.relative_to(ROOT).as_posix(), "bytes": path.stat().st_size,
            "sha256": sha256(path), "status": "RENDERED_REVIEW_REQUIRED"}, imported_all


def compose_sheet(entries, output: Path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    scene.render.resolution_x = 2400
    scene.render.resolution_y = 1450
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.world = bpy.data.worlds.new("EP002 integration sheet world")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (.045, .055, .065, 1)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .8

    columns, rows = 4, math.ceil(len(entries) / 4)
    cell_w, cell_h = 3.45, 2.82
    card = create_box("Fit sheet | card", (0, 0, 0), (cell_w, .03, cell_h),
                      create_material("Fit sheet | card gray", (.71, .73, .72), .8))
    bpy.data.objects.remove(card, do_unlink=True)
    card_mat = bpy.data.materials["Fit sheet | card gray"]
    label_mat = create_material("Fit sheet | label ink", (.018, .025, .028), .8)

    for index, entry in enumerate(entries):
        row = index // columns
        col = index % columns
        row_count = min(columns, len(entries) - row * columns)
        offset = (columns - row_count) / 2
        x = (col + offset - (columns - 1) / 2) * cell_w
        z = (rows - 1 - row) * cell_h
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, z))
        board = bpy.context.object
        board.name = "Fit sheet | preview tile"
        board.dimensions = (cell_w - .08, .025, cell_h - .08)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        board.data.materials.append(card_mat)
        image = bpy.data.images.load(str(ROOT / entry["path"]), check_existing=True)
        image.pack()
        material = bpy.data.materials.new("Fit sheet image | " + entry["id"])
        material.use_nodes = True
        nodes = material.node_tree.nodes
        nodes.clear()
        texture = nodes.new("ShaderNodeTexImage")
        texture.image = image
        texture.interpolation = "Linear"
        emission = nodes.new("ShaderNodeEmission")
        material_output = nodes.new("ShaderNodeOutputMaterial")
        material.node_tree.links.new(texture.outputs["Color"], emission.inputs["Color"])
        material.node_tree.links.new(emission.outputs["Emission"], material_output.inputs["Surface"])
        iw, ih = image.size
        aspect = iw / ih
        plane_w = cell_w - .22
        plane_h = plane_w / aspect
        if plane_h > cell_h - .38:
            plane_h = cell_h - .38
            plane_w = plane_h * aspect
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, -.02, z + .16))
        tile = bpy.context.object
        tile.name = "Fit sheet | rendered asset-fit preview"
        tile.dimensions = (plane_w, plane_h, 0)
        tile.rotation_euler = (math.pi / 2, 0, 0)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        tile.data.materials.append(material)
        data = bpy.data.curves.new("Fit sheet label font", "FONT")
        data.body = entry["label"]
        data.size = .115
        data.align_x = "CENTER"
        data.align_y = "CENTER"
        data.materials.append(label_mat)
        text = bpy.data.objects.new("Fit sheet | " + entry["id"], data)
        scene.collection.objects.link(text)
        text.location = (x, -.021, z - cell_h * .43)
        text.rotation_euler = (math.pi / 2, 0, 0)

    camera_data = bpy.data.cameras.new("EP002 fit sheet camera")
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = columns * cell_w + .25
    camera = bpy.data.objects.new(camera_data.name, camera_data)
    scene.collection.objects.link(camera)
    center_z = (rows - 1) * cell_h * .5
    camera.location = (0, -20, center_z)
    camera.rotation_euler = (Vector((0, 0, center_z)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = camera
    light_data = bpy.data.lights.new("Fit sheet | softbox", "AREA")
    light_data.energy = 2200
    light_data.shape = "DISK"
    light_data.size = 12
    light = bpy.data.objects.new("Fit sheet | softbox", light_data)
    scene.collection.objects.link(light)
    light.location = (0, -8, center_z)
    light.rotation_euler = (Vector((0, 0, center_z)) - light.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_y = round(scene.render.resolution_x * rows * cell_h / (columns * cell_w))
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)


def main():
    if not MASTER.is_file() or not LIBRARY_REPORT.is_file():
        raise SystemExit("Character master or modular asset report is missing")
    library_by_id = {item["asset_id"]: item for item in json.loads(LIBRARY_REPORT.read_text(encoding="utf-8"))["assets"]}
    scene, floor, wall = setup_scene()
    rigs, collections = load_cast(scene)
    OUT.mkdir(parents=True, exist_ok=True)

    entries = []
    for panel in PANELS:
        item, imported = configure_panel(panel, scene, rigs, collections, library_by_id)
        entries.append(item)
        delete_import(imported)

    sheet = OUT / "environment-fit-contact-sheet.png"
    compose_sheet(entries, sheet)
    report = {
        "schema_version": "1.0", "status": "RENDERED_REVIEW_REQUIRED",
        "fixture": "isolated 3D asset-fit review; no production scene/video",
        "blender_version": bpy.app.version_string,
        "character_master": MASTER.relative_to(ROOT).as_posix(),
        "panel_count": len(entries), "panels": entries,
        "contact_sheet": {"path": sheet.relative_to(ROOT).as_posix(), "bytes": sheet.stat().st_size,
                          "sha256": sha256(sheet)},
        "limitation": "Static review frames show one sampled action pose per panel; continuous acting is covered by each role's all-action preview video. Prop contact and clipping need owner visual approval.",
    }
    report_path = OUT / "environment-fit-report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "panels": len(entries),
                      "contact_sheet": report["contact_sheet"]["path"],
                      "report": report_path.relative_to(ROOT).as_posix()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
