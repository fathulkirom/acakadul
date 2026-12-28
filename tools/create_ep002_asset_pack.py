"""Create original, procedural EP002 3D assets with Blender primitives.
Run with: blender --background --python tools/create_ep002_asset_pack.py
Outputs remain in the ignored local-assets directory.
"""
import bpy, math, os, random
from mathutils import Matrix, Vector

ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
OUT=os.path.join(ROOT,"local-assets","created","EP002")
os.makedirs(OUT,exist_ok=True)
random.seed(20261228)
# Clear scene and data.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for block in list(bpy.data.collections):
    if block.name!='Collection': bpy.data.collections.remove(block)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=1.0
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1600; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.view_settings.view_transform='AgX'

# Warm Indonesian home palette, deliberately original and brand-free.
def mat(name,color,rough=.75,metal=0,trans=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    nt=m.node_tree; p=nt.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if trans:
        key='Transmission Weight' if 'Transmission Weight' in p.inputs else 'Transmission'
        p.inputs[key].default_value=trans
    # Fine procedural surface variation keeps materials readable at close range
    # without introducing generated images or undocumented external textures.
    tex=nt.nodes.new('ShaderNodeTexCoord'); noise=nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=42; noise.inputs['Detail'].default_value=3
    noise.inputs['Roughness'].default_value=.68; nt.links.new(tex.outputs['Generated'],noise.inputs['Vector'])
    ramp=nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=.2; ramp.color_ramp.elements[1].position=.8
    ramp.color_ramp.elements[0].color=tuple(v*.92 for v in color)+(1,)
    ramp.color_ramp.elements[1].color=tuple(min(1,v*1.04+.005) for v in color)+(1,)
    nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'],p.inputs['Base Color'])
    bump=nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.12 if rough>.5 else .06
    bump.inputs['Distance'].default_value=.012 if rough>.5 else .006
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height']); nt.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    return m
M={
 'wall':mat('Plaster | warm cream',(0.69,.58,.43)), 'wall_green':mat('Plaster | pale mint',(.45,.59,.48)),
 'cement':mat('Cement | warm gray',(.34,.34,.31)), 'tile':mat('Ceramic tile | ivory',(.73,.69,.60),.34),
 'wood':mat('Wood | teak',(.30,.135,.055)), 'wood_light':mat('Wood | worn honey',(.52,.31,.13)),
 'fabric':mat('Fabric | deep teal',(.055,.24,.24)), 'fabric_light':mat('Fabric | muted coral',(.63,.23,.16)),
 'skin':mat('Skin | warm medium brown',(.44,.245,.145),.7), 'skin2':mat('Skin | medium brown',(.56,.335,.21),.7),
 'hair':mat('Hair | dark brown',(.052,.028,.021)), 'black':mat('Rubber | charcoal',(.027,.035,.034)),
 'white':mat('Porcelain | warm white',(.85,.83,.75),.24), 'metal':mat('Brushed metal',(.37,.40,.39),.26,.72),
 'plastic':mat('Plastic | blue gray',(.15,.31,.34),.32), 'red':mat('Plastic | brick red',(.62,.09,.045),.38),
 'yellow':mat('Plastic | turmeric yellow',(.88,.53,.055),.4), 'green':mat('Leaf green',(.14,.31,.11),.85),
 'glass':mat('Glass | blue tint',(.27,.48,.5),.14,0,.35), 'cardboard':mat('Cardboard | kraft',(.53,.32,.16)),
 'cash':mat('Prop paper | pale green',(.40,.58,.38),.8), 'water':mat('Water | clear cyan',(.20,.50,.59),.12,0,.45),
 'screen':mat('Screen | dark glass',(.012,.025,.032),.14,.2), 'orange':mat('Snack pack | orange',(.89,.24,.045),.3),
 'soap_green':mat('Dish soap | vivid green PET',(.10,.42,.20),.28),
 'blue':mat('Clothing | courier blue',(.025,.20,.48)), 'white2':mat('Clothing | cream',(.83,.77,.63)),
 'pink':mat('Clothing | dusty rose',(.61,.26,.29)), 'silver':mat('Metal | muted silver',(.52,.54,.52),.22,.65),
}
# Collection helpers keep the file editable.
def coll(name,parent=None):
 c=bpy.data.collections.new(name); (parent or scene.collection).children.link(c); return c
def move(obj,c):
 for oc in list(obj.users_collection): oc.objects.unlink(obj)
 c.objects.link(obj); return obj
def box(c,n,loc,scale,ma,bev=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if ma: o.data.materials.append(M[ma] if isinstance(ma,str) else ma)
 if bev:
  mod=o.modifiers.new('soft handmade edges','BEVEL'); mod.width=bev; mod.segments=2
  o.modifiers.new('weighted corner normals','WEIGHTED_NORMAL')
 return move(o,c)
def cyl(c,n,loc,r,depth,ma,verts=24,axis='Z',bev=.01):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc); o=bpy.context.object; o.name=n
 if axis=='Y': o.rotation_euler[0]=math.pi/2
 if axis=='X': o.rotation_euler[1]=math.pi/2
 if ma: o.data.materials.append(M[ma] if isinstance(ma,str) else ma)
 if bev:
  mod=o.modifiers.new('rounded rim','BEVEL'); mod.width=bev; mod.segments=2
 return move(o,c)
def sphere(c,n,loc,scale,ma,seg=20,rings=12):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc); o=bpy.context.object; o.name=n; o.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if ma:o.data.materials.append(M[ma] if isinstance(ma,str) else ma)
 bpy.ops.object.shade_smooth(); return move(o,c)
def rod(c,n,a,b,r,ma,verts=12):
 a,b=Vector(a),Vector(b); d=b-a; o=cyl(c,n,(a+b)/2,r,d.length,ma,verts,bev=0); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o
def label(c,text,loc,size=.18,ma='black'):
 cu=bpy.data.curves.new('sign lettering','FONT'); cu.body=text; cu.size=size; cu.extrude=.001; o=bpy.data.objects.new(text,cu); c.objects.link(o); o.location=loc; cu.materials.append(M[ma]); return o

# Character library: segmented low-poly bodies with a usable humanoid control armature.
chars=coll('01 CHARACTERS | original four-person cast')
def character(name,x,shirt,pants,hair_style='short',apron=False,helmet=False):
 c=coll(name,chars); z=0
 # Armature bones at real human proportions. Each separate mesh segment gets a rigid bone weight.
 arm_data=bpy.data.armatures.new(name+' | humanoid armature'); arm=bpy.data.objects.new(name+' | RIG',arm_data); c.objects.link(arm); arm.location=(x,0,0); bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
 specs=[('root',(0,0,0),(0,0,.95),None),('spine',(0,0,.82),(0,0,1.45),'root'),('head',(0,0,1.42),(0,0,1.78),'spine'),('jaw',(0,-.02,1.60),(0,-.10,1.55),'head'),('brow.L',(-.06,-.18,1.70),(-.13,-.18,1.70),'head'),('brow.R',(.06,-.18,1.70),(.13,-.18,1.70),'head'),('upper_arm.L',(-.18,0,1.35),(-.48,0,1.05),'spine'),('forearm.L',(-.48,0,1.05),(-.52,-.02,.77),'upper_arm.L'),('hand.L',(-.52,-.02,.77),(-.52,-.02,.64),'forearm.L'),('upper_arm.R',(.18,0,1.35),(.48,0,1.05),'spine'),('forearm.R',(.48,0,1.05),(.52,-.02,.77),'upper_arm.R'),('hand.R',(.52,-.02,.77),(.52,-.02,.64),'forearm.R'),('thigh.L',(-.12,0,.87),(-.14,0,.48),'root'),('shin.L',(-.14,0,.48),(-.15,-.03,.12),'thigh.L'),('thigh.R',(.12,0,.87),(.14,0,.48),'root'),('shin.R',(.14,0,.48),(.15,-.03,.12),'thigh.R')]
 # Five articulated finger controls on each hand, including a thumb. The
 # geometry remains segmented so the small hero cast deforms predictably.
 for side,tag in [(-1,'L'),(1,'R')]:
  for fi in range(5):
   offset=(fi-2)*.042 if fi<4 else side*.135
   specs.append((f'finger.{tag}.{fi+1}',(side*.52+offset,-.09,.75),(side*.52+offset,-.10,.64),f'hand.{tag}'))
 bones={}
 for bn,h,t,par in specs:
  b=arm_data.edit_bones.new(bn); b.head=h; b.tail=t; bones[bn]=b
  if par: b.parent=bones[par]; b.use_connect=False
 bpy.ops.object.mode_set(mode='OBJECT'); arm.select_set(False)
 def bind(o,bone):
  group=o.vertex_groups.new(name=bone); group.add(list(range(len(o.data.vertices))),1.0,'REPLACE')
  modifier=o.modifiers.new('humanoid rigid skin','ARMATURE'); modifier.object=arm
  return o
 def part(n,loc,sc,ma,bone,shape='sphere'):
  if shape=='box': o=box(c,n,(x+loc[0],loc[1],loc[2]),sc,ma,.035)
  else:o=sphere(c,n,(x+loc[0],loc[1],loc[2]),sc,ma)
  return bind(o,bone)
 # Torso and neck/head
 part(name+' torso',(0,0,1.12),(.43,.26,.58),shirt,'spine','box')
 part(name+' neck',(0,0,1.47),(.13,.13,.16),'skin','head')
 part(name+' face',(0,-.015,1.62),(.24,.22,.29),'skin2','head')
 part(name+' hair cap',(0,.005,1.82),(.25,.23,.13),'hair','head')
 if hair_style=='long':
  part(name+' hair back',(0,.14,1.65),(.25,.12,.27),'hair','head')
  for dx in [-.19,.19]:part(name+' hair lock',(dx,-.03,1.56),(.07,.11,.27),'hair','head')
 elif hair_style=='curly':
  for i in range(9):
   a=2*math.pi*i/9; part(name+' curl',(math.cos(a)*.16,.02+math.sin(a)*.13,1.82),(.08,.08,.08),'hair','head')
 # eyes, brows, nose, smile. front faces -Y
 for dx in [-.085,.085]:
  bind(sphere(c,name+' eye white',(x+dx,-.211,1.665),(.034,.019,.028),'white'),'head')
  bind(sphere(c,name+' pupil',(x+dx,-.231,1.665),(.014,.010,.017),'black'),'head')
  bind(rod(c,name+' brow',(x+dx-.035,-.214,1.715),(x+dx+.035,-.214,1.715),.012,'hair',8),'brow.L' if dx<0 else 'brow.R')
 bind(rod(c,name+' nose',(x,-.229,1.62),(x,-.256,1.59),.018,'skin2',8),'head')
 bind(rod(c,name+' mouth',(x-.045,-.224,1.535),(x+.045,-.224,1.535),.008,'wood',8),'jaw')
 # limbs and hands
 for side in [-1,1]:
  tag='L' if side<0 else 'R'
  part(name+' upper arm '+tag,(side*.33,0,1.23),(.13,.14,.26),shirt,'upper_arm.'+tag)
  part(name+' elbow '+tag,(side*.48,0,1.04),(.115,.12,.12),'skin','forearm.'+tag)
  part(name+' forearm '+tag,(side*.5,-.01,.91),(.105,.11,.23),shirt,'forearm.'+tag)
  part(name+' hand '+tag,(side*.52,-.04,.75),(.105,.075,.09),'skin2','hand.'+tag)
  for f in range(5):
   xx=side*.52+((f-2)*.042 if f<4 else side*.135)
   bind(rod(c,name+' finger '+tag+' '+str(f+1),(x+xx,-.09,.73),(x+xx,-.10,.66),.013,'skin2',8),f'finger.{tag}.{f+1}')
  part(name+' thigh '+tag,(side*.13,0,.67),(.145,.16,.29),pants,'thigh.'+tag)
  part(name+' shin '+tag,(side*.145,-.015,.3),(.105,.12,.29),pants,'shin.'+tag)
  part(name+' sandal '+tag,(side*.15,-.08,.085),(.15,.25,.07),'black','shin.'+tag)
  bind(rod(c,name+' sandal strap',(x+side*.15-.075,-.12,.115),(x+side*.15+.075,-.12,.115),.024,'wood_light',8),'shin.'+tag)
 if apron:
  bind(box(c,name+' apron bib',(x, -.146,1.2),(.3,.04,.34),'wood',.015),'spine'); bind(box(c,name+' apron pocket',(x,-.173,1.1),(.16,.018,.09),'wood_light',.01),'spine')
  bind(box(c,name+' apron neck strap',(x,-.12,1.40),(.22,.035,.045),'wood',.012),'spine')
 # Small garment details make costume silhouettes read beyond flat color blocks.
 for dx in [-.17,.17]:
  bind(box(c,name+' shirt cuff',(x+dx,-.005,1.015),(.10,.15,.055),pants,.014),'forearm.'+('L' if dx<0 else 'R'))
 for bz in [1.26,1.16,1.06]:
  bind(sphere(c,name+' shirt button',(x,-.151,bz),(.018,.012,.018),'white',12,8),'spine')
 bind(box(c,name+' breast pocket',(x+.115,-.145,1.25),(.095,.025,.12),shirt,.012),'spine')
 if name.startswith('ISTRI'):
  bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.39,radius2=.23,depth=.52,location=(x,0,.65))
  skirt=move(bpy.context.object,c); skirt.name=name+' pleated skirt'; skirt.data.materials.append(M[shirt]); skirt.modifiers.new('soft skirt edge','BEVEL').width=.018
  bind(skirt,'root')
 if helmet:
  bind(sphere(c,name+' helmet shell',(x,0,1.88),(.28,.27,.18),'blue'),'head'); bind(box(c,name+' helmet visor',(x,-.22,1.82),(.31,.08,.045),'black',.015),'head')
 arm['cast_name']=name; arm['rig_note']='21-bone segmented character rig with articulated hands, brow and jaw pose controls; facial close-ups need shot-specific review.'
 # A single translation controller lets the cinematic timeline move the whole
 # cast member between the sofa, kitchen, parcel table and porch.
 root=bpy.data.objects.new(name+' | GLOBAL',None); root.empty_display_type='PLAIN_AXES'; root.empty_display_size=.35; c.objects.link(root)
 for ob in list(c.objects):
  if ob is root: continue
  world_matrix=ob.matrix_world.copy()
  if ob is arm:
   ob.parent=root; ob.matrix_parent_inverse=root.matrix_world.inverted()
  elif ob.type=='MESH' and any(mod.type=='ARMATURE' and mod.object==arm for mod in ob.modifiers):
   ob.parent=arm; ob.matrix_parent_inverse=arm.matrix_world.inverted()
  else:
   ob.parent=root; ob.matrix_parent_inverse=root.matrix_world.inverted()
  ob.matrix_world=world_matrix
 root['cast_name']=name; root['rig_object']=arm.name
 return c,arm,root
rigs=[]; cast_collections=[]
placements=[('SUAMI | brown house shirt',-.65,'wood_light','black','short',False,False,-.55),
            ('ISTRI | muted rose house dress',6.0,'pink','fabric','long',False,False,-.65),
            ('KURIR | blue delivery shirt',2.7,'blue','black','short',False,True,-3.65),
            ('PENJAGA WARUNG | teal shirt and apron',-7.0,'fabric','black','short',True,False,-1.05)]
for name,x,shirt,pants,hair,apron,helmet,y in placements:
 c,r,root=character(name,x,shirt,pants,hair,apron,helmet)
 root.location.y=y
 cast_collections.append(c); rigs.append(r)

# Reusable animation actions. Each action is authored against the common cast rig.
def action_clip(rig,label,frames,loop=False):
 action=bpy.data.actions.new(rig['cast_name']+' | '+label); action.use_fake_user=True
 rig.animation_data_create(); rig.animation_data.action=action
 for frame,pose in frames:
  scene.frame_set(frame)
  for bone_name,value in pose.items():
   pb=rig.pose.bones.get(bone_name)
   if not pb: continue
   if bone_name=='root.location':
    pb=rig.pose.bones['root']; pb.location=value; pb.keyframe_insert(data_path='location',frame=frame,group='root')
   else:
    pb.rotation_mode='XYZ'; pb.rotation_euler=value; pb.keyframe_insert(data_path='rotation_euler',frame=frame,group=bone_name)
 # Looping walk returns to its first pose; clip can be cyclically repeated by playback.
 return action

clip_defs={
 'Walk cycle':[(1,{'thigh.L':(.42,0,0),'thigh.R':(-.42,0,0),'upper_arm.L':(-.32,0,0),'upper_arm.R':(.32,0,0)}),(13,{'thigh.L':(-.42,0,0),'thigh.R':(.42,0,0),'upper_arm.L':(.32,0,0),'upper_arm.R':(-.32,0,0)}),(25,{'thigh.L':(.42,0,0),'thigh.R':(-.42,0,0),'upper_arm.L':(-.32,0,0),'upper_arm.R':(.32,0,0)})],
 'Sit down':[(1,{}),(12,{'spine':(.16,0,0),'thigh.L':(1.1,0,0),'thigh.R':(1.1,0,0),'shin.L':(-1.25,0,0),'shin.R':(-1.25,0,0)})],
 'Lie down':[(1,{}),(8,{'spine':(.25,0,0),'thigh.L':(.5,0,0),'thigh.R':(.5,0,0)}),(16,{'root':(0,1.48,0),'root.location':(0,0,-.03)})],
 'Stand up':[(1,{'root':(0,1.48,0),'root.location':(0,0,-.03),'spine':(.1,0,0)}),(8,{'spine':(.25,0,0),'thigh.L':(.5,0,0),'thigh.R':(.5,0,0)}),(16,{})],
 'Hold phone':[(1,{}),(8,{'upper_arm.R':(-.2,-.5,-.1),'forearm.R':(-.8,-.5,0),'hand.R':(0,0,0),'head':(.08,0,0)})],
 'Pick up and carry':[(1,{}),(8,{'spine':(.42,0,0),'thigh.L':(.22,0,0),'thigh.R':(.22,0,0)}),(18,{'spine':(-.08,0,0),'upper_arm.L':(-.7,0,.2),'upper_arm.R':(-.7,0,-.2),'forearm.L':(-.7,0,0),'forearm.R':(-.7,0,0)})],
 'Open door':[(1,{}),(10,{'upper_arm.R':(-.9,0,-.7),'forearm.R':(-.5,0,0),'spine':(-.08,0,0)})],
 'Handoff transaction':[(1,{}),(10,{'upper_arm.R':(-.45,0,-.85),'forearm.R':(-.2,0,0),'upper_arm.L':(-.45,0,.85),'forearm.L':(-.2,0,0)})],
 'Kitchen activity':[(1,{}),(8,{'upper_arm.R':(-.6,0,-.2),'forearm.R':(-.7,0,0),'upper_arm.L':(-.45,0,.3),'forearm.L':(-.3,0,0)}),(16,{'upper_arm.R':(-.35,0,-.4),'forearm.R':(-.3,0,0),'upper_arm.L':(-.6,0,.1),'forearm.L':(-.65,0,0)})],
 'Surprised expression':[(1,{}),(6,{'jaw':(-.35,0,0),'brow.L':(-.18,0,0),'brow.R':(-.18,0,0)})],
 'Worried expression':[(1,{}),(6,{'jaw':(.12,0,0),'brow.L':(.22,0,0),'brow.R':(-.22,0,0)})],
 'Secondary motion':[(1,{}),(6,{'head':(.04,0,.02),'spine':(-.03,0,0)}),(12,{'head':(-.03,0,-.02),'spine':(.03,0,0)}),(18,{})],
}
for rig in rigs:
 for clip_name,frames in clip_defs.items(): action_clip(rig,clip_name,frames,loop=(clip_name=='Walk cycle'))
for rig in rigs:
 rig.animation_data.action=None
 prefix=rig['cast_name']+' | '
 for action in [a for a in bpy.data.actions if a.name.startswith(prefix)]:
  track=rig.animation_data.nla_tracks.new(); track.name=action.name
  track.strips.new(action.name,int(action.frame_range[0]),action)

# Indonesian house shell: living room / kitchen / porch / storage corner in one editable modular set.
env=coll('02 ENVIRONMENT | Indonesian modest home and warung')
# foundations, tiled interior, porch and street
box(env,'house plinth',(1.8,0,.12),(9.2,6.4,.24),'cement')
box(env,'living room floor',(0.0,0,.27),(5.7,5.7,.08),'tile')
box(env,'kitchen floor',(5.55,0,.27),(3.25,5.7,.08),'cement')
box(env,'porch pad',(-3.75,-2.0,.22),(2.5,5.7,.16),'cement')
for i in range(3): box(env,'porch step '+str(i+1),(2.1,-3.05-i*.28,.13-i*.035),(.95,.28,.12),'cement')
box(env,'neighborhood road',(1,-5.3,.05),(18,4,.1),'cement')
# wall modules with door/window gaps built as pieces
for x in [-.95,2.75,5.5,8.75]:box(env,'warm plaster wall',(x,2.85,1.65),(.12,.16,2.9),'wall')
box(env,'back wall',(3.9,2.85,1.65),(9.7,.16,2.9),'wall')
for y in [-2.7,0.7]:box(env,'side wall',(8.75,y,1.65),(.16,4.0,2.9),'wall_green')
# door, window, ventilation, house roof
box(env,'front door slab',(2.1,-2.78,1.35),(.95,.12,2.2),'wood'); box(env,'door inset',(2.1,-2.85,1.4),(.68,.03,1.72),'wood_light')
cyl(env,'door knob',(2.45,-2.91,1.3),.045,.04,'metal',16,'Y')
for zhinge in [.55,1.95]:
 cyl(env,'metal door hinge',(1.62,-2.86,zhinge),.035,.20,'metal',12,'Y')
for y in [-2.6,-1.8,-1.0,-.2,.6,1.4,2.2]:
 box(env,'window grille',(4.15,y,1.82),(.06,.045,1.0),'wood_light'); box(env,'window sill',(4.15,y,1.3),(.1,.46,.08),'wood')
box(env,'window lintel',(4.15,-1.0,2.34),(.12,3.45,.08),'wood')
box(env,'roof left',(1.5,.1,3.15),(4.8,6.5,.16),'red'); box(env,'roof right',(6.1,.1,3.15),(4.8,6.5,.16),'red')
# store stall attached outside
box(env,'warung stall floor',(-7,-1.2,.18),(5.1,4.6,.22),'cement')
for loc in [(-9.4,0,1.5),(-4.6,0,1.5),(-9.4,-3.3,1.5),(-4.6,-3.3,1.5)]: box(env,'warung post',loc,(.13,.13,2.8),'wood')
box(env,'warung counter',(-7,-2.2,.9),(4.4,.85,1.15),'wood'); box(env,'warung counter top',(-7,-2.2,1.52),(4.6,.98,.09),'wood_light')
box(env,'warung awning',(-7,-1.6,2.92),(5.2,3.8,.14),'red')
label(env,'WARUNG HEMAT',(-8.8,-3.95,2.63),.31,'white')
# neighbor facade, gate/fence, drain, poles and cables
box(env,'neighbor house facade',(11.0,1.8,1.55),(3.8,.2,2.75),'wall_green'); box(env,'neighbor roof',(11,1.8,3.0),(4.2,1.2,.15),'red')
for xx in [-10,-9,-8,-7,-6,-5,-4,-3]:
 box(env,'fence slat',(xx,-4.2,.72),(.09,.12,1.35),'wood_light')
box(env,'fence rails',(-6.5,-4.2,.35),(7.2,.12,.1),'wood'); box(env,'fence rails',(-6.5,-4.2,1.0),(7.2,.12,.1),'wood')
box(env,'open drain',(2,-7.25,.05),(18,.42,.13),'black')
for x in [-10,10]:
 cyl(env,'electric pole',(x,-5.1,3.8),.10,7.6,'wood',12); rod(env,'street cable',(x,-5.1,7.0),(x+10,-5.1,7.0),.018,'black',8)
# interiors
furn=coll('03 FURNITURE | home, kitchen and cashier')
# living room
box(furn,'sofa base',(-.2,-.5,.55),(2.55,.95,.48),'fabric'); box(furn,'sofa back',(-.2,.0,1.0),(2.55,.25,.9),'fabric')
for x in [-1.0,-.2,.6]:box(furn,'sofa cushion',(x,-.47,.84),(.68,.68,.16),'fabric_light')
for x in [-1.1,.7]:box(furn,'sofa arm',(x,-.47,.83),(.22,1.0,.52),'fabric')
box(furn,'coffee table',(-.1,-1.9,.7),(1.65,.85,.12),'wood_light')
for x in [-.75,.55]:
 for y in [-2.2,-1.6]:rod(furn,'coffee table leg',(x,y,.2),(x,y,.68),.045,'wood')
box(furn,'TV stand',(2.2,-.35,.55),(1.5,.5,.65),'wood'); box(furn,'TV frame',(2.2,-.67,1.45),(1.42,.14,.9),'black'); box(furn,'TV screen',(2.2,-.75,1.45),(1.25,.025,.73),'screen')
box(furn,'rug',(-.15,-1.65,.34),(3.2,2.0,.025),'fabric_light')
box(furn,'storage shelf',(3.6,-.1,1.1),(.42,1.9,2.1),'wood');
for z in [.55,1.05,1.55]:box(furn,'shelf board',(3.55,-.1,z),(.55,1.9,.07),'wood_light')
# Kitchen run and equipment
box(furn,'kitchen counter',(6.5,-.9,.85),(3.4,.78,1.0),'wood'); box(furn,'countertop',(6.5,-.9,1.38),(3.5,.9,.08),'tile')
box(furn,'sink basin',(5.8,-.9,1.43),(.75,.55,.1),'metal'); rod(furn,'faucet',(5.8,-.58,1.45),(5.8,-.58,1.75),.035,'metal')
box(furn,'upper kitchen cabinet',(6.6,.3,2.25),(3.3,.55,.75),'wood_light')
for xx in [5.7,6.5,7.3]:box(furn,'cabinet door',(xx,-.005,2.25),(.72,.035,.66),'wood')
box(furn,'gas stove body',(7.7,-.8,1.48),(.72,.62,.18),'black')
for xx in [7.52,7.85]:cyl(furn,'burner',(xx,-.8,1.60),.12,.06,'metal',16)
# wall clock, fan, curtains, calendar, frame, outlets, lamp, doorbell
cyl(furn,'wall clock',(2.7,2.70,2.25),.28,.06,'white',32,'Y'); cyl(furn,'clock dark rim',(2.7,2.66,2.25),.30,.035,'wood',32,'Y')
rod(furn,'clock hand',(2.7,2.62,2.25),(2.7,2.62,2.43),.012,'black'); rod(furn,'clock hand',(2.7,2.61,2.25),(2.82,2.61,2.20),.012,'black')
box(furn,'calendar',(1.65,2.70,2.0),(.45,.04,.6),'white'); label(furn,'2026',(1.52,2.66,2.08),.12,'red')
box(furn,'photo frame',(1.0,2.70,1.95),(.52,.06,.45),'wood'); box(furn,'photo',(1.0,2.65,1.95),(.40,.02,.33),'pink')
box(furn,'wall outlet',(7.95,2.72,.65),(.20,.035,.18),'white'); box(furn,'switch',(8.2,2.72,1.1),(.15,.035,.22),'white')
cyl(furn,'fan pole',(1.3,-.4,1.6),.035,.9,'metal'); sphere(furn,'fan motor',(1.3,-.4,2.08),(.16,.13,.13),'metal')
for a in range(3):
 t=a*2*math.pi/3; rod(furn,'fan blade',(1.3,-.4,2.08),(1.3+math.cos(t)*.55,-.4+math.sin(t)*.55,2.08),.065,'plastic',10)
box(furn,'porch light',(2.2,-2.92,2.4),(.25,.13,.18),'yellow'); box(furn,'doorbell',(2.75,-2.91,1.15),(.12,.04,.18),'metal')
# story / kitchen / warung prop registry, each object has an identifiable model.
props=coll('04 STORY AND WARUNG PROPS')
def make_prop(name,c,loc,kind):
 x,y,z=loc
 if kind=='phone':
  box(c,name+' body',(x,y,z),(.16,.30,.025),'black',.025); box(c,name+' display',(x,y-.002,z+.016),(.135,.26,.009),'screen',.015); cyl(c,name+' camera',(x+.042,y-.010,z+.142),.009,.012,'metal',12)
 elif kind in ('box','parcel'):
  size=.34 if 'small' in name.lower() else .53 if 'medium' in name.lower() else .72
  box(c,name,(x,y,z+size/2),(size,size*.72,size),'cardboard',.018); box(c,name+' tape',(x,y,z+size+.006),(size*.13,size*.72,.012),'yellow',.003); box(c,name+' label',(x+size*.22,y-size*.36-.008,z+size*.6),(size*.34,.016,size*.22),'white',.004)
 elif kind=='bottle':
  cyl(c,name+' bottle',(x,y,z+.18),.12,.34,'plastic',20); cyl(c,name+' neck',(x,y,z+.39),.055,.09,'plastic',16); cyl(c,name+' cap',(x,y,z+.45),.06,.035,'yellow',16)
 elif kind=='dishsoap':
  box(c,name+' bottle body',(x,y,z+.125),(.19,.105,.23),'soap_green',.045)
  box(c,name+' shoulder',(x,y,z+.245),(.13,.095,.065),'soap_green',.025)
  cyl(c,name+' neck',(x,y,z+.29),.043,.055,'soap_green',20)
  cyl(c,name+' cap',(x,y,z+.325),.050,.035,'yellow',20)
  box(c,name+' front label',(x,y-.057,z+.125),(.145,.008,.105),'white',.012)
  label(c,'SABUN',(x-.052,y-.064,z+.137),.020,'blue')
  label(c,'CUCI PIRING',(x-.060,y-.064,z+.106),.010,'black')
  for text_ob in c.objects:
   if text_ob.name.startswith((name+' |','SABUN','CUCI PIRING')) and text_ob.type=='FONT':
    text_ob.rotation_euler[0]=math.pi/2
 elif kind in ('plate','bowl'):
  bpy.ops.mesh.primitive_torus_add(major_radius=.20 if kind=='plate' else .15,minor_radius=.025,major_segments=32,minor_segments=8,location=(x,y,z+.06)); move(bpy.context.object,c); bpy.context.object.name=name+' rim'; bpy.context.object.data.materials.append(M['white'])
  cyl(c,name+' base',(x,y,z+.025),.19 if kind=='plate' else .14,.035,'white',32)
 elif kind in ('cup','glass'):
  cyl(c,name+' body',(x,y,z+.15),.105,.30,'glass' if kind=='glass' else 'white',24)
 elif kind in ('pot','rice cooker'):
  cyl(c,name+' body',(x,y,z+.20),.24,.35,'metal' if kind=='pot' else 'white',24); cyl(c,name+' lid',(x,y,z+.40),.25,.05,'black',24); sphere(c,name+' knob',(x,y,z+.45),(.06,.06,.04),'black')
 elif kind=='pan':
  cyl(c,name+' pan',(x,y,z+.12),.23,.09,'metal'); rod(c,name+' handle',(x,y,z+.15),(x+.38,y,z+.16),.045,'black')
 elif kind=='utensil':
  rod(c,name+' handle',(x,y,z),(x,y,z+.3),.025,'metal'); sphere(c,name+' bowl',(x,y,z+.32),(.07,.045,.04),'metal')
 elif kind=='money':
  box(c,name+' banknote',(x,y,z+.015),(.38,.19,.012),'cash',.004)
  face='Rp20.000' if '20.000' in name else 'Rp2.000'
  label(c,face+' | PROP',(x-.16,y-.025,z+.026),.055,'black')
 elif kind=='tape':
  bpy.ops.mesh.primitive_torus_add(major_radius=.14,minor_radius=.045,major_segments=32,minor_segments=10,location=(x,y,z+.10)); move(bpy.context.object,c); bpy.context.object.name=name+' roll'; bpy.context.object.data.materials.append(M['yellow'])
  cyl(c,name+' cardboard core',(x,y,z+.10),.085,.10,'cardboard',24)
 elif kind=='label':
  box(c,name+' paper sticker',(x,y,z+.012),(.32,.20,.014),'white',.006)
  label(c,'PAKET',(x-.11,y-.025,z+.026),.045,'black')
 elif kind=='bubblewrap':
  box(c,name+' plastic sheet',(x,y,z+.015),(.42,.32,.018),'plastic',.01)
  for ix in range(5):
   for iy in range(4): sphere(c,name+' raised air bubble',(x-.16+ix*.08,y-.12+iy*.08,z+.032),(.027,.027,.018),'glass',12,8)
 elif kind=='bag':
  box(c,name+' bag body',(x,y,z+.16),(.30,.12,.32),'plastic',.06)
  rod(c,name+' handle L',(x-.11,y,z+.27),(x-.11,y,z+.43),.018,'plastic')
  rod(c,name+' handle R',(x+.11,y,z+.27),(x+.11,y,z+.43),.018,'plastic')
 elif kind=='separator':
  bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.18,radius2=.07,depth=.12,location=(x,y,z+.12)); move(bpy.context.object,c); bpy.context.object.name=name+' cup'; bpy.context.object.data.materials.append(M['yellow'])
  for i in range(7):
   a=2*math.pi*i/7; sphere(c,name+' drain hole',(x+math.cos(a)*.08,y+math.sin(a)*.08,z+.185),(.012,.012,.006),'black',8,6)
 elif kind=='helmet':
  sphere(c,name+' shell',(x,y,z+.18),(.26,.24,.18),'blue'); box(c,name+' brim',(x,y-.20,z+.11),(.36,.16,.05),'black',.025)
  for xx in [x-.20,x+.20]:box(c,name+' strap',(xx,y,z+.02),(.025,.025,.2),'black')
 elif kind=='scissors':
  for dx in [-.045,.045]:
   bpy.ops.mesh.primitive_torus_add(major_radius=.065,minor_radius=.012,major_segments=16,minor_segments=8,location=(x+dx,y,z+.04)); move(bpy.context.object,c); bpy.context.object.data.materials.append(M['red'])
  rod(c,name+' blade',(x,y,z+.04),(x+.23,y,z+.06),.012,'metal'); rod(c,name+' blade',(x,y,z+.04),(x+.23,y,z+.02),.012,'metal')
 elif kind=='sachet':
  box(c,name+' packet',(x,y,z+.12),(.16,.045,.24),'orange',.015); box(c,name+' band',(x,y-.026,z+.15),(.12,.009,.035),'yellow',.004)
 elif kind=='jar':
  cyl(c,name+' jar',(x,y,z+.18),.14,.34,'glass',20); cyl(c,name+' lid',(x,y,z+.37),.15,.05,'yellow',20)
 elif kind=='cylinder':
  cyl(c,name+' cylinder',(x,y,z+.31),.22,.58,'blue',24); cyl(c,name+' rim',(x,y,z+.61),.16,.05,'metal',20)
 elif kind=='hanger':
  rod(c,name+' hanger shoulder',(x-.2,y,z+.25),(x,y,z+.08),.018,'metal'); rod(c,name+' hanger shoulder',(x,y,z+.08),(x+.2,y,z+.25),.018,'metal'); rod(c,name+' hanger bar',(x-.2,y,z+.25),(x+.2,y,z+.25),.018,'metal'); rod(c,name+' hook',(x,y,z+.08),(x,y,z+.38),.016,'metal')
 elif kind=='brush':
  box(c,name+' grip',(x,y,z+.2),(.08,.08,.40),'wood_light'); box(c,name+' bristles',(x,y,z+.42),(.12,.12,.08),'black')
 elif kind=='sponge':
  box(c,name+' foam block',(x,y,z+.08),(.24,.15,.10),'yellow',.04)
  box(c,name+' scrub side',(x,y-.074,z+.08),(.22,.018,.08),'green',.01)
 elif kind=='cloth':
  box(c,name+' folded fabric',(x,y,z+.035),(.28,.22,.07),'fabric_light',.025)
  for i in range(4): rod(c,name+' stitched seam',(x-.105+i*.07,y-.105,z+.073),(x-.105+i*.07,y+.105,z+.073),.003,'white',6)
 elif kind=='cutting_board':
  box(c,name+' board',(x,y,z+.045),(.34,.25,.07),'wood_light',.045)
  bpy.ops.mesh.primitive_torus_add(major_radius=.027,minor_radius=.008,major_segments=16,minor_segments=8,location=(x+.125,y,z+.083)); move(bpy.context.object,c); bpy.context.object.name=name+' hanging hole'; bpy.context.object.data.materials.append(M['wood'])
 elif kind=='knife':
  box(c,name+' handle',(x-.11,y,z+.035),(.19,.055,.055),'wood',.018)
  blade=box(c,name+' steel blade',(x+.065,y,z+.04),(.22,.075,.018),'silver',.012); blade.rotation_euler[1]=-.12
 elif kind=='trashbin':
  cyl(c,name+' bin',(x,y,z+.22),.19,.42,'black',24); cyl(c,name+' rim',(x,y,z+.43),.205,.035,'metal',24)
  for a in range(8):
   t=a*math.tau/8; rod(c,name+' ventilation slot',(x+math.cos(t)*.191,y+math.sin(t)*.191,z+.12),(x+math.cos(t)*.191,y+math.sin(t)*.191,z+.28),.008,'silver',6)
 elif kind=='faucet':
  rod(c,name+' faucet stem',(x,y,z),(x,y,z+.25),.025,'silver'); rod(c,name+' faucet neck',(x,y,z+.25),(x,y-.14,z+.25),.025,'silver'); rod(c,name+' faucet spout',(x,y-.14,z+.25),(x,y-.14,z+.12),.025,'silver'); rod(c,name+' control lever',(x+.07,y,z+.1),(x+.07,y,z+.21),.012,'metal')
 elif kind=='sandal':
  for dx in [-.12,.12]:
   sphere(c,name+' sole',(x+dx,y,z+.045),(.105,.235,.035),'black',20,10)
   rod(c,name+' toe strap',(x+dx-.075,y-.03,z+.085),(x+dx,y+.07,z+.085),.016,'wood_light',8)
   rod(c,name+' toe strap',(x+dx,y+.07,z+.085),(x+dx+.075,y-.03,z+.085),.016,'wood_light',8)
 elif kind=='mat':
  box(c,name+' rubber base',(x,y,z+.025),(.36,.28,.05),'black',.025)
  for i in range(7): box(c,name+' raised rib',(x-.145+i*.048,y,z+.055),(.018,.24,.018),'wood_light',.005)
 elif kind=='hanger_tissue':
  box(c,name+' case',(x,y,z+.13),(.3,.20,.16),'plastic'); box(c,name+' lid',(x,y,z+.22),(.28,.18,.04),'white')
 elif kind=='motorcycle':
  for dx in [-.55,.55]:
   bpy.ops.mesh.primitive_torus_add(major_radius=.32,minor_radius=.07,major_segments=24,minor_segments=10,location=(x+dx,y,z+.35),rotation=(math.pi/2,0,0)); move(bpy.context.object,c); bpy.context.object.data.materials.append(M['black'])
  rod(c,name+' frame',(x-.55,y,z+.35),(x,y,z+.82),.065,'red'); rod(c,name+' frame',(x,y,z+.82),(x+.55,y,z+.35),.065,'red'); box(c,name+' seat',(x-.03,y,z+.87),(.78,.28,.13),'black'); sphere(c,name+' engine',(x,y,z+.5),(.28,.20,.25),'metal'); rod(c,name+' handlebar',(x+.45,y,z+.72),(x+.75,y,z+.86),.035,'metal')
 elif kind=='tree':
  cyl(c,name+' trunk',(x,y,z+.7),.13,1.4,'wood',12); sphere(c,name+' crown',(x,y,z+1.75),(.75,.7,.9),'green',16,10)
 elif kind=='plant':
  cyl(c,name+' pot',(x,y,z+.15),.22,.28,'red',20); sphere(c,name+' leaves',(x,y,z+.55),(.36,.32,.48),'green')
 elif kind=='cashbox':
  box(c,name+' box',(x,y,z+.18),(.42,.32,.30),'red'); box(c,name+' lid',(x,y,z+.35),(.44,.34,.06),'metal')
 else:
  box(c,name,(x,y,z+.12),(.25,.16,.24),'plastic')

# A clean studio catalog grid makes each custom prop easy to find and inspect.
rows={}
prop_specs=[
 ('Smartphone','phone'),('Botol sabun cuci piring','bottle'),('Kardus paket kecil','parcel'),('Kardus paket sedang','parcel'),('Kardus paket besar','parcel'),('Gantungan baju lipat','hanger'),('Tempat tisu tahan air','hanger_tissue'),('Sikat sela jendela','brush'),('Pemisah kuning telur','separator'),('Piring','plate'),('Spons','sponge'),('Mi instan','sachet'),('Panci','pot'),('Mangkuk','bowl'),('Sendok','utensil'),('Gelas','glass'),('Uang Rp20.000 properti','money'),('Uang Rp2.000 properti','money'),('Gunting','scissors'),('Lakban','tape'),('Label pengiriman','label'),('Bubble wrap','bubblewrap'),('Motor kurir','motorcycle'),('Helm kurir','helmet'),('Sandal','sandal'),('Remote TV','phone'),('Rice cooker','rice cooker'),('LPG','cylinder'),('Botol minyak','bottle'),('Wadah bumbu','jar'),('Lap dapur','cloth'),('Talenan','cutting_board'),('Pisau','knife'),('Tempat sampah','trashbin'),('Keset','mat'),('Snack sachet','sachet'),('Makanan ringan','sachet'),('Stoples','jar'),('Minuman botol','bottle'),('Galon air','cylinder'),('Kantong plastik','bag'),('Kotak uang','cashbox'),('Pot tanaman','plant'),('Pohon tropis','tree'),('Kemasan mi','sachet'),('Wajan','pan'),('Keran','faucet'),('Rangka gantungan lipat','hanger')]
for i,(nm,k) in enumerate(prop_specs):
 c=coll('PROP | '+nm,props); col=i%7; row=i//7; anchor=Vector((13+col*1.55,-1.0-row*1.55,.32)); before=set(bpy.data.objects)
 c['asset_name']=nm; c['asset_kind']=k; c['catalog_anchor']=list(anchor)
 make_prop(nm,c,anchor,k)
 # Scale a catalog prop as a single unit around its footpoint. The catalog is
 # an inspection library; story placement instances use authored scene scale.
 factor={'motorcycle':.55,'tree':.38,'plant':.78}.get(k,1.55)
 for o in set(bpy.data.objects)-before:
  o.location=anchor+(o.location-anchor)*factor; o.scale*=factor
 box(c,'display tile',(anchor.x,anchor.y,.08),(1.42,1.42,.10),'tile',.035)
 label(c,nm,(anchor.x-.66,anchor.y-.735,.14),.062,'black')

# Full-scale hero props placed in the actual house/warung set. The catalog
# remains separate; these are the story-specific working copies for close-ups.
story=coll('06 EP002 HERO PROPS | full-scale story staging',props)
story['episode']='EP002 | Suamiku Kalau Lagi Hemat'
make_prop('Dish soap | kitchen sink',story,(5.45,-.82,1.47),'dishsoap')
make_prop('Dish soap | return home hero',story,(3.22,-3.18,.98),'dishsoap')
make_prop('Rp2.000 | change returned',story,(2.18,-3.18,.98),'money')
phone_center=Vector((-.13,-.70,.92))
make_prop('Phone | sofa shopping',story,phone_center,'phone')
# Rotate this copy upright so the husband can read it while holding it. The
# catalog phone stays flat as a reusable prop variant.
turn=Matrix.Rotation(math.pi/2,4,'X')
for ob in [o for o in story.objects if o.name.startswith('Phone | sofa shopping')]:
 ob.location=phone_center+turn@(ob.location-phone_center); ob.rotation_euler[0]+=math.pi/2
# Brand-free shopping UI is modeled into the phone screen for close-up inserts.
phone_front_y=phone_center.y-.021
box(story,'phone UI | shopping top bar',(phone_center.x,phone_front_y,phone_center.z+.116),(.112,.004,.018),'white',.002)
box(story,'phone UI | shopping product tile',(phone_center.x,phone_front_y,phone_center.z+.065),(.112,.004,.070),'plastic',.004)
box(story,'phone UI | shopping price button',(phone_center.x,phone_front_y,phone_center.z+.002),(.094,.004,.018),'yellow',.004)
box(story,'phone UI | shopping shipping line',(phone_center.x,phone_front_y,phone_center.z-.058),(.096,.004,.012),'white',.002)
price=label(story,'20K',(phone_center.x-.025,phone_front_y-.004,phone_center.z-.004),.017,'black'); price.rotation_euler[0]=math.pi/2; price.name='phone UI | shopping price text'
ship=label(story,'ONGKIR 15K',(phone_center.x-.048,phone_front_y-.004,phone_center.z-.062),.009,'black'); ship.rotation_euler[0]=math.pi/2; ship.name='phone UI | shopping shipping text'
# A second generic screen state supports the later "forgot the soap" reveal.
box(story,'phone UI | history header',(phone_center.x,phone_front_y,phone_center.z+.115),(.112,.004,.022),'white',.002)
box(story,'phone UI | history row 1',(phone_center.x,phone_front_y,phone_center.z+.066),(.105,.004,.026),'plastic',.003)
box(story,'phone UI | history row 2',(phone_center.x,phone_front_y,phone_center.z+.025),(.105,.004,.026),'plastic',.003)
box(story,'phone UI | history row 3',(phone_center.x,phone_front_y,phone_center.z-.016),(.105,.004,.026),'plastic',.003)
box(story,'phone UI | history blank row',(phone_center.x,phone_front_y,phone_center.z-.061),(.105,.004,.034),'white',.003)
history_title=label(story,'RIWAYAT',(phone_center.x-.043,phone_front_y-.004,phone_center.z+.108),.011,'black'); history_title.rotation_euler[0]=math.pi/2; history_title.name='phone UI | history title'
history_item=label(story,'PAKET',(phone_center.x-.040,phone_front_y-.004,phone_center.z+.061),.010,'black'); history_item.rotation_euler[0]=math.pi/2; history_item.name='phone UI | history item'
history_item2=label(story,'HANGER',(phone_center.x-.040,phone_front_y-.004,phone_center.z+.020),.008,'black'); history_item2.rotation_euler[0]=math.pi/2; history_item2.name='phone UI | history item 2'
history_item3=label(story,'SIKAT',(phone_center.x-.040,phone_front_y-.004,phone_center.z-.021),.009,'black'); history_item3.rotation_euler[0]=math.pi/2; history_item3.name='phone UI | history item 3'
history_note=label(story,'SABUN?',(phone_center.x-.040,phone_front_y-.004,phone_center.z-.066),.010,'red'); history_note.rotation_euler[0]=math.pi/2; history_note.name='phone UI | history note'
phone_parent=bpy.data.objects.new('Phone | hand follow control',None); phone_parent.empty_display_type='CUBE'; phone_parent.empty_display_size=.04; story.objects.link(phone_parent); phone_parent.location=phone_center
bpy.context.view_layer.update()
phone_parts=[o for o in story.objects if o is not phone_parent and (o.name.startswith('Phone | sofa shopping') or o.name.startswith('phone UI |') or o.name in {'20K','ONGKIR 15K'})]
for ob in phone_parts:
 world_matrix=ob.matrix_world.copy(); ob.parent=phone_parent; ob.matrix_parent_inverse=phone_parent.matrix_world.inverted(); ob.matrix_world=world_matrix
for ob in phone_parts:
 if ob.name.startswith('phone UI | history'): ob.hide_render=True
phone_parent['attached_to']='SUAMI | hand.R via cinematic prop transform track'
phone_parent['prop']='brand-free shopping phone with generic price/shipping UI'
box(story,'Product display table top',(3.45,-1.7,.74),(.92,2.70,.10),'wood_light',.045)
for x in [3.12,3.78]:
 for y in [-2.82,-.58]: rod(story,'Product display table leg',(x,y,.30),(x,y,.69),.035,'wood')
make_prop('Folding hanger | product display',story,(3.45,-2.55,.80),'hanger')
make_prop('Waterproof tissue holder | product display',story,(3.45,-1.88,.80),'hanger_tissue')
make_prop('Window gap brush | product display',story,(3.45,-1.21,.80),'brush')
make_prop('Egg separator | final box reveal',story,(3.45,-.55,.80),'separator')
make_prop('Instant noodles | kitchen',story,(6.85,-1.35,1.48),'sachet')
make_prop('Cooking pot | kitchen',story,(7.15,-.75,1.48),'pot')
make_prop('Dirty plate | kitchen',story,(6.0,-1.55,1.48),'plate')
make_prop('Kitchen sponge | sink',story,(5.25,-1.2,1.48),'sponge')
make_prop('Parcel 1 small | porch delivery',story,(2.75,-3.05,.30),'parcel')
make_prop('Parcel 2 medium | porch delivery',story,(3.28,-3.05,.30),'parcel')
make_prop('Parcel 3 large | porch delivery',story,(3.95,-3.05,.30),'parcel')
make_prop('Parcel 4 medium | porch delivery',story,(3.28,-3.05,.88),'parcel')
make_prop('Rp20.000 | wife gives cash',story,(-7.45,-2.38,1.58),'money')
make_prop('Rp2.000 | shop change',story,(-6.55,-2.38,1.58),'money')
make_prop('Kitchen towel | table',story,(6.0,-1.1,1.48),'cloth')
make_prop('Rice cooker | kitchen counter',story,(6.1,-1.25,1.48),'rice cooker')
make_prop('LPG cylinder | kitchen corner',story,(8.1,.25,.30),'cylinder')
make_prop('Cooking oil bottle | kitchen counter',story,(6.7,-1.35,1.48),'bottle')
make_prop('Spice jar | kitchen counter',story,(7.0,-1.35,1.48),'jar')
make_prop('Cutting board | kitchen counter',story,(7.35,-1.35,1.48),'cutting_board')
make_prop('Kitchen knife | kitchen counter',story,(7.65,-1.35,1.48),'knife')
make_prop('Motorcycle | courier street',story,(5.0,-4.75,.12),'motorcycle')
make_prop('Potted plant | front porch',story,(1.35,-3.3,.24),'plant')
make_prop('Potted plant | kitchen window',story,(7.9,1.65,.27),'plant')
make_prop('Tropical street tree',story,(10.0,-4.25,.12),'tree')
for z in [.65,1.15,1.65,2.15]:
 box(story,'Storage rack shelf',(4.1,.55,z),(1.2,.45,.06),'wood_light',.025)
for x in [3.56,4.64]:
 rod(story,'Storage rack upright',(x,.55,.3),(x,.55,2.4),.035,'metal')
for y in [.36,.74]:
 rod(story,'Storage rack depth brace',(3.56,y,.3),(3.56,y,2.4),.022,'metal')
 rod(story,'Storage rack depth brace',(4.64,y,.3),(4.64,y,2.4),.022,'metal')
# The final visual gag stores the four unnecessary purchases on the new rack.
# Keep the product-table originals for the unboxing scenes and make separate
# editable display copies for the final setup.
for prefix, target_y, target_z in [
 ('Folding hanger | product display', .55, .61),
 ('Waterproof tissue holder | product display', .55, 1.15),
 ('Window gap brush | product display', .55, 1.65),
 ('Egg separator | final box reveal', .55, 2.15),
]:
 source = [o for o in list(story.objects) if o.name.startswith(prefix)]
 source_y = {'Folding hanger | product display': -2.55,
             'Waterproof tissue holder | product display': -1.88,
             'Window gap brush | product display': -1.21,
             'Egg separator | final box reveal': -.55}[prefix]
 dx, dy, dz = .65, target_y-source_y, target_z-.80
 label_name = prefix.split('|')[0].strip()
 for original in source:
  duplicate = original.copy()
  if original.data:
   duplicate.data = original.data.copy()
  story.objects.link(duplicate)
  duplicate.name = f'Rack contents | {label_name} | {original.name.rsplit(" ", 1)[-1]}'
  duplicate.location = original.location + Vector((dx, dy, dz))
  duplicate['story_role'] = 'final rack gag; duplicate of authored product prop'

# Shop shelf products and everyday small assets.
shop=coll('05 WARUNG STOCK AND SIGNS',props)
for i in range(12):
 x=-10+(i%4)*.65; z=1.72+(i//4)*.35
 make_prop('Generic unbranded snack '+str(i+1),shop,(x,-1.4,z),'sachet')
# Additional furniture and fixtures in the scene.
box(furn,'dish rack base',(7.1,-1.5,1.52),(.75,.32,.06),'metal')
for x in [6.8,7.0,7.2,7.4]: rod(furn,'dish rack prong',(x,-1.5,1.55),(x,-1.5,1.85),.012,'metal',8)
box(furn,'curtain panel',(4.15,-.97,2.0),(.12,.16,1.8),'fabric_light')
box(furn,'trash can',(8.0,-.1,.55),(.42,.42,.65),'black'); cyl(furn,'trash can lid',(8,-.1,.9),.23,.05,'metal')
# Wall-mounted porch lamp and outlet/wires.
rod(env,'porch wiring',(2.2,-2.94,2.48),(2.8,-2.94,2.48),.016,'black')
# Build named stylized world and lighting rig.
world=bpy.data.worlds.new('Indonesian humid daylight | procedural Nishita sky'); scene.world=world; world.use_nodes=True
bg=world.node_tree.nodes.get('Background'); sky=world.node_tree.nodes.new('ShaderNodeTexSky'); sky.sky_type='MULTIPLE_SCATTERING'; sky.sun_elevation=math.radians(38); sky.sun_rotation=math.radians(132); sky.air_density=1.2
world.node_tree.links.new(sky.outputs['Color'],bg.inputs['Color']); bg.inputs['Strength'].default_value=.10
# Export all 48 reusable NLA clips before muting the source tracks for a clean default pose.
glb=os.path.join(OUT,'acakadul_ep002_original_asset_pack.glb')
try:
 bpy.ops.export_scene.gltf(filepath=glb,export_format='GLB',export_apply=True,export_cameras=False,export_lights=False,export_animations=True,export_animation_mode='NLA_TRACKS',export_frame_range=False,export_force_sampling=True,export_optimize_animation_size=False,export_nla_strips=True)
 print('CREATED_GLB',glb)
except Exception as exc:
 print('GLB_EXPORT_BLOCKED',type(exc).__name__,str(exc))
for rig in rigs:
 for track in rig.animation_data.nla_tracks: track.mute=True
 # The saved starter scene opens in the neutral standing pose. Action clips are
 # retained as reusable NLA assets, but must not leak a stale pose into renders.
 for pb in rig.pose.bones:
  pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,0); pb.location=(0,0,0); pb.scale=(1,1,1)
scene.frame_set(1)
bpy.context.view_layer.update()
# Camera composition covers house and prop library; render preview stays a local artifact.
bpy.ops.object.camera_add(location=(5,-16,13)); cam=bpy.context.object; cam.name='Preview camera'; cam.rotation_euler=(Vector((4,-1,1.7))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=23; scene.camera=cam
for n,loc,power,size in [('Key',(-1,-8,12),620,9),('Fill',(10,2,9),420,8),('Rim',(-8,4,8),260,6)]:
 bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.name=n; l.data.energy=power; l.data.shape='DISK'; l.data.size=size; l.rotation_euler=(Vector((1,-.5,1))-l.location).to_track_quat('-Z','Y').to_euler()
# Three review views: full cutaway, cast lineup, and prop catalog.
def camera_at(name,loc,target,scale):
 bpy.ops.object.camera_add(location=loc); q=bpy.context.object; q.name=name; q.rotation_euler=(Vector(target)-q.location).to_track_quat('-Z','Y').to_euler(); q.data.type='ORTHO'; q.data.ortho_scale=scale; return q
def render_whitelist(groups):
 visible=set()
 for group in groups: visible.update(group.all_objects)
 for obj in scene.objects: obj.hide_render=(obj not in visible and obj.type not in {'CAMERA','LIGHT'})
scene.camera=cam; cam.data.ortho_scale=20.5; cam.location=(1,-15,11); cam.rotation_euler=(Vector((1,-.8,1.1))-cam.location).to_track_quat('-Z','Y').to_euler()
render_whitelist([env,furn,chars,props])
# Hide only roof planes for the cutaway review render.
for o in scene.objects:
 if o.name.startswith('roof '): o.hide_render=True
bpy.context.view_layer.update()
scene.render.filepath=os.path.join(OUT,'house-warung-cutaway.png'); bpy.ops.render.render(write_still=True)
# Character lineup. Temporarily place the four authored models on a studio line;
# restore hero-set positions immediately after the review render.
box(chars,'cast stage',(0,-.2,.015),(12.2,3.4,.08),'cement')
saved_locations={o.name:o.location.copy() for c in cast_collections for o in c.all_objects}
for c,target_x in zip(cast_collections,[-5.0,-1.7,1.7,5.0]):
 rig=next(o for o in c.objects if o.type=='ARMATURE')
 root=next(o for o in c.objects if o.type=='EMPTY' and o.get('cast_name'))
 dx=target_x-rig.matrix_world.translation.x; dy=-root.location.y
 root.location.x+=dx; root.location.y+=dy
# Isolate cast from the set dressing for a useful contact sheet.
render_whitelist([chars])
bpy.context.view_layer.update()
q=camera_at('Character review camera',(0,-9,3.0),(0,-.1,1.0),12.5); scene.camera=q; scene.render.filepath=os.path.join(OUT,'character-sheet.png'); bpy.ops.render.render(write_still=True)
for c in cast_collections:
 for o in c.all_objects:o.location=saved_locations[o.name]
# Prop catalog sheet.
# A top-down catalog grid keeps small props legible and shows all variants.
render_whitelist([props])
bpy.context.view_layer.update()
q2=camera_at('Prop review camera',(17.65,-5.65,18),(17.65,-5.65,0),11.6); scene.camera=q2; scene.render.resolution_x=1600; scene.render.resolution_y=1600; scene.render.filepath=os.path.join(OUT,'prop-contact-sheet.png'); bpy.ops.render.render(write_still=True)
for obj in scene.objects: obj.hide_render=False
scene.render.resolution_x=1600; scene.render.resolution_y=1000
# Save with the house cutaway as the opening review view.
scene.camera=cam; scene.render.filepath=os.path.join(OUT,'house-warung-cutaway.png')
blend=os.path.join(OUT,'acakadul_ep002_original_asset_pack.blend'); bpy.ops.wm.save_as_mainfile(filepath=blend)
print('CREATED_BLEND',blend)
print('CREATED_PREVIEW',scene.render.filepath)
print('OBJECTS',len(bpy.data.objects),'COLLECTIONS',len(bpy.data.collections))
