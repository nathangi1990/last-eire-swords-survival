import pathlib,struct,json,copy,hashlib
from retarget_bone_mapping import mapping as anatomical_mapping
from retarget_rotations import corrected,rest_world,local_rotation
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
  sj=[{'index':i,'name':src['nodes'][i].get('name','')} for i in sorted({i for skin in src['skins'] for i in skin['joints']})]
  tj=[{'index':i,'name':g['nodes'][i].get('name','')} for i in sorted(joints)]
  aliases={x['source']:x['target'] for x in anatomical_mapping(sj,tj)}
  sw,tw=rest_world(src['nodes']),rest_world(g['nodes'])
  extra=bytearray()
  def rotation_accessor(ai,si,ti):
   a=src['accessors'][ai];v=src['bufferViews'][a['bufferView']]
   assert a['componentType']==5126 and a['type']=='VEC4' and 'sparse' not in a
   start=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',16)
   if 'matrix' in g['nodes'][ti]:raise ValueError('animated target matrix requires TRS conversion')
   sl=local_rotation(src['nodes'][si]);tl=local_rotation(g['nodes'][ti])
   raw=bytearray();prev=None
   for k in range(a['count']):
    q=corrected(struct.unpack_from('<4f',sb,start+k*stride),sl,tl,sw(si),tw(ti))
    if prev and sum(x*y for x,y in zip(prev,q))<0:q=tuple(-x for x in q)
    raw.extend(struct.pack('<4f',*q));prev=q
   vi=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':offset+len(sb)+len(extra),'byteLength':len(raw)})
   extra.extend(raw);idx=len(g['accessors']);g['accessors'].append({'bufferView':vi,'componentType':5126,'count':a['count'],'type':'VEC4'});return idx
  try:
   if len(aliases)<20:raise ValueError('insufficient anatomical mapping')
   for a in src['animations']:
    if a.get('name') not in ('Idle_Loop','Walk_Loop','Jog_Fwd_Loop','Sprint_Loop','Fixing_Kneeling','Idle_Talking_Loop','Pistol_Idle_Loop','Pistol_Shoot','Pistol_Reload','Punch_Jab','Punch_Cross','Hit_Chest','Death01'):continue
    q={'name':a['name'],'channels':[],'samplers':[]}
    for c in a['channels']:
     t=c['target'];si=t['node'];ti=aliases.get(si);sam=a['samplers'][c['sampler']]
     if ti is None or t['path']!='rotation' or sam.get('interpolation','LINEAR') not in ('LINEAR','STEP'):continue
     idx=rotation_accessor(sam['output'],si,ti)
     q['channels'].append({'sampler':len(q['samplers']),'target':{'node':ti,'path':'rotation'}})
     q['samplers'].append({'input':accessor(sam['input']),'output':idx,'interpolation':sam.get('interpolation','LINEAR')})
    if len(q['channels'])>=15:clips.append(q)
  except (ValueError,AssertionError,struct.error) as e:
   clips=[];print('Retarget skipped',m['id'],str(e))
  if clips:b=pad(b+sb+extra);offset=None
 if not clips:
  out.append({'id':m['id'],'status':'no exact channel mapping'});continue
 g['animations']=clips;b=pad(b+sb) if offset is not None else b;g['buffers'][0]['byteLength']=len(b)
 j=pad(json.dumps(g,separators=(',',':')).encode(),b' ')
 data=struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b
 p=root/'assets/npcs/animated'/m['role']/(m['id']+'.glb');p.parent.mkdir(parents=True,exist_ok=True)
 if len(data)>=24000000:out.append({'id':m['id'],'status':'size limit exceeded'});continue
 p.write_bytes(data);out.append({'id':m['id'],'path':str(p.relative_to(root)),'clips':[a.get('name') for a in clips],'sha256':hashlib.sha256(data).hexdigest(),'license':m['license'],'author':m['author'],'source':m['source'],'animationSource':'assets/animations/quaternius/UAL1_Standard.glb','production_approved':False,'note':'Exact or anatomical rotation-only mapping; visual tests pending; retargeted clips omit translation and scale'})
p=root/'assets/npcs/animated/manifest.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
