export function npcLOD(distance,{mobile=false,previous=null,available=[0,1,2],enabled=true}={}){
 if(!enabled||!Number.isFinite(distance)||distance<0)return null;
 const [near,mid,far]=mobile?[12,28,55]:[20,45,85],h=mobile?2:4;
 if(distance>far+(previous!==null?h:0))return null;
 let tier=distance<=near?0:distance<=mid?1:2;
 if(previous===0&&distance<=near+h)tier=0;
 if(previous===1&&distance>near-h&&distance<=mid+h)tier=1;
 if(previous===2&&distance>mid-h)tier=2;
 return available.includes(tier)?tier:available.filter(x=>x>=tier).sort((a,b)=>a-b)[0]??null;
}
