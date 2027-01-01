import json,pathlib,urllib.request,urllib.parse,time
root=pathlib.Path(__file__).resolve().parents[1]
areas={'balheary':(53.4715,-6.2145,.013),'malahide':(53.4525,-6.176,.018),'airport':(53.425,-6.25,.023)}
for name,(lat,lon,span) in areas.items():
 p=root/'assets/maps'/f'{name}.json'
 if p.exists():continue
 bbox=','.join(map(str,(lat-span,lon-span*1.6,lat+span,lon+span*1.6)))
 q=f'[out:json][timeout:90];(way[building]({bbox});way[highway]({bbox});node[amenity=fuel]({bbox});way[amenity=fuel]({bbox}););out geom;'
 for endpoint in ['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass.private.coffee/api/interpreter']:
  try:
   req=urllib.request.Request(endpoint+'?'+urllib.parse.urlencode({'data':q}),headers={'User-Agent':'Last-Eire-district-cache/1.0'})
   with urllib.request.urlopen(req,timeout=120) as r: raw=r.read(24000001)
   assert len(raw)<24000000
   d=json.loads(raw);es=d['elements']
   assert not d.get('remark') and any(e.get('tags',{}).get('building') and len(e.get('geometry',[]))>=4 for e in es) and any(e.get('tags',{}).get('highway') and len(e.get('geometry',[]))>=2 for e in es)
   p.write_text(json.dumps(d,separators=(',',':')))
   print(name,len(es),endpoint);break
  except Exception as e: print(name,endpoint,str(e));time.sleep(5)
 else: raise RuntimeError('No valid map for '+name)
