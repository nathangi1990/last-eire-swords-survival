import pathlib,struct,json,copy,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
def read(p):
 b=p.read_bytes(); magic,v,n=struct.unpack_from('<4sII',b);assert magic==b'glTF' and v==2 and n==len(b)
 l,k=struct.unpack_from('<I4s',b,12);assert k==b'JSON'
 g=json.loads(b[20:20+l]);bl,bk=struct.unpack_from('<I4s',b,20+l);assert bk==b'BIN\0'
 return g,b[28+l:28+l+bl]
def pad(b,c=b'\0'):return b+c*((-len(b))%4)
src,sb=read(root/'assets/animations/quaternius/UAL1_Standard.glb')
manifest=json.loads((root/'assets/npcs/source-metadata/NPC_Assets_Part_02/npc-manifest.json').read_text())
out=[]
for m in manifest['models']:
 if not m['skins']:continue
 if not (root/m['path']).exists():continue
 g,b=read(root/m['path']);b=pad(b);offset=len(b)
 assert len(g['buffers'])==len(src['buffers'])==1
 joints={i for s in g['skins'] for i in s['joints']}
 names={}
 for i in joints:names.setdefault(g['nodes'][i].get('name'),[]).append(i)
 views={};acc={}
 def accessor(i):
  if i in acc:return acc[i]
  a=copy.deepcopy(src['accessors'][i]);assert 'sparse' not in a
  vi=a['bufferView']
  if vi not in views:
   v=copy.deepcopy(src['bufferViews'][vi]);v['byteOffset']=v.get('byteOffset',0)+offset;v['buffer']=0
   views[vi]=len(g['bufferViews']);g['bufferViews'].append(v)
  a['bufferView']=views[vi];acc[i]=len(g['accessors']);g['accessors'].append(a);return acc[i]
 clips=[]
 for a in src.get('animations',[]):
  mapping=[]
  for c in a['channels']:
   t=c['target'];n=src['nodes'][t['node']].get('name');ids=names.get(n,[])
   if len(ids)!=1 or t['path'] not in ('rotation','translation','scale'):break
   mapping.append(ids[0])
  if len(mapping)!=len(a['channels']):continue
  q=copy.deepcopy(a)
  for c,i in zip(q['channels'],mapping):c['target']['node']=i
  for s in q['samplers']:s['input']=accessor(s['input']);s['output']=accessor(s['output'])
  clips.append(q)
 if not clips:
  out.append({'id':m['id'],'status':'no exact channel mapping'});continue
 g['animations']=clips;b=pad(b+sb);g['buffers'][0]['byteLength']=len(b)
 j=pad(json.dumps(g,separators=(',',':')).encode(),b' ')
 data=struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b
 p=root/'assets/npcs/animated'/m['role']/(m['id']+'.glb');p.parent.mkdir(parents=True,exist_ok=True)
 if len(data)>=24000000:out.append({'id':m['id'],'status':'size limit exceeded'});continue
 p.write_bytes(data);out.append({'id':m['id'],'path':str(p.relative_to(root)),'clips':[a.get('name') for a in clips],'sha256':hashlib.sha256(data).hexdigest(),'license':m['license'],'author':m['author'],'source':m['source'],'animationSource':'assets/animations/quaternius/UAL1_Standard.glb','production_approved':False,'note':'Exact joint-name mapping; rest pose and visual tests pending'})
p=root/'assets/npcs/animated/manifest.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
