import pathlib,json,struct,re,hashlib
from retarget_bone_mapping import mapping as anatomical_mapping
root=pathlib.Path(__file__).resolve().parents[1]
def read(p):
 b=p.read_bytes();return json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
def skeleton(g):
 parents={c:i for i,n in enumerate(g['nodes']) for c in n.get('children',[])}
 joints={i for s in g.get('skins',[]) for i in s['joints']}
 return [{'index':i,'name':g['nodes'][i].get('name',''),'parent':parents.get(i),'rest':{k:g['nodes'][i][k] for k in ('translation','rotation','scale','matrix') if k in g['nodes'][i]}} for i in sorted(joints)]
def norm(n):
 n=n.split(':')[-1].lower()
 return re.sub('[^a-z0-9]','',n.removeprefix('mixamorig'))
source=skeleton(read(root/'assets/animations/quaternius/UAL1_Standard.glb'))
manifest=json.loads((root/'assets/npcs/source-metadata/NPC_Assets_Part_02/npc-manifest.json').read_text())
rows=[]
for m in manifest['models']:
 p=root/m['path']
 if not p.exists() or not m['skins']:continue
 target=skeleton(read(p));mapping=[]
 for j in source:
  candidates=[t for t in target if norm(t['name'])==norm(j['name'])]
  if len(candidates)==1:mapping.append({'source':j['index'],'target':candidates[0]['index'],'sourceName':j['name'],'targetName':candidates[0]['name']})
 rows.append({'id':m['id'],'sourceJoints':source,'targetJoints':target,'candidateMapping':mapping,'anatomicalMapping':anatomical_mapping(source,target),'approved':False,'note':'Normalized names are suggestions only; validate hierarchy, local axes and rest pose before retargeting.'})
print(json.dumps(rows,indent=2))
