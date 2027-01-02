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

import {diplomacyDecision,resourceRequest} from '../src/characters/faction-diplomacy.js';
test('autonomous trade respects trust, rivalry and suspension',()=>{const p={standing:65,trustA:45,trustB:45};assert.equal(diplomacyDecision(p),'trade');assert.equal(diplomacyDecision({...p,rival:true}),null);assert.equal(diplomacyDecision({...p,rival:true,peace:true}),'trade');assert.equal(diplomacyDecision({...p,suspended:true}),null)});
test('alliances require trade, mutual trust and pacts',()=>{const p={standing:85,trade:true,trustA:75,trustB:75,pactA:true,pactB:true};assert.equal(diplomacyDecision(p),'alliance');assert.equal(diplomacyDecision({...p,pactB:false}),null)});
test('resource requests require surplus and shortage',()=>{assert.equal(resourceRequest({food:55,water:40},{food:25,water:10}),'food');assert.equal(resourceRequest({food:54},{food:25}),null)});

import {specialistBenefits} from '../src/characters/specialist-benefits.js';
test('specialist benefits preserve legacy saves and require completed contracts',()=>{assert.deepEqual(specialistBenefits({jed:{stage:'complete'}}),{});assert.deepEqual(specialistBenefits({jed:{stage:'complete',requests:3},niall:{stage:'complete',requests:4},joe:{stage:'briefed',requests:9}}),{materials:1,electricity:2});assert.deepEqual(specialistBenefits({eoin:{stage:'complete',requests:2}}),{})});

test('asset recovery and preview cleanup remain wired',()=>{const n=readFileSync('src/characters/npc-templates.js','utf8'),w=readFileSync('src/world/world.js','utf8');assert.ok(n.includes("['02','01']"));assert.ok(n.includes('filename.toLowerCase()'));for(const marker of ['Invalid animated zombie',"dedicatedZombie(name)||dedicatedZombie('walker')",'d<35&&!g.userData.residentVisual','render.forceContextLoss()','cancelAnimationFrame(frame)'])assert.ok(w.includes(marker),marker)});
