import bpy,json,pathlib,hashlib,os
root=pathlib.Path.cwd()
models=json.loads((root/'assets/npcs/source-metadata/NPC_Assets_Part_02/npc-manifest.json').read_text())['models']
out=root/'assets/npcs/lod-review';out.mkdir(parents=True,exist_ok=True)
rows=[]
def triangles(meshes):
 return sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in meshes)
for m in models:
 if m['id'] not in os.environ.get('NPC_LOD_IDS','builder,0259').split(','):continue
 animated=root/'assets/npcs/animated/manifest.json'
 candidates=json.loads(animated.read_text()) if animated.exists() else []
 source=root/next((x['path'] for x in candidates if x['id']==m['id'] and x.get('path')),m['path'])
 for target in (15000,5000,1500):
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.ops.import_scene.gltf(filepath=str(source))
  meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
  before=triangles(meshes)
  for o in meshes:
   bpy.context.view_layer.objects.active=o
   mod=o.modifiers.new('Review simplification','DECIMATE');mod.ratio=min(1,target/max(before,1))
   bpy.ops.object.modifier_apply(modifier=mod.name)
  after=triangles(meshes)
  p=out/f"{m['id']}-{target}.glb"
  bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',export_animations=True,export_skins=True)
  rows.append({'id':m['id'],'path':str(p.relative_to(root)),'target':target,'before':before,'after':after,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'license':m['license'],'author':m['author'],'source':m['source'],'production_approved':False,'note':'Blender decimation; skin, animation and visual review pending'})
(out/'manifest.json').write_text(json.dumps(rows,indent=2))
print(json.dumps(rows,indent=2))
