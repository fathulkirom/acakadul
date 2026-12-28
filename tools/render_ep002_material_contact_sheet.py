"""Render a Blender contact sheet for the original EP002 procedural materials."""
from pathlib import Path
import json
import math
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"local-assets/created/EP002/asset-library"
LIB=OUT/"ep002_modular_asset_library.blend"
REPORT=OUT/"generated-asset-library-report.json"
bpy.ops.wm.open_mainfile(filepath=str(LIB))
data=json.loads(REPORT.read_text(encoding="utf-8"))
materials=[]
for item in data["material_library"]["materials"]:
    material=bpy.data.materials.get(item["name"])
    if material:materials.append(material)
scene=bpy.data.scenes.new("MATERIAL CONTACT SHEET | EP002")
scene.render.engine="BLENDER_EEVEE"
scene.render.resolution_x=2400;scene.render.resolution_y=2000;scene.render.resolution_percentage=80
scene.render.image_settings.file_format="PNG";scene.view_settings.view_transform="AgX"
world=bpy.data.worlds.new("Material sheet world");world.use_nodes=True
world.node_tree.nodes.get("Background").inputs["Color"].default_value=(.15,.17,.18,1)
world.node_tree.nodes.get("Background").inputs["Strength"].default_value=.65
scene.world=world
stage=bpy.data.collections.new("Material swatches and lettering");scene.collection.children.link(stage)
label_mat=bpy.data.materials.new("Catalog typography | warm charcoal")
label_mat.diffuse_color=(.035,.045,.05,1);label_mat.use_nodes=True
label_mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.035,.045,.05,1)
cols=6;spacing_x=2.20;spacing_z=1.56;rows=math.ceil(len(materials)/cols)
for index,material in enumerate(materials):
    row=index//cols;col=index%cols
    x=(col-(cols-1)/2)*spacing_x;z=(rows-1-row)*spacing_z
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=28,radius=.43,location=(x,0,z+.34))
    sphere=bpy.context.object
    for old in list(sphere.users_collection):old.objects.unlink(sphere)
    stage.objects.link(sphere);sphere.name="Material swatch | "+material.name
    sphere.data.materials.append(material)
    for face in sphere.data.polygons:face.use_smooth=True
    curve=bpy.data.curves.new("Material name","FONT");curve.body=material.name;curve.size=.095;curve.align_x="CENTER";curve.align_y="CENTER"
    label=bpy.data.objects.new("Label | "+material.name,curve);stage.objects.link(label)
    label.location=(x,-.02,z-.29);label.rotation_euler=(math.pi/2,0,0)
    curve.materials.append(label_mat)
camera_data=bpy.data.cameras.new("Material sheet camera");camera_data.type="ORTHO";camera_data.ortho_scale=14.4
camera=bpy.data.objects.new("Material sheet camera",camera_data);stage.objects.link(camera)
center_z=(rows-1)*spacing_z*.5+.30
camera.location=(0,-28,center_z+4);camera.rotation_euler=(Vector((0,0,center_z))-camera.location).to_track_quat("-Z","Y").to_euler()
scene.camera=camera
for name,loc,power,size in (("Key",(-5,-7,8),2100,7),("Fill",(6,-5,5),1200,6),("Rim",(0,4,7),1600,6)):
    light_data=bpy.data.lights.new(name,"AREA");light_data.energy=power;light_data.shape="DISK";light_data.size=size
    light=bpy.data.objects.new(name,light_data);stage.objects.link(light);light.location=loc
    light.rotation_euler=(Vector((0,0,center_z))-light.location).to_track_quat("-Z","Y").to_euler()
path=OUT/"contact-sheets"/"procedural-materials.png";path.parent.mkdir(parents=True,exist_ok=True)
scene.render.filepath=str(path)
bpy.ops.render.render(scene=scene.name,write_still=True)
data["material_library"]["contact_sheet"]=str(path.relative_to(ROOT))
data["material_library"]["rendered_in_blender"]=bpy.app.version_string
REPORT.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"status":"PASS_RENDERED","materials":len(materials),"contact_sheet":str(path.relative_to(ROOT))}))
