import json,pathlib,struct
root=pathlib.Path(__file__).resolve().parents[1]
manifest=json.loads((root/'assets/npcs/source-metadata/NPC_Assets_Part_02/npc-manifest.json').read_text())
rows=[]
for m in manifest['models']:
 if m['skins']:continue
 p=root/m['path']
 if not p.exists():rows.append({'id':m['id'],'status':'missing source'});continue
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n])
 meshes=[]
 for mesh in g.get('meshes',[]):
  for prim in mesh['primitives']:
   a=g['accessors'][prim['attributes']['POSITION']]
   meshes.append({'vertices':a['count'],'bounds_min':a.get('min'),'bounds_max':a.get('max'),'mode':prim.get('mode',4),'morph_targets':len(prim.get('targets',[]))})
 rows.append({'id':m['id'],'primitives':meshes,'mesh_nodes':[{'name':x.get('name'),'mesh':x['mesh'],'matrix':x.get('matrix'),'translation':x.get('translation'),'rotation':x.get('rotation'),'scale':x.get('scale')} for x in g['nodes'] if 'mesh' in x],'production_approved':False})
print(json.dumps(rows,indent=2))
