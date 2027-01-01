import pathlib,json,subprocess,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
manifest=json.loads((root/'assets/npcs/source-metadata/NPC_Assets_Part_02/npc-manifest.json').read_text())
known={m['path']:m for m in manifest['models']}
registry=json.loads((root/'licenses/third-party-assets.json').read_text())
for item in registry.get('publisherChecks',[]):
 if item.get('localPath'):known[item['localPath']]=item
derivatives=root/'assets/npcs/animated/manifest.json'
if derivatives.exists():
 for item in json.loads(derivatives.read_text()):
  if item.get('path'):
   p=root/item['path']
   if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=item['sha256']:raise SystemExit('Derivative integrity mismatch: '+item['path'])
   known[item['path']]=item
ext={'.glb','.gltf','.fbx','.obj','.zip','.png','.jpg','.jpeg','.webp','.ogg','.mp3','.wav','.bin','.gz'}
rows=[]
for name in filter(None,subprocess.check_output(['git','ls-files','-z'],cwd=root).decode().split('\0')):
 p=root/name
 if not p.is_file() or p.suffix.lower() not in ext:continue
 m=known.get(name)
 rows.append({'path':name,'bytes':p.stat().st_size,'category':'/'.join(name.split('/')[:2]) if name.startswith('assets/') else 'legacy-root-or-other','status':'source metadata recorded' if m else 'provenance review required','source':m['source'] if m else None,'license':m['license'] if m else None})
print(json.dumps({'total':len(rows),'documented':sum(r['source'] is not None for r in rows),'assets':rows},indent=2))
