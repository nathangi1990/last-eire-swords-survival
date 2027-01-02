const templates=new Map();
export function npcChoice(role,index=0){
 const roles={Medic:'doctor',Builder:'construction-worker',Mechanic:'construction-worker',Electrician:'construction-worker',Guard:'soldier',Scavenger:'runner-woman',Trader:'business-man',Leader:'business-man',Farmer:'casual-man',Cook:'casual-woman'};
 return roles[role]||['casual-man','casual-woman','business-man','runner-woman'][Math.abs(index)%4];
}
export function npcTemplate(loader,role,index,loadArchive){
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
