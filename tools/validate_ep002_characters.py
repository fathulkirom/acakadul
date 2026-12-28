"""Re-open EP002 character sources and re-import each exported GLB in Blender."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
CHAR_DIR = Path(os.environ.get("EP002_CHAR_OUT", str(ROOT / "local-assets/created/EP002/characters"))).expanduser()
PACK = json.loads((CHAR_DIR / "character-pack-report.json").read_text(encoding="utf-8"))
OUT = CHAR_DIR / "character-validation.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def action_curve_count(action: bpy.types.Action) -> int:
    # Blender 5.3 stores action curves in layered action channel bags.
    total = 0
    for layer in action.layers:
        for strip in layer.strips:
            for channelbag in getattr(strip, "channelbags", ()):
                total += len(channelbag.fcurves)
    return total


results = []
for item in PACK["characters"]:
    role = item["role"]
    display = item["display_name"]
    blend = ROOT / item["blend_path"]
    glb = ROOT / item["glb"]["path"]

    bpy.ops.wm.open_mainfile(filepath=str(blend))
    rigs = [obj for obj in bpy.data.objects if obj.type == "ARMATURE"]
    meshes = [obj for obj in bpy.data.objects if obj.type == "MESH"]
    rig = rigs[0] if len(rigs) == 1 else None
    body = next((obj for obj in meshes if "MPFB body" in obj.name and "high-poly" not in obj.name), None)
    bone_names = {bone.name for bone in rig.data.bones} if rig else set()
    actions = [action for action in bpy.data.actions if action.name.startswith(display + " |")]
    required_bones = ("root", "hand.L", "hand.R", "finger.L.1", "finger.R.1", "head", "jaw", "eye.L", "eye.R", "brow.L", "brow.R")
    action_curves = {action.name: action_curve_count(action) for action in actions}
    source_vertices = len(body.data.vertices) if body else 0
    source_shape_keys = len(body.data.shape_keys.key_blocks) if body and body.data.shape_keys else 0
    source_action_count = len(actions)
    source_ok = bool(
        rig and len(rig.data.bones) == item["armature_bones"] == 66
        and body and source_vertices >= 18000
        and body.data.shape_keys and len(body.data.shape_keys.key_blocks) > 1
        and all(name in bone_names for name in required_bones)
        and len(actions) == 12 and all(count > 0 for count in action_curves.values())
    )

    before = set(bpy.data.objects)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    imported = [obj for obj in bpy.data.objects if obj not in before]
    # Factory reset clears the pre-import set, so the set difference above is
    # intentionally only a convenience when Blender reuses the same session.
    if not imported:
        imported = list(bpy.data.objects)
    glb_rigs = [obj for obj in imported if obj.type == "ARMATURE"]
    glb_meshes = [obj for obj in imported if obj.type == "MESH"]
    glb_actions = [action for action in bpy.data.actions if action_curve_count(action) > 0]
    glb_bones = len(glb_rigs[0].data.bones) if len(glb_rigs) == 1 else 0
    glb_ok = bool(glb.is_file() and glb.stat().st_size > 0 and glb_meshes and glb_rigs and glb_bones == 66 and glb_actions)

    results.append({
        "role": role,
        "blend": {"path": str(blend.relative_to(ROOT)), "bytes": blend.stat().st_size,
                  "sha256": sha256(blend), "reopened": True, "rig_count": len(rigs),
                  "bones": len(bone_names), "body_vertices": source_vertices,
                  "body_shape_keys": source_shape_keys,
                  "action_count": source_action_count, "action_curve_counts": action_curves,
                  "required_bones_present": {name: name in bone_names for name in required_bones},
                  "status": "PASS" if source_ok else "FAIL"},
        "glb": {"path": str(glb.relative_to(ROOT)), "bytes": glb.stat().st_size if glb.is_file() else 0,
                "sha256": sha256(glb) if glb.is_file() else None, "reimported": True,
                "mesh_count": len(glb_meshes), "rig_count": len(glb_rigs), "bones": glb_bones,
                "animation_action_count": len(glb_actions), "status": "PASS" if glb_ok else "FAIL"},
    })
    print(f"CHARACTER_VALIDATED {role} blend={'PASS' if source_ok else 'FAIL'} glb={'PASS' if glb_ok else 'FAIL'}", flush=True)

overall = "PASS" if results and all(r["blend"]["status"] == r["glb"]["status"] == "PASS" for r in results) else "FAIL"
OUT.write_text(json.dumps({"schema_version": "1.0", "blender_version": bpy.app.version_string,
                           "status": overall, "characters": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"status": overall, "characters": len(results), "report": str(OUT)}, indent=2), flush=True)
