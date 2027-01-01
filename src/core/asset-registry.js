export const ASSETS = Object.freeze({
  "vehicles": "./assets/vehicles/packs/last-eire-vehicles-02.zip",
  "castle": "./assets/buildings/swords-castle/packs/swords-castle-textures.zip",
  "player": "./assets/characters/player/models/Wasteland_Sentinel_animated_v6.glb",
  "animations": "./assets/animations/packs/Last_Eire_animation_expansion.zip",
  "playerLegacy": "./assets/characters/player/models/legacy/Wasteland_Sentinel_animated_v5.glb",
  "zombies": "./assets/characters/zombies/packs/last-eire-animated-zombies.zip",
  "interiors": "./assets/buildings/interiors/packs/last-eire-interiors-01.zip",
  "environment1": "./assets/environment/packs/last-eire-environment-part-1.zip",
  "environment2": "./assets/environment/packs/last-eire-environment-part-2.zip"
});
export function assetURL(id){if(!Object.hasOwn(ASSETS,id))throw new Error('Unknown asset: '+id);return ASSETS[id];}
export function shrubURL(id){if(!['02','03','04'].includes(id))throw new Error('Unknown shrub: '+id);return './assets/environment/vegetation/packs/shrub_'+id+'_1k.gltf.zip';}
