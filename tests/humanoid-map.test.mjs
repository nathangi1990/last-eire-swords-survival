import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const {mapHumanoidBones,normalizeBoneName}=await import('data:text/javascript;base64,'+readFileSync(new URL('../src/characters/humanoid-map.js',import.meta.url)).toString('base64'));
const root=names=>({traverse(fn){for(const name of names)fn({name,isBone:true})}});
test('normalizes namespaced Mixamo bones',()=>assert.equal(normalizeBoneName('mixamorig:LeftArm'),'leftarm'));
test('maps different naming conventions',()=>{
 const a=mapHumanoidBones(root(['mixamorig:Hips','LeftArm','RightForeArm','thigh.L','calf.R']));
 assert.equal(a.bones.get('hips').name,'mixamorig:Hips');
 assert.equal(a.bones.get('leftUpperArm').name,'LeftArm');
 assert.equal(a.bones.get('rightLowerArm').name,'RightForeArm');
 assert.equal(a.bones.get('leftUpperLeg').name,'thigh.L');
 assert.equal(a.bones.get('rightLowerLeg').name,'calf.R');
 assert.ok(a.missing.includes('head'));
});
test('rejects ambiguous aliases',()=>{
 const a=mapHumanoidBones(root(['LeftArm','upper_arm.L']));
 assert.ok(a.ambiguous.includes('leftUpperArm'));
 assert.equal(a.bones.has('leftUpperArm'),false);
});
