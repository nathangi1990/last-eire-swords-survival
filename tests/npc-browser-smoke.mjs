import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {mkdir} from 'node:fs/promises';
await mkdir('browser-evidence',{recursive:true});
const browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
 for(const [name,viewport] of [['desktop',{width:1280,height:800}],['mobile',{width:390,height:844}]]){
  const page=await browser.newPage({viewport,hasTouch:name==='mobile',isMobile:name==='mobile'});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  try{
   await page.goto('http://127.0.0.1:8000/previews/characters/npc-inspector.html?model=male-animated',{timeout:90000});
   await page.waitForFunction(()=>document.querySelector('#status')?.textContent.includes('43 animation clips'),{},{timeout:90000});
   await page.locator('#animation').selectOption({label:'Walk_Loop'});
   await page.locator('#count').selectOption('5');
   await page.waitForTimeout(1500);
   assert.ok(await page.locator('canvas').isVisible());
   assert.equal(errors.length,0,errors.join('\n'));
   console.log(name,'animated model and controls passed');
  }finally{await page.screenshot({path:'browser-evidence/'+name+'.png'});await page.close();}
 }
}finally{await browser.close();}
