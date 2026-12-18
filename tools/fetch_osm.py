"""Fetch OSM road and building geometry for development; run manually.
Usage: python tools/fetch_osm.py --bbox SOUTH WEST NORTH EAST --output assets/maps/ridgewood.json
Choose and verify bounds against OpenStreetMap before running.
"""
import argparse
import json
import pathlib
import urllib.parse
import urllib.request

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bbox", nargs=4, type=float, required=True)
    p.add_argument("--output", type=pathlib.Path, required=True)
    args = p.parse_args()
    s,w,n,e = args.bbox
    if not (-90 <= s < n <= 90 and -180 <= w < e <= 180 and n-s <= .05 and e-w <= .08):
        p.error("Invalid or oversized bounding box")
    bbox = ",".join(map(str,args.bbox))
    query = f"[out:json][timeout:60];(way[building]({bbox});way[highway]({bbox}););out geom;"
    request = urllib.request.Request("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data":query}).encode(), headers={"User-Agent":"LastEireDevelopment/0.4 (manual map acquisition)"})
    with urllib.request.urlopen(request, timeout=90) as response:
        data = json.load(response)
    elements = data.get("elements", [])
    buildings = sum(bool(x.get("tags",{}).get("building")) and len(x.get("geometry",[]))>=4 for x in elements)
    roads = sum(bool(x.get("tags",{}).get("highway")) and len(x.get("geometry",[]))>=2 for x in elements)
    if not buildings or not roads or data.get("remark"):
        raise RuntimeError("Incomplete map response; existing files untouched")
    data["attribution"] = "© OpenStreetMap contributors, ODbL 1.0; https://www.openstreetmap.org/copyright"
    data["requested_bbox"] = args.bbox
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temp = args.output.with_suffix(".tmp")
    temp.write_text(json.dumps(data, separators=(",",":")), encoding="utf-8")
    temp.replace(args.output)
    print(f"Saved {buildings} building ways and {roads} road ways to {args.output}")

if __name__ == "__main__":
    main()
