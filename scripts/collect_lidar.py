import json, pathlib, re, tempfile, urllib.request, urllib.parse, zipfile, subprocess, hashlib
root=pathlib.Path("assets/geodata")
root.mkdir(parents=True,exist_ok=True)
report=json.loads((root/"coverage.json").read_text())
urls=set()
for source in report["sources"]:
    for feature in source.get("features",[]):
        for value in feature.get("attributes",{}).values():
            if isinstance(value,str):
                for url in re.findall(r'https?://[^\s<>"\']+?\.zip(?:\?[^\s<>"\']*)?',value,re.I):
                    if urllib.parse.urlparse(url).hostname in ("gsi.geodata.gov.ie","www.gsi.ie","gsi.ie"):
                        urls.add(url)
results=[]
limit=250*1024*1024
for url in sorted(urls)[:20]:
    item={"url":url,"status":"error","license":"CC BY 4.0","rasters":[]}
    results.append(item)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            archive=pathlib.Path(tmp)/"tile.zip"
            req=urllib.request.Request(url,headers={"User-Agent":"Last-Eire-geodata/1.0"})
            digest=hashlib.sha256()
            with urllib.request.urlopen(req,timeout=90) as response, archive.open("wb") as out:
                size=0
                while chunk:=response.read(1024*1024):
                    size+=len(chunk)
                    if size>limit: raise ValueError("Archive exceeds free processing safety limit")
                    out.write(chunk);digest.update(chunk)
            item.update(bytes=size,sha256=digest.hexdigest())
            with zipfile.ZipFile(archive) as z:
                item["members"]=[{"name":m.filename,"bytes":m.file_size} for m in z.infolist()][:500]
                if sum(m.file_size for m in z.infolist())>1024**3: raise ValueError("Expanded archive exceeds 1 GiB")
                for m in z.infolist():
                    if pathlib.PurePosixPath(m.filename).suffix.lower() not in (".tif",".tiff",".asc",".img"): continue
                    target=pathlib.Path(tmp)/pathlib.PurePosixPath(m.filename).name
                    with z.open(m) as src,target.open("wb") as dst:
                        import shutil
                        shutil.copyfileobj(src,dst)
                    p=subprocess.run(["gdalinfo","-json",str(target)],capture_output=True,text=True,timeout=90)
                    if p.returncode:
                        item["rasters"].append({"name":m.filename,"error":p.stderr[-1000:]})
                    else:
                        info=json.loads(p.stdout)
                        item["rasters"].append({"name":m.filename,"size":info.get("size"),"crs":info.get("coordinateSystem"),"geoTransform":info.get("geoTransform"),"bands":[{"type":b.get("type"),"noDataValue":b.get("noDataValue")} for b in info.get("bands",[])]})
            item["status"]="inspected"
    except Exception as e: item["error"]=str(e)
    print(url,item["status"],item.get("error",""),flush=True)
    (root/"lidar-inventory.json").write_text(json.dumps({"tiles":results,"discovered":len(urls)},indent=2))
(root/"lidar-inventory.json").write_text(json.dumps({"tiles":results,"discovered":len(urls)},indent=2))
if not results or not all(i["status"]=="inspected" for i in results): raise SystemExit("Incomplete collection; inspect inventory")
