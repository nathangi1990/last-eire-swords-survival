import osmium, json, pathlib, sys
class Extract(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.elements=[]
    def way(self,w):
        tags=dict(w.tags)
        if not (tags.get("building") or tags.get("highway")): return
        if not all(n.location.valid() for n in w.nodes): return
        pts=[{"lat":n.lat,"lon":n.lon} for n in w.nodes]
        if len(pts)<(4 if tags.get("building") else 2): return
        self.elements.append({"type":"way","id":w.id,"tags":tags,"geometry":pts})
h=Extract()
h.apply_file(sys.argv[1],locations=True)
b=sum(bool(e["tags"].get("building")) for e in h.elements)
r=sum(bool(e["tags"].get("highway")) for e in h.elements)
if b<10 or r<10: raise RuntimeError("Insufficient buildings or roads")
p=pathlib.Path(sys.argv[2]);p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(json.dumps({"elements":h.elements,"attribution":"© OpenStreetMap contributors; ODbL 1.0","source":"https://download.geofabrik.de/europe/ireland-and-northern-ireland.html"},separators=(",",":")),encoding="utf-8")
print(p,b,r)
