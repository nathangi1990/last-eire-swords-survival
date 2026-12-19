# Open-world mission discovery

The standalone mission menu remains a development/testing harness. The eventual campaign is a continuous open world. Rescue objectives are not exposed on the radar until the player accepts a request from an interactable NPC.

## Quest lifecycle
Undiscovered → offered through proximity interaction → accepted or declined → objective located → obstacle resolved → escort/carry → safe-house extraction → reward and follow-up dialogue. Declining leaves the offer available. Accepted quests persist across sessions. Completed quests cannot award rewards twice.

## UI
Nearby quest giver: amber speech bubble; Talk button appears within interaction range. Dialogue includes request, approximate area, accept and not now. On acceptance only, reveal blue rescue objective or approximate search area on radar. Red enemies, green safe house, white player remain consistent. Track one active quest at a time; journal holds other accepted quests. Unknown exact locations use a search radius until discovered.

## Examples
Parent missing child near a tree; owner reports dog trapped in parked car or house; friend injured beneath fallen branch; resident requests evacuation of family. NPCs can give follow-up base defence and supply quests. Rescued adults may become settlement allies. Carrying reduces movement and restricts combat. Tool requirements and interactions reuse the environmental interaction system.

## Implementation plan
1. Quest definitions and persistent state; proximity dialogue and accept/decline.
2. Gate radar objective and spawn/activate rescue scenario on acceptance without restarting world.
3. Integrate mapped safe houses, obstacle interactions, escort and carrying; return to exploration after extraction.
4. Quest journal, rewards, settlement recruitment and district progression.
5. Test mobile dialogue layout, declined offers, save/reload, duplicate rewards, mission failure and radar visibility.

This is a design specification, not implemented gameplay. No paid services required.
