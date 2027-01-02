import {chromium,devices} from 'playwright';
import {mkdir,writeFile} from 'node:fs/promises';
await mkdir('browser-results',{recursive:true});
const browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const results=[];
try{
 for(const [name,opts] of [['desktop',{viewport:{width:1280,height:800}}],['android',devices['Pixel 7']]]){
 const context=await browser.newContext(opts),page=await context.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(e.message));page.on('dialog',d=>d.accept());
 await page.route('**/*.supabase.co/**',r=>r.abort());
 try{
 await page.goto('http://127.0.0.1:8765/',{timeout:90000});
 await page.getByRole('button',{name:'Continue as guest'}).click({timeout:90000});
 await page.getByRole('button',{name:/Slot 1.*New game/}).click();
 await page.getByRole('button',{name:'Enter survival',exact:true}).click({timeout:90000});
 await page.getByRole('button',{name:'Open gameplay menu'}).click({timeout:90000});
 await page.getByRole('button',{name:'Player',exact:true}).click();
 await page.getByRole('button',{name:'Named survivors',exact:true}).filter({visible:true}).click({timeout:30000});
 await page.getByRole('button',{name:'Character preview & animations'}).click();
 const close=page.getByRole('button',{name:'✕ Close Preview'});
 await close.waitFor({state:'visible'});
 const models=[];for(let i=0;i<6;i++){await page.locator('select').filter({has:page.locator('option',{hasText:'Rigged NPC: Female civilian'})}).selectOption(String(i));await page.getByText(/Asset loaded · [1-9][0-9]* animation clips · [1-9][0-9]* bones/).waitFor({timeout:90000});models.push(await page.getByText(/Asset loaded · /).textContent());await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));await page.screenshot({path:'browser-results/'+name+'-model-'+i+'.png'})}const timing=await page.evaluate(()=>new Promise(resolve=>{let start=performance.now(),frames=0;function tick(t){frames++;if(t-start>=2000)resolve({frames,elapsedMs:t-start});else requestAnimationFrame(tick)}requestAnimationFrame(tick)}));
 await page.screenshot({path:'browser-results/'+name+'-preview.png'});
 if(name==='android')await close.tap();else await close.click();await close.waitFor({state:'hidden'});
 results.push({name,passed:true,timing,models,errors});
 }catch(e){results.push({name,passed:false,error:e.message,errors});await page.screenshot({path:'browser-results/'+name+'-failure.png'}).catch(()=>{})}finally{await context.close()}
 }
}finally{await browser.close();await writeFile('browser-results/report.json',JSON.stringify(results,null,2))}
if(results.some(r=>!r.passed||r.errors.length))process.exitCode=1;
