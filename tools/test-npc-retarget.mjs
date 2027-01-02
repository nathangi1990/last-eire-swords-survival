import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {retargetHumanoid} from '../src/characters/humanoid-retarget.js';
import {retargetRotations} from '../src/characters/retarget.js';
globalThis.self=globalThis;
globalThis.createImageBitmap=async()=>({width:1,height:1,close(){}});
const loader=new GLTFLoader();
async function load(zip,member){
 const bytes=execFileSync('unzip',['-p',zip,member],{maxBuffer:100*1024*1024});
 return loader.parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'');
}
function members(zip){return execFileSync('unzip',['-Z1',zip],{encoding:'utf8'}).trim().split('\n');}
const pack='assets/npcs/packs/Last_Eire_NPC_Rigged_01.zip';
const anim='assets/animations/packs/Last_Eire_Animation_Assets.zip';
const source=await load(anim,members(anim).find(x=>x.endsWith('/UAL1_Standard.glb')||x==='UAL1_Standard.glb'));
const report=[];
const packs=fs.readdirSync('assets/npcs/packs').filter(x=>/rigged.*\.zip$/i.test(x)).map(x=>'assets/npcs/packs/'+x);
for(const pack of packs)for(const member of members(pack).filter(x=>x.toLowerCase().endsWith('.glb'))){
 let available=[];
 try{
 const target=await load(pack,member);
 let clips;
 try{clips=retargetRotations(THREE,source.scene,target.scene,source.animations);}
 catch{clips=retargetHumanoid(THREE,source.scene,target.scene,source.animations);}
 available=clips.map(c=>c.name);
 const mixer=new THREE.AnimationMixer(target.scene);
 for(const type of ['idle','walk','run']){
 const clip=clips.find(c=>new RegExp(type==='run'?'run|sprint|jog':type,'i').test(c.name));
 if(!clip||!clip.validate())throw Error('Missing or invalid '+type);
 mixer.clipAction(clip).play();mixer.update(0.25);mixer.stopAllAction();
 }
 report.push({member,clips:clips.map(c=>c.name),ok:true});
 }catch(e){report.push({pack,member,available,ok:false,error:String(e)});}
}
fs.writeFileSync('npc-retarget-report.json',JSON.stringify(report,null,2));
console.log(JSON.stringify(report));
if(report.length!==6||report.some(r=>!r.ok))process.exitCode=1;
