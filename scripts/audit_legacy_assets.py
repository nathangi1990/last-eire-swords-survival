"""Read-only legacy alias dependency audit. Run from repository root."""
import pathlib, subprocess, json, collections
root=pathlib.Path(__file__).resolve().parents[1]
def git(*args):return subprocess.check_output(['git',*args],cwd=root)
blobs=collections.defaultdict(list)
for row in git('ls-files','-s','-z').decode().split('\0'):
 if not row:continue
 meta,path=row.split('\t',1);blobs[meta.split()[1]].append(path)
aliases=[]
for paths in blobs.values():
 for p in paths:
  if '/' not in p and any(x.startswith('assets/') for x in paths):
   aliases.append((p,[x for x in paths if x.startswith('assets/')]))
sources=[p for p in root.rglob('*') if p.is_file() and '.git' not in p.parts and p.suffix.lower() in ('.js','.html','.json','.py','.yml','.yaml','.css')]
report=[]
for legacy,canonical in aliases:
 refs=[]
 for p in sources:
  try:s=p.read_text(encoding='utf-8')
  except UnicodeError:continue
  # Conservative basename match includes canonical references and historical releases.
  if legacy in s:refs.append(p.relative_to(root).as_posix())
 report.append(dict(legacy=legacy,canonical=canonical,reference_candidates=refs,removal_approved=False))
print(json.dumps(report,indent=2))
