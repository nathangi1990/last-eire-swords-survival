// Candidate mapping only: never apply an ambiguous bone match automatically.
export function canonicalBone(name){
 let s=name.toLowerCase().replace(/^mixamorig[:_]?|^valvebiped[._]?bip01[._]?|^bip01[._]?/,'').replace(/[^a-z0-9]/g,'');
 const aliases={pelvis:'hips',lclavicle:'leftshoulder',rclavicle:'rightshoulder',lupperarm:'leftarm',rupperarm:'rightarm',lforearm:'leftforearm',rforearm:'rightforearm',lhand:'lefthand',rhand:'righthand',lthigh:'leftupleg',rthigh:'rightupleg',lcalf:'leftleg',rcalf:'rightleg',lfoot:'leftfoot',rfoot:'rightfoot'};
 return aliases[s]||s;
}
export function candidateBoneMap(sourceNames,targetNames){
 const map={},missing=[],ambiguous=[];
 for(const name of sourceNames){const matches=targetNames.filter(n=>canonicalBone(n)===canonicalBone(name));if(matches.length===1)map[name]=matches[0];else if(matches.length)ambiguous.push(name);else missing.push(name)}
 return {map,missing,ambiguous};
}
