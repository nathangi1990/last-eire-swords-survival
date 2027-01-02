import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
const read=p=>readFileSync(p,'utf8');
const html=read('index.html'), account=read('src/account/account.js'), world=read('src/world/world.js');
test('unique HTML IDs and required menu controls',()=>{const ids=[...html.matchAll(/id="([^"]+)"/g)].map(m=>m[1]);assert.equal(new Set(ids).size,ids.length);for(const id of ['campaign-section','management-controls','account-menu-footer','release-version'])assert.ok(ids.includes(id),id)});
test('matching world module cache revisions',()=>{const a=account.match(/import\('\.\.\/world\/world\.js([^']*)'\)/);const h=html.match(/href="\.\/src\/world\/world\.js([^"]*)"/);assert.ok(a&&h);assert.equal(a[1],h[1])});
test('registered asset paths exist',()=>{const registry=read('src/core/asset-registry.js');const paths=[...registry.matchAll(/"\.\/(assets\/[^"]+)"/g)].map(m=>m[1]);assert.ok(paths.length>=9);for(const p of paths)assert.ok(existsSync(p),p)});
test('production JavaScript parses',()=>{for(const p of ['src/account/account.js','src/world/world.js','src/core/asset-registry.js','asset-cache-architecture.js']){const r=spawnSync(process.execPath,['--input-type=module','--check'],{input:read(p),encoding:'utf8'});assert.equal(r.status,0,p+' '+r.stderr)}});
test('stabilisation safeguards remain present',()=>{for(const marker of ['le-diagnostics-toggle','activeMapLoads>0','mixer.uncacheRoot','minX:x+side*1.91-.21'])assert.ok(world.includes(marker),marker)});

test('character and save stabilisation safeguards',()=>{
 for(const marker of ["dedicatedZombie('walker')","Zombie visual upgrade failed","Local character rig loaded","skeleton?.dispose()","interval=combat?0"])assert.ok(world.includes(marker),marker);
 assert.ok(account.includes('while(dirty&&started)'));
 assert.ok(account.includes('if(!dirty&&!saving)location.reload()'));
});

test('NPC and infected GLB assets have valid containers',()=>{
 const registry=read('src/characters/npc-model-registry.js');
 const entries=JSON.parse(registry.slice(registry.indexOf('['),registry.lastIndexOf(']')+1));
 const paths=entries.filter(m=>m.enabled).map(m=>m.path);
 for(const m of entries.filter(m=>!m.enabled))console.log('Unavailable/disabled NPC: '+m.path);
 for(const p of ['eoin/Eoin','jed/Jed','joe/Joe','john-father/JohnDad','john/John','lilo/DogLilo','niall/Niall'])paths.push('assets/characters/named-npcs/'+p+'_textured.glb');
 for(const name of ['walker','runner','crawler','brute','woman','worker','nurse','office-worker','soldier','bloated','prisoner'])paths.push('assets/characters/zombies/vinish/zombie-'+name+'.glb');
 for(const p of paths){
  const b=readFileSync(p);assert.ok(b.length>=20,p);
  assert.equal(b.toString('ascii',0,4),'glTF',p);
  assert.equal(b.readUInt32LE(4),2,p);
  assert.equal(b.readUInt32LE(8),b.length,p);
  const n=b.readUInt32LE(12);assert.ok(n<=b.length-20,p);
  const doc=JSON.parse(b.toString('utf8',20,20+n));
  assert.ok(doc.meshes?.length,p+' missing meshes');
  console.log(p+' meshes='+doc.meshes.length+' skins='+(doc.skins?.length||0)+' animations='+(doc.animations||[]).map(a=>a.name||'unnamed').join(','));
 }
});
