// Explicit aliases only; ambiguous matches are rejected rather than guessed.
const aliases = {
 hips:['hips','pelvis'], spine:['spine','spine01'], chest:['chest','spine1','spine02'],
 upperChest:['upperchest','spine2','spine03','spine4'], neck:['neck','neck01','neck1'], head:['head','head1'],
};
for (const side of ['left','right']) {
 const s=side[0];
 for (const [part,names] of Object.entries({
 shoulder:['shoulder','clavicle'], upperArm:['arm','upperarm'], lowerArm:['forearm','lowerarm'],
 hand:['hand'], upperLeg:['upleg','thigh','upperleg'], lowerLeg:['leg','calf','shin','lowerleg'],
 foot:['foot','ankle'], toe:['toebase','toe','toe0']
 })) aliases[side+part[0].toUpperCase()+part.slice(1)]=names.flatMap(n=>[side+n,n+side,s+n,n+s]);
}
export function normalizeBoneName(name){
 return name.toLowerCase().replace(/^.*[:|]/,'').replace(/^valvebiped[_. -]*/,'').replace(/_\d+(?:_\d+)?$/,(suffix,offset,whole)=> /^(?:spine|neck)_0[123]$/.test(whole)?suffix:'').replace(/^(mixamorig\d*|armature|bip001|bip01|bip|def)[_. -]*/,'').replace(/[^a-z0-9]/g,'');
}
export function mapHumanoidBones(root){
 const candidates=new Map();
 root.traverse(b=>{
 if(!b.isBone)return;
 const name=normalizeBoneName(b.name);
 for(const [role,names] of Object.entries(aliases)) if(names.includes(name)){
 if(!candidates.has(role))candidates.set(role,[]);
 candidates.get(role).push(b);
 }
 });
 const bones=new Map(), ambiguous=[];
 for(const [role,items] of candidates) if(items.length===1)bones.set(role,items[0]);else ambiguous.push(role);
 const required=['hips','head','leftUpperArm','rightUpperArm','leftLowerArm','rightLowerArm','leftUpperLeg','rightUpperLeg','leftLowerLeg','rightLowerLeg'];
 return {bones,ambiguous,missing:required.filter(role=>!bones.has(role))};
}
