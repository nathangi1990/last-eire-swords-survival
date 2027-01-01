import json,pathlib,struct,math,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
m=next(x for x in json.loads((root/'assets/npcs/source-metadata/NPC_Assets_Part_02/npc-manifest.json').read_text())['models'] if x['id']=='biohazard_survivor')
data=(root/m['path']).read_bytes();n=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+n]);b=bytearray(data[28+n:])
def add(vals,fmt,typ,component):
 while len(b)%4:b.append(0)
 start=len(b)
 for v in vals:b.extend(struct.pack('<'+fmt,*v))
 vi=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':len(b)-start})
 ai=len(g['accessors']);g['accessors'].append({'bufferView':vi,'componentType':component,'count':len(vals),'type':typ});return ai
node=next(x for x in g['nodes'] if 'mesh' in x);prim=g['meshes'][node['mesh']]['primitives'][0]
a=g['accessors'][prim['attributes']['POSITION']];v=g['bufferViews'][a['bufferView']];assert a['componentType']==5126
pts=[struct.unpack_from('<3f',b,v.get('byteOffset',0)+a.get('byteOffset',0)+i*v.get('byteStride',12)) for i in range(a['count'])]
# Mesh-local Z-up T-pose, experimental landmark estimates.
bones=[('pelvis',-1,(0,0,20)),('spine',0,(0,0,25)),('head',1,(0,0,35))]
for sign,side in [(1,'l'),(-1,'r')]:
 k=len(bones);bones.extend([('upperarm_'+side,1,(sign*5,0,31)),('lowerarm_'+side,k,(sign*12,0,31)),('hand_'+side,k+1,(sign*18,0,31)),('thigh_'+side,0,(sign*3,0,19)),('calf_'+side,k+3,(sign*3,0,10)),('foot_'+side,k+4,(sign*3,0,2))])
base=len(g['nodes']);ib=[]
for name,parent,p in bones:
 origin=bones[parent][2] if parent>=0 else (0,0,0)
 g['nodes'].append({'name':name,'translation':[x-y for x,y in zip(p,origin)]})
 ib.append((1,0,0,0,0,1,0,0,0,0,1,0,-p[0],-p[1],-p[2],1))
for i,(_,parent,_) in enumerate(bones):
 if parent>=0:g['nodes'][base+parent].setdefault('children',[]).append(base+i)
node.setdefault('children',[]).append(base)
js=[];ws=[]
for p in pts:
 ranked=sorted((sum((x-y)**2 for x,y in zip(p,q)),i) for i,(_,_,q) in enumerate(bones))[:4]
 weights=[1/max(d,1)**2 for d,i in ranked];total=sum(weights)
 js.append(tuple(i for d,i in ranked));ws.append(tuple(w/total for w in weights))
prim['attributes']['JOINTS_0']=add(js,'4H','VEC4',5123);prim['attributes']['WEIGHTS_0']=add(ws,'4f','VEC4',5126)
node['skin']=len(g.setdefault('skins',[]));g['skins'].append({'joints':list(range(base,base+len(bones))),'skeleton':base,'inverseBindMatrices':add(ib,'16f','MAT4',5126)})
# Procedural in-place review clips in mesh-local Z-up coordinates.
g['animations']=[]
for name,period,amplitude in [('Idle_Loop',3.0,.035),('Walk_Loop',1.1,.42),('Jog_Fwd_Loop',.7,.75)]:
 times=[(period*i/16,) for i in range(17)]
 ti=add(times,'f','SCALAR',5126);g['accessors'][ti].update(min=[0],max=[period])
 clip={'name':name,'channels':[],'samplers':[]}
 for k,(bone,parent,pivot) in enumerate(bones):
  if not bone.startswith(('upperarm','lowerarm','thigh','calf','spine')):continue
  phase=math.pi if bone.endswith('_r') else 0
  samples=[]
  for i in range(17):
   wave=math.sin(2*math.pi*i/16+phase)
   angle=amplitude*wave
   if bone.startswith('upperarm'):angle=-angle*.65
   if bone.startswith('lowerarm'):angle=abs(angle)*.35
   if bone.startswith('calf'):angle=abs(angle)*.7
   if bone=='spine':angle*=.12
   samples.append((math.sin(angle/2),0,0,math.cos(angle/2)))
  ai=add(samples,'4f','VEC4',5126)
  clip['channels'].append({'sampler':len(clip['samplers']),'target':{'node':base+k,'path':'rotation'}})
  clip['samplers'].append({'input':ti,'output':ai,'interpolation':'LINEAR'})
 g['animations'].append(clip)
while len(b)%4:b.append(0)
g['buffers'][0]['byteLength']=len(b);j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
out=struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b
p=root/'assets/npcs/rigged-review/biohazard_survivor.glb';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(out)
(p.parent/'manifest.json').write_text(json.dumps({'id':m['id'],'path':str(p.relative_to(root)),'sha256':hashlib.sha256(out).hexdigest(),'license':m['license'],'author':m['author'],'source':m['source'],'joints':len(bones),'clips':[a['name'] for a in g['animations']],'production_approved':False,'note':'Estimated landmarks and distance weights; visual review required'},indent=2))
