"""Reusable Blender renderer for compact EP002 asset review sheets."""

from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector

CELL_W = 3.65
CELL_H = 2.23
CARD_H = 2.04
TARGET_ASPECT = 1.64


def _material(name, color, roughness):
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1.0)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    return material


def _bounds(collection):
    bpy.context.view_layer.update()
    points = []
    for obj in collection.all_objects:
        if obj.type != "MESH":
            continue
        for corner in obj.bound_box:
            points.append(obj.matrix_world @ Vector(corner))
    if not points:
        return None
    return (
        Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points))),
        Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points))),
    )


def _grid_for(count):
    best = None
    for columns in range(1, min(4, count) + 1):
        rows = math.ceil(count / columns)
        aspect = columns * CELL_W / (rows * CELL_H)
        empty_cells = columns * rows - count
        cost = abs(math.log(aspect / TARGET_ASPECT)) + .18 * empty_cells / max(1, count)
        candidate = (cost, columns, rows)
        if best is None or candidate < best:
            best = candidate
    return best[1], best[2]


def _mesh_card(collection, name, x0, x1, z0, z1, material):
    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata([(x0, .68, z0), (x1, .68, z0), (x1, .68, z1), (x0, .68, z1)], [], [(0, 1, 2, 3)])
    mesh.materials.append(material)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


def _text(collection, body, x, z, size, material):
    data = bpy.data.curves.new("Catalog label font", "FONT")
    data.body = body
    data.size = size
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.extrude = 0
    data.materials.append(material)
    obj = bpy.data.objects.new("Catalog label | " + body, data)
    collection.objects.link(obj)
    # Keep lettering nearly coplanar with the card. A text plane far in front
    # shifts down in this angled catalog camera and clips against the footer.
    obj.location = (x, .66, z)
    obj.rotation_euler = (math.pi / 2, 0, 0)
    return obj


def render_asset_review_sheet(group_name, assets, output_path: Path):
    """Render a tight, centered catalog page for (asset_id, label, collection)."""
    assets = list(assets)
    if not assets:
        raise ValueError(f"no catalog assets supplied for {group_name}")
    columns, rows = _grid_for(len(assets))
    grid_width = columns * CELL_W
    grid_height = rows * CELL_H

    scene = bpy.data.scenes.new(f"ASSET REVIEW | {group_name}")
    scene.render.engine = ("BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in
                           bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
                           else "BLENDER_EEVEE")
    scene.render.resolution_x = 2400
    scene.render.resolution_y = round(scene.render.resolution_x / (grid_width / grid_height))
    scene.render.resolution_percentage = 80
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"

    world = bpy.data.worlds.new(f"Asset review world | {group_name}")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (.11, .13, .15, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = .48
    scene.world = world

    stage = bpy.data.collections.new(f"Asset review stage | {group_name}")
    scene.collection.children.link(stage)
    card_mat = _material(f"Asset review card | {group_name}", (.72, .74, .72), .72)
    label_mat = _material(f"Asset review lettering | {group_name}", (.018, .025, .026), .72)

    for index, (_, label, source_collection) in enumerate(assets):
        row = index // columns
        in_row = index % columns
        items_in_row = min(columns, len(assets) - row * columns)
        row_offset = (columns - items_in_row) / 2
        col = in_row + row_offset
        cx = (col - (columns - 1) / 2) * CELL_W
        base_z = (rows - 1 - row) * CELL_H
        x0 = cx - CELL_W * .47
        x1 = cx + CELL_W * .47
        z0 = base_z
        z1 = base_z + CARD_H
        _mesh_card(stage, "Asset review background card", x0, x1, z0, z1, card_mat)

        bounds = _bounds(source_collection)
        if bounds:
            lo, hi = bounds
            size = hi - lo
            factor = 1.35 / max(size.x, size.y, size.z, .01)
            instance = bpy.data.objects.new("Asset review instance | " + label, None)
            instance.instance_type = "COLLECTION"
            instance.instance_collection = source_collection
            instance.scale = (factor, factor, factor)
            instance.location = (
                cx - (lo.x + hi.x) * .5 * factor,
                -(lo.y + hi.y) * .5 * factor,
                base_z + .52 - lo.z * factor,
            )
            stage.objects.link(instance)

        label_size = min(.112, 2.95 / (max(1, len(label)) * .58))
        _text(stage, label, cx, base_z + .21, label_size, label_mat)

    center_z = (rows - 1) * CELL_H * .5 + CARD_H * .5
    camera_data = bpy.data.cameras.new(f"Asset review camera | {group_name}")
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = grid_width + .50
    camera = bpy.data.objects.new(f"Asset review camera | {group_name}", camera_data)
    camera.location = (0, -34, center_z + 7.5)
    camera.rotation_euler = (Vector((0, 0, center_z)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    stage.objects.link(camera)
    scene.camera = camera

    for name, location, power, size in (
        ("Catalog key softbox", (-5, -8, center_z + 7), 1900, 8),
        ("Catalog fill softbox", (6, -4, center_z + 3), 1000, 7),
        ("Catalog rim softbox", (0, 4, center_z + 7), 1400, 8),
    ):
        light_data = bpy.data.lights.new(f"{name} | {group_name}", "AREA")
        light_data.energy = power
        light_data.shape = "DISK"
        light_data.size = size
        light_data.use_shadow = True
        light = bpy.data.objects.new(f"{name} | {group_name}", light_data)
        light.location = location
        light.rotation_euler = (Vector((0, 0, center_z)) - light.location).to_track_quat("-Z", "Y").to_euler()
        stage.objects.link(light)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(output_path)
    bpy.ops.render.render(scene=scene.name, write_still=True)
    return {
        "path": str(output_path),
        "columns": columns,
        "rows": rows,
        "assets": len(assets),
        "dimensions_px": [scene.render.resolution_x * scene.render.resolution_percentage // 100,
                          scene.render.resolution_y * scene.render.resolution_percentage // 100],
    }
