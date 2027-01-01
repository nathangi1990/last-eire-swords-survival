import pathlib,struct,json,copy
root=pathlib.Path(__file__).resolve().parents[1]
def read(p):
 b=p.read_bytes(); magic,v,n=struct.unpack_from('<4sII',b); assert magic==b'glTF' and v==2 and n==len(b)
 l,k=struct.unpack_from('<I4s',b,12);assert k==b'JSON'
 g=json.loads(b[20:20+l]); pos=20+l
 bl,bk=struct.unpack_from('<I4s',b,pos);assert bk==b'BIN\0'
 return g,b[pos+8:pos+8+bl]
src,buf=read(root/'assets/animations/quaternius/UAL1_Standard.glb')
manifest=json.loads((root/'assets/npcs/source-metadata/NPC_Assets_Part_02/npc-manifest.json').read_text())
report=[]
for m in manifest['models']:
 p=root/m['path']
 if not p.exists() or not m['skins']:continue
 g,_=read(p)
 names={}
 for i,n in enumerate(g['nodes']):names.setdefault(n.get('name',''),[]).append(i)
 joints={i for s in g.get('skins',[]) for i in s['joints']}
 clips=[]
 for a in src.get('animations',[]):
  missing=[];matched=0
  for c in a['channels']:
   n=src['nodes'][c['target']['node']].get('name','')
   ids=[i for i in names.get(n,[]) if i in joints]
   if len(ids)==1:matched+=1
   else:missing.append(n)
  clips.append({'name':a.get('name'),'matched_channels':matched,'total_channels':len(a['channels']),'unmatched_nodes':sorted(set(missing))})
 report.append({'id':m['id'],'clips':clips,'note':'Name matching only; rest pose and deformation not validated'})
print(json.dumps({'source_clips':len(src.get('animations',[])),'models':report},indent=2))
