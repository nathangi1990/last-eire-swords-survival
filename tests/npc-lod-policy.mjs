import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
const source=await readFile(new URL('../src/rendering/npc-lod-policy.js',import.meta.url),'utf8');
const {npcLOD}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
assert.equal(npcLOD(10),0);assert.equal(npcLOD(30),1);assert.equal(npcLOD(60),2);assert.equal(npcLOD(90),null);
assert.equal(npcLOD(22,{previous:0}),0);assert.equal(npcLOD(26,{previous:0}),1);
assert.equal(npcLOD(15,{mobile:true}),1);assert.equal(npcLOD(60,{mobile:true}),null);
assert.equal(npcLOD(10,{available:[1,2]}),1);assert.equal(npcLOD(60,{available:[0]}),null);
assert.equal(npcLOD(1,{enabled:false}),null);console.log('NPC LOD policy tests passed');
