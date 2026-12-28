"""Render one Blender thumbnail for every standalone EP002 custom asset."""
from pathlib import Path
import json
import math
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parent.parent
LIB=ROOT/"local-assets/created/EP002/asset-library/ep002_modular_asset_library.blend"
REPORT=ROOT/"local-assets/created/EP002/asset-library/generated-asset-library-report.json"
THUMBS=ROOT/"local-assets/created/EP002/asset-library/thumbnails"
THUMBS.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(LIB))
data=json.loads(REPORT.read_text(encoding="utf-8"))
root=bpy.data.collections.get("EP002 ASSET LIBRARY | standalone modular assets")
root.hide_viewport=False;root.hide_render=False
bpy.context.view_layer.update()

def bounds(collection):
    pts=[]
    for obj in collection.all_objects:
        if obj.type!="MESH":continue
        for corner in obj.bound_box:pts.append(obj.matrix_world@Vector(corner))
    lo=Vector((min(v.x for v in pts),min(v.y for v in pts),min(v.z for v in pts)))
    hi=Vector((max(v.x for v in pts),max(v.y for v in pts),max(v.z for v in pts)))
    return lo,hi

preview=bpy.data.scenes.new("ASSET THUMBNAILS | Blender renders")
preview.render.engine="BLENDER_EEVEE"
preview.render.resolution_x=640;preview.render.resolution_y=640;preview.render.resolution_percentage=100
preview.render.image_settings.file_format="PNG"
preview.view_settings.view_transform="AgX"
preview.render.film_transparent=False
world=bpy.data.worlds.new("Asset thumbnail studio world");world.use_nodes=True
world.node_tree.nodes.get("Background").inputs["Color"].default_value=(.56,.60,.62,1)
world.node_tree.nodes.get("Background").inputs["Strength"].default_value=.72
preview.world=world
stage=bpy.data.collections.new("Single asset preview stage");preview.collection.children.link(stage)
inst=bpy.data.objects.new("One asset collection instance",None)
inst.instance_type="COLLECTION";stage.objects.link(inst)
camera_data=bpy.data.cameras.new("Asset thumbnail camera");camera_data.type="ORTHO";camera_data.ortho_scale=2.10
camera=bpy.data.objects.new("Asset thumbnail camera",camera_data);stage.objects.link(camera);preview.camera=camera
camera.location=(0,-5.2,1.3);camera.rotation_euler=(Vector((0,0,0))-camera.location).to_track_quat("-Z","Y").to_euler()
camera_data.lens=55;camera_data.clip_start=.01;camera_data.clip_end=200
target=(0,0,0)
for name,location,energy,size in (("Key",(-3,-4,5),900,4),("Fill",(4,-2,2.5),500,3),("Rim",(0,3,4),700,3)):
    light_data=bpy.data.lights.new("Thumbnail "+name,"AREA");light_data.energy=energy;light_data.shape="DISK";light_data.size=size
    light=bpy.data.objects.new("Thumbnail "+name,light_data);stage.objects.link(light);light.location=location
    light.rotation_euler=(Vector(target)-light.location).to_track_quat("-Z","Y").to_euler()

for index,record in enumerate(data["assets"],1):
    collection=bpy.data.collections[record["asset_id"]]
    lo,hi=bounds(collection);extent=hi-lo;factor=1.45/max(extent.x,extent.y,extent.z,.01)
    inst.instance_collection=collection;inst.scale=(factor,factor,factor)
    inst.location=(-(lo.x+hi.x)*.5*factor,-(lo.y+hi.y)*.5*factor,-(lo.z+hi.z)*.5*factor)
    preview.render.filepath=str(THUMBS/(record["asset_id"]+".png"))
    bpy.ops.render.render(scene=preview.name,write_still=True)
    record["thumbnail"]={"path":str((THUMBS/(record["asset_id"]+".png")).relative_to(ROOT)),
                          "bytes":(THUMBS/(record["asset_id"]+".png")).stat().st_size,
                          "rendered_in_blender":bpy.app.version_string}
    if index%10==0:print(f"Rendered {index}/{len(data['assets'])} Blender thumbnails")

REPORT.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"status":"PASS_RENDERED","thumbnail_count":len(data["assets"]),"directory":str(THUMBS)},ensure_ascii=False))
