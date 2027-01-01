import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const source=fs.readFileSync(new URL('../world-l37a-r204e.js',import.meta.url),'utf8');
const names=['propertyCondition','propertyDefenseLevel','propertyWorkers','propertyWorkerLimit','propertyOutput','propertyProduction','moraleEfficiency','settlementDemand','vehicleOverlap','vehicleCondition','enginePerformance','damageEngine','vehicleProtectionBreached','changePropertyWorkers'];
// Extract the existing pure rules, not a second implementation.
function extract(name){
 const start=source.indexOf('function '+name+'(');
 assert.ok(start>=0,name);
 const end=source.indexOf('function ',start+9);
 return source.slice(start,end<0?undefined:end).trim();
}
const context=vm.createContext({settlement:{people:0,dogs:0,morale:60},properties:{},toast:()=>{},assigned:()=>0,gameStorage:{setItem:()=>{}},refreshSettlement:()=>{},propertyListButton:{onclick:()=>{}}});
for(const name of names)vm.runInContext(extract(name),context);
const run=code=>JSON.parse(JSON.stringify(vm.runInContext(code,context)));
assert.equal(run('propertyCondition({condition:-10})'),0);
assert.equal(run('propertyCondition({condition:120})'),100);
assert.equal(run('propertyCondition({})'),100);
assert.equal(run('propertyDefenseLevel({defense:9})'),3);
assert.equal(run('propertyDefenseLevel({defense:-1})'),0);
assert.equal(run('propertyWorkers({workers:9})'),4);
assert.equal(run('propertyWorkers({workers:2.9})'),2);
assert.equal(run('propertyWorkerLimit({beds:2})'),2);
assert.equal(run('propertyWorkerLimit({beds:8})'),4);
assert.deepEqual(run('settlementDemand()'),{food:0,water:0});
assert.deepEqual(run('settlement.people=7;settlement.dogs=4;settlementDemand()'),{food:5,water:5});
assert.deepEqual(run("properties={a:{role:'Workshop',workers:2},b:{role:'Food supply depot',workers:3},c:{role:'Medical post',workers:1}};propertyProduction()"),{materials:4,metal:2,food:9,medicine:2});
assert.deepEqual(run('settlement.morale=20;propertyProduction()'),{materials:2,metal:1,food:4,medicine:1});
assert.deepEqual(run('settlement.morale=90;propertyProduction()'),{materials:5,metal:2,food:11,medicine:2});
console.log('Settlement rule checks passed (14 assertions)');

assert.equal(run('vehicleOverlap(0,0,0,2,4,0,0,0,2,4)'),true);
assert.equal(run('vehicleOverlap(0,0,0,2,4,5,0,0,2,4)'),false);
assert.equal(run('vehicleOverlap(0,0,0,2,4,2,0,0,2,4)'),false);
assert.equal(run('vehicleOverlap(0,0,0,2,4,1,0,Math.PI/2,2,4)'),true);
assert.equal(run('var car={userData:{}};enginePerformance(car)'),1);
assert.equal(run('damageEngine(car,60);enginePerformance(car)'),.625);
assert.equal(run('damageEngine(car,100);vehicleCondition(car).engine'),0);
assert.equal(run('enginePerformance(car)'),0);
assert.equal(run('vehicleProtectionBreached(car)'),false);
assert.equal(run('vehicleCondition(car).leftWindow=0;vehicleProtectionBreached(car)'),false);
assert.equal(run('vehicleCondition(car).leftDoor=0;vehicleProtectionBreached(car)'),true);
console.log('Vehicle geometry, engine damage and protection checks passed (11 assertions)');

run("settlement.people=3;properties={a:{beds:2,workers:0}};changePropertyWorkers('a',1);0");
assert.equal(run('properties.a.workers'),1);
run("changePropertyWorkers('a',1);changePropertyWorkers('a',1);0");
assert.equal(run('properties.a.workers'),2);
run("changePropertyWorkers('a',-1);changePropertyWorkers('a',-1);changePropertyWorkers('a',-1);0");
assert.equal(run('properties.a.workers'),0);
run("settlement.people=0;changePropertyWorkers('a',1);0");
assert.equal(run('properties.a.workers'),0);
console.log('Resident assignment capacity and population guards passed (4 assertions)');
