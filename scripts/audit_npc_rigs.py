import json,struct,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
manifest=json.loads((root/'assets/npcs/source-metadata/NPC_Assets_Part_02/npc-manifest.json').read_text())
report=[]
for m in manifest['models']:
 p=root/m['path']
 row={'id':m['id'],'path':m['path'],'source_license':m['license'],'available':p.is_file(),'triangles':m['triangles']}
 if p.is_file():
  with p.open('rb') as f:
   magic,version,total=struct.unpack('<4sII',f.read(12))
   length,kind=struct.unpack('<I4s',f.read(8))
   assert magic==b'glTF' and version==2 and kind==b'JSON' and total==p.stat().st_size
   g=json.loads(f.read(length))
  nodes=g.get('nodes',[])
  skins=g.get('skins',[])
  row.update(skins=len(skins),joints=[[nodes[i].get('name',str(i)) for i in s['joints']] for s in skins],clips=[a.get('name','unnamed') for a in g.get('animations',[])],extensions=g.get('extensionsRequired',[]))
  row['next_step']='rig and weight paint' if not skins else 'retarget and validate animation clips' if not row['clips'] else 'visual animation validation'
 else:row['next_step']='recover source and optimize locally'
 row['production_approved']=False
 report.append(row)
print(json.dumps(report,indent=2))
