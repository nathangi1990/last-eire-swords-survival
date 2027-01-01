# Playable production candidate
Download the desktop playable artifact from the production candidate validation workflow. Extract it completely. Run `python -m http.server 8000` in the extracted directory. Open http://localhost:8000 on PC. On a phone connected to the same trusted Wi-Fi, use http://PC-LAN-IP:8000; allow Python through the private-network firewall if necessary. Stop the server after testing. Plain LAN HTTP does not support service workers on phones; test caching on HTTPS separately. Use guest mode because authenticated saves share the production backend. Do not expose the server to the internet.

## Acceptance checks
- District loading: all twelve maps, vegetation, water and crossings.
- Combat: fire, reload, reserve ammunition, zombie damage.
- Vehicles: enter, steer, brake, fuel, collision, exit.
- Buildings: enter, stairs, exit, clear, claim, save and reload.
- Named NPCs: model visibility, dialogue, missions and persistence.
- Performance: compare identical district, quality, resolution and gameplay conditions against live build.
- Record device, browser, district, settings, reproduction steps and screenshots for failures.

This is a test snapshot, not an approved production release.
