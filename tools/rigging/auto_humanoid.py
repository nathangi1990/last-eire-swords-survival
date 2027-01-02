"""Experimental upright humanoid auto-rig. Run with Blender --background --python ... -- input.glb output.glb.
Assumes front faces -Y, upright Z, arms extended. Review weights before production."""
import bpy, sys, math
from mathutils import Vector
from pathlib import Path
src,dst=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
if not meshes or any(o.type=='ARMATURE' for o in bpy.context.scene.objects): raise ValueError('Expected unrigged mesh')
pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
lo=Vector(tuple(min(p[i] for p in pts) for i in range(3))); hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)))
h=hi.z-lo.z
if h<=0: raise ValueError('Invalid height')
cx=(lo.x+hi.x)/2; cy=(lo.y+hi.y)/2
def p(x,z): return (cx+x*h,cy,lo.z+z*h)
arm=bpy.data.armatures.new('Humanoid'); rig=bpy.data.objects.new('Humanoid',arm); bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
 e=arm.edit_bones.new(name);e.head=p(*a);e.tail=p(*b)
 if parent:e.parent=arm.edit_bones[parent]
bone('Hips',(0,.48),(0,.57))
bone('Spine',(0,.57),(0,.69),'Hips')
bone('Chest',(0,.69),(0,.80),'Spine')
bone('Neck',(0,.80),(0,.86),'Chest')
bone('Head',(0,.86),(0,.98),'Neck')
for side,s in [('Left',1),('Right',-1)]:
 bone(side+'Arm',(s*.09,.78),(s*.25,.76),'Chest')
 bone(side+'ForeArm',(s*.25,.76),(s*.39,.74),side+'Arm')
 bone(side+'Hand',(s*.39,.74),(s*.46,.74),side+'ForeArm')
 bone(side+'UpLeg',(s*.075,.49),(s*.085,.27),'Hips')
 bone(side+'Leg',(s*.085,.27),(s*.085,.06),side+'UpLeg')
 bone(side+'Foot',(s*.085,.06),(s*.085,.015),side+'Leg')
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:o.select_set(True)
rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for o in meshes:
 if any(not any(g.weight>0 for g in v.groups) for v in o.data.vertices): raise ValueError('Unweighted vertices: '+o.name)
# Prototype walk cycle, not a production-quality animation.
for frame,phase in [(1,0),(9,1),(17,0),(25,-1),(33,0)]:
 for side,s in [('Left',1),('Right',-1)]:
  for name,angle in [('UpLeg',.35),('Arm',-.25)]:
   b=rig.pose.bones[side+name];b.rotation_mode='XYZ';b.rotation_euler.x=s*phase*angle;b.keyframe_insert(data_path='rotation_euler',frame=frame)
rig.animation_data.action.name='WalkPrototype'
bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=33
Path(dst).parent.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_animations=True)
