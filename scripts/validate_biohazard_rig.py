import pathlib,json,hashlib,struct,math
root=pathlib.Path(__file__).resolve().parents[1]
p=root/'assets/npcs/rigged-review'
m=json.loads((p/'manifest.json').read_text())
o=next(x for x in json.loads((root/'assets/npcs/source-metadata/NPC_Assets_Part_02/npc-manifest.json').read_text())['models'] if x['id']==m['id'])
assert all(m[k]==o[k] for k in ('author','source','license'))
assert m['production_approved'] is False
b=(root/m['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==m['sha256']
magic,version,size=struct.unpack_from('<4sII',b);assert (magic,version,size)==(b'glTF',2,len(b))
n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);raw=b[28+n:]
def values(i,fmt):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];w=struct.calcsize('<'+fmt);start=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',w)
 assert start+(a['count']-1)*stride+w<=v.get('byteOffset',0)+v['byteLength']<=len(raw)
 return [struct.unpack_from('<'+fmt,raw,start+k*stride) for k in range(a['count'])]
for node in g['nodes']:
 if 'skin' not in node:continue
 skin=g['skins'][node['skin']]
 for prim in g['meshes'][node['mesh']]['primitives']:
  a=prim['attributes'];js=values(a['JOINTS_0'],'4H');ws=values(a['WEIGHTS_0'],'4f')
  assert len(js)==len(ws)==g['accessors'][a['POSITION']]['count']
  assert all(0<=j<len(skin['joints']) for q in js for j in q)
  assert all(all(math.isfinite(w) and w>=0 for w in q) and abs(sum(q)-1)<1e-5 for q in ws)
for clip in g['animations']:
 for c in clip['channels']:
  s=clip['samplers'][c['sampler']];t=values(s['input'],'f');q=values(s['output'],'4f')
  assert len(t)==len(q) and all(math.isfinite(x[0]) for x in t) and all(y[0]>x[0] for x,y in zip(t,t[1:]))
  assert all(abs(sum(x*x for x in v)-1)<1e-5 for v in q)
  assert c['target']['node']<len(g['nodes'])
assert [a['name'] for a in g['animations']]==m['clips']
print(json.dumps({'id':m['id'],'clips':len(g['animations']),'skin_weights':'passed','attribution':'passed','visual_approved':False},indent=2))
