import bpy,math,json,pathlib,hashlib
from mathutils import Vector
root=pathlib.Path.cwd()
rows=json.loads((root/'assets/npcs/lod-review/manifest.json').read_text())
out=root/'assets/npcs/rigged-lod-review';out.mkdir(parents=True,exist_ok=True)
results=[]
for r in rows:
 if r['id']=='builder' or r['target']!=15000:continue
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(root/r['path']))
 meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
 pts=[o.matrix_world@v.co for o in meshes for v in o.data.vertices]
 lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
 h=hi.z-lo.z;assert h>0
 cx=(lo.x+hi.x)/2;cy=(lo.y+hi.y)/2
 def p(x,z):return (cx+x*h,cy,lo.z+z*h)
 arm=bpy.data.armatures.new('Review skeleton');rig=bpy.data.objects.new('Review rig',arm);bpy.context.collection.objects.link(rig)
 bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 def bone(n,a,b,parent=None):
  q=arm.edit_bones.new(n);q.head=p(*a);q.tail=p(*b)
  if parent:q.parent=arm.edit_bones[parent]
 bone('pelvis',(0,.48),(0,.57));bone('spine',(0,.57),(0,.77),'pelvis');bone('head',(0,.77),(0,.97),'spine')
 for sign,side in [(1,'L'),(-1,'R')]:
  bone('upperarm.'+side,(sign*.10,.75),(sign*.19,.61),'spine')
  bone('forearm.'+side,(sign*.19,.61),(sign*.22,.47),'upperarm.'+side)
  bone('thigh.'+side,(sign*.07,.49),(sign*.07,.27),'pelvis')
  bone('shin.'+side,(sign*.07,.27),(sign*.07,.05),'thigh.'+side)
 bpy.ops.object.mode_set(mode='OBJECT')
 for o in meshes:
  world=o.matrix_world.copy();o.parent=rig;o.matrix_world=world
  mod=o.modifiers.new('Review skin','ARMATURE');mod.object=rig
  groups=[o.vertex_groups.new(name=b.name) for b in arm.bones]
  for v in o.data.vertices:
   pos=o.matrix_world@v.co
   ds=[]
   for i,b in enumerate(arm.bones):
    a=b.head_local;d=b.tail_local-a;t=max(0,min(1,(pos-a).dot(d)/d.length_squared))
    ds.append(((pos-a-t*d).length_squared,i))
   nearest=sorted(ds)[:4];w=[1/max(d,h*h*.0001)**2 for d,i in nearest];total=sum(w)
   for (_,i),value in zip(nearest,w):groups[i].add([v.index],value/total,'REPLACE')
 for name,frames,amp in [('Idle_Loop',72,.025),('Walk_Loop',28,.35),('Jog_Fwd_Loop',18,.6)]:
  action=bpy.data.actions.new(name);rig.animation_data_create();rig.animation_data.action=action
  for frame in range(1,frames+2, max(1,frames//12)):
   for b in rig.pose.bones:
    phase=math.pi if b.name.endswith('.R') else 0
    a=amp*math.sin(2*math.pi*(frame-1)/frames+phase)
    b.rotation_mode='XYZ';b.rotation_euler=(a if b.name.startswith(('thigh','upperarm')) else a*.2,0,0)
    b.keyframe_insert(data_path='rotation_euler',frame=frame,group=b.name)
  track=rig.animation_data.nla_tracks.new();track.name=name;track.strips.new(name,1,action);track.mute=True;rig.animation_data.action=None
 for track in rig.animation_data.nla_tracks:track.mute=False
 pth=out/(r['id']+'.glb')
 bpy.ops.export_scene.gltf(filepath=str(pth),export_format='GLB',export_animations=True,export_skins=True,export_animation_mode='NLA_TRACKS')
 results.append({**r,'path':str(pth.relative_to(root)),'sha256':hashlib.sha256(pth.read_bytes()).hexdigest(),'production_approved':False,'note':'Estimated A-pose skeleton and procedural clips; visual approval required'})
(out/'manifest.json').write_text(json.dumps(results,indent=2))
