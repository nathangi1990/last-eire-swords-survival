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
