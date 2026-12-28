"""Validate downloaded EP002 source files and render review contact sheets.

Run in Blender background mode. This builds temporary, isolated review cards only;
it does not create or modify a production scene or episode video.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
POLYHAVEN = ROOT / "local-assets/collected/EP002/source-assets/polyhaven"
REPORT_PATH = POLYHAVEN / "download-report.json"
PREVIEW_ROOT = ROOT / "local-assets/collected/EP002/contact-sheets/polyhaven"
PREVIEW_ROOT.mkdir(parents=True, exist_ok=True)

report = json.loads(REPORT_PATH.read_text())
scene = bpy.context.scene
# Blender's startup cube would otherwise appear in every downloaded asset card.
for startup_object in list(bpy.data.objects):
    bpy.data.objects.remove(startup_object, do_unlink=True)
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 640
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_percentage = 75
scene.render.engine = "BLENDER_EEVEE"
scene.render.image_settings.color_mode = "RGBA"
scene.world.color = (0.16, 0.16, 0.16)
scene.render.filepath = str(PREVIEW_ROOT / "preview.png")


def material_simple(name: str, color: tuple[float, float, float], roughness: float = 0.65) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def create_studio() -> tuple[bpy.types.Object, list[bpy.types.Object]]:
    bpy.ops.mesh.primitive_plane_add(size=200.0, location=(0, 0, -0.02))
    ground = bpy.context.object
    ground.name = "REVIEW | neutral sweep"
    ground.data.materials.append(material_simple("REVIEW | neutral gray", (0.15, 0.17, 0.19), 0.82))
    camera_data = bpy.data.cameras.new("REVIEW | camera data")
    camera = bpy.data.objects.new("REVIEW | camera", camera_data)
    scene.collection.objects.link(camera)
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 2.7
    camera.location = (3.1, -5.2, 2.25)
    camera.rotation_euler = (Vector((0, 0, 0.72)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = camera
    lights = []
    for name, location, energy, color, size in (
        ("REVIEW | key", (-3.0, -4.0, 5.0), 820, (1.0, 0.86, 0.73), 4.0),
        ("REVIEW | fill", (4.0, -2.0, 3.2), 520, (0.74, 0.84, 1.0), 3.5),
        ("REVIEW | rim", (1.0, 3.0, 4.0), 760, (1.0, 0.94, 0.82), 3.0),
    ):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = energy
        data.color = color
        data.shape = "DISK"
        data.size = size
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        obj.location = location
        obj.rotation_euler = (Vector((0, 0, 0.65)) - obj.location).to_track_quat("-Z", "Y").to_euler()
        lights.append(obj)
    return ground, [camera, *lights]


ground, studio = create_studio()


def visible_bounds(meshes: list[bpy.types.Object]) -> tuple[Vector, Vector]:
    points = [obj.matrix_world @ Vector(corner) for obj in meshes for corner in obj.bound_box]
    return (
        Vector(tuple(min(p[i] for p in points) for i in range(3))),
        Vector(tuple(max(p[i] for p in points) for i in range(3))),
    )


def clear_model_objects(objects: list[bpy.types.Object]) -> None:
    for obj in objects:
        if obj.name in bpy.data.objects:
            bpy.data.objects.remove(obj, do_unlink=True)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.armatures):
        for datablock in list(datablocks):
            if datablock.users == 0:
                datablocks.remove(datablock)
    for datablock in list(bpy.data.materials):
        if datablock.users == 0:
            bpy.data.materials.remove(datablock)
    for datablock in list(bpy.data.images):
        if datablock.users == 0 and datablock.name not in {"Render Result", "Viewer Node"}:
            bpy.data.images.remove(datablock)


def import_model(path: Path) -> tuple[list[bpy.types.Object], list[dict]]:
    old_images = set(bpy.data.images)
    with bpy.data.libraries.load(str(path), link=False) as (source, destination):
        destination.objects = list(source.objects)
    imported = [obj for obj in destination.objects if obj is not None]
    for obj in imported:
        if obj.name not in scene.objects:
            scene.collection.objects.link(obj)
    meshes = [obj for obj in imported if obj.type == "MESH"]
    for obj in meshes:
        world = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = world
    images = [image for image in bpy.data.images if image not in old_images and image.filepath]
    image_checks = []
    source_dir = path.parent
    for image in images:
        resolved = bpy.path.abspath(image.filepath)
        if not os.path.isfile(resolved):
            matches = list(source_dir.rglob(Path(image.filepath).name))
            if matches:
                image.filepath = str(matches[0])
                resolved = str(matches[0])
        image_checks.append({"image": image.name, "path": str(Path(resolved).relative_to(ROOT)) if str(resolved).startswith(str(ROOT)) else resolved, "exists": os.path.isfile(resolved)})
    return imported, image_checks


def normalize_model(meshes: list[bpy.types.Object]) -> dict:
    bpy.context.view_layer.update()
    minimum, maximum = visible_bounds(meshes)
    dimensions = maximum - minimum
    pivots = [
        {
            "object": obj.name,
            "world_origin": [round(float(v), 6) for v in obj.matrix_world.translation],
            "object_scale": [round(float(v), 6) for v in obj.scale],
        }
        for obj in meshes
    ]
    max_dim = max(dimensions)
    if max_dim <= 0:
        raise RuntimeError("Downloaded model has no measurable geometry")
    scale = 1.48 / max_dim
    center = (minimum + maximum) * 0.5
    to_origin = Matrix.Translation(Vector((-center.x, -center.y, -minimum.z)))
    uniform = Matrix.Scale(scale, 4)
    for obj in meshes:
        obj.matrix_world = uniform @ to_origin @ obj.matrix_world
    bpy.context.view_layer.update()
    return {
        "source_dimensions": [round(float(x), 5) for x in dimensions],
        "source_bounds_min": [round(float(x), 5) for x in minimum],
        "source_bounds_max": [round(float(x), 5) for x in maximum],
        "source_mesh_object_origins_and_scales": pivots,
        "preview_scale": round(scale, 6),
    }


def render_model(record: dict) -> dict:
    blend_rel = next(item["path"] for item in record["files"] if item["path"].endswith(".blend"))
    blend_path = ROOT / blend_rel
    imported, image_checks = import_model(blend_path)
    meshes = [obj for obj in imported if obj.type == "MESH"]
    if not meshes:
        raise RuntimeError(f"No mesh objects found in {blend_rel}")
    geometry = normalize_model(meshes)
    mesh_data = [obj.data for obj in meshes]
    vertex_count = sum(len(mesh.vertices) for mesh in mesh_data)
    face_count = sum(len(mesh.polygons) for mesh in mesh_data)
    material_names = sorted({slot.material.name for obj in meshes for slot in obj.material_slots if slot.material})
    scene.render.resolution_x = 640
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 75
    camera = scene.camera
    camera.location = (3.1, -5.2, 2.25)
    camera.rotation_euler = (Vector((0, 0, 0.72)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = 2.7
    for obj in imported:
        obj.hide_render = obj.type != "MESH"
    ground.hide_render = False
    for obj in studio:
        obj.hide_render = False
    filename = f"{record['asset_id']}.png"
    out = PREVIEW_ROOT / "models" / record["group"]
    out.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out / filename)
    bpy.ops.render.render(write_still=True)
    preview_rel = str((out / filename).relative_to(ROOT))
    result = {
        "mesh_objects": len(meshes),
        "vertices": vertex_count,
        "faces": face_count,
        "materials": material_names,
        "modifiers": {obj.name: [modifier.type for modifier in obj.modifiers] for obj in meshes},
        "textures": image_checks,
        "missing_texture_count": sum(not item["exists"] for item in image_checks),
        "bounds_and_scale": geometry,
        "preview_path": preview_rel,
        "blender_compatibility": "opened and rendered in Blender " + bpy.app.version_string,
        "validation_status": "PASS" if image_checks and all(item["exists"] for item in image_checks) else "REVIEW_TEXTURES",
    }
    clear_model_objects(imported)
    return result


def make_texture_material(asset_id: str, folder: Path) -> bpy.types.Material:
    mat = bpy.data.materials.new(f"REVIEW | {asset_id}")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.72
    map_paths = {path.stem: path for path in folder.iterdir() if path.is_file() and path.suffix.lower() in {".jpg", ".png", ".exr"}}
    diffuse = next((p for k, p in map_paths.items() if k.lower() == "diffuse"), None)
    rough = next((p for k, p in map_paths.items() if k.lower() in {"rough", "roughness"}), None)
    normal = next((p for k, p in map_paths.items() if k.lower() in {"nor_gl", "normalgl"}), None)
    if diffuse:
        image = bpy.data.images.load(str(diffuse), check_existing=True)
        node = nodes.new("ShaderNodeTexImage")
        node.image = image
        links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    if rough:
        image = bpy.data.images.load(str(rough), check_existing=True)
        image.colorspace_settings.name = "Non-Color"
        node = nodes.new("ShaderNodeTexImage")
        node.image = image
        links.new(node.outputs["Color"], bsdf.inputs["Roughness"])
    if normal:
        image = bpy.data.images.load(str(normal), check_existing=True)
        image.colorspace_settings.name = "Non-Color"
        node = nodes.new("ShaderNodeTexImage")
        node.image = image
        normal_node = nodes.new("ShaderNodeNormalMap")
        links.new(node.outputs["Color"], normal_node.inputs["Color"])
        links.new(normal_node.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def render_material(record: dict) -> dict:
    ground.hide_render = False
    for obj in studio:
        obj.hide_render = False
    scene.world.use_nodes = False
    scene.world.color = (0.16, 0.16, 0.16)
    folder = POLYHAVEN / "materials" / record["asset_id"]
    mat = make_texture_material(record["asset_id"], folder)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=0.78, location=(0, 0, 0.78))
    sphere = bpy.context.object
    sphere.name = f"REVIEW | material sphere {record['asset_id']}"
    sphere.data.materials.append(mat)
    for face in sphere.data.polygons:
        face.use_smooth = True
    scene.render.resolution_x = 640
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 75
    scene.camera.location = (3.1, -5.2, 2.25)
    scene.camera.rotation_euler = (Vector((0, 0, 0.72)) - scene.camera.location).to_track_quat("-Z", "Y").to_euler()
    out = PREVIEW_ROOT / "materials"
    out.mkdir(parents=True, exist_ok=True)
    preview = out / f"{record['asset_id']}.png"
    scene.render.filepath = str(preview)
    bpy.ops.render.render(write_still=True)
    path_check = []
    for p in folder.iterdir():
        if p.is_file():
            path_check.append({"path": str(p.relative_to(ROOT)), "exists": True, "bytes": p.stat().st_size})
    bpy.data.objects.remove(sphere, do_unlink=True)
    bpy.data.materials.remove(mat, do_unlink=True)
    return {
        "textures": path_check,
        "preview_path": str(preview.relative_to(ROOT)),
        "blender_compatibility": "PBR maps loaded and rendered in Blender " + bpy.app.version_string,
        "validation_status": "PASS" if path_check else "FAIL_NO_TEXTURES",
    }


def make_sheet_material(name: str, image_path: Path) -> bpy.types.Material:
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


def render_contact_sheet(group: str, items: list[tuple[str, Path]], out_path: Path) -> None:
    for obj in list(bpy.data.objects):
        if obj not in studio and obj is not ground:
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj in studio:
        obj.hide_render = True
    ground.hide_render = True
    scene.world.color = (0.035, 0.042, 0.05)
    cols = 4
    rows = math.ceil(len(items) / cols)
    tile_w, tile_h = 3.0, 2.45
    gap_x, gap_z = 0.16, 0.22
    width = cols * tile_w + (cols - 1) * gap_x
    height = rows * tile_h + (rows - 1) * gap_z
    center_x = width * 0.5 - tile_w * 0.5
    center_z = height * 0.5 - tile_h * 0.5
    for index, (label_text, image_path) in enumerate(items):
        col, row = index % cols, index // cols
        x = col * (tile_w + gap_x) - center_x
        z = center_z - row * (tile_h + gap_z)
        bpy.ops.mesh.primitive_plane_add(size=2.0, location=(x, 0.0, z + 0.12))
        card = bpy.context.object
        card.name = f"REVIEW SHEET | {group} | {label_text}"
        card.rotation_euler.x = math.radians(90)
        card.scale = (tile_w * 0.5, tile_h * 0.5, 1.0)
        card.data.materials.append(make_sheet_material(card.name + " material", image_path))
        font = bpy.data.curves.new(card.name + " label font", "FONT")
        font.body = label_text.replace("_", " ")
        font.size = 0.13
        font.extrude = 0.0
        label = bpy.data.objects.new(card.name + " label", font)
        scene.collection.objects.link(label)
        label.location = (x - tile_w * 0.46, -0.045, z - tile_h * 0.40)
        label.rotation_euler.x = math.radians(90)
        label_mat = bpy.data.materials.new(card.name + " label material")
        label_mat.use_nodes = True
        label_mat.node_tree.nodes.clear()
        label_emission = label_mat.node_tree.nodes.new("ShaderNodeEmission")
        label_emission.inputs["Color"].default_value = (0.94, 0.94, 0.92, 1.0)
        label_output = label_mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
        label_mat.node_tree.links.new(label_emission.outputs["Emission"], label_output.inputs["Surface"])
        font.materials.append(label_mat)
    camera = scene.camera
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(width + 0.5, (height + 0.5) * 16.0 / 10.0)
    camera.location = (0.0, -22.0, 0.0)
    camera.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)
    for obj in list(bpy.data.objects):
        if obj not in studio and obj is not ground:
            bpy.data.objects.remove(obj, do_unlink=True)


def render_hdri(record: dict) -> dict:
    image_path = ROOT / record["files"][0]["path"]
    image = bpy.data.images.load(str(image_path), check_existing=True)
    world = scene.world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    nodes.clear()
    environment = nodes.new("ShaderNodeTexEnvironment")
    environment.image = image
    background = nodes.new("ShaderNodeBackground")
    background.inputs["Strength"].default_value = 0.75
    output = nodes.new("ShaderNodeOutputWorld")
    world.node_tree.links.new(environment.outputs["Color"], background.inputs["Color"])
    world.node_tree.links.new(background.outputs["Background"], output.inputs["Surface"])
    ground.hide_render = True
    for obj in studio:
        obj.hide_render = obj.type == "LIGHT"
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=0.8, location=(0, 0, 0.8))
    sphere = bpy.context.object
    sphere.name = f"REVIEW | HDRI sphere {record['asset_id']}"
    mat = material_simple(f"REVIEW | HDRI neutral {record['asset_id']}", (0.42, 0.38, 0.31), 0.34)
    mat.node_tree.nodes.get("Principled BSDF").inputs["Metallic"].default_value = 0.12
    sphere.data.materials.append(mat)
    for face in sphere.data.polygons:
        face.use_smooth = True
    camera = scene.camera
    camera.location = (3.1, -5.2, 2.25)
    camera.rotation_euler = (Vector((0, 0, 0.72)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 2.7
    scene.render.resolution_x = 640
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 75
    out = PREVIEW_ROOT / "hdris"
    out.mkdir(parents=True, exist_ok=True)
    preview = out / f"{record['asset_id']}.png"
    scene.render.filepath = str(preview)
    bpy.ops.render.render(write_still=True)
    result = {
        "source_file": str(image_path.relative_to(ROOT)),
        "image_size": [image.size[0], image.size[1]],
        "preview_path": str(preview.relative_to(ROOT)),
        "blender_compatibility": "HDR environment loaded and rendered in Blender " + bpy.app.version_string,
        "validation_status": "PASS" if image.size[0] > 0 and image.size[1] > 0 else "FAIL_IMAGE_DIMENSIONS",
    }
    bpy.data.objects.remove(sphere, do_unlink=True)
    bpy.data.materials.remove(mat, do_unlink=True)
    return result


# Blender software validation plus individual 3D model previews.
model_records = [record for record in report["assets"] if record["format"] == "BLEND"]
model_sheet_items: dict[str, list[tuple[str, Path]]] = {}
for record in model_records:
    record["technical_review"] = render_model(record)
    model_sheet_items.setdefault(record["group"], []).append((record["asset_id"], ROOT / record["technical_review"]["preview_path"]))
    print(f"VALIDATED MODEL {record['asset_id']} meshes={record['technical_review']['mesh_objects']} faces={record['technical_review']['faces']}", flush=True)

for group, items in model_sheet_items.items():
    safe_group = group.replace("/", "-")
    out = PREVIEW_ROOT / f"models-{safe_group}.png"
    render_contact_sheet(group, items, out)
    for record in model_records:
        if record["group"] == group:
            record["contact_sheet"] = str(out.relative_to(ROOT))

# Render the material library as PBR spheres and arrange one Blender sheet.
material_records = [record for record in report["assets"] if record["format"] == "PBR texture set"]
material_sheet_items = []
for record in material_records:
    record["technical_review"] = render_material(record)
    material_sheet_items.append((record["asset_id"], ROOT / record["technical_review"]["preview_path"]))
    print(f"VALIDATED MATERIAL {record['asset_id']}", flush=True)
render_contact_sheet("materials", material_sheet_items, PREVIEW_ROOT / "materials.png")

hdri_sheet_items = []
for record in report["assets"]:
    if record["format"] == "HDR":
        record["technical_review"] = render_hdri(record)
        hdri_sheet_items.append((record["asset_id"], ROOT / record["technical_review"]["preview_path"]))
        print(f"VALIDATED HDRI {record['asset_id']}", flush=True)
render_contact_sheet("hdris", hdri_sheet_items, PREVIEW_ROOT / "hdris.png")

report["blender_validation_version"] = bpy.app.version_string
report["review_note"] = "Contact sheets are review-only and are not a production scene. Geometry metrics and source textures are recorded per asset."
REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
print(f"ASSET_SOURCE_VALIDATION_DONE {REPORT_PATH}", flush=True)
