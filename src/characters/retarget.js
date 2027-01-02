// Rotation-only rest-pose correction for matching local bone hierarchies.
// Translation and scale tracks are deliberately excluded to preserve target proportions.
export function retargetRotations(THREE,source,target,clips){
 const collect=root=>{const m=new Map();root.traverse(o=>{if(o.isBone)m.set(o.name,o)});return m};
 const a=collect(source),b=collect(target);
 if(!a.size||a.size!==b.size)throw Error('Skeleton size mismatch');
 for(const [name,bone] of a){const other=b.get(name);if(!other|| (bone.parent?.isBone?bone.parent.name:null)!==(other.parent?.isBone?other.parent.name:null))throw Error('Skeleton hierarchy mismatch: '+name)}
 return clips.map(clip=>{
 const tracks=[];
 for(const track of clip.tracks){
 if(!track.name.endsWith('.quaternion'))continue;
 const name=track.name.slice(0,-11),src=a.get(name),dst=b.get(name);
 if(!src||!dst)continue;
 const values=track.values.slice(),inv=src.quaternion.clone().invert(),q=new THREE.Quaternion();
 for(let i=0;i<values.length;i+=4){q.fromArray(values,i);q.premultiply(inv).premultiply(dst.quaternion).normalize().toArray(values,i)}
 tracks.push(new THREE.QuaternionKeyframeTrack(name+'.quaternion',track.times.slice(),values));
 }
 return new THREE.AnimationClip(clip.name,clip.duration,tracks);
 }).filter(c=>c.tracks.length);
}
