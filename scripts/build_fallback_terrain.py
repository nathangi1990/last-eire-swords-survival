import pathlib,json,gzip,hashlib,urllib.request,tempfile
import numpy as np
from osgeo import gdal
gdal.UseExceptions()
root=pathlib.Path("assets/geodata/terrain")
url="https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N53_00_W007_00_DEM/Copernicus_DSM_COG_10_N53_00_W007_00_DEM.tif"
bounds=[-6.30,53.39,-6.17,53.49]
with tempfile.TemporaryDirectory() as tmp:
    p=pathlib.Path(tmp)/"source.tif"
    with urllib.request.urlopen(url,timeout=120) as response,p.open("wb") as out:
        total=0
        while chunk:=response.read(1024*1024):
            total+=len(chunk)
            if total>250*1024*1024: raise ValueError("Source exceeds download limit")
            out.write(chunk)
    ds=gdal.Warp("",str(p),format="MEM",dstSRS="EPSG:4326",outputBounds=bounds,xRes=0.0004,yRes=0.00027,resampleAlg="bilinear",dstNodata=-9999,outputType=gdal.GDT_Float32)
    a=ds.ReadAsArray()
    valid=np.isfinite(a)&(a!=-9999)
    if not valid.all(): raise ValueError("Fallback contains missing data")
    if np.any(np.abs(a)>327.67): raise ValueError("Height out of range")
    blob=gzip.compress(np.rint(a*100).astype("<i2").tobytes(),mtime=0)
    filename="copernicus-fallback.bin.gz"
    (root/filename).write_bytes(blob)
    gt=ds.GetGeoTransform()
    w,h=ds.RasterXSize,ds.RasterYSize
    report={"source":url,"attribution":"Copernicus DEM GLO-30, European Union / ESA; modified by Last Eire","licenseReference":"https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM","type":"DSM, not bare-earth DTM","crs":"EPSG:4326","encoding":"gzip little-endian signed int16; metres = value / 100","width":w,"height":h,"transform":list(gt),"bounds":[gt[0],gt[3]+h*gt[5],gt[0]+w*gt[1],gt[3]],"file":filename,"sha256":hashlib.sha256(blob).hexdigest(),"minMetres":float(a.min()),"maxMetres":float(a.max()),"coverage":float(valid.mean())}
    (root/"fallback-manifest.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
