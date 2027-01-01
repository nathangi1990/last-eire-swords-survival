import pathlib,json,sys
root=pathlib.Path(__file__).resolve().parents[1]
registry=json.loads((root/'licenses/third-party-assets.json').read_text())
blocked=set(registry['restricted'])
found=[str(p.relative_to(root)) for p in (root/'assets').rglob('*') if p.is_file() and p.name in blocked]
if found:sys.exit('Restricted assets found: '+', '.join(found))
assert (root/'THIRD_PARTY_NOTICES.md').is_file()
assert (root/registry['npcCredits']).is_file()
print(json.dumps({'restricted_paths_found':found,'pending_categories':registry['pendingCategories'],'status':'provisional; not legal clearance'},indent=2))
