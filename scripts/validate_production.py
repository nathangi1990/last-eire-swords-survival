import pathlib,re,json
root=pathlib.Path(__file__).resolve().parents[1]
entries=['index.html','game-l37a-r204e.html','src/world/world.js','src/account/account.js','src/world/terrain-engine.js','src/world/adaptive-terrain-x1.js','asset-cache-architecture.js','survival.html','credits.html']
missing=[];checked=set()
def check(p):
 p=p.resolve()
 if p in checked:return
 checked.add(p)
 if not p.is_file():missing.append(str(p.relative_to(root)));return
 if p.suffix not in ('.js','.html'):return
 s=p.read_text()
 for ref in re.findall(r'(?:from\s+|import\s*\(\s*|src\s*=\s*)["\x27]((?:\./|\.\./)[^"\x27]+)["\x27]',s):
  check(p.parent/ref.split('?')[0])
 for ref in re.findall(r'["\x27]((?:\./)?assets/[^"\x27\s`$]+\.(?:glb|zip|json|gz|png|jpg|webp))["\x27]',s):
  check(root/ref)
for p in entries:check(root/p)
assert './src/account/account.js' in (root/'index.html').read_text()
assert './index.html' in (root/'game-l37a-r204e.html').read_text()
print(json.dumps({'checked':len(checked),'missing':missing,'scope':'literal local imports and asset paths; dynamic references require browser tests'},indent=2))
assert not missing,missing
