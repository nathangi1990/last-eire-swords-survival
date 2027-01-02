import {NPC_MODELS} from './npc-model-registry.js';
const templates=new Map();
export function npcChoice(role,index=0){
 const roles={Medic:'scientist',Mechanic:'car_mechanic_or_plumber',Electrician:'car_mechanic_or_plumber',Builder:'builder',Guard:'alan_survivorrigged',Scavenger:'cardboard_backpack_survivor',Farmer:'male',Cook:'female'};
 const id=roles[role]||['male','female','female_survivor_in_a_post-apocalyptic_setting','alan_survivorrigged'][Math.abs(index)%4];
 return NPC_MODELS.find(m=>m.id===id);
}
export function npcTemplate(loader,role,index){
 const m=npcChoice(role,index);if(!m||!m.enabled)return Promise.resolve(null);
 if(!templates.has(m.id))templates.set(m.id,loader.loadAsync('./'+m.path).then(asset=>{
 let mesh=false;asset.scene?.traverse(o=>{if(o.isMesh)mesh=true});
 if(!mesh)throw Error('NPC asset has no mesh: '+m.id);
 return asset;
 }).catch(e=>{templates.delete(m.id);throw e}));
 return templates.get(m.id);
}
