# Last Éire – Swords Survival

Free-budget 3D survival game set in Swords, Ireland.

**Production:** [Play the game](https://nathangi1990.github.io/last-eire-swords-survival/) · GitHub Pages, branch `main` · R20.4e Living Settlements.

## Production architecture

- `index.html`: canonical entry and menu.
- `src/account/account.js`: authentication and save slots.
- `src/world/world.js`: 3D gameplay engine.
- `src/world/`, `src/core/`, `src/cache/`, `src/characters/`, `src/rendering/`: supporting modules.
- `assets/`: runtime assets and geography.
- `game-l37a-r204e.html`: compatibility redirect; retain existing bookmarks.
- `survival.html`: legacy offline prototype; not the main game.

Supabase project: `geawuhzpqlujsrruwdbl`. Account save slots use `survivor_save_slots`; guest progress is local. Do not change save keys or schemas during cleanup without a migration and recovery plan.

## Migration acceptance checklist

- [x] Restructured production promoted to main.
- [x] Canonical entry and R20.4e compatibility redirect present.
- [x] Pre-cleanup and pre-restructure archive branches retained.
- [x] Pages deployment successful for 035def7995456940e60c715d6b81b204fd5b283f.
- [ ] Verify latest production in a fresh browser on Android, iPhone and desktop.
- [ ] Verify authenticated save/continue across devices and guest local saves.
- [ ] Audit runtime asset paths, missing assets and remaining duplicate code.
- [ ] Regression-test all districts, travel, interiors, property claims, NPCs, missions, vehicles and castle gate/tunnel collision.
- [ ] Benchmark physical-device performance and repeated district transitions.
- [ ] Resolve regressions before adding gameplay features.

Rollback references: `archive/pre-cleanup-2027-01-01`, `archive/production-before-restructure-2027-01-01`, `release/restructured-production`. Do not delete these during cleanup.

## Production regression acceptance

Use the canonical root URL on Android Chrome, iPhone Safari and desktop. Test on a spare save slot; never delete existing player progress for testing.

| Gate | Acceptance criteria |
| --- | --- |
| Entry and menus | Account entry, guest entry, collapsed menus, release label, save-and-return, district camera selection; no developer overlay by default |
| Castle | Road-to-gate alignment, continuous masonry and floor, open/close/repair gate, passage in both directions, flat and elevated terrain |
| Diagnostics | Arrow expands/collapses statistics without firing or moving player; menu remains clear |
| Persistence | Save and continue in same slot; authenticated Android-to-desktop and reverse; guest local save survives reload |
| World | All district loads and travel, river crossings, interiors and stairs, property claims, named NPCs, missions, combat and vehicles |
| Performance | Compare FPS/frame time and resource counts after repeated district transitions on physical devices |
| Dependencies | Audit static and dynamic asset paths, licenses, missing resources and duplicates before deleting anything |

Keep R20.4e as the stabilization baseline until these gates pass. No schema changes or paid infrastructure are required for this checklist. Archive branches must remain intact. A source commit is not equivalent to a verified live deployment.

## Gameplay roadmap after migration acceptance

- R20.4f: visible residents, occupations and worker activity.
- R20.4g: physical supply shipments and delivery visibility.
- R20.4h: moving convoys, protection, breakdowns, delays and rescue.
- R20.4i: autonomous construction and settlement upgrades.
- R20.5: diplomacy, territorial control, patrols and regional emergencies.

Version sequencing is provisional; preserve existing functionality first.

## Licensing

See [credits](credits.html) and [third-party notices](THIRD_PARTY_NOTICES.md). Preserve OpenStreetMap attribution and asset redistribution rights; no extracted Google Maps assets. Maintain the free-budget deployment.

## Production audit — 2027-01-01

- Recursive main tree: 132 files, 361,457,360 bytes before this documentation update; no identical Git blob hashes across files.
- Both archive branches and release/restructured-production verified present.
- Canonical index and historical R20.4e redirect verified in source.
- Pages deployment 035def7995456940e60c715d6b81b204fd5b283f succeeded; subsequent bc5a27db4db52e121d9487338b984ba6d59bd9ff was in progress at audit time.
- Initial static import and asset literal review completed; dynamic archive members and runtime requests still require validation. Do not remove archives based on filename alone.
- Physical device and authenticated save acceptance remain open. No gameplay expansion until migration regressions are resolved.
