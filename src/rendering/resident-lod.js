export function residentDetail(distance,mobile,enabled,previous=false){
 if(!enabled)return false;
 const limit=mobile?18:32;
 return distance<(previous?limit+4:limit);
}
export function residentAnimationInterval(distance,mobile){
 if(distance>(mobile?18:25))return Infinity;
 return distance<10?(mobile?1/30:1/60):(mobile?1/12:1/24);
}
