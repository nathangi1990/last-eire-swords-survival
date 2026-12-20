import json,pathlib,urllib.request,urllib.parse,math
root=pathlib.Path("assets/geodata")
manifest=json.loads((root/"terrain/manifest.json").read_text())
areas={"town":(53.4597,-6.2181,.024),"ridge":(53.445,-6.237,.009),"rivervalley":(53.4535,-6.2365,.0055),"boroimhe":(53.4455,-6.2355,.0055),"airside":(53.4455,-6.217,.006),"manor":(53.4618,-6.245,.0045),"brackenstown":(53.458,-6.239,.006),"applewood":(53.4705,-6.232,.006),"centre":(53.4575,-6.219,.006),"airport":(53.425,-6.25,.023)}
import gzip,array,sys
tiles=[]
for t in manifest["tiles"]:
    a=array.array("h")
    a.frombytes(gzip.decompress((root/"terrain"/t["ground"]["file"]).read_bytes()))
    if sys.byteorder!="little": a.byteswap()
    if len(a)!=t["width"]*t["height"]: raise ValueError("Invalid tile size")
    tiles.append((t,a))
def covered(lat,lon):
    for t,a in tiles:
        west,south,east,north=t["bounds"]
        if west<=lon<east and south<lat<=north:
            x=int((lon-west)/(east-west)*t["width"])
            y=int((north-lat)/(north-south)*t["height"])
            if 0<=x<t["width"] and 0<=y<t["height"] and a[y*t["width"]+x]!=-32768:return True
    return False
report={"maps":{},"catalog":[]}
for name,(lat,lon,span) in areas.items():
    n=101
    count=sum(covered(lat+span*(2*i/(n-1)-1),lon+span*1.6*(2*j/(n-1)-1)) for i in range(n) for j in range(n))
    report["maps"][name]={"sampleCount":n*n,"validSamples":count,"coverage":count/(n*n)}
    print(name,count/(n*n),flush=True)
base="https://gsi.geodata.gov.ie/server/rest/services"
def get(url,params):
    req=urllib.request.Request(url+"?"+urllib.parse.urlencode(params),headers={"User-Agent":"Last-Eire-coverage/1.0"})
    with urllib.request.urlopen(req,timeout=40) as res:return json.load(res)
try:
    folders=get(base,{"f":"json"}).get("folders",[])
    for folder in folders:
        if not any(k in folder.lower() for k in ("lidar","elevation","topograph")):continue
        try:
            services=get(base+"/"+urllib.parse.quote(folder),{"f":"json"}).get("services",[])
            for service in services:
                url=base+"/"+service["name"]+"/"+service["type"]
                entry={"url":url}
                try:
                    meta=get(url,{"f":"json"})
                    entry["layers"]=meta.get("layers",[])
                    entry["extent"]=meta.get("fullExtent",meta.get("extent"))
                    entry["description"]=meta.get("serviceDescription","")[:1500]
                except Exception as e:entry["error"]=str(e)
                report["catalog"].append(entry)
        except Exception as e:report["catalog"].append({"folder":folder,"error":str(e)})
except Exception as e:report["catalogError"]=str(e)
(root/"terrain-coverage.json").write_text(json.dumps(report,indent=2))
