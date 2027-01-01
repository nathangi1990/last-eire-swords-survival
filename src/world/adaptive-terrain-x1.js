// True-scale terrain: one world metre per elevation metre, all maps.
export function adaptiveScale(lat,lon){return 1}
export function adaptiveHeight(model,area){return (x,z)=>model.height(x,z)}
