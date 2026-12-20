import json, pathlib, urllib.request, urllib.parse, time
AREAS={"town":(53.4597,-6.2181,.024),"ridge":(53.445,-6.237,.009),"rivervalley":(53.4535,-6.2365,.0055),"boroimhe":(53.4455,-6.2355,.0055),"airside":(53.4455,-6.217,.006),"manor":(53.4618,-6.245,.0045),"brackenstown":(53.458,-6.239,.006),"applewood":(53.4705,-6.232,.006),"centre":(53.4575,-6.219,.006),"airport":(53.425,-6.25,.023)}
root=pathlib.Path("assets/geodata/details")
root.mkdir(parents=True,exist_ok=True)
b=",".join(map(str,(min(a-s for a,o,s in AREAS.values()),min(o-s*1.6 for a,o,s in AREAS.values()),max(a+s for a,o,s in AREAS.values()),max(o+s*1.6 for a,o,s in AREAS.values()))))
filters=['nwr[natural~"^(tree|tree_row|wood|scrub|grassland)$"]','way[barrier~"^(fence|hedge|wall)$"]','node[barrier~"^(gate|bollard|lift_gate)$"]','nwr[leisure~"^(park|garden|playground|pitch)$"]','nwr[landuse~"^(grass|forest|recreation_ground|allotments|cemetery)$"]','nwr[amenity~"^(parking|bench|waste_basket|bicycle_parking|shelter)$"]','node[highway~"^(street_lamp|bus_stop|crossing)$"]','way[highway~"^(footway|path|cycleway|steps|service)$"]','way[building]["roof:shape"]','way[building]["building:levels"]','way[building]["building:material"]']
# Smaller sequential requests reduce server load and isolate malformed filters.
merged={}
timestamps=[]
for i in range(0,len(filters),3):
    batch=filters[i:i+3]
    q='[out:json][timeout:90];('+''.join(f+'('+b+');' for f in batch)+');out geom;'
    print("Collecting",batch,flush=True)
    for host in ["https://overpass.private.coffee/api/interpreter","https://overpass-api.de/api/interpreter"]:
        try:
            req=urllib.request.Request(host+"?"+urllib.parse.urlencode({"data":q}),headers={"User-Agent":"Last-Eire-map-builder/1.3 (+https://github.com/nathangi1990/last-eire-swords-survival)"})
            with urllib.request.urlopen(req,timeout=120) as res: raw=res.read(80*1024*1024+1)
            if len(raw)>80*1024*1024: raise ValueError("response too large")
            part=json.loads(raw)
            if part.get("remark") or not isinstance(part.get("elements"),list): raise ValueError("incomplete response: "+str(part.get("remark")))
            for e in part["elements"]: merged[(e["type"],e["id"])]=e
            timestamps.append(part.get("osm3s",{}))
            print("Received",len(part["elements"]),flush=True)
            break
        except urllib.error.HTTPError as exc:
            print(host,exc.code,exc.read(3000).decode("utf-8","replace"),flush=True)
            time.sleep(15)
        except Exception as exc:
            print(host,repr(exc),flush=True)
            time.sleep(15)
    else: raise SystemExit("Failed batch; no snapshot published: "+str(batch))
    time.sleep(5)
if not merged: raise SystemExit("Empty snapshot")
data={"elements":list(merged.values()),"osm3s":{"batches":timestamps}}
def points(e):
    if e["type"]=="node": return [e]
    return e.get("geometry",[]) or [p for m in e.get("members",[]) for p in m.get("geometry",[]) if p]
def intersects(e,a,o,s):
    p=[v for v in points(e) if v and "lat" in v and "lon" in v]
    return bool(p) and min(v["lat"] for v in p)<=a+s and max(v["lat"] for v in p)>=a-s and min(v["lon"] for v in p)<=o+s*1.6 and max(v["lon"] for v in p)>=o-s*1.6
from collections import Counter
report={}
for name,(a,o,s) in AREAS.items():
    elements=[e for e in data["elements"] if intersects(e,a,o,s)]
    payload={"source":"OpenStreetMap contributors","license":"ODbL-1.0","osm3s":data.get("osm3s",{}),"elements":elements}
    blob=json.dumps(payload,separators=(",",":"))
    if len(blob.encode())>20*1024*1024: raise ValueError("map exceeds size budget: "+name)
    (root/(name+".json")).write_text(blob,encoding="utf-8")
    report[name]={"elements":len(elements),"bytes":len(blob.encode()),"types":dict(Counter(e["type"] for e in elements)),"tags":dict(Counter(k for e in elements for k in e.get("tags",{}) if k in ["natural","barrier","leisure","landuse","amenity","highway","roof:shape","building:levels","building:material"]))}
    print(name,report[name],flush=True)
(root/"manifest.json").write_text(json.dumps({"source":"OpenStreetMap contributors","license":"ODbL-1.0","timestamp":data.get("osm3s",{}),"maps":report},indent=2))
