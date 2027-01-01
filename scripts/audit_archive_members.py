import pathlib,zipfile,io,json,hashlib,struct
root=pathlib.Path(__file__).resolve().parents[1]
rows=[];budget=512*1024*1024
def inspect(z,path,depth=0):
 global budget
 for m in z.infolist():
  if m.is_dir():continue
  ext=pathlib.PurePosixPath(m.filename).suffix.lower()
  if ext=='.zip' and depth<2 and m.file_size<=min(budget,100*1024*1024):
   budget-=m.file_size
   try:
    with zipfile.ZipFile(io.BytesIO(z.read(m))) as n:inspect(n,path+'!'+m.filename,depth+1)
   except zipfile.BadZipFile:pass
  if ext not in ('.glb','.gltf','.fbx','.obj','.ogg','.mp3','.wav'):continue
  r={'archive':path,'member':m.filename,'bytes':m.file_size,'status':'individual provenance pending'}
  if m.file_size<=min(budget,64*1024*1024):
   budget-=m.file_size;b=z.read(m);r['sha256']=hashlib.sha256(b).hexdigest()
   try:
    if ext=='.glb' and b[:4]==b'glTF':g=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
    elif ext=='.gltf':g=json.loads(b)
    else:g={}
    r['embeddedAsset']=g.get('asset',{})
   except (ValueError,struct.error):r['metadataError']=True
  rows.append(r)
for p in sorted((root/'assets').rglob('*.zip')):
 try:
  with zipfile.ZipFile(p) as z:inspect(z,str(p.relative_to(root)))
 except zipfile.BadZipFile:pass
from collections import Counter,defaultdict
by_hash=defaultdict(list)
for r in rows:
 if r.get('sha256'):by_hash[r['sha256']].append({'archive':r['archive'],'member':r['member'],'bytes':r['bytes']})
duplicates=[{'sha256':h,'entries':v,'redundantBytes':sum(x['bytes'] for x in v[1:])} for h,v in by_hash.items() if len(v)>1]
print(json.dumps({'countsByExtension':dict(Counter(pathlib.PurePosixPath(r['member']).suffix.lower() for r in rows)),'membersWithEmbeddedMetadata':sum(bool(r.get('embeddedAsset')) for r in rows),'membersWithChecksum':sum('sha256' in r for r in rows),'uniqueHashedMembers':len(by_hash),'duplicateGroups':duplicates,'potentialUncompressedDuplicateBytes':sum(x['redundantBytes'] for x in duplicates),'members':rows,'remainingReadBudget':budget,'note':'Embedded metadata is evidence only; no automatic licence approval.'},indent=2))
