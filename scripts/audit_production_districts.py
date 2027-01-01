import json,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
districts='town ridge rivervalley boroimhe airside manor brackenstown applewood centre malahide balheary airport'.split()
rows=[]
for d in districts:
 p=root/'assets/maps'/f'{d}.json'
 detail=root/'assets/geodata/details'/f'{d}.json'
 water=root/'assets/maps'/f'{d}-water.json'
 row={'district':d,'bundled':p.is_file(),'details':detail.is_file(),'water':water.is_file()}
 if p.is_file():
  data=json.loads(p.read_text());elements=data.get('elements',[])
  row['buildings']=sum(bool(e.get('tags',{}).get('building')) and len(e.get('geometry',[]))>=4 for e in elements)
  row['roads']=sum(bool(e.get('tags',{}).get('highway')) and len(e.get('geometry',[]))>=2 for e in elements)
  assert row['buildings'] and row['roads'] and not data.get('remark'),row
 else: row['dependency']='live map or existing cache'
 rows.append(row)
print(json.dumps(rows,indent=2))
assert all(r['bundled'] for r in rows if r['district'] in ('ridge','manor'))
