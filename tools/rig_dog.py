"""Experimental quadruped rig for a standing dog, facing -Y in Blender.
Run: blender -b --python-exit-code 1 -P tools/rig_dog.py -- input.glb output.glb
"""
import bpy, sys, math
from pathlib import Path
from mathutils import Vector
src,dst=map(Path,sys.argv[sys.argv.index('--')+1:])
assert src.resolve()!=dst.resolve() and not dst.exists()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert meshes and not any(o.type=='ARMATURE' for o in bpy.context.scene.objects)
pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)))
hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
d=hi-lo
assert min(d)>0 and d.y>d.x, 'Expected dog facing along Y'
def p(x,y,z):return lo+Vector((x*d.x,y*d.y,z*d.z))
bpy.ops.object.armature_add()
rig=bpy.context.object;rig.name='LiloPrototype'
bpy.ops.object.mode_set(mode='EDIT')
eb=rig.data.edit_bones
for b in list(eb):eb.remove(b)
def bone(n,a,b,parent=None):
 e=eb.new(n);e.head=p(*a);e.tail=p(*b)
 if parent:e.parent=eb[parent]
bone('Pelvis',(.5,.72,.55),(.5,.55,.58))
bone('Spine',(.5,.55,.58),(.5,.32,.62),'Pelvis')
bone('Neck',(.5,.32,.62),(.5,.20,.82),'Spine')
bone('Head',(.5,.20,.82),(.5,.06,.80),'Neck')
bone('Tail',(.5,.72,.55),(.5,.95,.76),'Pelvis')
for side,x in [('Left',.28),('Right',.72)]:
 for leg,y,parent in [('Front',.32,'Spine'),('Rear',.72,'Pelvis')]:
  n=side+leg
  bone(n+'Upper',(x,y,.58),(x,y,.30),parent)
  bone(n+'Lower',(x,y,.30),(x,y,.06),n+'Upper')
  bone(n+'Paw',(x,y,.06),(x,y-.08,.035),n+'Lower')
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:o.select_set(True)
rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for o in meshes:
 assert any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers),o.name
 assert all(any(g.weight>0 for g in v.groups) for v in o.data.vertices),'Unweighted vertices: '+o.name
for frame in (1,7,13,19,25):
 phase=(frame-1)*math.pi/12
 for side in ('Left','Right'):
  for leg in ('Front','Rear'):
   sign=1 if (side=='Left')==(leg=='Front') else -1
   b=rig.pose.bones[side+leg+'Upper'];b.rotation_mode='XYZ';b.rotation_euler.x=sign*.25*math.sin(phase);b.keyframe_insert(data_path='rotation_euler',frame=frame)
 b=rig.pose.bones['Tail'];b.rotation_mode='XYZ';b.rotation_euler.z=.15*math.sin(phase);b.keyframe_insert(data_path='rotation_euler',frame=frame)
rig.animation_data.action.name='PrototypeTrot'
bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=25
dst.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(dst),export_format='GLB',export_animations=True)
