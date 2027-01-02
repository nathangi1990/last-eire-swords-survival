import * as T from 'https://esm.sh/three@0.170.0';
const templates=new Map();
export function npcChoice(role,index=0){
 const roles={Medic:'doctor',Builder:'construction-worker',Mechanic:'construction-worker',Electrician:'construction-worker',Guard:'soldier',Scavenger:'runner-woman',Trader:'business-man',Leader:'business-man',Farmer:'casual-man',Cook:'casual-woman'};
 return roles[role]||['casual-man','casual-woman','business-man','runner-woman'][Math.abs(index)%4];
}
export function npcTemplate(loader,role,index,loadArchive,THREE){
 const legacyId=legacyOccupation(role,index);
 if(THREE&&new URLSearchParams(location.search).has('legacyNPCs')&&legacyId)return legacyCivilian(loader,legacyId,loadArchive,THREE).catch(e=>{console.warn('Legacy civilian fallback',e);return npcTemplate(loader,role,index,loadArchive)});
 const id=npcChoice(role,index);
 if(!templates.has(id))templates.set(id,(async()=>{
 const files=await loadArchive('./assets/npcs/packs/Last_Eire_NPC_Animated.zip');
 const key=Object.keys(files).find(k=>k.split('/').pop().toLowerCase()===id+'.glb');
 if(!key)throw Error('Missing NPC archive member '+id);
 const b=files[key],asset=await loader.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
 let mesh=false;asset.scene?.traverse(o=>{if(o.isSkinnedMesh)mesh=true});
 if(!mesh||!asset.animations?.length)throw Error('NPC lacks animated mesh '+id);
 return asset;
 })().catch(e=>{templates.delete(id);throw e}));
 return templates.get(id);
}

async function archiveModel(loader,loadArchive,path,filename){
 const files=await loadArchive(path),key=Object.keys(files).find(k=>k.split('/').pop().toLowerCase()===filename.toLowerCase());
 if(!key)throw Error('Missing '+filename);
 const b=files[key];return loader.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
}
export function legacyOccupation(role,index=0){
 return {Farmer:'male',Cook:'female',Medic:'scientist',Builder:'builder',Mechanic:'car_mechanic_or_plumber',Guard:'alan_survivorrigged'}[role]||null;
}
export function legacyCivilian(loader,id,loadArchive,THREE){
 const key='legacy-'+id;
 if(!templates.has(key))templates.set(key,(async()=>{
 let target,lastError;for(const pack of (['male','female'].includes(id)?['01','02']:['02','01'])){try{target=await archiveModel(loader,loadArchive,'./assets/npcs/packs/Last_Eire_NPC_Rigged_'+pack+'.zip',id+'.glb');break}catch(e){lastError=e}}if(!target)throw lastError;
 if(!templates.has('universal-source'))templates.set('universal-source',archiveModel(loader,loadArchive,'./assets/animations/packs/Last_Eire_Animation_Assets.zip','UAL1_Standard.glb').catch(e=>{templates.delete('universal-source');throw e}));
 const source=await templates.get('universal-source');
 const animationModule=await import('./retarget.js?v=startup-64');
 try {
 target.animations=animationModule.retargetRotations(THREE,source.scene,target.scene,source.animations);
 } catch(error) {
 const humanoid=await import('./humanoid-retarget.js');
 target.animations=humanoid.retargetHumanoid(THREE,source.scene,target.scene,source.animations);
 }
 if(!target.animations.some(c=>/idle/i.test(c.name))||!target.animations.some(c=>/walk/i.test(c.name)))throw Error('Missing retargeted locomotion');
 return target;
 })().catch(e=>{templates.delete(key);throw e}));
 return templates.get(key);
}
