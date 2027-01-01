import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const source=fs.readFileSync(new URL('../world-l37a-r204e.js',import.meta.url),'utf8');
const names=['propertyCondition','propertyDefenseLevel','propertyWorkers','propertyWorkerLimit','propertyOutput','propertyProduction','moraleEfficiency','settlementDemand'];
// Extract the existing pure rules, not a second implementation.
function extract(name){
 const start=source.indexOf('function '+name+'(');
 assert.ok(start>=0,name);
 const end=source.indexOf('function ',start+9);
 return source.slice(start,end<0?undefined:end).trim();
}
const context=vm.createContext({settlement:{people:0,dogs:0,morale:60},properties:{}});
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
