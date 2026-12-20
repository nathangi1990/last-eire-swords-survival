import json, pathlib, urllib.request, urllib.parse, time
AREAS={"town":(53.4597,-6.2181,.024),"ridge":(53.445,-6.237,.009),"rivervalley":(53.4535,-6.2365,.0055),"boroimhe":(53.4455,-6.2355,.0055),"airside":(53.4455,-6.217,.006),"manor":(53.4618,-6.245,.0045),"brackenstown":(53.458,-6.239,.006),"applewood":(53.4705,-6.232,.006),"centre":(53.4575,-6.219,.006),"airport":(53.425,-6.25,.023)}
root=pathlib.Path("assets/geodata/details")
root.mkdir(parents=True,exist_ok=True)
b=",".join(map(str,(min(a-s for a,o,s in AREAS.values()),min(o-s*1.6 for a,o,s in AREAS.values()),max(a+s for a,o,s in AREAS.values()),max(o+s*1.6 for a,o,s in AREAS.values()))))
filters=['nwr[natural~"^(tree|tree_row|wood|scrub|grassland)$"]','way[barrier~"^(fence|hedge|wall)$"]','node[barrier~"^(gate|bollard|lift_gate)$"]','nwr[leisure~"^(park|garden|playground|pitch)$"]','nwr[landuse~"^(grass|forest|recreation_ground|allotments|cemetery)$"]','nwr[amenity~"^(parking|bench|waste_basket|bicycle_parking|shelter)$"]','node[highway~"^(street_lamp|bus_stop|crossing)$"]','way[highway~"^(footway|path|cycleway|steps|service)$"]','way[building]["roof:shape"]','way[building]["building:levels"]','way[building]["building:material"]']
# Offline regional extract; retain complete way and relation geometry.
import osmium
import re
import sys
source="https://download.geofabrik.de/europe/ireland-and-northern-ireland-latest.osm.pbf"
rules=[("natural","tree|tree_row|wood|scrub|grassland"),("barrier","fence|hedge|wall|gate|bollard|lift_gate"),("leisure","park|garden|playground|pitch"),("landuse","grass|forest|recreation_ground|allotments|cemetery"),("amenity","parking|bench|waste_basket|bicycle_parking|shelter"),("highway","street_lamp|bus_stop|crossing|footway|path|cycleway|steps|service")]
def wanted(tags):
    return any(re.fullmatch(v,tags.get(k,"")) for k,v in rules) or ("building" in tags and any(k in tags for k in ("roof:shape","building:levels","building:material")))
merged={}
ways={}
relations=[]
class Collector(osmium.SimpleHandler):
    def node(self,n):
        t=dict(n.tags)
        if wanted(t) and n.location.valid():
            merged[("node",n.id)]={"type":"node","id":n.id,"lat":n.location.lat,"lon":n.location.lon,"tags":t}
    def way(self,w):
        t=dict(w.tags)
        geom=[{"lat":n.lat,"lon":n.lon} for n in w.nodes if n.location.valid()]
        if len(geom)!=len(w.nodes): return
        ways[w.id]=geom
        if wanted(t):
            merged[("way",w.id)]={"type":"way","id":w.id,"tags":t,"geometry":geom}
    def relation(self,r):
        t=dict(r.tags)
        if wanted(t):
            relations.append((r.id,t,[(m.type,m.ref,m.role) for m in r.members]))
Collector().apply_file(sys.argv[1],locations=True)
for rid,t,members in relations:
    geom=[{"type":"way","ref":ref,"role":role,"geometry":ways[ref]} for typ,ref,role in members if typ=="w" and ref in ways]
    if geom: merged[("relation",rid)]={"type":"relation","id":rid,"tags":t,"members":geom}
if not merged: raise SystemExit("Empty regional snapshot")
data={"elements":list(merged.values()),"osm3s":{"source":source}}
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
