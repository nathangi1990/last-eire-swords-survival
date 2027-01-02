import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
test('legacy retargeting runtime modules parse',()=>{for(const p of ['src/characters/retarget.js','src/characters/npc-templates.js'])assert.equal(spawnSync(process.execPath,['--check',p]).status,0,p)});
test('legacy retargeting is opt-in and has animated fallback',()=>{const s=readFileSync('src/characters/npc-templates.js','utf8');for(const marker of ["has('legacyNPCs')","retargetRotations(THREE,source.scene,target.scene,source.animations)","return npcTemplate(loader,role,index,loadArchive)","Missing retargeted locomotion"])assert.ok(s.includes(marker),marker)});
