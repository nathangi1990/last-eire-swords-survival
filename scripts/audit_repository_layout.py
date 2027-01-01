"""Generate a read-only inventory of runtime and historical files."""
import json,pathlib,subprocess,collections
root=pathlib.Path(__file__).resolve().parents[1]
paths=subprocess.check_output(['git','ls-files','-z'],cwd=root).decode().split('\0')
groups=collections.defaultdict(lambda:{'files':0,'bytes':0})
for p in filter(None,paths):
 f=root/p
 if not f.is_file():continue
 if '/' not in p:
  key='root/historical-game' if p.startswith('game-') and p.endswith('.html') else 'root/other'
 else:key='/'.join(p.split('/')[:2])
 groups[key]['files']+=1;groups[key]['bytes']+=f.stat().st_size
print(json.dumps(dict(sorted(groups.items())),indent=2))
