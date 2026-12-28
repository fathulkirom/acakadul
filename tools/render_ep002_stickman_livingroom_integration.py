#!/usr/bin/env python3
"""Append one stickman into the existing EP002 living-room asset blockout and render a still."""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
CREATED = ROOT / "local-assets/created/EP002"
ENVIRONMENT_BLEND = CREATED / "acakadul_ep002_cinematic_project.blend"


def candidate_dir():
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return Path(values[0]).expanduser().resolve() if values else CREATED / "stickman-master-v02"


CANDIDATE = candidate_dir()
MASTER_BLEND = CANDIDATE / "stickman_master.blend"
OUT_DIR = CANDIDATE / "integration"
OUT_BLEND = OUT_DIR / "living-room-stickman-integration.blend"
OUT_RENDER = OUT_DIR / "living-room-stickman.png"


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def make_phone(location):
    body_mat = bpy.data.materials.new("Integration | matte graphite phone")
    body_mat.diffuse_color = (.035, .045, .055, 1)
    body_mat.use_nodes = True
    body_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.035, .045, .055, 1)
    body_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .24
    screen_mat = bpy.data.materials.new("Integration | generic no-brand phone screen")
    screen_mat.diffuse_color = (.08, .18, .24, 1)
    screen_mat.use_nodes = True
    screen_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.08, .18, .24, 1)
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    body = bpy.context.object
    body.name = "Integration prop | unbranded phone"
    body.dimensions = (.108, .022, .18)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    body.data.materials.append(body_mat)
    bevel = body.modifiers.new("Rounded phone edge", "BEVEL")
    bevel.width = .008
    bevel.segments = 4
    body.modifiers.new("Phone normals", "WEIGHTED_NORMAL")
    bpy.ops.mesh.primitive_cube_add(size=1, location=(location[0], location[1] - .013, location[2]))
    screen = bpy.context.object
    screen.name = "Integration prop | screen"
    screen.dimensions = (.092, .003, .158)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    screen.data.materials.append(screen_mat)
    bevel = screen.modifiers.new("Screen edge", "BEVEL")
    bevel.width = .002
    bevel.segments = 2


def append_role(role):
    collection_name = f"CHAR | {role} | Volumetric Stickman"
    with bpy.data.libraries.load(str(MASTER_BLEND), link=False) as (src, dst):
        if collection_name not in src.collections:
            raise RuntimeError(f"Collection not found in stickman master: {collection_name}")
        dst.collections = [collection_name]
        dst.actions = list(src.actions)
    collection = bpy.data.collections.get(collection_name)
    if collection is None:
        raise RuntimeError("Appended stickman collection did not load")
    bpy.context.scene.collection.children.link(collection)
    rig = next(o for o in collection.objects if o.type == "ARMATURE")
    role_actions = json.loads(rig.get("actions", "{}"))
    action = bpy.data.actions.get(role_actions["Sit On Sofa"])
    if action is None:
        raise RuntimeError("Sit On Sofa action is missing after append")
    rig.animation_data_create()
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    return collection, rig


def make_integration_camera(scene, rig):
    name = "EP002 | Stickman family-room integration"
    data = bpy.data.cameras.new(name)
    data.lens = 42
    data.dof.use_dof = True
    data.dof.focus_object = rig
    data.dof.aperture_fstop = 5.6
    camera = bpy.data.objects.new(name, data)
    scene.collection.objects.link(camera)
    camera.location = (-.35, -6.6, 2.65)
    target = (-.5, -.55, 1.15)
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    return camera


def main():
    if not ENVIRONMENT_BLEND.is_file() or not MASTER_BLEND.is_file():
        raise SystemExit("Missing environment or stickman master blend")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(ENVIRONMENT_BLEND))
    scene = bpy.context.scene

    legacy_prefixes = ("SUAMI |", "ISTRI |", "KURIR |", "PENJAGA WARUNG |")
    legacy_objects = [o for o in list(bpy.data.objects) if o.name.startswith(legacy_prefixes)]
    legacy_names = [o.name for o in legacy_objects]
    for obj in legacy_objects:
        bpy.data.objects.remove(obj, do_unlink=True)
    source_phone_objects = [o for o in list(bpy.data.objects)
                            if o.name.startswith(("Phone | sofa shopping", "Smartphone"))]
    for obj in source_phone_objects:
        bpy.data.objects.remove(obj, do_unlink=True)
    for coll in list(bpy.data.collections):
        if coll.name.startswith(legacy_prefixes) or coll.name == "01 CHARACTERS | original four-person cast":
            bpy.data.collections.remove(coll)

    collection, rig = append_role("Suami")
    # Use the seated hold frame, not the transition's standing first frame.
    scene.frame_set(16)
    # The blockout sofa has a deep back; seat the character on the camera-side
    # half of the cushion so the back does not hide the torso in the test shot.
    anchor = bpy.data.objects.new("EP002 | sofa seat placement", None)
    scene.collection.objects.link(anchor)
    anchor.location = (0, -.95, 0)
    rig.parent = anchor
    rig.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    hand_world = rig.matrix_world @ rig.pose.bones["hand_ik.L"].matrix.translation
    make_phone(tuple(hand_world))
    scene.camera = make_integration_camera(scene, rig)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 864
    scene.render.resolution_y = 1536
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .45
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 64
        scene.eevee.use_raytracing = True
    scene.render.filepath = str(OUT_RENDER)

    # The existing project is read as an environment/prop source only; save to a new local asset file.
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    bpy.ops.render.render(write_still=True)
    report = {
        "schema_version": "1.0",
        "status": "RENDERED; visual owner review pending",
        "preview_type": "single still asset integration checkpoint; not video production",
        "source_environment_blend": str(ENVIRONMENT_BLEND.relative_to(ROOT)),
        "source_environment_sha256": sha256(ENVIRONMENT_BLEND),
        "source_stickman_master": str(MASTER_BLEND.relative_to(ROOT)),
        "stickman_master_sha256": sha256(MASTER_BLEND),
        "legacy_actor_objects_removed_from_copy": legacy_names,
        "legacy_source_project_modified": False,
        "character_role": "suami",
        "rig": rig.name,
        "action": "Sit On Sofa", "action_frame": 16,
        "camera": scene.camera.name,
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "render_engine": scene.render.engine,
        "output_blend": str(OUT_BLEND.relative_to(ROOT)),
        "output_render": str(OUT_RENDER.relative_to(ROOT)),
        "production_video_started": False,
    }
    (OUT_DIR / "integration-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"STICKMAN_INTEGRATION_RENDERED camera={scene.camera.name} path={OUT_RENDER}")


if __name__ == "__main__":
    main()
