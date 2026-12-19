# Water and natural environment

Implement after castle development. All districts: ridge, town, rivervalley, boroimhe, airside, manor, brackenstown, applewood, centre, airport.

1. Acquire separate OSM snapshots for natural=water, waterway=river/stream/canal/drain/ditch, landuse=reservoir, and water multipolygon relations. Preserve IDs, geometry, relation outer/inner rings, attribution and snapshot date. Existing building/highway snapshots do not contain complete water data. Validate coverage and geometry; no invented water bodies. Include Ward River and Broadmeadow River where mapped.
2. Render polygons with holes and ribbons for centerlines without mapped banks, using tagged width where available or clearly estimated widths. Deduplicate polygon/line overlap. Add mobile-friendly ripples, bank vegetation, shallow edge shading and weather-dependent surface appearance. Avoid expensive real-time reflections by default.
3. Add water collision shared by player, zombies and NPCs; preserve bridge crossings using mapped bridge tags and test connectivity. Do not treat all roads crossing water as bridges. Flat terrain remains a limitation until elevation data is added. No swimming until explicitly designed.
4. Store per-district snapshots locally in repository, load independently of building data, retain playable map if water unavailable. Display water counts and source status. Add preview for major rivers and test Android frame rate, memory and collision.
5. Later terrain elevation, wetlands, parks and shoreline detail. No paid services required; OSM attribution retained.
