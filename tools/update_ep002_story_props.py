#!/usr/bin/env python3
"""Repair authored scale and legibility in targeted EP002 story props.

This targeted updater changes only two fictional money notes and household
scissors, their GLBs, and corresponding local report records. It does not
regenerate the 77-asset library.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "local-assets/created/EP002/asset-library"
LIBRARY = OUT / "ep002_modular_asset_library.blend"
REPORT = OUT / "generated-asset-library-report.json"


def checksum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def ensure_material(name: str, color: tuple[float, float, float], roughness: float) -> bpy.types.Material:
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1.0)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    return material


def apply_material(obj: bpy.types.Object, material: bpy.types.Material) -> None:
    obj.data.materials.clear()
    obj.data.materials.append(material)


def export_collection(collection: bpy.types.Collection, output: Path) -> None:
    collection_states = {item.name: (item.hide_viewport, item.hide_render) for item in bpy.data.collections}
    for item in bpy.data.collections:
        item.hide_viewport = False
        item.hide_render = False
    bpy.ops.object.select_all(action="DESELECT")
    selected = []
    try:
        for obj in collection.all_objects:
            if obj.type in {"MESH", "FONT", "EMPTY"}:
                obj.hide_set(False)
                obj.select_set(True)
                selected.append(obj)
        if not selected:
            raise RuntimeError(f"No exportable objects in {collection.name}")
        bpy.context.view_layer.objects.active = next((obj for obj in selected if obj.type == "EMPTY"), selected[0])
        bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB", use_selection=True,
                                  export_animations=False, export_cameras=False, export_lights=False)
    finally:
        bpy.ops.object.select_all(action="DESELECT")
        for item in bpy.data.collections:
            item.hide_viewport, item.hide_render = collection_states[item.name]


def main() -> None:
    if not LIBRARY.is_file() or not REPORT.is_file():
        raise SystemExit("Existing EP002 asset library/report is missing")
    bpy.ops.wm.open_mainfile(filepath=str(LIBRARY))

    colors = {
        "Paper | emerald fictional prop note": ((.075, .34, .25), .82),
        "Paper | ochre fictional prop note": ((.72, .43, .11), .82),
        "Ink | deep green fictional prop note": ((.018, .105, .068), .58),
        "Ink | dark umber fictional prop note": ((.16, .065, .018), .58),
    }
    materials = {name: ensure_material(name, color, roughness)
                 for name, (color, roughness) in colors.items()}
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    report_by_id = {item["asset_id"]: item for item in report["assets"]}
    designs = {
        "prop_rp20000": {
            "denomination": "Rp20.000",
            "paper": "Paper | emerald fictional prop note",
            "ink": "Ink | deep green fictional prop note",
            "border": "Ink | deep green fictional prop note",
        },
        "prop_rp2000": {
            "denomination": "Rp2.000",
            "paper": "Paper | ochre fictional prop note",
            "ink": "Ink | dark umber fictional prop note",
            "border": "Ink | dark umber fictional prop note",
        },
    }

    for asset_id, design in designs.items():
        collection = bpy.data.collections.get(asset_id)
        if collection is None or asset_id not in report_by_id:
            raise RuntimeError(f"Asset collection/report record missing: {asset_id}")
        for obj in collection.all_objects:
            if obj.type == "MESH" and "cotton paper" in obj.name.lower():
                apply_material(obj, materials[design["paper"]])
            elif obj.type == "MESH" and "inner border" in obj.name.lower():
                apply_material(obj, materials[design["border"]])
            elif obj.type == "MESH" and "center panel" in obj.name.lower():
                obj.dimensions = (.119, .046, .002)
                apply_material(obj, bpy.data.materials["Paper | warm matte label"])
            elif obj.type == "FONT" and "denomination" in obj.name.lower():
                obj.data.body = design["denomination"]
                obj.data.size = .026
                obj.location = (0, -.006, .0155)
                apply_material(obj, materials[design["ink"]])
            elif obj.type == "FONT" and "legal clarity" in obj.name.lower():
                obj.data.body = "PROP"
                obj.data.size = .009
                obj.location = (0, .028, .0155)
                apply_material(obj, bpy.data.materials["Polymer | brick red"])

        rosettes = [obj for obj in collection.all_objects
                    if obj.type == "MESH" and "corner rosette" in obj.name.lower()]
        rosette_positions = [(-.064, -.025), (-.064, .025), (.064, -.025), (.064, .025)]
        if len(rosettes) != 4:
            raise RuntimeError(f"Expected four decorative corner details in {asset_id}")
        for obj, (x, y) in zip(rosettes, rosette_positions):
            obj.location = (x, y, .015)
            for polygon in obj.data.polygons:
                polygon.use_smooth = True

        record = report_by_id[asset_id]
        meshes = [obj for obj in collection.all_objects if obj.type == "MESH"]
        bpy.context.view_layer.update()
        points = [obj.matrix_world @ Vector(corner)
                  for obj in meshes for corner in obj.bound_box]
        lo = tuple(min(point[axis] for point in points) for axis in range(3))
        hi = tuple(max(point[axis] for point in points) for axis in range(3))
        record["dimensions_m"] = [round(hi[i] - lo[i], 4) for i in range(3)]
        record["bounds_min_m"] = [round(value, 4) for value in lo]
        record["bounds_max_m"] = [round(value, 4) for value in hi]
        record["vertex_count"] = sum(len(obj.data.vertices) for obj in meshes)
        record["mesh_object_count"] = len(meshes)
        record["polygon_count"] = sum(len(obj.data.polygons) for obj in meshes)
        record["material_names"] = sorted({material.name for obj in meshes for material in obj.data.materials if material})
        record["details"] = (
            "Fictional story cash prop with a large centered readable denomination, distinct colorway, "
            "and visible PROP mark; not a reproduction of Indonesian legal tender."
        )
        record["visual_design_revision"] = "v2 | denomination legibility and color distinction"
        output = ROOT / record["glb"]["path"]
        export_collection(collection, output)
        record["glb"] = {"path": record["glb"]["path"], "bytes": output.stat().st_size,
                         "sha256": checksum(output)}
        record["validation_status"] = "UPDATED_PENDING_FRESH_REIMPORT"

    scissors_id = "household_scissors"
    scissors_collection = bpy.data.collections.get(scissors_id)
    if scissors_collection is None or scissors_id not in report_by_id:
        raise RuntimeError("Household scissors collection/report record is missing")
    scissors_root = next((obj for obj in scissors_collection.objects if obj.type == "EMPTY"), None)
    if scissors_root is None:
        raise RuntimeError("Household scissors asset pivot is missing")
    # Original geometry spanned about 56 cm; the authored hand prop should be
    # about 22–25 cm. Some children store a parent-inverse compensation matrix,
    # so scale each child transform after normalizing that matrix instead of
    # scaling only the collection empty.
    old_scissors_dims = report_by_id[scissors_id].get("dimensions_m", [])
    scale_factor = .4 if old_scissors_dims and max(old_scissors_dims) > .4 else 1.0
    scissors_root.scale = (1, 1, 1)
    if not scissors_root.get("ep002_hand_scale_correction"):
        for obj in scissors_collection.all_objects:
            if obj == scissors_root:
                continue
            obj.matrix_parent_inverse = Matrix.Identity(4)
            if scale_factor != 1.0:
                obj.location *= scale_factor
                obj.scale *= scale_factor
        scissors_root["ep002_hand_scale_correction"] = scale_factor
    scissors_meshes = [obj for obj in scissors_collection.all_objects if obj.type == "MESH"]
    bpy.context.view_layer.update()
    scissors_points = [obj.matrix_world @ Vector(corner)
                       for obj in scissors_meshes for corner in obj.bound_box]
    scissors_lo = tuple(min(point[axis] for point in scissors_points) for axis in range(3))
    scissors_hi = tuple(max(point[axis] for point in scissors_points) for axis in range(3))
    scissors_record = report_by_id[scissors_id]
    scissors_record["dimensions_m"] = [round(scissors_hi[i] - scissors_lo[i], 4) for i in range(3)]
    scissors_record["bounds_min_m"] = [round(value, 4) for value in scissors_lo]
    scissors_record["bounds_max_m"] = [round(value, 4) for value in scissors_hi]
    scissors_record["vertex_count"] = sum(len(obj.data.vertices) for obj in scissors_meshes)
    scissors_record["mesh_object_count"] = len(scissors_meshes)
    scissors_record["polygon_count"] = sum(len(obj.data.polygons) for obj in scissors_meshes)
    scissors_record["material_names"] = sorted({material.name for obj in scissors_meshes
                                                 for material in obj.data.materials if material})
    scissors_record["details"] = "Compact hand-sized household scissors with shaped blades, central screw, finger loops and molded grips."
    scissors_record["visual_design_revision"] = "v2 | hand-scale correction from 56 cm"
    scissors_output = ROOT / scissors_record["glb"]["path"]
    export_collection(scissors_collection, scissors_output)
    scissors_record["glb"] = {"path": scissors_record["glb"]["path"],
                               "bytes": scissors_output.stat().st_size,
                               "sha256": checksum(scissors_output)}
    scissors_record["validation_status"] = "UPDATED_PENDING_FRESH_REIMPORT"

    # Unhide only the source catalog tree in memory, then save the authored
    # source. The catalog remains a blank scene when opened.
    root = bpy.data.collections.get("EP002 ASSET LIBRARY | standalone modular assets")
    if root:
        root.hide_viewport = True
        root.hide_render = True
    bpy.ops.wm.save_as_mainfile(filepath=str(LIBRARY), compress=True)
    report["library_blend"]["bytes"] = LIBRARY.stat().st_size
    report["library_blend"]["sha256"] = checksum(LIBRARY)
    material_names = {item["name"] for item in report["material_library"].get("materials", [])}
    material_names.update(materials)
    material_path = ROOT / report["material_library"]["path"]
    missing_materials = sorted(name for name in material_names if bpy.data.materials.get(name) is None)
    if missing_materials:
        with bpy.data.libraries.load(str(material_path), link=False) as (data_from, data_to):
            data_to.materials = [name for name in data_from.materials if name in missing_materials]
    available_materials = {name: bpy.data.materials.get(name) for name in material_names}
    available_materials = {name: material for name, material in available_materials.items() if material}
    bpy.data.libraries.write(material_path.as_posix(),
                             set(available_materials.values()),
                             fake_user=True, compress=True)
    report["material_library"]["bytes"] = material_path.stat().st_size
    report["material_library"]["sha256"] = checksum(material_path)
    material_report = report["material_library"].setdefault("materials", [])
    reported = {item["name"] for item in material_report}
    for name in sorted(available_materials):
        if name not in reported:
            report["material_library"].setdefault("materials", []).append(
                {"name": name, "license": "Original procedural Blender shader"})
    report["targeted_visual_repairs"] = {
        "assets": [*designs, scissors_id],
        "root_causes": [
            "small denomination text sat at the long edge on near-identical pale-green notes",
            "scissors geometry spanned about 56 cm, too large for a hand prop",
        ],
        "fixes": [
            "large centered denomination on wider matte panel, distinct green and ochre note colors, visible PROP label",
            "scissor geometry reduced to hand scale in the generator; existing saved collection root and GLB updated",
        ],
        "scope": "only two authored story-money assets and household scissors; remaining 74 assets were not regenerated",
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "UPDATED", "assets": [*designs, scissors_id],
                      "library_bytes": LIBRARY.stat().st_size,
                      "library_sha256": checksum(LIBRARY)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
