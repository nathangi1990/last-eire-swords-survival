import pathlib,json,sys,subprocess,zipfile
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
print(json.dumps({'restricted_paths_found':found,'archives_checked':archives,'pending_categories':registry['pendingCategories'],'status':'provisional; filename checks only, not legal clearance'},indent=2))
