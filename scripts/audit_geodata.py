import json, urllib.request, urllib.parse, pathlib
# Shared extent covering the existing ten map bounding boxes.
bbox=(-6.2868,53.402,-6.1797,53.4837)
root="https://gsi.geodata.gov.ie/server/rest/services/Lidar"
def get(url,params):
    req=urllib.request.Request(url+"?"+urllib.parse.urlencode(params),headers={"User-Agent":"Last-Eire-geodata-audit/1.0"})
    with urllib.request.urlopen(req,timeout=90) as res: data=json.load(res)
    if "error" in data: raise RuntimeError(str(data["error"]))
    return data
report={"bbox":bbox,"crs":"EPSG:4326","sources":[]}
for name,layer in [("GSI_DCHG_DP_IE26_ITM",0),("NYU_Dublin_IE26_ITM",4),("OPW_NASC_IE26_ITM",3)]:
    url=f"{root}/IE_GSI_LiDAR_Coverage_{name}/MapServer/{layer}/query"
    entry={"source":url,"license":"CC BY 4.0"}
    try:
        data=get(url,{"f":"json","where":"1=1","geometry":",".join(map(str,bbox)),"geometryType":"esriGeometryEnvelope","inSR":4326,"outSR":4326,"spatialRel":"esriSpatialRelIntersects","outFields":"*","returnGeometry":"true"})
        entry.update(status="partial" if data.get("exceededTransferLimit") else "queried",features=data.get("features",[]))
    except Exception as e: entry.update(status="error",error=str(e))
    report["sources"].append(entry)
    print(name,entry["status"],len(entry.get("features",[])),flush=True)
for name,url,license in [
    ("OpenStreetMap","https://www.openstreetmap.org/copyright","ODbL"),
    ("Mapillary","https://www.mapillary.com/app/","CC BY-SA; API access required"),
    ("KartaView","https://kartaview.org/","verify before reuse"),
    ("Panoramax","https://panoramax.xyz/","verify instance and image license"),
    ("Tailte Eireann","https://tailte.ie/services/mapgenie/","permission required"),
    ("Copernicus","https://dataspace.copernicus.eu/","verify product terms")]:
    report["sources"].append(dict(name=name,source=url,license=license,status="not queried"))
p=pathlib.Path("assets/geodata/coverage.json")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(json.dumps(report,indent=2))
if not any(x["status"] in ("queried","partial") for x in report["sources"]):
    raise SystemExit("All LiDAR coverage queries failed; inspect report artifact")
