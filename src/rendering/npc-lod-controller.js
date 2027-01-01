import {npcLOD} from './npc-lod-policy.js';
export function createNpcLODController({load,attach,release,available=[0,1,2],mobile=false}){
 let current=null,tier=null,desired=null,revision=0,disposed=false,pending=false;
 async function update(distance,enabled=true){
  if(disposed)return;
  const next=npcLOD(distance,{mobile,previous:tier,available,enabled});
  if(next===desired&&(pending||next===tier))return;
  desired=next;const token=++revision;pending=false;
  if(next===null){if(current)release(current);current=null;tier=null;return;}
  if(next===tier)return;
  pending=true;let candidate;
  try{candidate=await load(next);}
  catch(e){if(token===revision){pending=false;desired=tier;}return;}
  if(disposed||token!==revision){if(candidate)release(candidate);return;}
  pending=false;if(!candidate){desired=tier;return;}
  const old=current;
  try{attach(candidate,old);}catch(e){release(candidate);desired=tier;return;}
  current=candidate;tier=next;if(old)release(old);
 }
 return {update,dispose(){disposed=true;revision++;if(current)release(current);current=null;tier=null;},get tier(){return tier;}};
}
export function transferAnimationPhase(oldAction,newAction){
 if(!oldAction||!newAction)return;
 const a=oldAction.getClip().duration,b=newAction.getClip().duration;
 if(a>0&&b>0)newAction.time=((oldAction.time%a+a)%a)/a*b;
}
