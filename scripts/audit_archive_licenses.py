import pathlib,zipfile,io,json,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
rows=[];budget=512*1024*1024
def inspect(z,path,depth=0):
 global budget
 for i in z.infolist():
  if i.is_dir():continue
  name=i.filename.lower();row={'archive':path,'member':i.filename,'bytes':i.file_size}
  if any(k in pathlib.PurePosixPath(name).name for k in ('license','licence','readme','credit','attribution','source')):
   if i.file_size<=65536:
    b=z.read(i);row['sha256']=hashlib.sha256(b).hexdigest();row['evidence']=b.decode('utf-8',errors='replace')[:12000]
   rows.append(row)
  elif name.endswith('.zip'):
   if depth<2 and i.file_size<=min(budget,100*1024*1024):
    budget-=i.file_size
    try:
     with zipfile.ZipFile(io.BytesIO(z.read(i))) as nested:inspect(nested,path+'!'+i.filename,depth+1)
    except zipfile.BadZipFile:rows.append({**row,'status':'invalid nested archive'})
   else:rows.append({**row,'status':'nested inspection limit reached'})
seen={}
for p in sorted(root.rglob('*.zip')):
 if '.git' in p.parts:continue
 digest=hashlib.sha256(p.read_bytes()).hexdigest()
 if digest in seen:
  rows.append({'archive':str(p.relative_to(root)),'status':'identical archive','same_as':seen[digest],'sha256':digest});continue
 seen[digest]=str(p.relative_to(root))
 try:
  with zipfile.ZipFile(p) as z:inspect(z,str(p.relative_to(root)))
 except zipfile.BadZipFile:rows.append({'archive':str(p.relative_to(root)),'status':'invalid archive'})
print(json.dumps({'evidence':rows,'note':'Archive documents are evidence candidates, not licence approval.'},indent=2))
