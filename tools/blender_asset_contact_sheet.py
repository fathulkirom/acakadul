"""Render a Blender preview for a CC0 ambientCG material archive.
Run from repository root with the Blender executable in background mode.
"""
import bpy
import math
import os
from mathutils import Vector

root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
asset_dir = os.path.join(root, "local-assets", "ambientcg", "Concrete001", "source")
out = os.path.join(root, "local-assets", "ambientcg", "Concrete001", "contact-sheet.png")

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    for block in list(datablocks):
        if block.users == 0:
            datablocks.remove(block)

mat = bpy.data.materials.new("Concrete001 | CC0 preview")
mat.diffuse_color = (0.34, 0.36, 0.35, 1)
mat.use_nodes = True
nodes, links = mat.node_tree.nodes, mat.node_tree.links
nodes.clear()
out_node = nodes.new("ShaderNodeOutputMaterial")
bsdf = nodes.new("ShaderNodeBsdfPrincipled")
links.new(bsdf.outputs["BSDF"], out_node.inputs["Surface"])
color = nodes.new("ShaderNodeTexImage")
color.image = bpy.data.images.load(os.path.join(asset_dir, "Concrete001_1K-JPG_Color.jpg"), check_existing=True)
links.new(color.outputs["Color"], bsdf.inputs["Base Color"])
normal_tex = nodes.new("ShaderNodeTexImage")
normal_tex.image = bpy.data.images.load(os.path.join(asset_dir, "Concrete001_1K-JPG_NormalGL.jpg"), check_existing=True)
normal_tex.image.colorspace_settings.name = "Non-Color"
normal = nodes.new("ShaderNodeNormalMap")
links.new(normal_tex.outputs["Color"], normal.inputs["Color"])
links.new(normal.outputs["Normal"], bsdf.inputs["Normal"])
bsdf.inputs["Roughness"].default_value = 0.88

bpy.ops.mesh.primitive_plane_add(size=5, location=(0, 0, 0))
plane = bpy.context.object
plane.name = "Concrete sample plane"
plane.data.materials.append(mat)

bpy.ops.mesh.primitive_cube_add(size=1.2, location=(0, 0, 0.6))
cube = bpy.context.object
cube.name = "Concrete sample block"
cube.data.materials.append(mat)
bevel = cube.modifiers.new("soft edges", "BEVEL")
bevel.width = 0.08
bevel.segments = 3
cube.modifiers.new("weighted normals", "WEIGHTED_NORMAL")

bpy.ops.object.camera_add(location=(4.7, -6.8, 4.5))
cam = bpy.context.object
cam.rotation_euler = (Vector((0, 0, 0.45)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene = bpy.context.scene
scene.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = 5.4

for name, loc, energy, size in [("key", (1, -4, 6), 1100, 5), ("fill", (-4, -1, 3), 650, 4)]:
    bpy.ops.object.light_add(type="AREA", location=loc)
    light = bpy.context.object
    light.name = name
    light.data.energy = energy
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 0)) - light.location).to_track_quat("-Z", "Y").to_euler()

scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 32
scene.render.resolution_x = 1280
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.world.color = (0.06, 0.06, 0.06)
scene.view_settings.view_transform = "AgX"
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("CONTACT_SHEET", out)
