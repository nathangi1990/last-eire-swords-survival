import pathlib,json,sys,subprocess,zipfile,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
registry=json.loads((root/'licenses/third-party-assets.json').read_text())
blocked={x.lower() for x in registry['restricted']} | {'apocalyptic_survivor.glb','henry_-_mercenary_soldier_tomb_survivors.glb'}
paths=subprocess.check_output(['git','ls-files','-z'],cwd=root).decode().split('\0')
found=[];archives=0
for name in filter(None,paths):
 p=root/name
 if not p.is_file():continue
 if p.name.lower() in blocked:found.append(name)
 if p.suffix.lower()=='.zip':
  with zipfile.ZipFile(p) as z:
   archives+=1
   for entry in z.namelist():
    if pathlib.PurePosixPath(entry.replace('\\','/')).name.lower() in blocked:found.append(name+'::'+entry)
if found:sys.exit('Restricted assets found: '+', '.join(found))
assert (root/'THIRD_PARTY_NOTICES.md').is_file()
assert (root/registry['npcCredits']).is_file()
manifest=json.loads((root/'assets/npcs/source-metadata/NPC_Assets_Part_02/npc-manifest.json').read_text())
verified=[];missing=[]
for model in manifest['models']:
 p=root/model['path']
 if not p.exists():
  missing.append(model['id']);continue
 if hashlib.sha256(p.read_bytes()).hexdigest()!=model['sha256']:sys.exit('NPC source hash mismatch: '+model['id'])
 if not all(model.get(k) for k in ('author','source','license')):sys.exit('Missing attribution: '+model['id'])
 verified.append(model['id'])
derivatives=[]
dp=root/'assets/npcs/animated/manifest.json'
if dp.exists():
 originals={m['id']:m for m in manifest['models']}
 for d in json.loads(dp.read_text()):
  if not d.get('path'):continue
  original=originals[d['id']]
  p=root/d['path']
  assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==d['sha256'], 'Derivative hash mismatch'
  assert all(d.get(k)==original.get(k) for k in ('license','author','source')), 'Derivative attribution mismatch'
  assert d.get('production_approved') is False, 'Review candidate unexpectedly approved'
  derivatives.append(d['id'])
print(json.dumps({'derivative_attribution_verified':derivatives,'restricted_paths_found':found,'archives_checked':archives,'npc_hashes_verified':verified,'npc_not_extracted':missing,'pending_categories':registry['pendingCategories'],'status':'provisional; filename checks only, not legal clearance'},indent=2))
