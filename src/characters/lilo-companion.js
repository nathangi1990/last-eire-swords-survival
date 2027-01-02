export function companionStep(dog,player,dt,clear){
 const dx=player.x-dog.x,dz=player.z-dog.z,d=Math.hypot(dx,dz);
 if(d<=2.2)return null;
 const step=Math.min(d-2,Math.max(0,Math.min(.1,dt))*3.2);
 if(!step)return null;
 for(const angle of [0,.6,-.6,1.2,-1.2]){
 const a=Math.atan2(dx,dz)+angle,x=dog.x+Math.sin(a)*step,z=dog.z+Math.cos(a)*step;
 if(clear(x,z))return {x,z,heading:a};
 }
 return null;
}
export function nearestDanger(dog,enemies,radius=18){
 let best=null,dist=radius;
 for(const e of enemies){const p=e.position||e,d=Math.hypot(p.x-dog.x,p.z-dog.z);if(d<dist){dist=d;best={distance:d,x:p.x,z:p.z};}}
 return best;
}
