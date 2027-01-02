export function diplomacyDecision({standing=50,trade=false,alliance=false,suspended=false,rival=false,peace=false,trustA=0,trustB=0,pactA=false,pactB=false}){
 if(suspended||rival&&!peace)return null;
 if(!trade&&standing>=60&&Math.min(trustA,trustB)>=40)return 'trade';
 if(trade&&!alliance&&standing>=80&&Math.min(trustA,trustB)>=70&&pactA&&pactB)return 'alliance';
 return null;
}
export function resourceRequest(p,q){return ['food','water','materials'].find(k=>p[k]>=55&&q[k]<=25)||null}
