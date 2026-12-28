#!/usr/bin/env python3
"""Export the four shared-rig EP002 stickman variants to animated GLB files."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy


def out_dir():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return Path(args[0]).expanduser().resolve() if args else Path("local-assets/created/EP002/stickman-v01").resolve()


def roles_to_export():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    roles = ["suami", "istri", "kurir", "penjaga_warung"]
    if "--roles" in args:
        index = args.index("--roles")
        roles = [role.strip().lower() for role in args[index + 1].split(",") if role.strip()]
    unknown = sorted(set(roles) - {"suami", "istri", "kurir", "penjaga_warung"})
    if unknown:
        raise ValueError(f"Unknown role(s): {', '.join(unknown)}")
    return roles


def main():
    output = out_dir()
    master = output / "stickman_master.blend"
    reports = []
    for role in roles_to_export():
        bpy.ops.wm.open_mainfile(filepath=str(master))
        collection = next(c for c in bpy.data.collections if c.name.startswith("CHAR | ") and role.replace("_", " ").title() in c.name)
        rig = next(o for o in collection.objects if o.type == "ARMATURE")
        own_actions = set(json.loads(rig["actions"]).values())
        for action in list(bpy.data.actions):
            if action.name not in own_actions:
                bpy.data.actions.remove(action)
        bpy.ops.object.select_all(action="DESELECT")
        for obj in collection.objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = rig
        path = output / f"{role}.glb"
        result = bpy.ops.export_scene.gltf(
            filepath=str(path), export_format="GLB", use_selection=True,
            export_animations=True, export_animation_mode="ACTIONS", export_extra_animations=True,
            export_skins=True, export_all_influences=True, export_yup=True,
            export_cameras=False, export_lights=False, export_materials="EXPORT",
            # Bake non-armature modifiers such as the curved apron bevel;
            # the armature remains a skinned rig with sampled animation.
            export_apply=True, export_current_frame=False, export_frame_range=False,
            export_force_sampling=True, export_optimize_animation_size=False,
        )
        if "FINISHED" not in result or not path.is_file():
            raise RuntimeError(f"GLB export failed for {role}: {result}")
        reports.append({"role": role, "path": path.name, "bytes": path.stat().st_size,
                        "rig": rig.name, "bone_count": len(rig.data.bones),
                        "actions_in_blend": json.loads(rig["actions"])})
    (output / "stickman-glb-export-report.json").write_text(json.dumps({
        "schema_version": "1.0", "format": "glTF binary GLB", "exporter": "Blender 5.3.1 glTF 2.0",
        "animation_mode": "ACTIONS", "variants": reports,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"STICKMAN_GLB_EXPORTED variants={len(reports)} total_bytes={sum(x['bytes'] for x in reports)}")


if __name__ == "__main__":
    main()
