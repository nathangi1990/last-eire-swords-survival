import pathlib,json,urllib.request,zipfile,tempfile,hashlib,io,gzip,math
from osgeo import gdal,osr
import numpy as np
gdal.UseExceptions()
root=pathlib.Path("assets/geodata")
inventory=json.loads((root/"lidar-inventory.json").read_text())
out=root/"terrain"
out.mkdir(exist_ok=True)
manifest={"version":1,"source":"GSI / OPW NASC","license":"CC BY 4.0","encoding":"gzip little-endian signed int16; metres = value / 100; -32768 missing","crs":"EPSG:4326","tiles":[]}
for tile in inventory["tiles"]:
    url=tile["url"]
    if not url.startswith("https://gsi.geodata.gov.ie/downloads/LiDAR/"): raise ValueError(url)
    with urllib.request.urlopen(url,timeout=90) as response:
        raw=response.read(250*1024*1024+1)
    if len(raw)>250*1024*1024 or hashlib.sha256(raw).hexdigest()!=tile["sha256"]: raise ValueError("Archive changed: "+url)
    with zipfile.ZipFile(io.BytesIO(raw)) as z, tempfile.TemporaryDirectory() as tmp:
        if sum(m.file_size for m in z.infolist())>1024**3: raise ValueError("Archive too large")
        paths={}
        for kind in ("DTM","DSM"):
            member=next(m for m in z.namelist() if m.upper().endswith("_"+kind+".TIF"))
            p=pathlib.Path(tmp)/(kind+".tif")
            p.write_bytes(z.read(member))
            paths[kind]=str(p)
        dtm=gdal.Warp("",paths["DTM"],format="MEM",dstSRS="EPSG:4326",xRes=0.000030,yRes=0.000018,resampleAlg="bilinear",dstNodata=-9999,outputType=gdal.GDT_Float32)
        gt=dtm.GetGeoTransform()
        w,h=dtm.RasterXSize,dtm.RasterYSize
        bounds=[gt[0],gt[3]+h*gt[5],gt[0]+w*gt[1],gt[3]]
        dsm=gdal.Warp("",paths["DSM"],format="MEM",dstSRS="EPSG:4326",outputBounds=bounds,width=w,height=h,resampleAlg="bilinear",dstNodata=-9999,outputType=gdal.GDT_Float32)
        ground=dtm.ReadAsArray()
        surface=dsm.ReadAsArray()
        valid=np.isfinite(ground)&(ground!=-9999)
        sv=valid&np.isfinite(surface)&(surface!=-9999)
        if not valid.any(): raise ValueError("Empty ground tile "+url)
        name=pathlib.Path(url).stem
        record={"id":name,"bounds":bounds,"transform":list(gt),"width":w,"height":h,"groundCoverage":float(valid.mean()),"surfaceCoverage":float(sv.mean()),"minMetres":float(ground[valid].min()),"maxMetres":float(ground[valid].max()),"source":url}
        for kind,arr,mask in [("ground",ground,valid),("aboveGround",np.maximum(0,surface-ground),sv)]:
            if np.any(np.abs(arr[mask])>327.67): raise ValueError("Elevation outside encoding range")
            data=np.full(arr.shape,-32768,dtype="<i2")
            data[mask]=np.rint(arr[mask]*100).astype("<i2")
            filename=name+"-"+kind+".bin.gz"
            blob=gzip.compress(data.tobytes(),compresslevel=9,mtime=0)
            (out/filename).write_bytes(blob)
            record[kind]={"file":filename,"bytes":len(blob),"sha256":hashlib.sha256(blob).hexdigest()}
        manifest["tiles"].append(record)
        print(name,w,h,record["groundCoverage"],flush=True)
if len(manifest["tiles"])!=len(inventory["tiles"]) or not manifest["tiles"]: raise ValueError("Incomplete terrain")
(out/"manifest.json").write_text(json.dumps(manifest,indent=2))
