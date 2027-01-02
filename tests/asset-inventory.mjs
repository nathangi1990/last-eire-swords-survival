import {readdirSync,readFileSync,statSync,writeFileSync,mkdirSync} from 'node:fs';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
function walk(dir){return readdirSync(dir,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(join(dir,e.name)):e.isFile()?[join(dir,e.name)]:[])}
const sources=['index.html','asset-cache-architecture.js',...walk('src').filter(p=>/\.(js|json|html|css)$/.test(p))].map(p=>({p,text:readFileSync(p,'utf8')}));
const files=walk('assets').map(path=>{const bytes=statSync(path).size;const sha256=createHash('sha256').update(readFileSync(path)).digest('hex');return {path,bytes,sha256,directReferences:sources.filter(s=>s.text.includes(path)).map(s=>s.p)}});
const hashes=new Map();for(const f of files){if(!hashes.has(f.sha256))hashes.set(f.sha256,[]);hashes.get(f.sha256).push(f.path)}
const report={totalFiles:files.length,totalBytes:files.reduce((n,f)=>n+f.bytes,0),duplicateGroups:[...hashes.values()].filter(g=>g.length>1),noDirectReference:files.filter(f=>!f.directReferences.length).map(f=>f.path),files,warning:'No direct reference does not establish that an asset is unused: dynamic paths, archives and legacy builds require separate review.'};
mkdirSync('test-results',{recursive:true});writeFileSync('test-results/asset-inventory.json',JSON.stringify(report,null,2));console.log(JSON.stringify({totalFiles:report.totalFiles,totalBytes:report.totalBytes,duplicateGroups:report.duplicateGroups.length,noDirectReference:report.noDirectReference.length}));
