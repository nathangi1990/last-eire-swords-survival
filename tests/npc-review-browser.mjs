import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {mkdir,readFile,writeFile} from 'node:fs/promises';
await mkdir('browser-evidence',{recursive:true});
const browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const rows=[];
try{
 const page=await browser.newPage({viewport:{width:1100,height:800}});
 await page.goto('http://127.0.0.1:8000/previews/characters/npc-inspector.html?model=male-animated');
 await page.waitForFunction(()=>document.querySelector('#status')?.textContent.includes('43 animation clips'),{},{timeout:90000});
 const models=await page.locator('#model option').evaluateAll(os=>os.map(o=>o.value).filter(x=>x.endsWith('-animated')||x.endsWith('-rigged-review')||x.endsWith('-rigged-lod-review')));
 assert.equal(models.length,10);
 for(const id of models){
  try{
   await page.locator('#model').selectOption(id);
   await page.waitForFunction(id=>document.querySelector('#status')?.textContent.startsWith(id+' |'),id,{timeout:90000});
   await page.locator('#animation').selectOption({label:'Walk_Loop'});
   await page.waitForTimeout(600);
   await page.screenshot({path:'browser-evidence/'+id+'.png'});
   rows.push({id,status:'loaded and walking clip selected',visualApproved:false});
  }catch(e){rows.push({id,status:'failed',error:e.message});}
 }
 await writeFile('browser-evidence/results.json',JSON.stringify(rows,null,2));
 assert.ok(rows.every(x=>x.status!=='failed'),JSON.stringify(rows));
}finally{await browser.close();}
