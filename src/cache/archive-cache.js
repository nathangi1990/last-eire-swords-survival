// Coalesce simultaneous archive requests; retain only a bounded set of decoded packs.
const pending=new Map(), ready=new Map();
const LIMIT=2, BYTE_LIMIT=48*1024*1024;
let bytes=0;
export function loadArchive(url){
 if(ready.has(url)){const item=ready.get(url);ready.delete(url);ready.set(url,item);return Promise.resolve(item.files);}
 if(pending.has(url))return pending.get(url);
 const task=(async()=>{const {unzipSync}=await import('https://esm.sh/fflate@0.8.2');const response=await fetch(url);if(!response.ok)throw Error('Asset archive '+response.status+': '+url);const files=unzipSync(new Uint8Array(await response.arrayBuffer()));const size=Object.values(files).reduce((n,v)=>n+v.byteLength,0);if(size<=BYTE_LIMIT){while(ready.size>=LIMIT||bytes+size>BYTE_LIMIT){const key=ready.keys().next().value;const old=ready.get(key);bytes-=old.size;ready.delete(key);}ready.set(url,{files,size});bytes+=size;}return files;})().finally(()=>pending.delete(url));
 pending.set(url,task);return task;
}
export function archiveStats(){return {pending:pending.size,retained:ready.size,decodedBytes:bytes};}
