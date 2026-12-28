"""Inspect the freely downloadable Quaternius UAL standard GLB in Blender.

Run from the repository root with the Blender executable and `--background --python`.
This is an import/rig compatibility check only; it does not create a production scene.
"""
import json
import os
import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SOURCE = os.path.join(
    ROOT,
    "local-assets/collected/EP002/source-assets/quaternius/"
    "Universal_Animation_Library_Standard/Universal Animation Library[Standard]/"
    "Unreal-Godot/UAL1_Standard.glb",
)
CHARACTER = os.path.join(ROOT, "local-assets/created/EP002/characters/suami.blend")
OUT = os.path.join(ROOT, "local-assets/collected/EP002/source-assets/quaternius/validation.json")

bpy.ops.wm.open_mainfile(filepath=CHARACTER)
mpfb = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
if mpfb is None:
    raise RuntimeError("Character file contains no armature")
mpfb_names = [b.name for b in mpfb.data.bones]
mpfb_names_lower = {n.lower() for n in mpfb_names}

bpy.ops.import_scene.gltf(filepath=SOURCE)
ual_rigs = [o for o in bpy.context.scene.objects if o.type == "ARMATURE" and o != mpfb]
actions = sorted(bpy.data.actions, key=lambda a: a.name)
rig_reports = []
for rig in ual_rigs:
    names = [b.name for b in rig.data.bones]
    exact = sorted(set(names) & set(mpfb_names))
    lower = sorted({n.lower() for n in names} & mpfb_names_lower)
    rig_reports.append({
        "name": rig.name,
        "bone_count": len(names),
        "bone_names": names,
        "exact_bone_name_overlap": len(exact),
        "casefold_bone_name_overlap": len(lower),
        "exact_overlap_names": exact,
        "casefold_overlap_names": lower,
        "dimensions": [round(float(v), 5) for v in rig.dimensions],
        "scale": [round(float(v), 5) for v in rig.scale],
    })

report = {
    "source": os.path.relpath(SOURCE, ROOT),
    "blender_version": bpy.app.version_string,
    "status": "PASS_IMPORT" if ual_rigs and actions else "FAIL_IMPORT_CONTENT",
    "mpfb_rig": {"name": mpfb.name, "bone_count": len(mpfb_names), "bone_names": mpfb_names},
    "ual_rigs": rig_reports,
    "action_count": len(actions),
    "actions": [{"name": a.name, "frames": list(a.frame_range)} for a in actions],
    "compatibility_note": "Rig/animation imports are verified; skinning retarget to EP002 characters requires a separate deformation review.",
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
print(json.dumps({"status": report["status"], "rigs": rig_reports, "action_count": len(actions), "actions": report["actions"][:12]}, ensure_ascii=False, indent=2))
