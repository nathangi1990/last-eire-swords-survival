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

## Gameplay roadmap after migration acceptance

R20.4f resident simulation; R20.4g shipment improvements; R20.4h moving convoys; R20.4i construction; R20.5 regional systems and integration, performance and persistence improvements. Subsequent work includes convoy protection and expanded physical workers/facilities. Version sequencing is provisional; preserve existing functionality first.

## Licensing

See [credits](credits.html) and [third-party notices](THIRD_PARTY_NOTICES.md). Preserve OpenStreetMap attribution and asset redistribution rights; no extracted Google Maps assets. Maintain the free-budget deployment.
