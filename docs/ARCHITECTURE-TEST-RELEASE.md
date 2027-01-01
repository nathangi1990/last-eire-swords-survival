# Restructuring test release checklist

Use the architecture-restructure branch; do not overwrite production.
Entry: game-l37a-r204e.html
Inspector: previews/characters/npc-inspector.html?model=0259

Local preview: from a checkout of this branch run python -m http.server 8000.
Open http://localhost:8000/previews/characters/npc-inspector.html?model=0259.
The game requires its existing authentication and network dependencies.

Before public deployment:
- Confirm Pages deployment configuration and avoid replacing main.
- Use isolated preview origin or scope to avoid service worker conflicts.
- Check account login and save compatibility without modifying production saves.
- Compare same district, resolution, quality and population on desktop and mobile.
- Record cold/warm startup, FPS, frame time, draw calls, triangles and textures.
- Check NPC appearance, animations, zombie variants, district transitions, vehicles, interiors and named missions.
- Verify no missing asset requests and audit legacy paths before deletion.

No measured performance result is implied by passing static validation.
