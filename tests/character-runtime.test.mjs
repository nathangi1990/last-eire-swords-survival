import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
test('legacy retargeting runtime modules parse',()=>{for(const p of ['src/characters/retarget.js','src/characters/npc-templates.js'])assert.equal(spawnSync(process.execPath,['--check',p]).status,0,p)});
test('legacy retargeting is opt-in and has animated fallback',()=>{const s=readFileSync('src/characters/npc-templates.js','utf8');for(const marker of ["has('legacyNPCs')","retargetRotations(THREE,source.scene,target.scene,source.animations)","return npcTemplate(loader,role,index,loadArchive)","Missing retargeted locomotion"])assert.ok(s.includes(marker),marker)});

import {companionStep,nearestDanger} from '../src/characters/lilo-companion.js';
test('Lilo follows at bounded speed and stops nearby',()=>{const d={x:0,z:0};assert.equal(companionStep(d,{x:1,z:0},.1,()=>true),null);const p=companionStep(d,{x:10,z:0},1,()=>true);assert.ok(Math.hypot(p.x,p.z)<=.321);assert.equal(companionStep(d,{x:10,z:0},.1,()=>false),null)});
test('Lilo tracks nearest infected within alert radius',()=>{assert.equal(nearestDanger({x:0,z:0},[{position:{x:20,z:0}}]),null);assert.equal(nearestDanger({x:0,z:0},[{position:{x:8,z:0}},{position:{x:3,z:0}}]).distance,3)});

test('convoy crew and one-time delivery reward integration remain wired',()=>{const s=readFileSync('src/world/world.js','utf8');for(const marker of ["convoyCrew(g,'male'","convoyCrew(g,'alan_survivorrigged'","c.mixer.uncacheRoot(c.model)","j.protection==='secured'&&amount","j.protection='rewarded'","j.protection='secured'"])assert.ok(s.includes(marker),marker)});

import {factionProfile,factionProduction} from '../src/characters/faction-profile.js';
test('faction specialties are stable and production preserves input',()=>{const rates={food:4,water:3,materials:2};assert.equal(factionProfile('applewood').personality,'Agricultural');assert.deepEqual(factionProduction('applewood',rates),{food:5,water:3,materials:2});assert.equal(rates.food,4);assert.equal(factionProduction('airside',rates).materials,3)});
test('convoy ambush is guarded by persisted shipment flag',()=>{const s=readFileSync('src/world/world.js','utf8');assert.ok(s.includes("j.ambush||"));assert.ok(s.includes("j.ambush=true;saveStory()"))});
