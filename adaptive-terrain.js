// Geographic prototype: broad zones, not parcel or road classification.
const zones=[
[53.445,-6.237,550,1.8],[53.4455,-6.2355,450,1.8],[53.4455,-6.217,450,1.8],
[53.4618,-6.245,450,1.8],[53.458,-6.239,400,1.8],[53.4705,-6.232,550,1.8],
[53.4575,-6.219,450,1.8],[53.45983,-6.22013,140,1.25],
[53.425,-6.25,2200,1]];
const smooth=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
export function adaptiveScale(lat,lon){let scale=3;for(const [a,b,r,s] of zones){const d=Math.hypot((lat-a)*111320,(lon-b)*111320*Math.cos(a*Math.PI/180));scale=Math.min(scale,3-(3-s)*(1-smooth((d-r*.55)/(r*.9))))}return scale}
export function adaptiveHeight(model,area){const datum=40,cos=111320*Math.cos(area.lat*Math.PI/180),originScale=adaptiveScale(area.lat,area.lon),offset=(model.origin-datum)*originScale;return (x,z)=>{const lat=area.lat-z/111320,lon=area.lon+x/cos;return (model.height(x,z)+model.origin-datum)*adaptiveScale(lat,lon)-offset}}
