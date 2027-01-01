import {NPC_MODELS} from './npc-model-registry.js';
const templates=new Map();
export function npcChoice(role,index=0){const id=role==='Medic'?'scientist':role==='Mechanic'?'car_mechanic_or_plumber':role==='Guard'?'alan_survivorrigged':index%2?'female':'male';return NPC_MODELS.find(m=>m.id===id);}
export function npcTemplate(loader,role,index){const m=npcChoice(role,index);if(!m)return Promise.resolve(null);if(!templates.has(m.id))templates.set(m.id,loader.loadAsync('./'+m.path).catch(e=>{templates.delete(m.id);throw e}));return templates.get(m.id);}
