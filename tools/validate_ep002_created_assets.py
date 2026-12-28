"""Re-import every custom EP002 GLB and verify the saved Blender library."""
from pathlib import Path
import hashlib
import json
import math
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parent.parent
LIB=ROOT/"local-assets/created/EP002/asset-library/ep002_modular_asset_library.blend"
REPORT=ROOT/"local-assets/created/EP002/asset-library/generated-asset-library-report.json"
OUT=ROOT/"local-assets/created/EP002/asset-library/validation.json"
data=json.loads(REPORT.read_text(encoding="utf-8"))

def sha256(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()

bpy.ops.wm.read_factory_settings(use_empty=True)
results=[]
for i,record in enumerate(data["assets"],1):
    path=ROOT/record["glb"]["path"]
    file_ok=path.is_file() and path.stat().st_size==record["glb"]["bytes"] and sha256(path)==record["glb"]["sha256"]
    if not file_ok:
        results.append({"asset_id":record["asset_id"],"status":"FAIL_FILE_CHECK","path":str(path)})
        continue
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    bpy.context.view_layer.update()
    imported=[obj for obj in bpy.data.objects if obj not in before]
    meshes=[obj for obj in imported if obj.type=="MESH"]
    vertices=sum(len(obj.data.vertices) for obj in meshes)
    faces=sum(len(obj.data.polygons) for obj in meshes)
    materials=sorted({mat.name for obj in meshes for mat in obj.data.materials if mat})
    points=[]
    for obj in meshes:
        for corner in obj.bound_box:points.append(obj.matrix_world@Vector(corner))
    if points:
        lo=Vector((min(p.x for p in points),min(p.y for p in points),min(p.z for p in points)))
        hi=Vector((max(p.x for p in points),max(p.y for p in points),max(p.z for p in points)))
        dimensions=hi-lo
        finite=all(math.isfinite(v) for p in points for v in p)
        nonzero=all(v>.0001 for v in dimensions)
    else:
        dimensions=Vector((0,0,0));finite=False;nonzero=False
    ok=bool(meshes and vertices and faces and finite and nonzero)
    results.append({"asset_id":record["asset_id"],"status":"PASS_REIMPORT" if ok else "FAIL_GEOMETRY",
                    "glb_bytes":path.stat().st_size,"sha256":record["glb"]["sha256"],
                    "imported_objects":len(imported),"mesh_objects":len(meshes),"vertices":vertices,"faces":faces,
                    "materials":materials,"dimensions_m_reimported":[round(float(v),5) for v in dimensions],
                    "finite_bounds":finite,"nonzero_dimensions":nonzero})
    for obj in imported:
        bpy.data.objects.remove(obj,do_unlink=True)
    if i%10==0:print(f"Validated {i}/{len(data['assets'])} GLBs")

glb_pass=sum(x["status"]=="PASS_REIMPORT" for x in results)
glb_fail=len(results)-glb_pass
bpy.ops.wm.open_mainfile(filepath=str(LIB))
source_root=bpy.data.collections.get("EP002 ASSET LIBRARY | standalone modular assets")
source_collections=[]
if source_root:
    for child in source_root.children:
        source_collections.extend(list(child.children))
blend_ok=bool(source_root and len(source_collections)==len(data["assets"]))
report={"schema_version":"1.0","blender_version":bpy.app.version_string,
        "library_blend":{"path":str(LIB.relative_to(ROOT)),"opens_in_blender":blend_ok,
                         "source_asset_collection_count":len(source_collections)},
        "glb_count":len(results),"glb_pass_count":glb_pass,"glb_fail_count":glb_fail,
        "status":"PASS" if blend_ok and glb_fail==0 else "FAIL",
        "assets":results}
OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"status":report["status"],"library_opens":blend_ok,"asset_collections":len(source_collections),
                  "glb_pass":glb_pass,"glb_fail":glb_fail,"report":str(OUT)},ensure_ascii=False,indent=2))
