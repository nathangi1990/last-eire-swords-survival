import json,pathlib,urllib.request,urllib.parse,time
root=pathlib.Path(__file__).resolve().parents[1]
for name,lat,lon,span in [('balheary',53.4715,-6.2145,.013),('malahide',53.4525,-6.176,.018)]:
 b=','.join(map(str,(lat-span,lon-span*1.6,lat+span,lon+span*1.6)))
 for path,selectors in [(root/'assets/geodata/details'/f'{name}.json',['node[natural=tree]','way[natural=tree_row]','way[natural=wood]','way[landuse=forest]','way[leisure=park]','node[highway=street_lamp]','node[highway=bus_stop]','node[amenity=bench]','node[amenity=waste_basket]','node[highway=crossing]']), (root/'assets/maps'/f'{name}-water.json',['way[natural=water]','way[landuse=reservoir]','way[waterway]','relation[natural=water]','way[natural=coastline]'])]:
  if path.exists():continue
  q='[out:json][timeout:90];('+''.join(f'{s}({b});' for s in selectors)+');out geom;'
  for endpoint in ['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass.private.coffee/api/interpreter']:
   try:
    req=urllib.request.Request(endpoint+'?'+urllib.parse.urlencode({'data':q}),headers={'User-Agent':'Last-Eire-district-cache/1.0'})
    with urllib.request.urlopen(req,timeout=120) as r: raw=r.read(24000001)
    assert len(raw)<24000000
    d=json.loads(raw);assert isinstance(d.get('elements'),list) and d['elements'] and not d.get('remark')
    d.update(source='OpenStreetMap contributors',license='ODbL-1.0')
    path.write_text(json.dumps(d,separators=(',',':')));print(path,len(d['elements']));break
   except Exception as e: print(endpoint,e);time.sleep(5)
  else:raise RuntimeError(str(path))
