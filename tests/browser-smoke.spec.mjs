import {test,expect} from '@playwright/test';
test('account gateway and isolated guest slots',async({page},info)=>{
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:8080/',{waitUntil:'domcontentloaded'});
  await expect(page.getByRole('button',{name:'Continue as guest'})).toBeVisible({timeout:60000});
  await expect(page.getByRole('button',{name:'Sign in',exact:true})).toBeVisible();
  await page.getByRole('button',{name:'Continue as guest'}).click();
  for(let i=1;i<=3;i++)await expect(page.getByRole('button',{name:'Slot '+i+' · New game'})).toBeVisible();
  await page.evaluate(()=>localStorage.setItem('le-r190-guest-slot-1',JSON.stringify({data:{},updated_at:new Date().toISOString()})));
  await page.reload({waitUntil:'domcontentloaded'});
  await page.getByRole('button',{name:'Continue as guest'}).click({timeout:60000});
  await expect(page.getByRole('button',{name:/Slot 1 · Continue/})).toBeVisible();
  await expect(page.getByRole('button',{name:'Slot 2 · New game'})).toBeVisible();
  await page.screenshot({path:info.outputPath('guest-slots.png')});
  expect(errors).toEqual([]);
});
test('guest world startup and survival entry',async({page},info)=>{
  test.setTimeout(240000);
  await page.goto('http://127.0.0.1:8080/',{waitUntil:'domcontentloaded'});
  await page.getByRole('button',{name:'Continue as guest'}).click({timeout:60000});
  page.on('dialog',d=>d.accept());
  await page.getByRole('button',{name:'Slot 1 · New game'}).click();
  try{await expect(page.locator('#gateway')).toBeHidden({timeout:180000});}catch(e){await info.attach('startup-diagnostics',{body:JSON.stringify(await page.evaluate(()=>({status:document.getElementById('account-status')?.textContent,engine:document.getElementById('status')?.textContent,webgl2:!!document.createElement('canvas').getContext('webgl2')})),null,2),contentType:'application/json'});await page.screenshot({path:info.outputPath('startup-failure.png')});throw e;}
  await expect(page.locator('canvas').first()).toBeVisible();
  await expect(page.locator('#play')).toBeVisible();
  await page.screenshot({path:info.outputPath('world-menu.png')});
  await page.locator('#play').click();
  await expect(page.locator('#hud')).toBeVisible({timeout:30000});
  await page.screenshot({path:info.outputPath('survival.png')});
  const samples=await page.evaluate(()=>new Promise(resolve=>{
    const frames=[];let previous=performance.now(),start=previous;
    function frame(now){frames.push(now-previous);previous=now;if(now-start<20000)requestAnimationFrame(frame);else{const sorted=frames.slice().sort((a,b)=>a-b);resolve({frames:frames.length,elapsedMs:now-start,meanFps:frames.length*1000/(now-start),p95FrameMs:sorted[Math.floor((sorted.length-1)*.95)],viewport:{width:innerWidth,height:innerHeight},devicePixelRatio});}}
    requestAnimationFrame(frame);
  }));
  await info.attach('frame-timing',{body:JSON.stringify(samples,null,2),contentType:'application/json'});
  await expect(page.locator('#hud')).toBeVisible();
  await page.locator('#exit').click();
  await expect(page.locator('#menu')).toBeVisible({timeout:30000});

});
