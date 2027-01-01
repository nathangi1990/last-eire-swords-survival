const terrainBuffers=new Map(),terrainPending=new Map();let terrainBytes=0;const TERRAIN_LIMIT=24*1024*1024;
const ROOT='./assets/geodata/terrain/';
export async function loadTerrain(area){
 const get=async f=>{const r=await fetch(ROOT+f);if(!r.ok)throw Error(f+' '+r.status);return r};
 const [manifest,fallback]=await Promise.all(['manifest.json','fallback-manifest.json'].map(async f=>(await get(f)).json()));
 async function read(t,file){let buf;if(terrainBuffers.has(file)){buf=terrainBuffers.get(file);terrainBuffers.delete(file);terrainBuffers.set(file,buf)}else{if(!terrainPending.has(file)){const task=(async()=>{const r=await get(file),b=await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();if(b.byteLength!==t.width*t.height*2)throw Error('Invalid terrain tile '+file);if(b.byteLength<=TERRAIN_LIMIT){while(terrainBytes+b.byteLength>TERRAIN_LIMIT){const key=terrainBuffers.keys().next().value;terrainBytes-=terrainBuffers.get(key).byteLength;terrainBuffers.delete(key)}terrainBuffers.set(file,b);terrainBytes+=b.byteLength}return b})().finally(()=>terrainPending.delete(file));terrainPending.set(file,task)}buf=await terrainPending.get(file)}if(buf.byteLength!==t.width*t.height*2)throw Error('Invalid terrain tile '+file);return {...t,data:new DataView(buf)}}
 const base=await read(fallback,fallback.file);
 const bounds=[area.lon-area.span*1.6,area.lat-area.span,area.lon+area.span*1.6,area.lat+area.span];
 const tiles=await Promise.all(manifest.tiles.filter(t=>t.bounds[0]<bounds[2]&&t.bounds[2]>bounds[0]&&t.bounds[1]<bounds[3]&&t.bounds[3]>bounds[1]).map(t=>read(t,t.ground.file)));
 function sample(t,lat,lon){const g=t.transform,x=(lon-g[0])/g[1]-.5,y=(lat-g[3])/g[5]-.5;if(x<-.5||y<-.5||x>t.width-.5||y>t.height-.5)return null;const u=Math.max(0,Math.min(t.width-1,x)),v=Math.max(0,Math.min(t.height-1,y)),i=Math.floor(u),j=Math.floor(v),i1=Math.min(i+1,t.width-1),j1=Math.min(j+1,t.height-1);let sum=0,w=0;for(const [a,b,k] of [[i,j,(1-u+i)*(1-v+j)],[i1,j,(u-i)*(1-v+j)],[i,j1,(1-u+i)*(v-j)],[i1,j1,(u-i)*(v-j)]]){const n=t.data.getInt16(2*(b*t.width+a),true);if(n!==-32768){sum+=n*k;w+=k}}return w>.999?sum/w/100:null}
 function elevation(lat,lon){for(const t of tiles){const h=sample(t,lat,lon);if(h!==null)return {metres:h,source:'LiDAR'}}const h=sample(base,lat,lon);return h===null?null:{metres:h,source:'Copernicus DSM'}}
 const origin=elevation(area.lat,area.lon)?.metres??0;
 const scale=111320*Math.cos(area.lat*Math.PI/180);
 function height(x,z){return (elevation(area.lat-z/111320,area.lon+x/scale)?.metres??origin)-origin}
 function mesh(T,material,segments=160,heightFn=height){const w=area.span*3.2*scale,d=area.span*2*111320,g=new T.PlaneGeometry(w,d,segments,segments);g.rotateX(-Math.PI/2);const p=g.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,heightFn(p.getX(i),p.getZ(i)));p.needsUpdate=true;g.computeVertexNormals();const m=new T.Mesh(g,material);m.receiveShadow=true;return m}
 return {height,elevation,origin,mesh,tiles:tiles.length,bounds};
}
