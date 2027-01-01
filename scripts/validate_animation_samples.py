import json,pathlib,struct,math,sys
root=pathlib.Path(__file__).resolve().parents[1]
rows=[]
manifest=json.loads((root/(sys.argv[1] if len(sys.argv)>1 else 'assets/npcs/animated/manifest.json')).read_text())
for m in manifest if isinstance(manifest,list) else [manifest]:
 if not m.get('path'):continue
 b=(root/m['path']).read_bytes()
 magic,version,size=struct.unpack_from('<4sII',b);assert (magic,version,size)==(b'glTF',2,len(b))
 n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);raw=b[28+n:]
 def values(i,width):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
  assert a['componentType']==5126 and 'sparse' not in a
  start=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',4*width)
  assert start+(a['count']-1)*stride+4*width<=v.get('byteOffset',0)+v['byteLength']<=len(raw)
  return [struct.unpack_from('<'+'f'*width,raw,start+k*stride) for k in range(a['count'])]
 for clip in g['animations']:
  for c in clip['channels']:
   s=clip['samplers'][c['sampler']];t=c['target'];assert t['node']<len(g['nodes'])
   times=[x[0] for x in values(s['input'],1)]
   assert all(math.isfinite(x) for x in times) and all(y>x for x,y in zip(times,times[1:]))
   width=4 if t['path']=='rotation' else 3
   samples=values(s['output'],width)
   assert len(samples)==len(times)*(3 if s.get('interpolation')=='CUBICSPLINE' else 1)
   assert all(math.isfinite(x) for q in samples for x in q)
   if width==4:
    for q in samples[1::3] if s.get('interpolation')=='CUBICSPLINE' else samples:
     assert abs(sum(x*x for x in q)-1)<.02, (m['id'],clip['name'],q)
 rows.append({'id':m['id'],'clips':len(g['animations']),'status':'numeric checks passed','visual_approved':False})
print(json.dumps(rows,indent=2))
