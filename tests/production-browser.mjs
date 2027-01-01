import {chromium} from 'playwright';
import {mkdir} from 'node:fs/promises';
import assert from 'node:assert/strict';
await mkdir('production-evidence',{recursive:true});
const browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
 const mobile=process.env.TEST_MOBILE==='1';
 const page=await browser.newPage({viewport:mobile?{width:844,height:390}:{width:1280,height:800},hasTouch:mobile,isMobile:mobile});
 const started=Date.now();
 const errors=[],missing=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('response',r=>{if(r.url().startsWith('http://127.0.0.1:8000/')&&r.status()>=400)missing.push(r.url())});
 page.on('dialog',d=>d.accept());
 try{
  await page.goto('http://127.0.0.1:8000/',{timeout:90000});
  await page.getByRole('button',{name:'Continue as guest'}).click({timeout:90000});
  await page.getByRole('button',{name:'Slot 1 · New game',exact:true}).click();
  await page.waitForFunction(()=>document.querySelector('#gateway')?.hidden===true,{},{timeout:180000});
  assert.ok(await page.locator('canvas').count());
  await page.screenshot({path:'production-evidence/first-startup.png'});
  const before=await page.evaluate(()=>JSON.parse(localStorage.getItem('le-r190-guest-slot-1')));
  assert.ok(before?.data);
  await page.getByRole('button',{name:'Save and return to account menu'}).click();
  await page.getByRole('button',{name:'Continue as guest'}).click({timeout:90000});
  await page.getByRole('button',{name:/Slot 1 · Continue/}).click();
  await page.waitForFunction(()=>document.querySelector('#gateway')?.hidden===true,{},{timeout:180000});
  assert.ok(await page.evaluate(()=>JSON.parse(localStorage.getItem('le-r190-guest-slot-1'))?.data));
  console.log('Guest save and continue round trip passed');
  for(const [district,selector] of [['manor','[data-district="manor"]'],['balheary','[data-district="balheary"]'],['malahide','[data-district="malahide"]'],['airport','[data-district="airport"]'],['ridge','#ridge']]){
   const button=page.locator(selector);
   await button.evaluate(el=>{for(let p=el.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;});
   await button.click({timeout:60000});
   await page.waitForFunction(d=>{const s=window.lastEireDiagnostics?.();return s?.area===d&&s.ready&&!s.mapLoading&&!s.demo},district,{timeout:180000});
   await page.screenshot({path:'production-evidence/district-'+district+'.png'});
   console.log('Bundled district map loaded:',district);
  }
  await page.locator('#play').click();
  await page.waitForFunction(()=>document.querySelector('#hud')?.hidden===false,{},{timeout:120000});
  await page.waitForFunction(()=>{const s=window.lastEireDiagnostics?.();return s?.playing&&!s.demo&&s.enemies>0},{},{timeout:60000});
  const initial=await page.evaluate(()=>window.lastEireDiagnostics());
  assert.ok(initial.playing&&!initial.demo&&initial.enemies>0,'Expected real survival scene with enemies');
  if(mobile){await page.locator('[data-key="w"]').tap();}else{await page.keyboard.down('w');await page.waitForTimeout(500);await page.keyboard.up('w');}
  const afterMove=await page.evaluate(()=>window.lastEireDiagnostics());
  assert.ok(afterMove.position&&Number.isFinite(afterMove.position.x)&&Number.isFinite(afterMove.position.z));
  console.log('Runtime diagnostics:',afterMove);
  console.log('Movement displacement:',Math.hypot(afterMove.position.x-initial.position.x,afterMove.position.z-initial.position.z));
  console.log('Viewport:',mobile?'mobile landscape':'desktop','elapsed milliseconds:',Date.now()-started);
  const frameTimes=await page.evaluate(()=>new Promise(resolve=>{const times=[];let last=performance.now();function sample(now){times.push(now-last);last=now;if(times.length>=120)resolve(times.slice(1));else requestAnimationFrame(sample)}requestAnimationFrame(sample)}));
  const sorted=[...frameTimes].sort((a,b)=>a-b);
  console.log('Software WebGL frame timing:',JSON.stringify({mobile,samples:sorted.length,meanMs:sorted.reduce((a,b)=>a+b,0)/sorted.length,p95Ms:sorted[Math.floor(sorted.length*.95)]}));
  await page.screenshot({path:'production-evidence/gameplay.png'});
  console.log('Survival mode and movement input smoke test passed');
  const beforeFire=await page.evaluate(()=>window.lastEireDiagnostics());
  assert.ok(beforeFire.playing&&beforeFire.hp>0,'Player must be alive before weapon test');
  const fire=page.locator('#fire');
  const bounds=await fire.boundingBox();
  assert.ok(bounds,'Fire control missing');
  await page.mouse.move(bounds.x+bounds.width/2,bounds.y+bounds.height/2);
  await page.mouse.down();
  try{await page.waitForFunction(a=>window.lastEireDiagnostics().ammo<a,beforeFire.ammo,{timeout:15000});}finally{await page.mouse.up();}
  const afterFire=await page.evaluate(()=>window.lastEireDiagnostics());
  await page.locator('#weapon-reload').click();
  await page.waitForFunction(a=>window.lastEireDiagnostics().ammo>a,afterFire.ammo,{timeout:20000});
  const afterReload=await page.evaluate(()=>window.lastEireDiagnostics());
  assert.ok(afterReload.reserve<afterFire.reserve,'Reload must consume reserve ammunition');
  console.log('Weapon fire and reload passed');
  const vehicleEntry=page.getByRole('button',{name:/Enter vehicle · Fuel/});
  if(await vehicleEntry.isVisible()){
   await vehicleEntry.click();
   await page.waitForFunction(()=>window.lastEireDiagnostics().driving);
   const v=await page.evaluate(()=>window.lastEireDiagnostics());
   assert.ok(Number.isFinite(v.vehicleFuelLitres));
   await page.keyboard.down('w');
   try{await page.waitForFunction(()=>Math.abs(window.lastEireDiagnostics().driveSpeed)>.5,{},{timeout:15000});}finally{await page.keyboard.up('w');}
   await page.waitForFunction(()=>Math.abs(window.lastEireDiagnostics().driveSpeed)<.5,{},{timeout:15000});
   const stopped=await page.evaluate(()=>window.lastEireDiagnostics());
   assert.ok(stopped.vehicleFuelLitres<=v.vehicleFuelLitres);
   await page.getByRole('button',{name:'Exit vehicle',exact:true}).click();
   await page.waitForFunction(()=>!window.lastEireDiagnostics().driving,{},{timeout:15000});
   console.log('Vehicle entry, acceleration, fuel and exit passed');
  }else console.log('Vehicle scenario skipped: no accessible parked vehicle at player position');
  const checkpoint=await page.evaluate(()=>{window.lastEireSaveCheckpoint();return window.lastEireStorage.getItem('last-eire-checkpoint')});
  assert.ok(checkpoint,'Gameplay checkpoint missing');
  const point=JSON.parse(checkpoint);
  assert.ok(Number.isFinite(point.x)&&Number.isFinite(point.z));
  await page.locator('#exit').click();
  await page.getByRole('button',{name:'Save and return to account menu'}).click();
  await page.getByRole('button',{name:'Continue as guest'}).click({timeout:90000});
  const persisted=await page.evaluate(()=>JSON.parse(localStorage.getItem('le-r190-guest-slot-1')).data['last-eire-checkpoint']);
  assert.ok(persisted,'Checkpoint was not persisted');
  assert.equal(JSON.parse(persisted).area,point.area);
  console.log('Gameplay checkpoint persisted across reload');
  await page.getByRole('button',{name:/Slot 1 · Continue/}).click();
  await page.waitForFunction(()=>document.querySelector('#gateway')?.hidden===true,{},{timeout:180000});
  const manor=page.locator('[data-district="manor"]');
  await manor.evaluate(el=>{for(let p=el.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;});
  await manor.click({timeout:60000});
  await page.waitForFunction(()=>{const s=window.lastEireDiagnostics?.();return s?.area==='manor'&&s.ready&&!s.mapLoading&&!s.demo},{},{timeout:180000});
  await page.locator('#play').click();
  await page.waitForFunction(()=>window.lastEireDiagnostics()?.playing&&document.querySelector('#hud')?.hidden===false,{},{timeout:120000});
  const named=await page.evaluate(()=>window.lastEireDiagnostics().namedSurvivors);
  for(const id of ['jed','lilo','john'])assert.ok(named.some(n=>n.id===id),'Missing Manor survivor '+id);
  console.log('Manor named survivor spawn records passed',named);
  await page.screenshot({path:'production-evidence/manor-survivors.png'});
  assert.equal(errors.length,0,errors.join('\n'));
  assert.equal(missing.length,0,missing.join('\n'));
  console.log('Guest account, new local save and engine startup passed');
 }catch(e){console.error('Production regression failure:',e);throw e;}finally{await page.screenshot({path:'production-evidence/startup.png'});console.log({errors,missing});}
}finally{await browser.close();}
