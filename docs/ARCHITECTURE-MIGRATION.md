# Architecture migration

Baseline: 6d9f217134efa0158be2bbbc39ff7480e02e0502. Main remains unchanged.

Target: assets/characters/{player,named-npcs,zombies}, assets/npcs, assets/vehicles, assets/buildings, assets/environment, assets/animations, assets/manifests, src/cache, previews, tests and archive.

Inventory: 835 blobs, no exact duplicate SHA groups in returned tree. Historical revisions are not proven redundant.

Migration gates: extract and license-check source packs; inventory runtime dependencies including dynamic URLs and ZIP loaders; migrate references and preserve historical links; validate HTTP assets and browser gameplay on desktop and mobile; benchmark before/after; only then remove obsolete paths. Preserve Supabase and saves. Do not publish restricted review assets in new runtime directories.

No runtime files moved yet. ZIPs may be runtime dependencies; do not relocate without checking loaders.

## Root source-pack candidates (not approved for removal)
- `Last_Eire_NPC_Inventory.json` → `archive/asset-source-packs/Last_Eire_NPC_Inventory.json`
- `Last_Eire_NPC_facial_refinement_v7.zip` → `archive/asset-source-packs/Last_Eire_NPC_facial_refinement_v7.zip`
- `Last_Eire_NPC_material_refinement_v6.zip` → `archive/asset-source-packs/Last_Eire_NPC_material_refinement_v6.zip`
- `Last_Eire_NPC_mobile_v2.zip` → `archive/asset-source-packs/Last_Eire_NPC_mobile_v2.zip`
- `Last_Eire_NPC_rigged_v3.zip` → `archive/asset-source-packs/Last_Eire_NPC_rigged_v3.zip`
- `Last_Eire_NPC_seam_repair_v5.zip` → `archive/asset-source-packs/Last_Eire_NPC_seam_repair_v5.zip`
- `Last_Eire_NPC_texture_fix_v4.zip` → `archive/asset-source-packs/Last_Eire_NPC_texture_fix_v4.zip`
- `Last_Eire_NPC_textured_v1.zip` → `archive/asset-source-packs/Last_Eire_NPC_textured_v1.zip`
- `Last_Eire_animation_expansion.zip` → `archive/asset-source-packs/Last_Eire_animation_expansion.zip`
- `NPC_Assets_Part_01.zip` → `archive/asset-source-packs/NPC_Assets_Part_01.zip`
- `NPC_Assets_Part_02.zip` → `archive/asset-source-packs/NPC_Assets_Part_02.zip`
- `NPC_Assets_Part_03.zip` → `archive/asset-source-packs/NPC_Assets_Part_03.zip`
- `NPC_Review_Small_Files.zip` → `archive/asset-source-packs/NPC_Review_Small_Files.zip`
- `Wasteland_Sentinel_development_v2_v5.zip` → `archive/asset-source-packs/Wasteland_Sentinel_development_v2_v5.zip`
- `apocalyptic_survivor.glb.part01` → `archive/asset-source-packs/apocalyptic_survivor.glb.part01`
- `apocalyptic_survivor.glb.part02` → `archive/asset-source-packs/apocalyptic_survivor.glb.part02`
- `last-eire-animated-zombies.zip` → `archive/asset-source-packs/last-eire-animated-zombies.zip`
- `last-eire-bonus-01.zip` → `archive/asset-source-packs/last-eire-bonus-01.zip`
- `last-eire-bonus-02.zip` → `archive/asset-source-packs/last-eire-bonus-02.zip`
- `last-eire-bonus-03.zip` → `archive/asset-source-packs/last-eire-bonus-03.zip`
- `last-eire-environment-part-1.zip` → `archive/asset-source-packs/last-eire-environment-part-1.zip`
- `last-eire-environment-part-2.zip` → `archive/asset-source-packs/last-eire-environment-part-2.zip`
- `last-eire-environment-part-3.zip` → `archive/asset-source-packs/last-eire-environment-part-3.zip`
- `last-eire-interiors-01.zip` → `archive/asset-source-packs/last-eire-interiors-01.zip`
- `last-eire-settlement-01.zip` → `archive/asset-source-packs/last-eire-settlement-01.zip`
- `last-eire-vehicle-assets.zip` → `archive/asset-source-packs/last-eire-vehicle-assets.zip`
- `last-eire-vehicles-01.zip` → `archive/asset-source-packs/last-eire-vehicles-01.zip`
- `last-eire-vehicles-02.zip` → `archive/asset-source-packs/last-eire-vehicles-02.zip`
- `shrub_02_1k.gltf.zip` → `archive/asset-source-packs/shrub_02_1k.gltf.zip`
- `shrub_03_1k.gltf.zip` → `archive/asset-source-packs/shrub_03_1k.gltf.zip`
- `shrub_04_1k.gltf.zip` → `archive/asset-source-packs/shrub_04_1k.gltf.zip`
- `swords-castle-textures.zip` → `archive/asset-source-packs/swords-castle-textures.zip`
