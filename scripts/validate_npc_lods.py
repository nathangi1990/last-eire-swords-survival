import json,pathlib,struct,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
def read(p):
 b=p.read_bytes();magic,v,n=struct.unpack_from('<4sII',b);assert (magic,v,n)==(b'glTF',2,len(b))
 return json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
originals={m['id']:m for m in json.loads((root/'assets/npcs/source-metadata/NPC_Assets_Part_02/npc-manifest.json').read_text())['models']}
rows=json.loads((root/'assets/npcs/lod-review/manifest.json').read_text())
assert {(r['id'],r['target']) for r in rows}=={(i,t) for i in ('builder','0259') for t in (15000,5000,1500)}
source=read(root/'assets/npcs/animated/workers/builder.glb')
clips={a['name'] for a in source['animations']}
for r in rows:
 p=root/r['path'];g=read(p);o=originals[r['id']]
 assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
 assert all(r[k]==o[k] for k in ('license','author','source'))
 assert r['production_approved'] is False
 actual=sum((g['accessors'][p['indices']]['count'] if 'indices' in p else g['accessors'][p['attributes']['POSITION']]['count'])//3 for mesh in g['meshes'] for p in mesh['primitives'] if p.get('mode',4)==4)
 assert 0<actual<=r['target']*1.05
 assert 0<r['after']<=r['target']*1.05
 if r['id']=='builder':
  assert g.get('skins'), 'Builder skin lost'
  assert clips <= {a.get('name') for a in g.get('animations',[])}, 'Builder animation names lost'
 print(r['id'],r['target'],r['after'],'validated')
