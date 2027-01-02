import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
function readGLB(zip,entry){const r=spawnSync('unzip',['-p',zip,entry],{maxBuffer:80*1024*1024});assert.equal(r.status,0,entry);const b=r.stdout;assert.equal(b.toString('ascii',0,4),'glTF');return JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)))}
function bones(d){return d.skins[0].joints.map(i=>d.nodes[i].name)}
test('legacy civilian skeletons match universal animation bone names',()=>{
 const source=readGLB('assets/animations/packs/Last_Eire_Animation_Assets.zip','quaternius/Unreal-Godot/UAL1_Standard.glb');
 const zip='assets/npcs/packs/Last_Eire_NPC_Rigged_01.zip';
 const listing=spawnSync('unzip',['-Z1',zip],{encoding:'utf8'}).stdout.split(/\r?\n/);
 for(const id of ['female','male']){const entry=listing.find(n=>n.split('/').pop()===id+'.glb');assert.ok(entry,id);const target=readGLB(zip,entry);assert.deepEqual(bones(target),bones(source));console.log(id,'matching bones',bones(target).length,'source clips',source.animations.length);}
});

import {candidateBoneMap} from '../src/characters/bone-map.js';
test('report actual legacy custom skeleton mapping coverage',()=>{
 const source=readGLB('assets/animations/packs/Last_Eire_Animation_Assets.zip','quaternius/Unreal-Godot/UAL1_Standard.glb');
 const wanted=['scientist','builder','alan_survivorrigged','car_mechanic_or_plumber'];
 const found=new Set();
 for(const zip of ['assets/npcs/packs/Last_Eire_NPC_Rigged_01.zip','assets/npcs/packs/Last_Eire_NPC_Rigged_02.zip']){
 const entries=spawnSync('unzip',['-Z1',zip],{encoding:'utf8'}).stdout.split(/\r?\n/);
 for(const id of wanted){const entry=entries.find(n=>n.split('/').pop().toLowerCase()===id+'.glb');if(!entry)continue;const target=readGLB(zip,entry);const report=candidateBoneMap(bones(source),bones(target));console.log(JSON.stringify({id,...report}));found.add(id);}
 }
 assert.equal(found.size,wanted.length,'All four custom rigs must be inspected');
});
