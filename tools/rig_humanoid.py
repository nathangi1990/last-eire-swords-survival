"""Experimental humanoid auto-rig. Run with blender -b -P tools/rig_humanoid.py -- input.glb output.glb.
Assumes upright, front-facing (-Y), approximately T-pose human mesh. Never overwrites input.
"""
import bpy, sys, math
from mathutils import Vector
from pathlib import Path
src,dst=map(Path,sys.argv[sys.argv.index('--')+1:])
assert src.resolve()!=dst.resolve() and not dst.exists()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert meshes and not any(o.type=='ARMATURE' for o in bpy.context.scene.objects)
points=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
lo=Vector(tuple(min(v[i] for v in points) for i in range(3)))
hi=Vector(tuple(max(v[i] for v in points) for i in range(3)))
h=hi.z-lo.z
assert h>0 and .5<(hi.x-lo.x)/h<1.4, 'Expected upright T-pose humanoid'
cx=(lo.x+hi.x)/2;cy=(lo.y+hi.y)/2
def p(x,z):return (cx+x*h,cy,lo.z+z*h)
bpy.ops.object.armature_add()
rig=bpy.context.object;rig.name='Humanoid'
bpy.ops.object.mode_set(mode='EDIT')
eb=rig.data.edit_bones
for b in list(eb):eb.remove(b)
def bone(n,a,b,parent=None):
 e=eb.new(n);e.head=p(*a);e.tail=p(*b)
 if parent:e.parent=eb[parent]
bone('Hips',(0,.48),(0,.57))
bone('Spine',(0,.57),(0,.69),'Hips')
bone('Chest',(0,.69),(0,.79),'Spine')
bone('Neck',(0,.79),(0,.86),'Chest')
bone('Head',(0,.86),(0,.99),'Neck')
for side,s in [('Left',1),('Right',-1)]:
 bone(side+'Shoulder',(0,.78),(s*.13,.78),'Chest')
 bone(side+'Arm',(s*.13,.78),(s*.29,.78),side+'Shoulder')
 bone(side+'ForeArm',(s*.29,.78),(s*.43,.78),side+'Arm')
 bone(side+'Hand',(s*.43,.78),(s*.49,.78),side+'ForeArm')
 bone(side+'UpLeg',(s*.085,.49),(s*.085,.27),'Hips')
 bone(side+'Leg',(s*.085,.27),(s*.085,.055),side+'UpLeg')
 bone(side+'Foot',(s*.085,.055),(s*.085,.015),side+'Leg')
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:o.select_set(True)
rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for o in meshes:
 assert any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers),o.name
 missing=[v for v in o.data.vertices if not any(g.weight>0 for g in v.groups)]
 print('Fallback weighting',o.name,len(missing),'of',len(o.data.vertices))
 def distance(p,b):
  a=rig.matrix_world@b.head_local;c=rig.matrix_world@b.tail_local;v=c-a
  return (p-a-v*max(0,min(1,(p-a).dot(v)/max(v.length_squared,1e-12)))).length_squared
 for v in missing:
  p=o.matrix_world@v.co
  nearest=sorted(rig.data.bones,key=lambda b:distance(p,b))[:2]
  weights=[1/max(distance(p,b),1e-8) for b in nearest]
  for b,w in zip(nearest,weights):
   group=o.vertex_groups.get(b.name) or o.vertex_groups.new(name=b.name)
   group.add([v.index],w/sum(weights),'REPLACE')
 assert all(any(g.weight>0 for g in v.groups) for v in o.data.vertices), 'Unweighted vertices: '+o.name
def clip(name,frames,pose):
 action=bpy.data.actions.new(name)
 rig.animation_data_create()
 rig.animation_data.action=action
 for frame in frames:
  for b in rig.pose.bones:
   b.rotation_mode='XYZ'
   b.rotation_euler=pose(b.name,(frame-1)/(frames[-1]-1))
   b.keyframe_insert(data_path='rotation_euler',frame=frame,group=b.name)
 rig.animation_data.action=None
 track=rig.animation_data.nla_tracks.new()
 track.name=name
 track.strips.new(name,1,action)
 track.mute=True
def gait(name,t,amp):
 sign=1 if name.startswith('Left') else -1
 wave=math.sin(t*2*math.pi)*sign
 return (amp*wave if name.endswith('UpLeg') else -.6*amp*wave if name.endswith('Arm') and not name.endswith('ForeArm') else 0,0,0)
clip('PrototypeWalk',[1,7,13,19,25],lambda n,t:gait(n,t,.3))
clip('PrototypeRun',[1,5,9,13,17],lambda n,t:gait(n,t,.6))
clip('PrototypeIdle',[1,16,31],lambda n,t:(.025*math.sin(t*2*math.pi) if n=='Chest' else 0,0,0))
for track in rig.animation_data.nla_tracks:track.mute=False
bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=31
dst.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(dst),export_format='GLB',export_animations=True)
