// Bounded cache of immutable response text, not scene objects.
const ready=new Map(),pending=new Map();let bytes=0;
const maxBytes=12*1024*1024,maxEntries=6;
export async function districtJSON(url){
 if(ready.has(url)){const item=ready.get(url);ready.delete(url);ready.set(url,item);return JSON.parse(item.text)}
 if(!pending.has(url)){const task=(async()=>{const r=await fetch(url,{signal:AbortSignal.timeout(8000)});if(!r.ok)throw Error('HTTP '+r.status+' '+url);const text=await r.text();JSON.parse(text);const size=text.length*2;if(size<=maxBytes){while(ready.size>=maxEntries||bytes+size>maxBytes){const key=ready.keys().next().value;bytes-=ready.get(key).size;ready.delete(key)}ready.set(url,{text,size});bytes+=size}return text})().finally(()=>pending.delete(url));pending.set(url,task)}
 return JSON.parse(await pending.get(url));
}
export function districtCacheStats(){return {entries:ready.size,bytes,pending:pending.size}}
