import json, pathlib, urllib.request, urllib.parse, time
AREAS={"town":(53.4597,-6.2181,.024),"ridge":(53.445,-6.237,.009),"rivervalley":(53.4535,-6.2365,.0055),"boroimhe":(53.4455,-6.2355,.0055),"airside":(53.4455,-6.217,.006),"manor":(53.4618,-6.245,.0045),"brackenstown":(53.458,-6.239,.006),"applewood":(53.4705,-6.232,.006),"centre":(53.4575,-6.219,.006),"airport":(53.425,-6.25,.023)}
root=pathlib.Path("assets/maps")
root.mkdir(parents=True,exist_ok=True)
b=",".join(map(str,(min(a-s for a,o,s in AREAS.values()),min(o-s*1.6 for a,o,s in AREAS.values()),max(a+s for a,o,s in AREAS.values()),max(o+s*1.6 for a,o,s in AREAS.values()))))
q='[out:json][timeout:90];(way[natural=water]('+b+');way[landuse=reservoir]('+b+');way[waterway~"^(river|stream|canal|drain|ditch|riverbank)$"]('+b+');relation[natural=water]('+b+');relation[landuse=reservoir]('+b+');relation[waterway=riverbank]('+b+'););out geom;'
for host in ["https://overpass-api.de/api/interpreter","https://overpass.kumi.systems/api/interpreter","https://overpass.private.coffee/api/interpreter"]:
    try:
        req=urllib.request.Request(host,data=urllib.parse.urlencode({"data":q}).encode(),headers={"User-Agent":"Last-Eire-map-builder/1.0"})
        with urllib.request.urlopen(req,timeout=120) as res: data=json.load(res)
        assert not data.get("remark") and isinstance(data.get("elements"),list) and data["elements"]
        break
    except Exception as exc: print(host,exc)
else: raise SystemExit("No valid water snapshot; existing files preserved")
def points(e):
    return e.get("geometry",[]) or [p for m in e.get("members",[]) for p in m.get("geometry",[])]
def intersects(e,a,o,s):
    p=points(e)
    return bool(p) and min(v["lat"] for v in p)<=a+s and max(v["lat"] for v in p)>=a-s and min(v["lon"] for v in p)<=o+s*1.6 and max(v["lon"] for v in p)>=o-s*1.6
assert any("ward" in e.get("tags",{}).get("name","").lower() for e in data["elements"]), "Ward River missing; inspect source before publishing"
for name,(a,o,s) in AREAS.items():
    elements=[e for e in data["elements"] if intersects(e,a,o,s)]
    payload={"source":"OpenStreetMap contributors","license":"ODbL-1.0","osm3s":data.get("osm3s",{}),"elements":elements}
    path=root/(name+"-water.json")
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")
    tmp.replace(path)
    print(name,len(elements))
