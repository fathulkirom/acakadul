"""Build a standalone, modular, original EP002 prop/environment library.

All geometry and shader detail in this file is authored with Blender's native
mesh/curve primitives. It creates asset-library files and group contact sheets
only; it does not build a production set, timeline, shot, or video.

Run:
  /Applications/Blender.app/Contents/MacOS/Blender --background --python tools/create_ep002_detailed_asset_library.py
"""
from __future__ import annotations

import json
import math
import os
import random
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "local-assets/created/EP002/asset-library"
OUT.mkdir(parents=True, exist_ok=True)
random.seed(20261229)

# Reset only this isolated generation process, never any other worktree/file.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0
scene.render.engine = "BLENDER_EEVEE"
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"

ROOT_COLLECTION = bpy.data.collections.new("EP002 ASSET LIBRARY | standalone modular assets")
scene.collection.children.link(ROOT_COLLECTION)
GROUPS: dict[str, bpy.types.Collection] = {}
ASSETS: list[dict] = []
CURRENT_COLLECTION = None
CURRENT_ROOT = None
CURRENT_RECORD = None


def make_mat(name, color, roughness=.65, metallic=0.0, transmission=0.0, texture="fine"):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    shader = nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    if transmission:
        key = "Transmission Weight" if "Transmission Weight" in shader.inputs else "Transmission"
        shader.inputs[key].default_value = transmission
        if "IOR" in shader.inputs:
            shader.inputs["IOR"].default_value = 1.333 if name.startswith("Water") else 1.46
    if texture:
        texcoord = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 135.0 if texture == "fine" else 7.0
        noise.inputs["Detail"].default_value = 3.0
        noise.inputs["Roughness"].default_value = .68
        links.new(texcoord.outputs["Generated"], noise.inputs["Vector"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .12 if texture == "fine" else .18
        bump.inputs["Distance"].default_value = .0014 if texture == "fine" else .006
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        if texture == "wood":
            wave = nodes.new("ShaderNodeTexWave")
            wave.wave_type = "BANDS"
            wave.bands_direction = "X"
            wave.inputs["Scale"].default_value = 3.0
            wave.inputs["Distortion"].default_value = 5.0
            wave.inputs["Detail"].default_value = 3.0
            links.new(texcoord.outputs["Generated"], wave.inputs["Vector"])
            mix = nodes.new("ShaderNodeMixRGB")
            mix.blend_type = "MULTIPLY"
            mix.inputs["Fac"].default_value = .13
            mix.inputs["Color1"].default_value = (*color, 1.0)
            mix.inputs["Color2"].default_value = (.72, .54, .36, 1.0)
            links.new(wave.outputs["Color"], mix.inputs["Fac"])
            links.new(mix.outputs["Color"], shader.inputs["Base Color"])
        elif texture == "fabric":
            wave = nodes.new("ShaderNodeTexWave")
            wave.wave_type = "BANDS"
            wave.bands_direction = "X"
            wave.inputs["Scale"].default_value = 175.0
            links.new(texcoord.outputs["UV"], wave.inputs["Vector"])
            bump.inputs["Strength"].default_value = .08
            links.new(wave.outputs["Color"], bump.inputs["Height"])
    return mat


M = {
    "plaster": make_mat("Wall | warm Indonesian lime plaster", (.69, .60, .47), .9, texture="fine"),
    "plaster_mint": make_mat("Wall | pale mint lime plaster", (.49, .62, .51), .88, texture="fine"),
    "concrete": make_mat("Cement | weathered warm gray", (.39, .39, .35), .94, texture="fine"),
    "tile": make_mat("Ceramic | warm ivory glaze", (.83, .80, .71), .24),
    "terracotta": make_mat("Roof | terracotta clay", (.48, .18, .085), .72, texture="fine"),
    "wood": make_mat("Timber | teak satin", (.32, .16, .075), .48, texture="wood"),
    "wood_light": make_mat("Timber | honey teak", (.55, .34, .16), .48, texture="wood"),
    "wood_dark": make_mat("Timber | aged dark teak", (.20, .10, .05), .56, texture="wood"),
    "fabric_teal": make_mat("Fabric | deep teal cotton weave", (.06, .25, .25), .92, texture="fabric"),
    "fabric_coral": make_mat("Fabric | muted coral cotton weave", (.62, .27, .22), .92, texture="fabric"),
    "fabric_cream": make_mat("Fabric | natural cotton", (.76, .70, .58), .95, texture="fabric"),
    "fabric_blue": make_mat("Fabric | indigo cotton weave", (.08, .20, .34), .9, texture="fabric"),
    "plastic": make_mat("Polymer | warm gray appliance plastic", (.25, .29, .29), .34),
    "plastic_dark": make_mat("Polymer | charcoal rubberized plastic", (.045, .055, .057), .45),
    "plastic_white": make_mat("Polymer | warm white", (.80, .81, .76), .32),
    "red": make_mat("Polymer | brick red", (.62, .105, .065), .35),
    "yellow": make_mat("Polymer | turmeric yellow", (.91, .57, .09), .36),
    "green": make_mat("Polymer | leaf green", (.15, .40, .22), .38),
    "blue": make_mat("Polymer | courier blue", (.035, .21, .47), .32),
    "porcelain": make_mat("Porcelain | glazed warm white", (.88, .85, .77), .19),
    "metal": make_mat("Metal | brushed stainless steel", (.43, .48, .48), .24, .78),
    "chrome": make_mat("Metal | satin chrome", (.69, .73, .71), .16, .88),
    "glass": make_mat("Glass | smoke blue", (.18, .36, .39), .14, .08, .28),
    "screen": make_mat("Glass | deep screen black", (.008, .014, .018), .12, .24),
    "cardboard": make_mat("Cardboard | natural kraft corrugate", (.55, .36, .20), .88, texture="fine"),
    "label": make_mat("Paper | warm matte label", (.91, .88, .77), .82),
    "rubber": make_mat("Rubber | charcoal tire", (.018, .026, .027), .88, texture="fine"),
    "skin": make_mat("Skin | warm medium brown", (.40, .23, .15), .58, texture="fine"),
    "hair": make_mat("Hair | natural dark brown", (.035, .022, .018), .53, texture="fine"),
    "leaf": make_mat("Foliage | layered tropical green", (.13, .31, .12), .83, texture="fine"),
    "leaf_light": make_mat("Foliage | new leaf", (.27, .43, .14), .84, texture="fine"),
    "asphalt": make_mat("Road | aged charcoal asphalt", (.15, .16, .155), .96, texture="fine"),
    "water": make_mat("Water | clear dish water", (.24, .57, .62), .1, 0, .65, None),
    "soap": make_mat("Bottle | translucent dish soap green", (.10, .43, .20), .22, .02, .14),
    "money": make_mat("Paper | generic pale green prop note", (.55, .69, .48), .84),
    "orange": make_mat("Packaging | warm orange", (.89, .28, .055), .32),
    "pink": make_mat("Packaging | dusty rose", (.73, .38, .38), .5),
    "teal": make_mat("Packaging | blue teal", (.12, .41, .44), .34),
    "gold": make_mat("Metal | muted brass", (.54, .35, .10), .26, .72),
}


def begin_asset(group_name, asset_id, display_name, details, scale="meters; pivot at floor center"):
    global CURRENT_COLLECTION, CURRENT_ROOT, CURRENT_RECORD
    if group_name not in GROUPS:
        group = bpy.data.collections.new(group_name)
        ROOT_COLLECTION.children.link(group)
        GROUPS[group_name] = group
    collection = bpy.data.collections.new(asset_id)
    GROUPS[group_name].children.link(collection)
    root = bpy.data.objects.new(asset_id + " | asset pivot", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = .14
    collection.objects.link(root)
    root["asset_id"] = asset_id
    root["display_name"] = display_name
    root["category"] = group_name
    root["license"] = "Original Blender-authored geometry and procedural material; ACAKADUL EP002"
    root["pivot"] = scale
    CURRENT_COLLECTION, CURRENT_ROOT = collection, root
    CURRENT_RECORD = {"asset_id": asset_id, "name": display_name, "group": group_name, "details": details,
                      "license": "Original Blender-authored geometry and procedural materials",
                      "source": "Created locally in Blender 5.3.1; no AI-generated imagery or external model parts",
                      "pivot": scale, "modification_status": "original"}
    ASSETS.append(CURRENT_RECORD)
    return collection


def link_object(obj):
    for collection in list(obj.users_collection):
        collection.objects.unlink(obj)
    CURRENT_COLLECTION.objects.link(obj)
    obj.parent = CURRENT_ROOT
    obj.matrix_parent_inverse = CURRENT_ROOT.matrix_world.inverted_safe()
    return obj


def finish_asset():
    global CURRENT_COLLECTION, CURRENT_ROOT, CURRENT_RECORD
    if CURRENT_COLLECTION:
        mesh_objects = [o for o in CURRENT_COLLECTION.objects if o.type == "MESH"]
        CURRENT_ROOT["mesh_object_count"] = len(mesh_objects)
        CURRENT_ROOT["polygon_count"] = sum(len(o.data.polygons) for o in mesh_objects)
        CURRENT_RECORD["mesh_object_count"] = len(mesh_objects)
        CURRENT_RECORD["polygon_count"] = sum(len(o.data.polygons) for o in mesh_objects)
        CURRENT_COLLECTION = CURRENT_ROOT = CURRENT_RECORD = None


def box(name, location, dimensions, material, bevel=.025, bevel_segments=4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        obj.data.materials.append(M[material] if isinstance(material, str) else material)
    if bevel:
        modifier = obj.modifiers.new("Soft edge radius | crafted realism", "BEVEL")
        modifier.width = bevel
        modifier.segments = bevel_segments
        modifier.limit_method = "ANGLE"
        obj.modifiers.new("Weighted studio normals", "WEIGHTED_NORMAL")
    return link_object(obj)


def sphere(name, location, scale, material, segments=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        obj.data.materials.append(M[material] if isinstance(material, str) else material)
    for face in obj.data.polygons:
        face.use_smooth = True
    return link_object(obj)


def cylinder(name, location, radius, depth, material, vertices=48, axis="Z", bevel=.008):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    if axis == "Y": obj.rotation_euler[0] = math.pi / 2
    if axis == "X": obj.rotation_euler[1] = math.pi / 2
    if material:
        obj.data.materials.append(M[material] if isinstance(material, str) else material)
    if bevel:
        mod = obj.modifiers.new("Machined edge fillet", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    for face in obj.data.polygons:
        if len(face.vertices) == 4: face.use_smooth = True
    return link_object(obj)


def torus(name, location, major_radius, minor_radius, material, axis="Z", major_segments=48, minor_segments=12):
    bpy.ops.mesh.primitive_torus_add(major_segments=major_segments, minor_segments=minor_segments,
                                     location=location, major_radius=major_radius, minor_radius=minor_radius)
    obj = bpy.context.object
    obj.name = name
    if axis == "Y": obj.rotation_euler[0] = math.pi / 2
    if axis == "X": obj.rotation_euler[1] = math.pi / 2
    if material: obj.data.materials.append(M[material] if isinstance(material, str) else material)
    for face in obj.data.polygons: face.use_smooth = True
    return link_object(obj)


def beam(name, start, end, radius, material, vertices=16):
    a, b = Vector(start), Vector(end)
    delta = b - a
    obj = cylinder(name, (a + b) / 2, radius, delta.length, material, vertices, bevel=.004)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = delta.to_track_quat("Z", "Y")
    return obj


def curve(name, points, radius, material, cyclic=False, resolution=2):
    data = bpy.data.curves.new(name + " | swept profile", "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 16
    data.bevel_depth = radius
    data.bevel_resolution = resolution
    spline = data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, co in zip(spline.points, points):
        p.co = (*co, 1.0)
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, data)
    CURRENT_COLLECTION.objects.link(obj)
    obj.data.materials.append(M[material] if isinstance(material, str) else material)
    obj.parent = CURRENT_ROOT
    obj.matrix_parent_inverse = CURRENT_ROOT.matrix_world.inverted_safe()
    return obj


def text(name, body, location, size, material="plastic_dark", rotation=(math.pi/2, 0, 0), align="CENTER", extrude=.0004):
    data = bpy.data.curves.new(name + " | lettering", "FONT")
    data.body = body
    data.size = size
    data.align_x = align
    data.align_y = "CENTER"
    data.extrude = extrude
    obj = bpy.data.objects.new(name, data)
    CURRENT_COLLECTION.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    data.materials.append(M[material] if isinstance(material, str) else material)
    obj.parent = CURRENT_ROOT
    obj.matrix_parent_inverse = CURRENT_ROOT.matrix_world.inverted_safe()
    return obj


def mesh_object(name, verts, faces, material, smooth=False, subdiv=0):
    mesh = bpy.data.meshes.new(name + " | shaped mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(M[material] if isinstance(material, str) else material)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    CURRENT_COLLECTION.objects.link(obj)
    obj.parent = CURRENT_ROOT
    obj.matrix_parent_inverse = CURRENT_ROOT.matrix_world.inverted_safe()
    if smooth:
        for face in mesh.polygons: face.use_smooth = True
    if subdiv:
        mod = obj.modifiers.new("Silhouette refinement", "SUBSURF")
        mod.levels = subdiv
        mod.render_levels = subdiv
    return obj


def curved_panel(name, material, x0, x1, z0, z1, y, bulge=.06, folds=7):
    verts, faces = [], []
    nx, nz = folds * 6, 18
    for j in range(nz + 1):
        v = j / nz
        for i in range(nx + 1):
            u = i / nx
            x = x0 + (x1 - x0) * u
            yy = y + bulge * math.sin(u * math.pi * folds * 2) * (0.2 + .8 * math.sin(v * math.pi))
            z = z0 + (z1 - z0) * v
            verts.append((x, yy, z))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mesh_object(name, verts, faces, material, smooth=True, subdiv=1)


def finish_and_return():
    finish_asset()


def asset(group, aid, name, details):
    return begin_asset(group, aid, name, details)


# ---------------------------------------------------------------------------
# Indonesian home | living room and modular building parts
# ---------------------------------------------------------------------------
asset("Home | living room", "sofa_3seat_teak_cotton", "Three-seat family sofa",
      "Soft upholstered three-seat sofa, separate seat/back cushions, throw pillows, teak feet and stitched seams.")
box("Sofa | upholstered frame", (0, .06, .39), (2.12, .82, .48), "fabric_teal", .13)
box("Sofa | lower plinth", (0, .06, .19), (1.92, .68, .19), "wood", .045)
for i, x in enumerate((-.66, 0, .66), 1):
    box(f"Seat cushion {i} | rounded piping", (x, -.19, .55), (.62, .61, .19), "fabric_teal", .085)
    box(f"Back cushion {i} | soft tufted", (x, .34, .82), (.62, .24, .54), "fabric_teal", .11)
    curve(f"Back cushion seam {i}", [(x-.22,.205,.80),(x,.205,.80),(x+.22,.205,.80)], .003, "fabric_cream")
for x in (-.86, .86):
    for y in (-.22, .30):
        beam("Sofa | tapered teak foot", (x,y,.04), (x*1.01,y,.20), .045, "wood")
for x, angle in ((-.74,-.15),(.74,.15)):
    pillow = box("Sofa | coral throw pillow", (x,.02,.82), (.36,.20,.34), "fabric_coral", .12)
    pillow.rotation_euler[1] = angle
    curve("Pillow piping", [(x-.13,-.091,.70),(x-.16,-.09,.83),(x,-.09,.97),(x+.16,-.09,.83),(x+.13,-.09,.70)], .004, "fabric_cream")
finish_asset()

asset("Home | living room", "coffee_table_drawer_teak", "Low teak coffee table",
      "Rounded solid-wood top, apron, drawer pulls, tapered legs and visible joinery.")
box("Tabletop | teak", (0,0,.48), (1.16,.67,.10), "wood_light", .055)
box("Table apron", (0,.0,.37), (1.02,.54,.14), "wood", .025)
for x in (-.46,.46):
    for y in (-.23,.23):
        beam("Tapered table leg", (x,y,.04), (x*.94,y*.94,.38), .043, "wood")
box("Drawer front", (0,-.285,.38), (.50,.035,.105), "wood_light", .016)
for x in (-.15,.15): sphere("Brass drawer pull", (x,-.313,.38), (.018,.014,.018), "gold", 20, 12)
finish_asset()

asset("Home | living room", "tv_console_open_storage", "TV console and storage cabinet",
      "Teak cabinet with two closed doors, open center bay, shelves, recessed pulls and ventilated rear panel.")
box("Console | cabinet body", (0,0,.40), (1.48,.43,.66), "wood", .04)
box("Console | top slab", (0,0,.75), (1.56,.49,.075), "wood_light", .025)
box("Console | recessed open bay", (0,-.222,.40), (.44,.018,.34), "wood_dark", .005)
box("Console | center shelf", (0,0,.38), (.48,.37,.035), "wood_light", .009)
for x in (-.52,.52):
    box("Cabinet door", (x,-.229,.40), (.48,.025,.56), "wood_light", .025)
    for z in (.25,.55):
        box("Inset door panel", (x,-.246,z), (.37,.012,.21), "wood", .017)
    cylinder("Small brass door knob", (x+(.17 if x<0 else -.17),-.275,.40), .022,.025,"gold",24,axis="Y",bevel=.003)
for x in (-.58,.58):
    beam("Cabinet foot", (x,.14,.05), (x,.14,.12), .035, "wood_dark")
finish_asset()

asset("Home | living room", "television_32in_flat_panel", "32-inch television",
      "Thin flat panel with glass screen, subtle bezel, stand, rear cable ports and status light.")
box("Television | rear chassis", (0,.035,.66), (1.08,.09,.66), "plastic_dark", .045)
box("Television | display glass", (0,-.018,.68), (1.035,.014,.60), "screen", .025)
box("Television | lower bezel", (0,-.031,.355), (1.08,.025,.055), "plastic", .012)
sphere("Status LED", (.47,-.05,.355), (.012,.008,.008), "red", 16, 8)
beam("Stand neck", (0,.0,.33), (0,.04,.16), .042, "metal")
box("Stand foot", (0,-.005,.135), (.34,.25,.035), "plastic_dark", .016)
box("Cable port plate", (0,.086,.62), (.26,.012,.12), "plastic", .012)
for x in (-.07,0,.07): sphere("Cable port", (x,.096,.62), (.012,.007,.018), "screen", 16, 8)
finish_asset()

asset("Home | living room", "television_remote_control", "TV remote control",
      "Rounded matte remote with directional ring, tactile buttons, infrared window and battery seam.")
box("Remote | shell", (0,0,.045), (.072,.25,.035), "plastic_dark", .035)
box("Remote | top infrared glass", (0,-.112,.065), (.036,.025,.012), "screen", .009)
for i in range(4):
    z=.09-i*.038
    for x in (-.018,.018): sphere("Remote | tactile key", (x,-.035,z), (.009,.010,.006), "plastic", 16, 8)
torus("Remote | navigation ring", (0,.008,.066), .020,.004,"plastic",major_segments=32,minor_segments=8)
sphere("Remote | select key", (0,.008,.066), (.008,.008,.004), "yellow", 16, 8)
curve("Remote | battery-cover seam", [(-.025,.074,.063),(0,.076,.063),(.025,.074,.063)], .0015,"plastic")
finish_asset()

asset("Home | living room", "woven_floor_rug", "Woven floor rug",
      "Thick woven cotton rug with fringe, warp/weft relief and restrained Indonesian geometric border.")
box("Rug | padded woven base", (0,0,.035), (1.45,1.08,.045), "fabric_cream", .045)
for x in (-.57,.57):
    box("Rug | teal border", (x,0,.062), (.035,.88,.008), "fabric_teal", .009)
for y in (-.42,.42):
    box("Rug | coral border", (0,y,.064), (1.12,.026,.008), "fabric_coral", .009)
for row in range(5):
    y=-.30+row*.15
    for col in range(9):
        x=-.47+col*.118
        diamond=box("Rug | woven diamond motif", (x,y,.068), (.075,.075,.009), "fabric_teal" if (row+col)%2 else "fabric_coral", .009)
        diamond.rotation_euler[2]=math.pi/4
for i in range(13):
    x=-.60+i*.10
    for edge in (-.56,.56):
        beam("Rug | cotton fringe", (x,edge,.055), (x,edge+(.10 if edge<0 else -.10),.04), .003, "fabric_cream", 8)
finish_asset()

asset("Home | living room", "wall_clock_teak_frame", "Round wall clock",
      "Quiet analog clock with teak rim, ivory face, raised hour markers, minute track and metal hands.")
cylinder("Clock | wood bezel", (0,0,.04), .255,.075,"wood",64,axis="Y",bevel=.018)
cylinder("Clock | face", (0,-.041,.04), .218,.016,"porcelain",64,axis="Y",bevel=.004)
torus("Clock | brass inner ring", (0,-.054,.04), .193,.003,"gold",axis="Y",major_segments=64)
for i in range(60):
    a=math.tau*i/60
    r1=.178 if i%5==0 else .183
    r2=.188
    beam("Clock | minute marker", (math.sin(a)*r1,-.060,.04+math.cos(a)*r1),
         (math.sin(a)*r2,-.060,.04+math.cos(a)*r2), .003 if i%5==0 else .0015,"wood_dark",8)
for i in range(12):
    a=math.tau*i/12
    sphere("Clock | raised hour index", (math.sin(a)*.164,-.064,.04+math.cos(a)*.164),(.009,.004,.009),"gold",16,8)
beam("Clock | hour hand", (0,-.071,.04), (-.065,-.071,.13), .006,"wood_dark")
beam("Clock | minute hand", (0,-.074,.04), (.10,-.074,.06), .004,"wood_dark")
sphere("Clock | pivot", (0,-.08,.04),(.012,.006,.012),"gold",16,8)
finish_asset()

asset("Home | living room", "pedestal_fan_16inch", "Pedestal fan",
      "Tall oscillating fan with weighted base, height lock, motor housing, guard ring, radial spokes and three swept blades.")
sphere("Fan | weighted base", (0,.03,.11), (.27,.20,.10), "plastic", 48,24)
box("Fan | base control panel", (0,-.13,.15), (.17,.025,.045), "plastic_dark", .015)
for x in (-.045,0,.045): sphere("Fan | push button", (x,-.149,.15),(.012,.009,.009),"plastic_white",16,8)
cylinder("Fan | pedestal tube", (0,.03,.68), .035,1.0,"metal",32,bevel=.005)
box("Fan | height clamp", (0,-.012,.50), (.095,.08,.12), "plastic_dark", .022)
sphere("Fan | motor pod", (0,0,1.28),(.14,.12,.15),"plastic",40,24)
torus("Fan | outer safety cage", (0,-.105,1.30), .37,.018,"metal",axis="Y",major_segments=64,minor_segments=10)
torus("Fan | inner safety cage", (0,-.108,1.30), .31,.009,"metal",axis="Y",major_segments=64,minor_segments=8)
for r in (.10,.19,.27,.34): torus("Fan | protective circular wire", (0,-.11,1.30),r,.004,"metal",axis="Y",major_segments=48,minor_segments=6)
for i in range(20):
    a=math.tau*i/20
    beam("Fan | radial guard wire", (0,-.115,1.30), (math.sin(a)*.36,-.115,1.30+math.cos(a)*.36),.0035,"metal",8)
for i in range(3):
    a=math.tau*i/3
    blade=sphere("Fan | swept polymer blade", (math.sin(a)*.16,-.16,1.30+math.cos(a)*.16),(.095,.028,.205),"plastic_white",32,18)
    blade.rotation_euler[1]=a+.3
sphere("Fan | center cap", (0,-.19,1.30),(.075,.035,.075),"plastic",32,18)
finish_asset()

asset("Home | living room", "curtain_pair_pleated_cotton", "Pleated curtain pair",
      "Two naturally folded cotton panels, stitched hems, hanging loops, rod and tiebacks.")
beam("Curtain | teak rod", (-1.10,.04,2.15),(1.10,.04,2.15),.026,"wood")
for x in (-1.12,1.12):
    sphere("Curtain | finial",(x,.04,2.15),(.06,.05,.06),"wood_light")
for i in range(10):
    x=-1.0+i*.22
    torus("Curtain | hanging loop",(x,.04,2.10),.035,.009,"metal",axis="X",major_segments=24,minor_segments=8)
curved_panel("Curtain | left pleated drape","fabric_teal",-1.03,-.10,.13,2.03,.04,.035,5)
curved_panel("Curtain | right pleated drape","fabric_teal",.10,1.03,.13,2.03,.04,.035,5)
for x in (-.12,.12):
    curve("Curtain | soft tieback",[(x,.0,.65),(x+(.16 if x<0 else -.16),-.03,.72),(x,-.01,.80)],.012,"fabric_coral")
box("Curtain | stitched lower hem L",(-.56,.005,.15),(.92,.02,.04),"fabric_coral",.012)
box("Curtain | stitched lower hem R",(.56,.005,.15),(.92,.02,.04),"fabric_coral",.012)
finish_asset()

asset("Home | modular architecture", "window_wood_two_panel", "Timber two-panel window module",
      "Real-scale timber sash window with clear panes, rails, muntins, latch and metal hinge plates.")
box("Window | outer casing",(0,0,1.15),(1.55,.11,1.42),"wood",.045)
box("Window | inset reveal",(0,-.061,1.15),(1.36,.018,1.24),"wood_dark",.02)
box("Window | glazing",(0,-.075,1.15),(1.25,.012,1.12),"glass",.008)
for x in (-.66,0,.66): box("Window | vertical sash",(x,-.09,1.15),(.065,.07,1.25),"wood_light",.015)
for z in (.58,1.15,1.72): box("Window | horizontal sash",(0,-.09,z),(1.35,.07,.065),"wood_light",.015)
for x in (-.71,.71):
    for z in (.62,1.65):
        box("Window | hinge leaf",(x,-.12,z),(.055,.012,.105),"metal",.006)
        for dz in (-.028,.028): sphere("Window | hinge screw",(x,-.13,z+dz),(.006,.004,.006),"gold",12,8)
box("Window | center latch",(.06,-.145,1.15),(.11,.03,.045),"gold",.012)
finish_asset()

asset("Home | modular architecture", "door_teak_panelled", "Panelled teak front door",
      "Full-height timber door with inset panels, grain rails, lockset, brass handle and three visible hinges.")
box("Door | slab",(0,0,1.12),(1.00,.11,2.18),"wood",.055)
for z,h,w in ((.43,.42,.72),(1.28,.76,.72),(1.86,.25,.72)):
    box("Door | carved inset panel",(0,-.061,z),(w,.025,h),"wood_light",.035)
    box("Door | recessed panel center",(0,-.079,z),(w-.075,.009,h-.075),"wood",.024)
for x in (-.43,.43):
    for z in (.20,1.10,2.04):
        box("Door | hinge plate",(x,-.11,z),(.10,.018,.15),"metal",.012)
        cylinder("Door | hinge barrel",(x,-.12,z),.022,.18,"gold",24,axis="Z",bevel=.004)
box("Door | lock plate",(.34,-.10,1.00),(.10,.018,.23),"gold",.014)
beam("Door | curved lever handle",(.29,-.13,1.06),(.48,-.19,1.06),.018,"gold",20)
sphere("Door | round rose",(.29,-.13,1.06),(.045,.018,.045),"gold",28,16)
text("Door | discreet maker mark","",(0,0,0),.01)
finish_asset()

asset("Home | storage and electrical", "open_storage_shelf_teak", "Open household storage rack",
      "Four-bay timber shelf with thick boards, dowel joints and mixed household storage baskets.")
for z in (.12,.58,1.04,1.50):
    box("Shelf | plank",(0,0,z),(1.18,.38,.055),"wood_light",.02)
for x in (-.54,.54): box("Shelf | side post",(x,0,.78),(.065,.36,1.52),"wood",.024)
for z in (.35,.81,1.27):
    box("Shelf | rear stretcher",(0,.16,z),(1.08,.04,.05),"wood",.012)
for i,x in enumerate((-.30,.26)):
    box("Shelf | woven storage basket",(x,-.04,.30),( .40,.26,.25),"fabric_cream",.035)
    for z in (.22,.28,.34):
        box("Basket | woven strand",(x,-.176,z),(.36,.008,.009),"wood_light",.003)
    box("Basket | recessed hand slot",(x,-.185,.35),(.10,.006,.028),"wood_dark",.01)
finish_asset()

asset("Home | storage and electrical", "wall_outlet_switch_pair", "Wall outlet and light switch",
      "Surface-mounted Indonesian-style outlet and rocker switch with screws, recesses and cable conduit stub.")
box("Outlet | back plate",(0,0,.62),(.18,.035,.22),"plastic_white",.025)
box("Outlet | inner recess",(0,-.022,.62),(.125,.012,.15),"plastic",.018)
for x in (-.035,.035):
    sphere("Outlet | socket hole",(x,-.032,.62),(.016,.008,.022),"screen",18,10)
box("Outlet | earth socket",(0,-.033,.67),(.012,.008,.012),"screen",.004)
for z in (.54,.70): sphere("Outlet | mounting screw",(0,-.034,z),(.006,.004,.006),"metal",12,8)
box("Switch | separate wall plate",(.32,0,.62),(.14,.035,.22),"plastic_white",.022)
box("Switch | rocker",(.32,-.025,.62),(.075,.02,.12),"plastic",.016)
curve("Conduit | short vertical",[(0,.06,.72),(0,.06,.91),(.18,.06,.91)],.016,"plastic")
finish_asset()

asset("Home | storage and electrical", "extension_cable_and_plug", "Coiled extension cable with plug",
      "Flexible insulated three-core cable coil, molded plug housing, strain relief and two metal prongs.")
curve("Cable | five smooth coil loops",[( -.23+.20*math.cos(t),.03,.12+.07*math.sin(t)) for t in [math.tau*i/96*5 for i in range(97)]],.012,"plastic_dark")
curve("Cable | lead to plug",[(.14,.03,.12),(.29,.03,.12),(.40,.03,.20),(.48,.03,.26)],.013,"plastic_dark")
box("Plug | molded body",(.53,.03,.27),(.13,.07,.095),"plastic_dark",.025)
for x in (.56,.61): beam("Plug | round pin",(x,-.01,.28),(x,-.085,.28),.008,"metal",12)
for i in range(4):
    a=math.tau*i/4
    sphere("Cable | strain-relief rib",(.45+math.cos(a)*.03,.03+math.sin(a)*.03,.26),(.008,.008,.025),"plastic",16,8)
finish_asset()

asset("Home | wall details", "wall_calendar_indonesia", "Indonesian wall calendar",
      "Hanging wall calendar with wire binding, printed month title and clean grid, sized for a modest family home.")
box("Calendar | board",(0,0,.57),(.43,.035,.72),"label",.025)
box("Calendar | colored header",(0,-.021,.84),(.39,.012,.15),"fabric_teal",.012)
text("Calendar | title","KALENDER 2026",(0,-.030,.86),.052,"fabric_cream")
for i in range(7):
    x=-.15+i*.05
    box("Calendar | vertical grid",(x,-.031,.57),(.003,.004,.35),"plastic",.001)
for j in range(6):
    z=.40+j*.052
    box("Calendar | horizontal grid",(0,-.031,z),(.34,.004,.003),"plastic",.001)
for i in range(8):
    x=-.15+i*.043
    torus("Calendar | binding loop",(x,-.048,.94),.014,.003,"metal",axis="X",major_segments=16,minor_segments=6)
finish_asset()

asset("Home | wall details", "framed_family_landscape_photo", "Framed family photo",
      "Warm wood frame with glass, abstract local home portrait silhouettes and a tropical garden print.")
box("Photo | wood frame",(0,0,.62),(.64,.065,.48),"wood",.035)
box("Photo | mat board",(0,-.037,.62),(.55,.018,.39),"label",.008)
box("Photo | sky print",(0,-.049,.67),(.48,.006,.27),"teal",.002)
box("Photo | garden band",(0,-.054,.54),(.48,.006,.10),"green",.002)
sphere("Photo | adult portrait left",(-.10,-.066,.63),(.06,.025,.09),"skin",24,16)
sphere("Photo | adult hair left",(-.10,-.067,.69),(.062,.027,.034),"hair",24,16)
sphere("Photo | adult portrait right",(.10,-.066,.63),(.06,.025,.09),"skin",24,16)
sphere("Photo | adult hair right",(.10,-.067,.69),(.062,.027,.034),"hair",24,16)
for x in (-.25,.25):
    beam("Frame | corner joinery",(x,-.04,.40),(x,-.04,.84),.006,"gold",8)
finish_asset()

asset("Home | everyday details", "pair_of_rubber_house_sandals", "Pair of home sandals",
      "Pair of realistic rubber sandals with contoured footbeds, molded straps, toe posts and tread grooves.")
for x in (-.16,.16):
    sphere("Sandal | molded sole",(x,0,.04),(.115,.28,.045),"rubber",40,18)
    sphere("Sandal | cushioned footbed",(x,0,.063),(.096,.245,.018),"plastic",40,18)
    for side in (-1,1):
        beam("Sandal | V strap",(x,-.17,.086),(x+side*.065,.04,.10),.014,"plastic_dark",16)
    sphere("Sandal | toe post",(x,-.12,.09),(.016,.017,.018),"plastic_dark",16,10)
    for i in range(5):
        y=-.19+i*.085
        beam("Sandal | outsole tread",(x-.06,y,.012),(x+.06,y,.012),.003,"plastic",8)
finish_asset()

asset("Home | modular architecture", "breeze_block_ventilation_panel", "Patterned ventilation block panel",
      "Cement breeze-block panel with repeated cross-shaped apertures and a softly worn plaster edge.")
box("Ventilation | outer cement frame",(0,0,.58),(1.02,.16,.78),"concrete",.035)
for ix in range(4):
    for iz in range(3):
        x=-.36+ix*.24; z=.34+iz*.24
        box("Ventilation | raised rounded cell",(x,-.093,z),(.19,.028,.19),"plaster",.045)
        box("Ventilation | inset aperture",(x,-.111,z),(.095,.012,.095),"screen",.028)
        for dx,dz in ((-.055,0),(.055,0),(0,-.055),(0,.055)):
            beam("Ventilation | curved aperture bridge",(x+dx,-.124,z+dz),(x+dx*.55,-.124,z+dz*.55),.015,"concrete",12)
finish_asset()

asset("Home | modular architecture", "stucco_wall_corner_module", "Warm stucco wall module",
      "Reusable 2.4 m wall section with plaster microtexture, skirting, corner return and subtle construction seams.")
box("Wall | main panel",(0,0,1.25),(2.40,.18,2.50),"plaster",.035)
box("Wall | left corner return",(-1.19,.18,1.25),(.18,.54,2.50),"plaster_mint",.025)
box("Wall | skirting board",(0,-.105,.10),(2.40,.035,.20),"wood",.014)
for x in (-1.05,-.52,0,.52,1.05):
    curve("Wall | fine plaster join",[(x,-.093,.23),(x,-.093,2.32)],.0015,"concrete",resolution=1)
finish_asset()

asset("Home | modular architecture", "ceramic_floor_tile_panel", "Ceramic floor-tile module",
      "Four large glazed ceramic tiles with recessed grout, restrained beige variation and softened edges.")
box("Floor module | mortar bed",(0,0,.025),(1.25,1.25,.05),"concrete",.018)
for x in (-.31,.31):
    for y in (-.31,.31):
        box("Floor module | ceramic tile",(x,y,.066),(.60,.60,.04),"tile",.012)
for x in (-.625,0,.625): box("Floor module | grout line",(x,0,.064),(.008,1.24,.006),"concrete",.002)
for y in (-.625,0,.625): box("Floor module | grout line",(0,y,.064),(1.24,.008,.006),"concrete",.002)
finish_asset()

asset("Home | modular architecture", "painted_ceiling_panel", "Ceiling panel with lamp point",
      "Warm off-white ceiling module, plaster edge, electrical junction and a small surface-mounted lamp fitting.")
box("Ceiling | gypsum board",(0,0,.05),(1.8,1.4,.08),"plaster",.025)
for x in (-.85,.85): box("Ceiling | perimeter trim",(x,0,.0),(.035,1.38,.09),"wood_light",.012)
for y in (-.67,.67): box("Ceiling | perimeter trim",(0,y,.0),(1.72,.035,.09),"wood_light",.012)
cylinder("Ceiling | lamp base",(0,0,-.02),.16,.04,"plastic_white",48,bevel=.012)
sphere("Ceiling | diffuser",(0,0,-.07),(.125,.125,.045),"porcelain",32,16)
finish_asset()

asset("Home | modular architecture", "terracotta_roof_tile_module", "Terracotta roof-tile module",
      "Layered clay tile sample with interlocking ridges, staggered courses, tile lips and weather-softened finish.")
box("Roof | substrate",(0,0,.03),(1.25,.92,.08),"wood_dark",.02)
for row in range(4):
    y=-.34+row*.23
    for col in range(5):
        x=-.50+col*.25+(row%2)*.12
        tile=box("Roof | interlocking clay pan",(x,y,.11),( .245,.25,.055),"terracotta",.075)
        tile.rotation_euler[0]=-.16
        curve("Roof | raised water channel",[(x-.11,y-.08,.14),(x-.11,y+.08,.13)],.012,"red",resolution=2)
for x in (-.6,.6): beam("Roof | fascia edge",(x,-.46,.13),(x,.46,.01),.035,"wood",16)
finish_asset()

asset("Home | modular architecture", "three_step_entry_stair", "Three-step entry stair",
      "A small residential porch stair with rounded concrete nosings, risers and subtle tiled top faces.")
for i in range(3):
    z=.14*(i+1); y=.27*(i-1)
    box(f"Stair | concrete riser {i+1}",(0,y,z/2),(1.55,.28,z),"concrete",.025)
    box(f"Stair | ceramic tread {i+1}",(0,y-.02,z+.025),(1.58,.34,.05),"tile",.018)
    curve(f"Stair | nosing trim {i+1}",[(-.76,y-.18,z+.02),(.76,y-.18,z+.02)],.008,"wood_light")
finish_asset()

asset("Home | modular architecture", "door_hinge_detail", "Residential door hinge",
      "Reusable brass-plated hinge component with three knuckles, leaf plates, pin head and countersunk screws.")
for x in (-.075,.075):
    box("Hinge | leaf plate",(x,0,.13),(.13,.018,.24),"metal",.018)
    for z in (.055,.13,.205):
        sphere("Hinge | screw",(x,-.012,z),(.008,.004,.008),"gold",12,8)
cylinder("Hinge | knuckle pin",(0,0,.13),.018,.28,"gold",32,bevel=.004)
for z in (.06,.13,.20): cylinder("Hinge | knuckle",(0,0,z),.026,.055,"chrome",32,bevel=.004)
finish_asset()


# ---------------------------------------------------------------------------
# Kitchen | appliances, sink, cookware, dishes and daily consumables
# ---------------------------------------------------------------------------
asset("Kitchen | fixed fixtures", "kitchen_sink_cabinet", "Two-door sink cabinet",
      "Real-scale kitchen base cabinet, stone worktop, inset stainless bowl, drain and two softly detailed doors.")
box("Sink cabinet | carcass",(0,0,.45),(1.52,.62,.80),"wood_light",.035)
box("Sink cabinet | toe kick",(0,-.01,.07),(1.40,.53,.12),"wood_dark",.022)
box("Sink cabinet | worktop",(0,0,.90),(1.64,.71,.10),"concrete",.035)
box("Sink cabinet | backsplash",(0,.31,1.10),(1.64,.06,.30),"tile",.018)
for x in (-.38,.38):
    box("Sink | stainless basin",(x,-.05,.955),(.59,.43,.075),"metal",.085)
    box("Sink | dark interior",(x,-.05,.989),(.49,.33,.018),"plastic_dark",.07)
    torus("Sink | rolled rim",(x,-.05,.995),.25,.012,"chrome",axis="Z",major_segments=48,minor_segments=10)
    cylinder("Sink | drain",(x,-.05,.999),.045,.009,"chrome",32,bevel=.002)
    for j in range(3): sphere("Sink | drain perforation",(x-.026+j*.026,-.05,.006+1.002),(.004,.003,.004),"plastic_dark",10,6)
for x in (-.38,.38):
    box("Cabinet | door",(x,-.322,.48),(.69,.025,.65),"wood",.028)
    box("Cabinet | inset panel",(x,-.340,.48),(.56,.012,.52),"wood_light",.022)
    for dx in (-.22,.22):
        for z in (.27,.69): sphere("Cabinet | hinge screw",(x+dx,-.35,z),(.006,.004,.006),"gold",12,8)
    cylinder("Cabinet | pull handle",(x,-.371,.48),.012,.12,"gold",20,axis="Z",bevel=.003)
finish_asset()

asset("Kitchen | fixed fixtures", "chrome_gooseneck_faucet", "Gooseneck kitchen faucet",
      "Brushed chrome mixer faucet with a curved spout, aerator, hot/cold lever and mounting escutcheon.")
cylinder("Faucet | mounting base",(0,0,.065),.065,.035,"chrome",40,bevel=.008)
curve("Faucet | tubular gooseneck",[(0,0,.08),(0,0,.20),(0,0,.35),(.06,0,.43),(.19,0,.43),(.24,0,.36),(.24,0,.29)],.023,"chrome",resolution=3)
cylinder("Faucet | aerator",(.24,0,.28),.028,.055,"metal",32,axis="Z",bevel=.005)
box("Faucet | single mixer lever",(-.11,0,.14),(.09,.045,.09),"chrome",.022)
beam("Faucet | mixer handle",(-.11,0,.18),(-.11,-.02,.29),.012,"chrome",16)
dot=sphere("Faucet | hot marker",(-.14,-.031,.15),(.009,.005,.009),"red",12,8)
sphere("Faucet | cold marker",(-.08,-.031,.15),(.009,.005,.009),"blue",12,8)
finish_asset()

asset("Kitchen | fixed fixtures", "dish_drying_rack", "Stainless dish-drying rack",
      "Compact countertop rack with draining tray, wire dividers, upright plates, cups and utensil cup.")
box("Dish rack | drain tray",(0,0,.07),(.72,.45,.075),"plastic_white",.035)
for x in (-.33,.33): beam("Dish rack | side rail",(x,-.20,.11),(x,.20,.11),.012,"chrome",12)
for y in (-.17,-.08,.01,.10,.19): beam("Dish rack | base wire",(-.31,y,.11),(.31,y,.11),.008,"chrome",10)
for x in (-.26,-.16,-.06,.04,.14,.24):
    curve("Dish rack | curved plate divider",[(x,-.04,.12),(x,-.04,.30),(x,.08,.34),(x,.16,.12)],.008,"chrome")
for i in range(4):
    x=-.21+i*.14
    cylinder("Dish rack | standing ceramic plate",(x,.035,.24),.095,.025,"porcelain",48,axis="Y",bevel=.009)
    torus("Dish rack | plate rim",(x,.016,.24),.082,.006,"tile",axis="Y",major_segments=48,minor_segments=8)
cylinder("Dish rack | cutlery cup",(.26,-.13,.25),.065,.28,"plastic_white",40,bevel=.01)
for x in (.23,.26,.29): beam("Dish rack | upright spoon",(x,-.13,.30),(x,-.13,.47),.006,"metal",10)
finish_asset()

asset("Kitchen | appliances", "two_burner_lpg_cooktop", "Two-burner tabletop gas stove",
      "Enamelled two-burner stove with cast grates, burner caps, gas controls and rubber feet.")
box("Cooktop | enamel body",(0,0,.14),(.76,.49,.20),"plastic_dark",.065)
box("Cooktop | top enamel",(0,0,.245),(.72,.46,.035),"plastic",.035)
for x in (-.22,.22):
    torus("Cooktop | burner ring",(x,-.015,.275),.125,.018,"metal",major_segments=48,minor_segments=12)
    torus("Cooktop | inner burner ring",(x,-.015,.282),.072,.012,"gold",major_segments=40,minor_segments=10)
    cylinder("Cooktop | burner cap",(x,-.015,.292),.058,.025,"metal",40,bevel=.006)
    for a in range(8):
        angle=math.tau*a/8
        beam("Cooktop | grate arm",(x+math.cos(angle)*.06,-.015+math.sin(angle)*.06,.31),
             (x+math.cos(angle)*.15,-.015+math.sin(angle)*.15,.31),.012,"plastic_dark",12)
for x in (-.16,0,.16):
    sphere("Cooktop | rotary control",(x,-.253,.16),(.042,.022,.042),"plastic_white",24,12)
    curve("Cooktop | knob pointer",[(x,-.277,.16),(x,-.279,.185)],.0025,"plastic_dark",resolution=1)
for x in (-.29,.29):
    for y in (-.16,.16): sphere("Cooktop | foot",(x,y,.035),(.05,.05,.025),"rubber",20,12)
finish_asset()

asset("Kitchen | appliances", "blue_lpg_gas_cylinder", "3 kg LPG cylinder",
      "A compact domestic Indonesian LPG cylinder with formed shoulders, protective steel collar, valve and foot ring.")
profile=[(.21,.05),(.24,.10),(.25,.18),(.25,.55),(.23,.63),(.18,.68),(.16,.73),(.13,.75)]
verts=[]; faces=[]; seg=64
for r,z in profile:
    for i in range(seg):
        a=math.tau*i/seg; verts.append((r*math.cos(a),r*math.sin(a),z))
for j in range(len(profile)-1):
    for i in range(seg):
        a=j*seg+i; b=j*seg+(i+1)%seg
        faces.append((a,b,b+seg,a+seg))
mesh_object("Cylinder | rounded formed shell",verts,faces,"blue",smooth=True)
torus("Cylinder | reinforced base ring",(0,0,.085),.225,.025,"metal",major_segments=64,minor_segments=12)
for z in (.18,.53): torus("Cylinder | rolled shell bead",(0,0,z),.251,.008,"blue",major_segments=64,minor_segments=8)
cylinder("Cylinder | top valve plate",(0,0,.75),.13,.045,"metal",48,bevel=.009)
torus("Cylinder | protective collar",(0,0,.805),.145,.035,"metal",major_segments=48,minor_segments=12)
cylinder("Cylinder | valve stem",(0,0,.85),.04,.07,"gold",32,bevel=.006)
beam("Cylinder | valve crossbar",(-.055,0,.89),(.055,0,.89),.012,"gold",16)
box("Cylinder | blank safety decal",(0,-.251,.39),(.26,.006,.18),"label",.008)
text("Cylinder | prop identifier","GAS",(0,-.258,.40),.075,"blue")
finish_asset()

asset("Kitchen | appliances", "family_rice_cooker", "Household rice cooker",
      "Rounded rice cooker with hinged lid, handle, steam vent, control panel, inner pot rim and removable cord.")
sphere("Rice cooker | lower body",(0,0,.31),(.36,.31,.29),"plastic_white",48,28)
sphere("Rice cooker | lid",(0,0,.55),(.36,.31,.11),"plastic",48,24)
torus("Rice cooker | lid seal",(0,0,.49),.287,.018,"metal",major_segments=48,minor_segments=10)
box("Rice cooker | front control inset",(0,-.286,.31),(.19,.027,.16),"plastic_dark",.025)
box("Rice cooker | cook switch",(0,-.306,.29),(.07,.018,.045),"red",.012)
sphere("Rice cooker | indicator light",(-.052,-.306,.35),(.014,.008,.014),"yellow",16,8)
for x in (-.37,.37): box("Rice cooker | side handle",(x,0,.40),(.10,.17,.10),"plastic_white",.035)
box("Rice cooker | lid handle",(0,0,.675),(.24,.16,.07),"plastic_dark",.025)
box("Rice cooker | steam vent",(.22,-.11,.62),(.08,.06,.035),"metal",.014)
curve("Rice cooker | cord",[(.24,.18,.18),(.40,.20,.12),(.47,.13,.10)],.012,"plastic_dark")
finish_asset()

asset("Kitchen | pantry", "cooking_oil_bottle", "Clear cooking-oil bottle",
      "Generic unbranded PET bottle with warm oil, molded grip shoulders, ribbed cap and plain label.")
cylinder("Oil bottle | body",(0,0,.31),.14,.48,"glass",48,bevel=.035)
sphere("Oil bottle | rounded shoulders",(0,0,.57),(.14,.14,.11),"glass",32,20)
cylinder("Oil bottle | neck",(0,0,.66),.063,.13,"glass",36,bevel=.014)
cylinder("Oil bottle | cap",(0,0,.755),.073,.075,"yellow",36,bevel=.012)
for z in (.73,.745,.76,.775): torus("Oil bottle | cap rib",(0,0,z),.072,.003,"orange",major_segments=32,minor_segments=6)
box("Oil bottle | generic label",(0,-.142,.36),(.21,.012,.18),"label",.012)
box("Oil bottle | label color band",(0,-.151,.31),(.20,.008,.035),"yellow",.006)
text("Oil bottle | generic lettering","MINYAK",(0,-.16,.38),.034,"plastic_dark")
finish_asset()

asset("Kitchen | pantry", "assorted_spice_jars", "Assorted spice jars",
      "Three clear jars with grounded spices, metal lids, glass highlights and blank household labels.")
for i,(x,color) in enumerate(((-.27,"yellow"),(0,"red"),(.27,"green"))):
    cylinder("Spice jar | glass body",(x,0,.16),.095,.26,"glass",40,bevel=.018)
    cylinder("Spice jar | spice fill",(x,-.003,.10),.082,.12,color,36,bevel=.012)
    cylinder("Spice jar | lid",(x,0,.31),.10,.045,"metal",40,bevel=.009)
    torus("Spice jar | lid rim",(x,0,.295),.094,.006,"chrome",major_segments=40,minor_segments=8)
    box("Spice jar | label",(x,-.095,.18),(.12,.009,.07),"label",.008)
    text("Spice jar | plain label",("GARAM","CABAI","KUNYIT")[i],(x,-.102,.18),.021,"plastic_dark")
finish_asset()

asset("Kitchen | textiles and tools", "folded_hanging_dish_towel", "Hanging kitchen towel",
      "Soft striped cotton towel draped from a metal rail, visible hems, weave and fold shadows.")
beam("Towel | hanging rail",(-.36,0,.72),(.36,0,.72),.018,"chrome",16)
for x in (-.24,-.08,.08,.24): torus("Towel | hanging loop",(x,0,.69),.024,.006,"fabric_coral",axis="X",major_segments=20,minor_segments=8)
curved_panel("Towel | softly draped cloth","fabric_cream",-.32,.32,.10,.65,-.02,.018,4)
for x in (-.22,.22):
    box("Towel | narrow woven stripe",(x,-.042,.38),(.018,.008,.48),"fabric_coral",.004)
box("Towel | stitched bottom hem",(0,-.01,.12),(.62,.016,.035),"fabric_teal",.006)
finish_asset()

asset("Kitchen | textiles and tools", "cutting_board_and_chef_knife", "Chopping board and kitchen knife",
      "Thick teak chopping board with rounded corners, hanging hole, polished steel blade and shaped handle.")
box("Chopping board | teak plank",(0,0,.075),(.54,.40,.075),"wood_light",.065)
for x in (-.16,-.08,0,.08,.16):
    curve("Chopping board | grain streak",[(x,-.14,.114),(x+.018,0,.115),(x-.006,.13,.115)],.0015,"wood",resolution=1)
torus("Chopping board | hanging hole rim",(.20,-.12,.115),.027,.005,"wood_dark",major_segments=24,minor_segments=8)
beam("Knife | steel blade spine",(-.20,.11,.16),(.05,.11,.16),.018,"metal",24)
mesh_object("Knife | tapered blade",[(-.20,.09,.145),(.05,.09,.145),(.10,.09,.16),(.05,.09,.175),(-.20,.09,.175)],[(0,1,2,3,4)],"chrome")
box("Knife | molded handle",(-.31,.11,.16),(.20,.065,.055),"wood_dark",.024)
for x in (-.36,-.30,-.24): sphere("Knife | handle rivet",(x,.073,.16),(.008,.005,.008),"gold",12,8)
finish_asset()

asset("Kitchen | hygiene and waste", "lidded_kitchen_waste_bin", "Lidded kitchen waste bin",
      "Tall pedal bin with rounded body, removable lid, foot pedal and a tucked reusable liner edge.")
cylinder("Bin | tapered body",(0,0,.34),.22,.64,"plastic_white",48,bevel=.035)
torus("Bin | bottom bumper",(0,0,.055),.19,.018,"plastic",major_segments=48,minor_segments=10)
cylinder("Bin | swing lid",(0,0,.68),.235,.065,"plastic",48,bevel=.028)
torus("Bin | lid seam",(0,0,.645),.22,.012,"plastic_dark",major_segments=48,minor_segments=8)
box("Bin | front pedal",(0,-.24,.10),(.12,.065,.035),"metal",.012)
beam("Bin | pedal arms",(-.06,-.19,.11),(-.06,-.15,.24),.009,"metal",12)
box("Bin | liner fold",(0,-.18,.58),(.27,.025,.025),"label",.009)
finish_asset()

asset("Kitchen | cookware", "aluminium_saucepan_lid", "Aluminium saucepan with lid",
      "Medium aluminium saucepan with rolled rim, deep bowl, long insulated handle and fitted lid with vent.")
cylinder("Saucepan | body",(0,0,.17),.24,.30,"metal",64,bevel=.025)
torus("Saucepan | rolled rim",(0,0,.32),.232,.018,"chrome",major_segments=64,minor_segments=12)
cylinder("Saucepan | interior dark surface",(0,0,.323),.205,.012,"plastic_dark",64,bevel=.004)
curve("Saucepan | tapered handle",[(.20,0,.21),(.34,0,.24),(.53,0,.26),(.70,0,.26)],.035,"metal",resolution=3)
box("Saucepan | handle grip",(.67,0,.26),(.19,.10,.08),"plastic_dark",.035)
cylinder("Saucepan | lid",(0,0,.35),.237,.035,"chrome",64,bevel=.016)
sphere("Saucepan | lid dome",(0,0,.375),(.205,.205,.045),"metal",48,20)
sphere("Saucepan | lid knob",(0,0,.43),(.065,.055,.045),"plastic_dark",28,16)
for a in range(12):
    angle=math.tau*a/12
    sphere("Saucepan | rivet",(math.cos(angle)*.205,math.sin(angle)*.205,.20),(.009,.009,.009),"gold",12,8)
finish_asset()

asset("Kitchen | tableware", "daily_plate_bowl_spoon_glass_set", "Daily plates, bowl, spoon and glass",
      "A coordinated set of everyday ceramic plates and bowl, stainless spoon and ribbed drinking glass.")
for i,r in enumerate((.22,.18,.14)):
    cylinder("Plate | warm porcelain",(-.35,0,.035+i*.012),r,.022,"porcelain",64,bevel=.009)
    torus("Plate | fine rim",(-.35,0,.049+i*.012),r*.84,.004,"tile",major_segments=64,minor_segments=8)
cylinder("Bowl | foot ring",(.16,.02,.04),.105,.045,"porcelain",48,bevel=.012)
sphere("Bowl | curved porcelain body",(.16,.02,.13),(.145,.145,.11),"porcelain",48,24)
cylinder("Bowl | inner dark opening",(.16,.02,.205),.115,.012,"tile",48,bevel=.004)
torus("Bowl | lip",(.16,.02,.205),.122,.009,"porcelain",major_segments=48,minor_segments=10)
cylinder("Glass | ribbed tumbler",(.46,.02,.14),.085,.26,"glass",48,bevel=.012)
for z in (.04,.08,.12,.16,.20,.24): torus("Glass | vertical relief ring",(.46,.02,z),.084,.003,"chrome",major_segments=48,minor_segments=6)
for z in (.07,.12,.17,.22):
    beam("Spoon | steel handle",(.14,-.29,z),(.14,-.10,z),.009,"chrome",12)
sphere("Spoon | oval bowl",(.14,-.31,.225),(.035,.055,.012),"metal",28,16)
finish_asset()

asset("Kitchen | pantry", "plain_instant_noodle_packet", "Unbranded instant noodle packet",
      "Crisp sealed pillow pouch with folded seams, printed generic soup illustration and no commercial brand identity.")
box("Noodle pack | pillow pouch",(0,0,.14),(.24,.11,.29),"orange",.052)
for z in (.015,.265):
    box("Noodle pack | crimped end",(0,-.002,z),(.25,.12,.025),"yellow",.009)
for x in (-.105,.105):
    curve("Noodle pack | sealed side seam",[(x,-.055,.04),(x,-.057,.13),(x,-.055,.24)],.0025,"label",resolution=1)
box("Noodle pack | illustration panel",(0,-.062,.15),(.18,.008,.12),"label",.012)
text("Noodle pack | generic type","MI INSTAN",(0,-.071,.21),.027,"red")
sphere("Noodle pack | bowl illustration",(0,-.074,.12),(.052,.008,.026),"yellow",24,12)
for i in range(5): beam("Noodle pack | steam mark",(-.025+i*.012,-.081,.14),(-.025+i*.012,-.081,.17),.002,"plastic_dark",8)
finish_asset()

asset("Kitchen | hygiene and waste", "dish_soap_pump_bottle", "Dishwashing liquid pump bottle",
      "Ergonomic refillable dish-soap bottle with translucent green body, molded shoulder, pump spout and blank label.")
sphere("Dish soap | rounded bottle body",(0,0,.28),(.19,.14,.28),"soap",40,24)
box("Dish soap | front label",(0,-.136,.29),(.23,.014,.16),"label",.025)
box("Dish soap | label color tab",(0,-.147,.23),(.19,.008,.035),"green",.008)
text("Dish soap | generic type","SABUN CUCI",(0,-.156,.32),.029,"green")
cylinder("Dish soap | neck",(0,0,.54),.075,.10,"soap",36,bevel=.012)
cylinder("Dish soap | pump collar",(0,0,.60),.082,.035,"plastic_white",40,bevel=.009)
beam("Dish soap | pump stem",(0,0,.62),(0,0,.70),.018,"plastic_white",16)
beam("Dish soap | pump spout",(0,0,.70),(.11,-.025,.70),.018,"plastic_white",16)
sphere("Dish soap | spout tip",(.11,-.025,.70),(.023,.022,.018),"plastic_white",20,12)
finish_asset()

asset("Kitchen | hygiene and waste", "two_layer_kitchen_sponge", "Two-layer dish sponge",
      "Soft porous yellow foam block with a shaped dark-green abrasive scouring layer and rounded corners.")
box("Sponge | foam body",(0,0,.045),(.18,.11,.085),"yellow",.027)
box("Sponge | abrasive layer",(0,-.002,.092),(.18,.11,.035),"green",.02)
for i in range(12):
    x=-.075+(i%4)*.05; y=-.035+(i//4)*.035
    sphere("Sponge | pore indentation",(x,y,.11),(.004,.004,.002),"plastic_dark",10,6)
finish_asset()

asset("Kitchen | hygiene and waste", "stainless_egg_yolk_separator", "Egg-yolk separator",
      "Small stainless separator cup with perforated bowl, rolled lip, hook and shaped hanging ear.")
cylinder("Egg separator | cup shell",(0,0,.09),.105,.12,"metal",48,bevel=.018)
sphere("Egg separator | shallow bowl",(0,0,.145),(.105,.105,.065),"metal",40,20)
cylinder("Egg separator | central basin",(0,0,.182),.074,.008,"plastic_dark",40,bevel=.003)
for i in range(14):
    a=math.tau*i/14
    sphere("Egg separator | drain perforation",(math.cos(a)*.065,math.sin(a)*.065,.185),(.006,.006,.004),"screen",12,8)
torus("Egg separator | rolled rim",(0,0,.19),.105,.012,"chrome",major_segments=48,minor_segments=10)
curve("Egg separator | pan hook",[(.085,0,.19),(.15,0,.19),(.20,0,.15),(.20,0,.10)],.012,"metal",resolution=3)
finish_asset()


# ---------------------------------------------------------------------------
# Story objects | parcel opening, household hacks, phone and cash props
# ---------------------------------------------------------------------------
asset("Story | phone and household finds", "smartphone_case_glass_detail", "Smartphone",
      "Modern 6.1-inch generic smartphone with dark glass, rounded frame, side controls, speaker, cameras and charging port.")
box("Phone | aluminium mid-frame",(0,0,.092),(.078,.012,.154),"metal",.012)
box("Phone | front glass",(0,-.008,.092),(.072,.006,.146),"screen",.010)
box("Phone | active display",(0,-.012,.094),(.067,.004,.132),"screen",.008)
box("Phone | earpiece",(0,-.016,.158),(.021,.003,.002),"metal",.001)
sphere("Phone | selfie camera",(.019,-.016,.158),(.003,.002,.003),"blue",12,8)
box("Phone | side power key",(.041,-.001,.112),(.004,.018,.024),"plastic_dark",.002)
for z in (.126,.145): box("Phone | volume key",(-.041,-.001,z),(.004,.018,.014),"plastic_dark",.002)
box("Phone | charging port",(0,-.002,.014),(.018,.004,.004),"screen",.002)
for x in (-.022,-.014,.014,.022): sphere("Phone | speaker perforation",(x,-.004,.014),(.002,.002,.002),"screen",10,6)
# Rear camera island and three optical lenses.
box("Phone | rear camera island",(.022,.009,.151),(.031,.005,.030),"plastic_dark",.006)
for x,z in ((.014,.142),(.028,.142),(.014,.157)):
    sphere("Phone | rear lens",(x,.012,z),(.004,.003,.004),"screen",16,10)
finish_asset()


def parcel(asset_id, display, dimensions, details):
    w,d,h=dimensions
    asset("Story | parcels and packing",asset_id,display,details)
    box("Parcel | corrugated kraft shell",(0,0,h/2),(w,d,h),"cardboard",min(.035,min(dimensions)*.11))
    # A restrained top flap break, overlapping central tape and generic label.
    box("Parcel | center packing tape",(0,-.003,h+.006),(min(.075,w*.20),d+.01,.012),"yellow",.006)
    box("Parcel | cross tape",(0,0,h+.013),(w+.01,min(.065,d*.20),.012),"yellow",.006)
    box("Parcel | shipping label",(w*.27,-d/2-.007,h*.68),(w*.36,.009,h*.33),"label",.012)
    box("Parcel | label header rule",(w*.27,-d/2-.014,h*.78),(w*.26,.003,.009),"plastic",.002)
    for j in range(3):
        z=h*(.60-j*.055)
        box("Parcel | address redaction line",(w*.27,-d/2-.015,z),(w*(.13+(j%2)*.09),.003,.004),"plastic_dark",.001)
    text("Parcel | generic handling mark","PAKET",(-w*.23,-d/2-.009,h*.66),min(.07,w*.13),"wood_dark")
    # Fine fold marks add a cardboard construction read at close-up.
    for x in (-w*.25,w*.25):
        curve("Parcel | scored flap seam",[(x,-d*.46,h+.014),(x,d*.46,h+.014)],.0018,"wood",resolution=1)
    finish_asset()


parcel("parcel_small_taped","Small taped parcel",(.25,.18,.14),
       "Small mailer-scale carton with accurately proportioned tape seam, scored flaps and a blank delivery label.")
parcel("parcel_medium_taped","Medium taped parcel",(.44,.32,.25),
       "Medium kraft parcel with crossing tape, realistic folded edges, address label and packing seams.")
parcel("parcel_large_taped","Large taped parcel",(.67,.48,.39),
       "Large household parcel with reinforced tape, three-ply corrugate edge cues and generic shipping label.")

asset("Story | parcels and packing", "clear_bubble_wrap_sheet_roll", "Clear bubble wrap roll and loose sheet",
      "Glossy transparent polyethylene roll with a loose perforated sheet and several rows of embossed air cells.")
cylinder("Bubble wrap | inner paper core",(0,0,.31),.07,.62,"cardboard",48,axis="X",bevel=.008)
for i in range(4):
    x=-.24+i*.12
    cylinder("Bubble wrap | wound clear film",(x,0,.31),.16,.13,"glass",48,axis="X",bevel=.004)
    torus("Bubble wrap | spiral lip",(x-.066,0,.31),.14,.006,"plastic_white",axis="X",major_segments=48,minor_segments=6)
for row in range(5):
    z=.07+row*.075
    for col in range(9):
        x=-.38+col*.095
        torus("Bubble wrap | pressed air cell",(x,-.06,z),.025,.006,"glass",axis="Y",major_segments=18,minor_segments=6)
curve("Bubble wrap | loose curled film edge",[(-.42,-.06,.04),(-.49,-.07,.08),(-.51,-.06,.18),(-.49,-.07,.27)],.004,"glass")
finish_asset()

asset("Story | parcels and packing", "folding_clothes_hanger", "Foldable clothes hanger",
      "Compact collapsible garment hanger with articulated shoulder arms, swivel hook, hinge rivets and crossbar.")
curve("Hanger | metal hook",[(0,0,.40),(0,0,.56),(.02,0,.62),(.08,0,.61),(.10,0,.57),(.08,0,.53)],.012,"metal",resolution=3)
torus("Hanger | swivel collar",(0,0,.38),.025,.008,"chrome",major_segments=24,minor_segments=8)
beam("Hanger | center hinge",(0,0,.37),(0,0,.34),.025,"plastic",20)
for side in (-1,1):
    curve("Hanger | folding shoulder arm",[(0,0,.35),(side*.11,0,.27),(side*.24,0,.18),(side*.35,0,.18)],.018,"plastic",resolution=3)
    sphere("Hanger | brass hinge screw",(side*.10,-.022,.28),(.012,.008,.012),"gold",16,8)
curve("Hanger | lower trouser bar",[(-.34,0,.16),(-.34,0,.11),(0,0,.08),(.34,0,.11),(.34,0,.16)],.014,"plastic",resolution=3)
for x in (-.29,.29):
    sphere("Hanger | arm-end cap",(x,0,.17),(.024,.022,.02),"plastic_white",18,10)
finish_asset()

asset("Story | phone and household finds", "waterproof_tissue_holder", "Water-resistant tissue holder",
      "Latching splash-resistant plastic tissue case with gasket seam, internal roll recess and flexible dispensing slot.")
box("Tissue case | rounded housing",(0,0,.12),(.37,.26,.22),"plastic_white",.065)
box("Tissue case | tinted lid",(0,-.004,.239),(.32,.21,.025),"plastic",.045)
box("Tissue case | dispensing slot",(0,-.01,.254),(.17,.035,.012),"plastic_dark",.016)
mesh_object("Tissue case | pulled tissue",[(-.055,-.03,.25),(.055,-.03,.25),(.08,-.11,.39),(.02,-.14,.42),(-.04,-.12,.35)],[(0,1,2,3,4)],"label",smooth=True,subdiv=1)
torus("Tissue case | waterproof seal",(0,0,.12),.0,.0,"plastic") if False else None
curve("Tissue case | lid gasket seam",[(-.16,-.10,.22),(.16,-.10,.22),(.16,.10,.22),(-.16,.10,.22)],.004,"plastic_dark",cyclic=True)
for x in (-.13,.13):
    box("Tissue case | latch",(x,-.13,.14),(.045,.025,.06),"plastic",.01)
finish_asset()

asset("Story | phone and household finds", "window_track_cleaning_brush", "Window-track cleaning brush",
      "Narrow angled nylon brush with dense soft bristle row, molded grip, hanging eyelet and fine tip.")
beam("Brush | ergonomic handle",(-.30,0,.13),(.15,0,.13),.035,"plastic_white",24)
box("Brush | neck collar",(.18,0,.13),(.09,.085,.08),"plastic",.018)
box("Brush | angled bristle bed",(.28,0,.10),(.22,.12,.055),"wood_light",.018)
for row in range(4):
    y=-.042+row*.028
    for col in range(11):
        x=.19+col*.018
        z=.066+(row%2)*.008
        beam("Brush | individual nylon bristle",(x,y,z),(x+.006,y,z-.045),.002,"fabric_cream",8)
torus("Brush | hanging eyelet",(-.34,0,.13),.025,.006,"plastic",axis="Y",major_segments=20,minor_segments=8)
finish_asset()

asset("Story | parcels and packing", "packing_tape_roll", "Clear packing tape roll",
      "Wide clear adhesive tape roll with paper core, thin film wrap and realistic inner bore.")
cylinder("Tape roll | wound film",(0,0,.05),.075,.048,"yellow",64,axis="Y",bevel=.004)
cylinder("Tape roll | cardboard core",(0,-.027,.05),.035,.008,"cardboard",48,axis="Y",bevel=.002)
torus("Tape roll | outer edge highlight",(0,-.026,.05),.072,.003,"plastic_white",axis="Y",major_segments=64,minor_segments=8)
finish_asset()

asset("Story | parcels and packing", "packing_tape_dispenser", "Handheld tape dispenser",
      "Kraft tape gun with rounded handle, fitted tape roll, spring spindle and serrated metal tear blade.")
box("Tape gun | frame",(0,0,.13),(.27,.07,.23),"red",.035)
box("Tape gun | ergonomic handle",(-.08,0,.01),(.12,.09,.27),"plastic_dark",.035)
for x in (-.025,.025):
    cylinder("Tape gun | spindle pin",(x,0,.22),.022,.09,"metal",24,axis="X",bevel=.004)
    cylinder("Tape gun | tape roll",(x,0,.22),.085,.045,"yellow",48,axis="X",bevel=.004)
    cylinder("Tape gun | core",(x,0,.22),.038,.048,"cardboard",36,axis="X",bevel=.003)
beam("Tape gun | guide arm",(.04,0,.16),(.19,0,.10),.018,"metal",16)
box("Tape gun | serrated blade",(.20,0,.075),(.08,.10,.025),"chrome",.006)
for i in range(9):
    x=.17+i*.007
    beam("Tape gun | tooth",(x,-.055,.088),(x+.004,-.055,.103),.0025,"metal",8)
finish_asset()

asset("Story | parcels and packing", "household_scissors", "Household scissors",
      "Steel scissors with two shaped blades, central screw, finger loops and molded rust-red grips.")
beam("Scissor | left blade",(-.03,0,.12),(.28,0,.42),.018,"metal",24)
beam("Scissor | right blade",(.03,0,.12),(-.28,0,.42),.018,"chrome",24)
mesh_object("Scissor | blade taper L",[(-.04,-.012,.13),(.28,-.012,.42),(.23,-.012,.43)],[(0,1,2)],"chrome")
mesh_object("Scissor | blade taper R",[(.04,.012,.13),(-.28,.012,.42),(-.23,.012,.43)],[(0,1,2)],"metal")
sphere("Scissor | pivot screw",(0,-.02,.15),(.025,.012,.025),"gold",24,12)
torus("Scissor | handle loop L",(-.16,0,.04),.095,.024,"red",axis="Y",major_segments=32,minor_segments=12)
torus("Scissor | handle loop R",(.16,0,.04),.095,.024,"red",axis="Y",major_segments=32,minor_segments=12)
box("Scissor | handle bridge",(0,0,.08),(.13,.07,.09),"red",.028)
finish_asset()

asset("Story | parcels and packing", "blank_shipping_label", "Blank shipping label",
      "Self-adhesive matte label with generic sender/recipient rules, barcode-like bars and no personal data.")
box("Shipping label | paper",(0,0,.008),(.22,.15,.012),"label",.012)
for x in (-.08,-.03,.02,.07):
    box("Shipping label | address rule",(x,-.005,.016),(.045,.003,.002),"plastic",.001)
for i,w in enumerate((.004,.002,.006,.003,.008,.002,.005,.003,.007,.002,.004)):
    x=-.08+i*.015
    box("Shipping label | barcode stripe",(x,.045,.017),(w,.035,.002),"plastic_dark",.0008)
text("Shipping label | descriptor","PENGIRIM  /  PENERIMA",(0,-.05,.017),.013,"plastic_dark")
finish_asset()


def prop_note(asset_id, denomination, value_text):
    asset("Story | prop money",asset_id,f"Rp {denomination} story-prop note",
          "Generic paper cash prop using the denomination cue only; marked PROP, not a reproduction of Indonesian legal tender.")
    box("Prop note | cotton paper",(0,0,.006),(.145,.068,.008),"money",.004)
    box("Prop note | inner border",(0,0,.011),(.132,.057,.002),"green",.003)
    box("Prop note | center panel",(0,0,.013),(.064,.041,.002),"label",.003)
    for x in (-.054,.054):
        for z in (-.019,.019): sphere("Prop note | corner rosette",(x,z,.015),(.008,.008,.002),"gold",16,8)
    text("Prop note | denomination",value_text,(0,-.032,.015),.017,"green",rotation=(0,0,0))
    text("Prop note | legal clarity","PROP",(0,.024,.016),.012,"red",rotation=(0,0,0))
    finish_asset()


prop_note("prop_rp20000","20.000","Rp20.000")
prop_note("prop_rp2000","2.000","Rp2.000")

asset("Courier | safety equipment", "courier_motorcycle_helmet", "Unbranded motorcycle helmet",
      "Modern rounded full-face helmet with shell, clear visor, eye port gasket, vents, comfort padding and chin strap.")
sphere("Helmet | aerodynamic shell",(0,0,.20),(.24,.30,.22),"blue",56,32)
box("Helmet | lower chin bar",(0,-.18,.10),(.37,.25,.11),"blue",.06)
torus("Helmet | eye-port gasket",(0,-.264,.22),.20,.015,"rubber",axis="Y",major_segments=48,minor_segments=10)
box("Helmet | clear visor",(0,-.274,.22),(.34,.018,.16),"glass",.065)
box("Helmet | visor hinge L",(-.20,-.26,.18),(.045,.04,.045),"metal",.015)
box("Helmet | visor hinge R",(.20,-.26,.18),(.045,.04,.045),"metal",.015)
for x in (-.12,-.06,0,.06,.12):
    box("Helmet | front ventilation slot",(x,-.292,.12),(.025,.009,.012),"plastic_dark",.005)
curve("Helmet | chin strap",[(-.14,-.05,.12),(-.13,-.12,-.03),(0,-.14,-.10),(.13,-.12,-.03),(.14,-.05,.12)],.012,"plastic_dark",resolution=3)
box("Helmet | strap buckle",(.13,-.13,-.04),(.045,.025,.05),"metal",.008)
box("Helmet | blank rear reflective decal",(0,.296,.21),(.12,.01,.07),"label",.018)
finish_asset()


# ---------------------------------------------------------------------------
# Warung | furniture, generic products, packaging and transaction details
# ---------------------------------------------------------------------------
asset("Warung | fixtures and products", "warung_counter_teak_formica", "Warung counter",
      "Compact shop counter with teak laminate, rounded worktop, drawer, shelf, kickplate and cashier-side toe space.")
box("Warung counter | cabinet",(0,0,.48),(1.55,.66,.84),"wood",.035)
box("Warung counter | rounded laminate top",(0,0,.93),(1.64,.72,.095),"wood_light",.045)
box("Warung counter | customer-facing kickplate",(0,-.341,.13),(1.38,.025,.18),"wood_dark",.015)
box("Warung counter | drawer front",(.34,-.345,.66),(.38,.035,.15),"wood_light",.018)
beam("Warung counter | drawer pull",(.21,-.372,.66),(.47,-.372,.66),.012,"gold",16)
box("Warung counter | open lower shelf",(-.15,.03,.28),(.92,.49,.045),"wood_light",.015)
for x in (-.70,.70):
    box("Warung counter | side trim",(x,-.347,.54),(.035,.025,.66),"wood_light",.01)
finish_asset()

asset("Warung | fixtures and products", "warung_display_shelf_metal_wood", "Warung display shelf",
      "Narrow steel-framed retail shelf with five adjustable levels, wood-look decks, price lips and stocked goods.")
for x in (-.52,.52):
    beam("Display shelf | upright",(x,0,.05),(x,0,1.65),.028,"metal",20)
    for z in (.25,.55,.85,1.15,1.45):
        box("Display shelf | adjustable bracket",(x,-.02,z),(.11,.06,.025),"metal",.008)
for i,z in enumerate((.18,.48,.78,1.08,1.38)):
    box("Display shelf | timber deck",(0,0,z),(1.12,.42,.055),"wood_light",.018)
    box("Display shelf | price lip",(0,-.21,z+.055),(1.12,.028,.055),"plastic_white",.008)
    for x in (-.36,-.12,.12,.36):
        color=("orange","yellow","green","teal")[(i+round(x*10))%4]
        box("Display shelf | generic product pack",(x,-.05,z+.15),(.15,.17,.15),color,.025)
        box("Display shelf | pack label panel",(x,-.142,z+.15),(.10,.008,.075),"label",.009)
finish_asset()

asset("Warung | fixtures and products", "metal_cash_box_with_change_tray", "Cash box with change tray",
      "Small lockable cash box with sliding lid, coin compartments, key slot, metal hinge and removable tray.")
box("Cash box | lower case",(0,0,.12),(.34,.24,.20),"metal",.035)
box("Cash box | lid",(0,0,.235),(.35,.25,.045),"chrome",.018)
box("Cash box | front lock plate",(0,-.126,.15),(.08,.012,.085),"gold",.012)
torus("Cash box | key ring",(0,-.14,.15),.018,.004,"metal",axis="Y",major_segments=18,minor_segments=8)
box("Cash box | change tray",(0,0,.29),(.30,.21,.045),"plastic_dark",.012)
for x in (-.10,0,.10): box("Cash box | coin partition",(x,0,.31),(.008,.18,.03),"metal",.002)
for x in (-.24,.24):
    cylinder("Cash box | hinge barrel",(x,.10,.235),.014,.08,"gold",20,axis="X",bevel=.002)
finish_asset()

asset("Warung | fixtures and products", "hanging_generic_sachet_strip", "Hanging sachet display strip",
      "Retail hanging strip with repeated unbranded sachets in varied colors, sealed edges and euro-slot header.")
box("Sachet strip | header card",(0,0,1.12),(.28,.04,.23),"yellow",.022)
box("Sachet strip | hanging slot",(0,-.024,1.18),(.065,.006,.025),"screen",.012)
for row in range(4):
    z=.87-row*.22
    for col,x in enumerate((-.10,0,.10)):
        color=("orange","teal","pink","yellow")[(row+col)%4]
        box("Sachet | rounded sealed packet",(x,0,z),(.088,.025,.18),color,.014)
        box("Sachet | label face",(x,-.016,z),(.066,.006,.09),"label",.007)
        box("Sachet | crimped top",(x,-.018,z+.084),(.082,.008,.012),"plastic_white",.003)
        box("Sachet | crimped bottom",(x,-.018,z-.084),(.082,.008,.012),"plastic_white",.003)
curve("Sachet strip | hanging cord",[(0,0,1.01),(0,0,.02)],.012,"plastic_dark")
finish_asset()

asset("Warung | fixtures and products", "snack_bag_assortment", "Assorted snack packets",
      "Three different pillow-pack snacks with crimped seals, color-coded generic labels and no commercial marks.")
for i,(x,color) in enumerate(((-.22,"orange"),(0,"yellow"),(.22,"teal"))):
    box("Snack | pillow pack",(x,0,.16),(.18,.09,.31),color,.042)
    box("Snack | front label",(x,-.052,.17),(.13,.008,.17),"label",.016)
    text("Snack | generic type",("KERIPIK","BISKUIT","KACANG")[i],(x,-.060,.18),.021,"plastic_dark")
    for z in (.02,.30):
        box("Snack | heat-sealed edge",(x,-.002,z),(.185,.095,.025),"plastic_white",.008)
    for j in range(4):
        xline=x-.045+j*.03
        curve("Snack | decorative stripe",[(xline,-.058,.12),(xline+.01,-.058,.24)],.002,"red",resolution=1)
finish_asset()

asset("Warung | fixtures and products", "glass_snack_jar_lid", "Glass snack jar",
      "Clear cylindrical counter jar with screw lid, gasket, glass thickness, small crackers and blank label.")
cylinder("Snack jar | clear vessel",(0,0,.24),.18,.42,"glass",56,bevel=.028)
cylinder("Snack jar | snack contents",(0,0,.16),.15,.24,"yellow",48,bevel=.022)
for i in range(9):
    a=math.tau*i/9
    sphere("Snack jar | cracker",(math.cos(a)*.10,math.sin(a)*.10,.20+(i%3)*.035),(.028,.025,.018),"fabric_cream",18,10)
torus("Snack jar | screw thread",(0,0,.46),.17,.008,"chrome",major_segments=56,minor_segments=8)
cylinder("Snack jar | metal lid",(0,0,.48),.18,.055,"metal",56,bevel=.012)
torus("Snack jar | lid rim",(0,0,.45),.176,.008,"gold",major_segments=56,minor_segments=8)
box("Snack jar | blank label",(0,-.181,.24),(.19,.012,.095),"label",.012)
finish_asset()

asset("Warung | fixtures and products", "generic_drink_bottle", "Generic cold drink bottle",
      "PET cold-drink bottle with ribbed cap, condensation beads, clear body and abstract unbranded wrap label.")
cylinder("Drink | PET body",(0,0,.30),.105,.46,"glass",48,bevel=.018)
sphere("Drink | shoulder",(0,0,.55),(.105,.105,.10),"glass",36,20)
cylinder("Drink | neck",(0,0,.64),.045,.10,"glass",32,bevel=.01)
cylinder("Drink | ribbed cap",(0,0,.72),.052,.055,"red",36,bevel=.009)
for z in (.70,.712,.724,.736): torus("Drink | cap rib",(0,0,z),.05,.0025,"plastic_white",major_segments=32,minor_segments=6)
box("Drink | abstract label",(0,-.105,.32),(.17,.014,.19),"orange",.018)
box("Drink | label field",(0,-.114,.32),(.13,.006,.11),"label",.012)
text("Drink | generic label","MINUMAN",(0,-.12,.32),.024,"teal")
for i in range(15):
    a=random.random()*math.tau; z=.25+random.random()*.35
    sphere("Drink | condensation bead",(math.cos(a)*.103,math.sin(a)*.103,z),(.004,.004,.006),"glass",12,8)
finish_asset()

asset("Warung | fixtures and products", "refillable_water_gallon", "19-litre refillable water jug",
      "Reusable translucent blue water jug with formed handles, cap, neck, base ring and visible water surface.")
cylinder("Gallon | broad body",(0,0,.48),.22,.70,"glass",56,bevel=.055)
sphere("Gallon | rounded shoulder",(0,0,.84),(.22,.22,.14),"glass",48,24)
cylinder("Gallon | neck",(0,0,.97),.105,.14,"glass",44,bevel=.025)
cylinder("Gallon | cap",(0,0,1.06),.115,.06,"blue",44,bevel=.016)
for z in (.31,.38,.55,.72): torus("Gallon | strengthening rib",(0,0,z),.218,.012,"blue",major_segments=56,minor_segments=8)
box("Gallon | molded side handle",(.18,0,.79),(.09,.11,.20),"glass",.032)
box("Gallon | water line",(0,0,.58),(.30,.02,.006),"water",.003)
finish_asset()

asset("Warung | fixtures and products", "reusable_plastic_carry_bag", "Thin plastic carry bag",
      "Lightweight semi-transparent grocery bag with naturally slack film, loop handles, gusset folds and no logo.")
mesh_object("Carry bag | broad body",[(-.20,0,.06),(.20,0,.06),(.17,.0,.46),(-.17,.0,.46),(-.20,.03,.06),(.20,.03,.06),(.17,.03,.46),(-.17,.03,.46)],
           [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],"glass",smooth=True,subdiv=1)
curve("Carry bag | left handle",[(-.12,0,.43),(-.12,0,.55),(-.04,0,.56),(-.02,0,.43)],.018,"glass",resolution=3)
curve("Carry bag | right handle",[(.02,0,.43),(.04,0,.56),(.12,0,.55),(.12,0,.43)],.018,"glass",resolution=3)
curve("Carry bag | gusset fold L",[(-.16,-.005,.08),(-.11,-.012,.24),(-.16,-.008,.42)],.002,"plastic_white",resolution=1)
curve("Carry bag | gusset fold R",[(.16,-.005,.08),(.11,-.012,.24),(.16,-.008,.42)],.002,"plastic_white",resolution=1)
finish_asset()

asset("Warung | fixtures and products", "warung_signboard_awning", "Warung signboard and awning",
      "Generic Indonesian WARUNG fascia with weathered timber frame, teal painted sign, warm fabric awning and brackets.")
box("Warung sign | teak frame",(0,0,1.45),(2.10,.16,.47),"wood",.035)
box("Warung sign | teal face",(0,-.09,1.45),(1.96,.02,.33),"fabric_teal",.018)
text("Warung sign | readable Indonesian lettering","WARUNG",(0,-.108,1.45),.22,"fabric_cream")
box("Awning | canvas valance",(0,-.30,1.08),(2.20,.62,.10),"fabric_coral",.032)
for i in range(9):
    x=-.98+i*.245
    box("Awning | cream stripe",(x,-.30,1.137),(.12,.60,.008),"fabric_cream",.009)
for x in (-.94,.94):
    beam("Awning | timber bracket",(x,.01,1.21),(x,-.57,1.06),.028,"wood_light",16)
finish_asset()


# ---------------------------------------------------------------------------
# Indonesian neighborhood exterior | house modules, road, plants and transport
# ---------------------------------------------------------------------------
asset("Exterior | neighborhood", "porch_gate_steel_wood", "Residential porch gate",
      "Compact painted steel gate with rounded bars, timber-look top rail, lock hasp and masonry mounting posts.")
box("Gate | top rail",(0,0,1.02),(1.58,.08,.09),"wood",.025)
box("Gate | bottom rail",(0,0,.11),(1.58,.08,.10),"metal",.025)
for i in range(11):
    x=-.68+i*.136
    beam("Gate | rounded vertical bar",(x,0,.15),(x,0,.98),.018,"metal",20)
for x in (-.79,.79):
    box("Gate | post plate",(x,0,.55),(.08,.09,.94),"wood_light",.018)
    for z in (.30,.80): sphere("Gate | bolt",(x,-.052,z),(.012,.006,.012),"gold",14,8)
box("Gate | lock hasp",(.60,-.06,.51),(.12,.028,.075),"gold",.015)
finish_asset()

asset("Exterior | neighborhood", "woven_front_door_doormat", "Woven coir doormat",
      "Thick coir doormat with tightly woven fibers, stitched border and subtle household welcome lettering.")
box("Doormat | dense coir body",(0,0,.035),(.72,.43,.07),"wood_light",.035)
for i in range(19):
    x=-.33+i*.036
    beam("Doormat | vertical woven strand",(x,-.19,.073),(x,.19,.073),.0025,"wood",8)
for j in range(15):
    y=-.17+j*.024
    beam("Doormat | horizontal woven strand",(-.33,y,.075),(.33,y,.075),.0025,"wood_dark",8)
text("Doormat | simple welcome","SUGENG RAWUH",(0,-.08,.08),.045,"fabric_cream",rotation=(0,0,0))
finish_asset()

asset("Exterior | neighborhood", "doorbell_and_porch_lamp", "Doorbell and porch lamp",
      "Weather-rated doorbell, warm LED wall lantern, frosted diffuser, rain hood and mounting screws.")
box("Bell | weatherproof backplate",(-.23,0,.78),(.18,.045,.27),"plastic_white",.035)
box("Bell | push button",(-.23,-.03,.78),(.075,.02,.075),"metal",.022)
sphere("Bell | center",(-.23,-.045,.78),(.014,.006,.014),"gold",16,8)
box("Porch lamp | wall plate",(.23,0,.78),(.19,.055,.33),"metal",.03)
box("Porch lamp | metal hood",(.23,-.11,.95),(.29,.23,.07),"wood_dark",.035)
sphere("Porch lamp | frosted globe",(.23,-.13,.78),(.115,.105,.13),"porcelain",36,20)
torus("Porch lamp | cage rim",(.23,-.17,.78),.12,.01,"gold",axis="Y",major_segments=32,minor_segments=8)
for z in (.65,.91):
    box("Porch lamp | cage band",(.23,-.17,z),(.23,.018,.016),"metal",.006)
for x in (.16,.30): sphere("Lamp | screw",(x,-.04,.63),(.006,.004,.006),"gold",12,8)
finish_asset()


def tropical_pot(asset_id, display, plant_type="broad"):
    asset("Exterior | neighborhood",asset_id,display,
          "Layered tropical houseplant with glazed pot, visible soil, branching stems and varied modeled leaves.")
    cylinder("Plant pot | ceramic body",(0,0,.13),.19,.25,"terracotta",48,bevel=.025)
    torus("Plant pot | rolled lip",(0,0,.25),.19,.018,"tile",major_segments=48,minor_segments=10)
    cylinder("Plant pot | dark soil",(0,0,.255),.17,.024,"wood_dark",48,bevel=.004)
    for i in range(9):
        a=math.tau*i/9
        h=.35+(i%3)*.10
        x=math.cos(a)*.25; y=math.sin(a)*.18
        beam("Plant | flexible stem",(0,0,.26),(x,y,h),.008,"green",10)
        leaf=sphere("Plant | broad leaf",(x*1.15,y*1.15,h+.04),(.06,.13,.025),"leaf_light" if i%3==0 else "leaf",32,18)
        leaf.rotation_euler[2]=a
        curve("Plant | center vein",[(x*.3,y*.3,.29),(x*.7,y*.7,h),(x*1.15,y*1.15,h+.04)],.0025,"leaf_light",resolution=1)
    for i in range(5):
        x=-.11+i*.055
        sphere("Plant | soil pebble",(x,-.04,.272),(.012,.009,.005),"concrete",14,8)
    finish_asset()


tropical_pot("potted_tropical_houseplants","Pair of potted tropical plants")

asset("Exterior | neighborhood", "tropical_street_tree", "Tropical neighborhood tree",
      "Curved trunk, branching limbs and layered dense canopy using varied smooth leaves with warm natural shading.")
profile=[(.15,.06),(.18,.16),(.17,.55),(.14,1.0),(.13,1.55),(.10,2.1),(.06,2.55)]
verts=[];faces=[];seg=32
for radius,z in profile:
    for i in range(seg):
        a=math.tau*i/seg
        x=radius*math.cos(a)+.05*math.sin(z*1.6)
        y=radius*math.sin(a)
        verts.append((x,y,z))
for j in range(len(profile)-1):
    for i in range(seg):
        a=j*seg+i;b=j*seg+(i+1)%seg
        faces.append((a,b,b+seg,a+seg))
mesh_object("Tree | tapered organic trunk",verts,faces,"wood",smooth=True,subdiv=1)
for start,end,r in [((0,0,1.05),(-.45,0,2.05),.065),((.02,0,1.35),(.48,.05,2.25),.06),((0,0,1.65),(-.12,.35,2.35),.05)]:
    beam("Tree | branching limb",start,end,r,"wood",24)
for i in range(110):
    a=random.random()*math.tau
    radius=random.uniform(.25,.80)
    z=random.uniform(1.75,2.75)
    x=math.cos(a)*radius
    y=math.sin(a)*radius*.72
    size=random.uniform(.10,.19)
    leaf=sphere("Tree | layered canopy leaf cluster",(x,y,z),(size,size*.7,size*.63),"leaf_light" if random.random()<.25 else "leaf",24,14)
    leaf.rotation_euler[2]=a
for x in (-.26,-.12,0,.12,.26):
    beam("Tree | exposed root",(x,0,.05),(x*.55,0,.34),.035,"wood",16)
finish_asset()

asset("Exterior | neighborhood", "asphalt_road_and_curb_section", "Neighborhood asphalt road section",
      "Reusable road segment with fine asphalt relief, two repaired patches, drainage edge and worn painted shoulder.")
box("Road | asphalt slab",(0,0,.06),(3.0,1.8,.12),"asphalt",.045)
box("Road | curb stone",(0,-.91,.15),(3.0,.20,.22),"concrete",.035)
box("Road | shoulder paint",(0,-.79,.126),(3.0,.035,.008),"label",.009)
for x in (-.92,.62):
    box("Road | repaired asphalt patch",(x,.12,.124),(.40,.31,.008),"plastic_dark",.055)
    curve("Road | patch hairline seam",[(x-.17,-.01,.13),(x+.14,.16,.13),(x+.16,.28,.13)],.002,"concrete",resolution=1)
finish_asset()

asset("Exterior | neighborhood", "open_concrete_drain_gutter", "Open concrete drainage gutter",
      "Small open neighborhood drain with sloped concrete walls, water channel, inspection grate and clean curb alignment.")
box("Drain | concrete base",(0,0,.07),(1.75,.60,.14),"concrete",.018)
box("Drain | left sidewall",(0,-.28,.18),(1.75,.06,.22),"concrete",.015)
box("Drain | right sidewall",(0,.28,.18),(1.75,.06,.22),"concrete",.015)
box("Drain | shallow water channel",(0,0,.15),(1.65,.44,.025),"water",.01)
for i in range(13):
    x=-.76+i*.127
    beam("Drain | steel grate bar",(x,-.31,.30),(x,.31,.30),.012,"metal",12)
for y in (-.31,.31):
    beam("Drain | grate rail",(-.82,y,.30),(.82,y,.30),.018,"metal",12)
finish_asset()

asset("Exterior | neighborhood", "concrete_utility_pole_wires", "Concrete utility pole and overhead cables",
      "Tapered concrete distribution pole with crossarms, insulators, stay wire and gently sagging overhead lines.")
beam("Power pole | tapered shaft",(0,0,0),(0,0,4.35),.105,"concrete",32)
beam("Power pole | upper crossarm",(-.72,0,3.95),(.72,0,3.95),.055,"wood",24)
beam("Power pole | lower crossarm",(-.45,0,3.45),(.45,0,3.45),.042,"wood",20)
for z in (3.48,3.98):
    for x in (-.62,-.31,0,.31,.62):
        cylinder("Power pole | porcelain insulator",(x,0,z+.07),.065,.13,"porcelain",32,bevel=.015)
        torus("Power pole | insulator collar",(x,0,z+.05),.061,.009,"metal",major_segments=32,minor_segments=8)
for x in (-.62,-.31,0,.31,.62):
    curve("Power pole | overhead insulated wire",[(x,0,4.11),(x*.5,-1,3.91),(x*-.4,-2,3.89),(-x,-3,4.08)],.009,"plastic_dark",resolution=3)
curve("Power pole | stay wire",[(0,.07,.28),(.35,.08,2.1),(.60,.08,3.45)],.007,"metal",resolution=3)
finish_asset()

asset("Exterior | neighborhood", "neighbor_house_facade_module", "Neighbor house background facade",
      "A single reusable modest Indonesian home facade module with pale plaster, tile roof, timber door and jalousie window.")
box("Neighbor facade | wall",(0,0,1.30),(4.20,.24,2.60),"plaster_mint",.04)
box("Neighbor facade | foundation",(0,-.015,.13),(4.25,.32,.26),"concrete",.025)
box("Neighbor facade | front door",(-1.18,-.135,1.17),(.82,.08,2.12),"wood",.035)
for z in (.65,1.37,1.87):
    box("Neighbor facade | door panel",(-1.18,-.182,z),(.63,.012,.38),"wood_light",.022)
box("Neighbor facade | window frame",(.55,-.14,1.43),(1.22,.10,1.10),"wood",.035)
box("Neighbor facade | glazed opening",(.55,-.196,1.43),(1.03,.014,.91),"glass",.014)
for x in (.20,.38,.56,.74,.92):
    box("Neighbor facade | jalousie slat",(x,-.212,1.43),(.035,.028,.91),"wood_light",.014)
for z in (1.00,1.86): box("Neighbor facade | window rail",(.56,-.215,z),(1.12,.04,.055),"wood",.012)
# A pitched local clay roof profile represented as one module, not an assembled shot.
mesh_object("Neighbor facade | front roof tile surface",[(-2.22,-.02,2.48),(0,-.02,3.25),(2.22,-.02,2.48),(-2.22,.84,2.48),(0,.84,3.25),(2.22,.84,2.48)],
           [(0,1,4,3),(1,2,5,4)],"terracotta",smooth=False)
for x in (-1.82,-1.40,-.98,-.56,-.14,.28,.70,1.12,1.54,1.96):
    curve("Neighbor facade | roof tile rib",[(x,-.04,2.54),(x*.55,-.04,3.05),(x*.08,-.04,3.22),(x*.08,.84,3.22),(x*.55,.84,3.05),(x,.84,2.54)],.018,"red",resolution=2)
beam("Neighbor facade | eaves fascia",(-2.20,-.05,2.48),(2.20,-.05,2.48),.045,"wood",24)
box("Neighbor facade | small porch lamp",(-1.75,-.19,1.95),(.18,.08,.25),"gold",.025)
finish_asset()

asset("Exterior | neighborhood", "indonesian_warung_facade_module", "Small neighborhood warung facade",
      "Reusable shopfront module with raised counter opening, folding awning, steel grille and generic WARUNG fascia.")
box("Warung facade | wall",(0,0,1.35),(3.40,.24,2.70),"plaster",.04)
box("Warung facade | base plinth",(0,-.02,.14),(3.44,.30,.28),"concrete",.025)
box("Warung facade | shop opening",(0,-.135,1.55),(2.15,.06,1.48),"wood_dark",.028)
box("Warung facade | recess",(0,-.17,1.56),(1.98,.018,1.30),"plastic_dark",.015)
for x in (-1.03,1.03): box("Warung facade | window jamb",(x,-.205,1.52),(.08,.08,1.42),"wood",.02)
for z in (.86,2.18): box("Warung facade | opening rail",(0,-.205,z),(2.13,.08,.08),"wood",.02)
for x in (-.82,-.55,-.28,0,.28,.55,.82):
    beam("Warung facade | folding security grille",(x,-.25,.93),(x,-.25,2.13),.012,"metal",12)
box("Warung facade | counter shelf",(0,-.39,.82),(2.42,.45,.12),"wood_light",.03)
box("Warung facade | fascia frame",(0,-.13,2.48),(2.50,.13,.38),"wood",.028)
box("Warung facade | teal sign",(0,-.205,2.48),(2.36,.025,.27),"fabric_teal",.012)
text("Warung facade | shop sign","WARUNG",(0,-.223,2.48),.19,"fabric_cream")
box("Warung facade | striped awning",(0,-.51,2.20),(2.75,.69,.10),"fabric_coral",.025)
for i in range(9):
    x=-1.22+i*.305
    box("Warung facade | awning stripe",(x,-.51,2.26),(.15,.65,.008),"fabric_cream",.008)
finish_asset()

asset("Exterior | neighborhood", "small_motor_scooter_unbranded", "Small unbranded commuter scooter",
      "A complete domestic scooter with curved body panels, treaded tires, alloy hubs, seat, lights, mirrors, exhaust and stand.")
# Front wheel toward +X. Both wheels have realistic rubber sidewalls, hubs, spokes and tread.
for x,label in ((-.68,"rear"),(.67,"front")):
    torus(f"Scooter | {label} tire",(x,0,.32),.31,.075,"rubber",axis="Y",major_segments=64,minor_segments=20)
    cylinder(f"Scooter | {label} alloy rim",(x,0,.32),.24,.10,"metal",64,axis="Y",bevel=.012)
    cylinder(f"Scooter | {label} hub",(x,-.06,.32),.09,.08,"chrome",48,axis="Y",bevel=.012)
    for side in (-1,1):
        y=side*.066
        for i in range(12):
            a=math.tau*i/12
            beam(f"Scooter | {label} spoke",(x,y,.32),(x+math.cos(a)*.21,y,.32+math.sin(a)*.21),.005,"chrome",10)
    for i in range(20):
        a=math.tau*i/20
        beam(f"Scooter | {label} tire tread",(x+math.cos(a)*.371,-.055,.32+math.sin(a)*.371),(x+math.cos(a)*.371,.055,.32+math.sin(a)*.371),.006,"plastic_dark",8)
# Rounded chassis and side skirt.
sphere("Scooter | central engine casing",(-.10,.0,.50),(.54,.32,.28),"metal",48,26)
sphere("Scooter | lower body skirt",(.05,0,.59),(.72,.31,.24),"blue",48,28)
sphere("Scooter | front leg shield",(.48,0,.84),(.25,.26,.45),"blue",48,28)
box("Scooter | floorboard",(-.02,0,.42),(.58,.32,.10),"plastic_dark",.035)
sphere("Scooter | side cowling",(-.43,-.19,.64),(.34,.06,.20),"blue",40,22)
curve("Scooter | side body accent",[(-.65,-.235,.69),(-.42,-.245,.76),(-.18,-.24,.70)],.009,"fabric_cream",resolution=2)
# Seat, under-seat panel, rear grab rail and front steering.
sphere("Scooter | seat pan",(-.24,0,.92),(.49,.23,.105),"plastic_dark",48,24)
box("Scooter | seat seam",(-.24,-.225,.93),(.55,.012,.014),"fabric_cream",.005)
curve("Scooter | rear grab rail",[(-.68,0,.88),(-.52,0,1.03),(-.10,0,1.04),(.04,0,.96)],.025,"chrome",resolution=3)
beam("Scooter | front steering column",(.55,0,.79),(.67,0,1.28),.045,"metal",24)
beam("Scooter | handlebar",(.53,-.27,1.25),(.53,.27,1.25),.025,"metal",20)
for y in (-.32,.32):
    cylinder("Scooter | rubber grip",(.53,y,1.25),.035,.12,"rubber",32,axis="Y",bevel=.006)
    beam("Scooter | mirror stalk",(.53,y,1.28),(.58,y*1.15,1.57),.009,"metal",12)
    sphere("Scooter | mirror",(.58,y*1.15,1.59),(.10,.055,.075),"plastic_dark",32,18)
    box("Scooter | mirror glass",(.58,y*1.15-.04,1.59),(.14,.012,.09),"glass",.028)
# Lights, reflectors, exhaust and stands.
box("Scooter | headlight bezel",(.70,-.18,.98),(.12,.10,.17),"plastic_dark",.035)
sphere("Scooter | headlamp lens",(.73,-.235,.98),(.10,.035,.125),"porcelain",32,18)
for x in (-.76,-.66):
    box("Scooter | tail light",(x,-.22,.72),(.10,.025,.08),"red",.022)
beam("Scooter | muffler",(-.57,.22,.36),(-.12,.24,.41),.065,"metal",32)
box("Scooter | muffler heat shield",(-.37,.286,.42),(.32,.02,.07),"plastic_dark",.025)
beam("Scooter | side stand",(-.31,.15,.34),(-.48,.21,.07),.018,"metal",16)
beam("Scooter | center stand",(-.20,0,.34),(-.20,0,.055),.022,"metal",16)
box("Scooter | blank plate",(.80,-.06,.52),(.17,.018,.10),"label",.012)
text("Scooter | neutral plate","B 0000 XX",(.80,-.072,.52),.018,"plastic_dark")
finish_asset()


# ---------------------------------------------------------------------------
# Contact sheets, measurements, source export and validation evidence
# ---------------------------------------------------------------------------
def collection_bounds(collection):
    bpy.context.view_layer.update()
    points=[]
    for obj in collection.all_objects:
        if obj.type != "MESH":
            continue
        for corner in obj.bound_box:
            points.append(obj.matrix_world @ Vector(corner))
    if not points:
        return None
    lo=Vector((min(p.x for p in points),min(p.y for p in points),min(p.z for p in points)))
    hi=Vector((max(p.x for p in points),max(p.y for p in points),max(p.z for p in points)))
    return lo,hi


def add_preview_mesh(collection, name, verts, faces, material):
    data=bpy.data.meshes.new(name+" mesh")
    data.from_pydata(verts,[],faces);data.materials.append(material);data.update()
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj)
    return obj


def add_preview_text(collection, name, body, location, size, material):
    data=bpy.data.curves.new(name+" font","FONT")
    data.body=body;data.size=size;data.align_x="CENTER";data.align_y="CENTER"
    data.extrude=0
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj)
    obj.location=location;obj.rotation_euler=(math.pi/2,0,0);data.materials.append(material)
    return obj


def add_area_light(collection, name, location, energy, size, target):
    data=bpy.data.lights.new(name,"AREA");data.energy=energy;data.shape="DISK";data.size=size
    obj=bpy.data.objects.new(name,data);collection.objects.link(obj);obj.location=location
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
    return obj


def render_contact_sheet(group_name, collections, page_number, page_count):
    page_scene=bpy.data.scenes.new(f"CATALOG PREVIEW | {group_name} | {page_number:02d}")
    page_scene.render.engine="BLENDER_EEVEE"
    page_scene.render.resolution_x=2400;page_scene.render.resolution_y=2200;page_scene.render.resolution_percentage=70
    page_scene.render.image_settings.file_format="PNG"
    page_scene.view_settings.view_transform="AgX"
    page_scene.render.film_transparent=False
    page_collection=bpy.data.collections.new("Catalog preview stage")
    page_scene.collection.children.link(page_collection)
    world=bpy.data.worlds.new(f"Catalog world {group_name} {page_number}")
    world.use_nodes=True
    world.node_tree.nodes.get("Background").inputs["Color"].default_value=(.11,.13,.15,1)
    world.node_tree.nodes.get("Background").inputs["Strength"].default_value=.48
    page_scene.world=world
    card_mat=make_mat(f"Catalog card | {group_name} {page_number}",(.72,.74,.72),.72,texture=None)
    label_mat=make_mat(f"Catalog lettering | {group_name} {page_number}",(.045,.065,.07),.72,texture=None)
    cols=4;rows=5;cell_w=3.65;cell_h=2.23
    for index,collection in enumerate(collections):
        row=index//cols;col=index%cols
        cx=(col-(cols-1)/2)*cell_w
        base_z=(rows-1-row)*cell_h
        x0=cx-cell_w*.47;x1=cx+cell_w*.47;z0=base_z;z1=base_z+2.04;y=.68
        add_preview_mesh(page_collection,"Catalog background card",[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],card_mat)
        bounds=collection_bounds(collection)
        if bounds:
            lo,hi=bounds;size=hi-lo
            maximum=max(size.x,size.y,size.z,.01)
            factor=1.48/maximum
            inst=bpy.data.objects.new("Catalog instance | "+collection.name,None)
            inst.instance_type="COLLECTION";inst.instance_collection=collection
            inst.scale=(factor,factor,factor)
            inst.location=(cx-(lo.x+hi.x)*.5*factor,-(lo.y+hi.y)*.5*factor,base_z+.34-lo.z*factor)
            page_collection.objects.link(inst)
        record=next(r for r in ASSETS if r["asset_id"]==collection.name)
        label=record["name"]
        size=min(.112,2.95/(max(1,len(label))*.58))
        add_preview_text(page_collection,"Catalog label",label,(cx,-.18,base_z+.13),size,label_mat)
    camera_data=bpy.data.cameras.new("Catalog orthographic camera")
    camera_data.type="ORTHO";camera_data.ortho_scale=16.6
    camera=bpy.data.objects.new("Catalog orthographic camera",camera_data)
    center_z=(rows-1)*cell_h*.5+1.0
    camera.location=(0,-34,center_z+7.5)
    camera.rotation_euler=(Vector((0,0,center_z))-camera.location).to_track_quat("-Z","Y").to_euler()
    page_collection.objects.link(camera);page_scene.camera=camera
    add_area_light(page_collection,"Catalog key softbox",(-5,-8,center_z+7),1900,8,(0,0,center_z))
    add_area_light(page_collection,"Catalog fill softbox",(6,-4,center_z+3),1000,7,(0,0,center_z))
    add_area_light(page_collection,"Catalog rim softbox",(0,4,center_z+7),1400,8,(0,0,center_z))
    slug="".join(ch.lower() if ch.isalnum() else "-" for ch in group_name).strip("-")
    path=OUT/"contact-sheets"/f"{slug}-{page_number:02d}.png"
    path.parent.mkdir(parents=True,exist_ok=True)
    page_scene.render.filepath=str(path)
    bpy.ops.render.render(scene=page_scene.name,write_still=True)
    return str(path.relative_to(ROOT))


def export_asset_glb(collection, path):
    bpy.ops.object.select_all(action="DESELECT")
    selected=[]
    for obj in collection.all_objects:
        if obj.type in {"MESH","FONT","EMPTY"}:
            obj.hide_set(False)
            obj.select_set(True)
            selected.append(obj)
    if not selected:
        raise RuntimeError(f"No exportable objects in {collection.name}")
    bpy.context.view_layer.objects.active=next((o for o in selected if o.type=="EMPTY"),selected[0])
    path.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB",use_selection=True,
                              export_animations=False,export_cameras=False,export_lights=False)
    bpy.ops.object.select_all(action="DESELECT")


def checksum(path):
    import hashlib
    digest=hashlib.sha256()
    with open(path,"rb") as stream:
        for block in iter(lambda:stream.read(1024*1024),b""):
            digest.update(block)
    return digest.hexdigest()


# Record real dimensions/mesh counts, render one sheet per category page, and
# export independent GLBs so no unrelated assets share the same origin.
by_group={}
for record in ASSETS:
    collection=bpy.data.collections[record["asset_id"]]
    bounds=collection_bounds(collection)
    if not bounds:
        raise RuntimeError("Asset has no renderable geometry: "+collection.name)
    lo,hi=bounds;dimensions=hi-lo
    record["dimensions_m"]=[round(float(v),4) for v in dimensions]
    record["bounds_min_m"]=[round(float(v),4) for v in lo]
    record["bounds_max_m"]=[round(float(v),4) for v in hi]
    record["vertex_count"] = sum(len(o.data.vertices) for o in collection.all_objects if o.type=="MESH")
    record["material_names"] = sorted({m.name for o in collection.all_objects if o.type=="MESH" for m in o.data.materials if m})
    by_group.setdefault(record["group"],[]).append(collection)

for group_name,collections in by_group.items():
    for start in range(0,len(collections),20):
        page=(start//20)+1
        sheet=render_contact_sheet(group_name,collections[start:start+20],page,math.ceil(len(collections)/20))
        for record in ASSETS:
            if record["asset_id"] in {c.name for c in collections[start:start+20]}:
                record["contact_sheet"] = sheet

for record in ASSETS:
    collection=bpy.data.collections[record["asset_id"]]
    path=OUT/"glb"/(record["asset_id"]+".glb")
    export_asset_glb(collection,path)
    record["glb"]={"path":str(path.relative_to(ROOT)),"bytes":path.stat().st_size,"sha256":checksum(path)}
    record["compatibility"]="GLB import/export available; source collection retains metric units and an origin-centered floor pivot"
    record["validation_status"]="GENERATED_PENDING_REIMPORT_CHECK"

material_path=OUT/"ep002_procedural_materials.blend"
bpy.data.libraries.write(str(material_path),set(M.values()),fake_user=True,compress=True)
material_record={"path":str(material_path.relative_to(ROOT)),"bytes":material_path.stat().st_size,"sha256":checksum(material_path),
                 "materials":[{"name":m.name,"license":"Original procedural Blender shader"} for m in M.values()]}

# The source collections are kept as a proper appendable asset library. They
# intentionally share the origin so each collection can be appended alone.
# Hide the whole source tree in its empty catalog scene so nothing overlaps on
# opening; preview sheets and one-asset GLBs provide visible review/use paths.
try:
    ROOT_COLLECTION.hide_viewport=True
    ROOT_COLLECTION.hide_render=True
except Exception:
    pass

library_path=OUT/"ep002_modular_asset_library.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(library_path),compress=True)
report={
    "schema_version":"1.0",
    "project":"ACAKADUL SHORTS EP002 | full 3D asset library",
    "creation_method":"Native Blender mesh/curve modeling and procedural shader nodes; no generative image/video models.",
    "blender_version":bpy.app.version_string,
    "library_blend":{"path":str(library_path.relative_to(ROOT)),"bytes":library_path.stat().st_size,"sha256":checksum(library_path)},
    "material_library":material_record,
    "asset_count":len(ASSETS),
    "group_count":len(by_group),
    "assets":ASSETS,
}
report_path=OUT/"generated-asset-library-report.json"
report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"status":"CREATED","asset_count":len(ASSETS),"groups":{k:len(v) for k,v in by_group.items()},
                  "library":str(library_path),"report":str(report_path)},ensure_ascii=False,indent=2))
