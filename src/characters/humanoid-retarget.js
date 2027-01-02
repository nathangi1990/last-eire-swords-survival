import {mapHumanoidBones} from './humanoid-map.js';
// Experimental: transfer local rotation deltas through rest-world bone axes.
// No root translation or scale transfer; target proportions remain unchanged.
export function retargetHumanoid(THREE,source,target,clips){
 const a=mapHumanoidBones(source),b=mapHumanoidBones(target);
 for(const [label,m] of [['source',a],['target',b]]) {
 const blocking=m.ambiguous.filter(role=>role!=='upperChest');
 if(m.missing.length||blocking.length)throw Error(label+' incomplete humanoid mapping: '+[...m.missing,...blocking].join(', '));
 // Optional ambiguous upper chest remains unmapped; never guess a joint.
 }
 source.updateMatrixWorld(true);target.updateMatrixWorld(true);
 const mappings=new Map();
 for(const [role,src] of a.bones){
 const dst=b.bones.get(role);if(!dst)continue;
 const sw=src.getWorldQuaternion(new THREE.Quaternion()),dw=dst.getWorldQuaternion(new THREE.Quaternion());
 const basis=dw.clone().invert().multiply(sw);
 mappings.set(src.name,{dst,rest:src.quaternion.clone().invert(),basis,inverse:basis.clone().invert()});
 }
 return clips.map(clip=>{
 const tracks=[];
 for(const track of clip.tracks){
 if(!track.name.endsWith('.quaternion'))continue;
 const m=mappings.get(track.name.slice(0,-11));if(!m)continue;
 const values=track.values.slice(),q=new THREE.Quaternion();
 for(let i=0;i<values.length;i+=4){
 q.fromArray(values,i).premultiply(m.rest).premultiply(m.basis).multiply(m.inverse).premultiply(m.dst.quaternion).normalize().toArray(values,i);
 }
 tracks.push(new THREE.QuaternionKeyframeTrack(m.dst.name+'.quaternion',track.times.slice(),values));
 }
 return new THREE.AnimationClip(clip.name,clip.duration,tracks);
 }).filter(c=>c.tracks.length);
}
