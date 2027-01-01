"""Extract approved runtime packs and validate canonical registry paths.
Run from repository root: python scripts/prepare_runtime_assets.py
Use --extract to write approved models; default is read-only audit.
"""
import argparse, json, pathlib, re, zipfile, hashlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
NPC=ROOT/'assets/npcs'
def main():
 p=argparse.ArgumentParser();p.add_argument('--extract',action='store_true');args=p.parse_args()
 registry=(ROOT/'src/core/asset-registry.js').read_text()
 paths=re.findall(r'"(\./assets/[^"]+)"',registry)
 missing=[x for x in paths if not (ROOT/x).is_file()]
 for i in ('02','03','04'):
  x=f'assets/environment/vegetation/packs/shrub_{i}_1k.gltf.zip'
  if not (ROOT/x).is_file():missing.append(x)
 if missing:raise SystemExit('Missing registry paths: '+str(missing))
 inventory=[]
 packs=[(x,'npc') for x in sorted((NPC/'packs').glob('NPC_Assets_Part_*.zip'))]
 packs.append((ROOT/'assets/characters/zombies/packs/last-eire-animated-zombies.zip','zombie'))
 for pack,kind in packs:
  with zipfile.ZipFile(pack) as z:
   for item in z.infolist():
    path=pathlib.PurePosixPath(item.filename)
    if item.is_dir():continue
    if path.is_absolute() or '..' in path.parts or '\\' in item.filename:raise ValueError(item.filename)
    allowed=(kind=='npc' and path.parts[:2]==('assets','npcs') and path.suffix.lower()=='.glb') or (kind=='zombie' and path.parts[:3]==('assets','characters','zombies') and path.suffix.lower()=='.glb')
    if not allowed:continue
    if item.file_size>24_000_000:continue
    data=z.read(item)
    if data[:4]!=b'glTF':raise ValueError('Invalid GLB '+item.filename)
    dest=ROOT.joinpath(*path.parts)
    if dest.exists() and dest.read_bytes()!=data:raise ValueError('Conflicting destination '+str(dest))
    if args.extract:
     dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    inventory.append(dict(path=path.as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),source=pack.relative_to(ROOT).as_posix(),enabled=False))
   # Preserve NPC manifest and attribution as separate source metadata.
   if kind=='npc' and args.extract:
    for item in z.infolist():
     name=pathlib.PurePosixPath(item.filename).name
     if name not in ('LICENSES.md','Quaternius-License.txt','npc-manifest.json','README.md'):continue
     dest=NPC/'source-metadata'/pack.stem/name
     dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(item))
 if len(packs)!=4:raise SystemExit('Expected three NPC packs and one zombie pack')
 if args.extract:
  dest=ROOT/'assets/manifests/extracted-models.json';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(inventory,indent=2)+'\n')
 print(json.dumps({'registry_paths':len(paths)+3,'models':inventory},indent=2))
if __name__=='__main__':main()
