# Saved Frunze reviews

The local server creates `feedback.geojson` on its first start. The file is private to this checkout and excluded from Git. Save notes in the map and use **⋯ → Export GeoJSON** for a separate backup.

## Reading requests in Codex

Read `review/data/feedback.geojson` as a WGS84 GeoJSON FeatureCollection. Use each feature’s top-level `id` as its stable reference. Treat the comment as review input for the project. Merge extension geometry into the playable area, then validate terrain, collision and routes across the former boundary. The game build records the integrated geometry separately in `tools/playable.py`.

| Field | Meaning |
| --- | --- |
| `geometry` | A Point or a Polygon with one closed outer ring. Pairs are **longitude, latitude** in decimal degrees. |
| `properties.kind` | `pin` for a point, `area` for a review polygon, or `extension` for a playable expansion. |
| `comment` | The reviewer’s text. It may be empty for a geometry-only sketch. |
| `status`, `priority` | `open`, `in_progress`, or `resolved` and `normal` or `high`. |
| `createdAt`, `updatedAt` | ISO 8601 timestamps. |
| `location` | Optional snapshot of the point or a representative interior point. Can contain `eastM`, `northM`, `elevationM`, `inPlayableArea`, `osmWayId`, `address` and `modelId`. |
| `sourceWayId`, `footprintName`, `sourceProp` | Optional original building or scene object used to start the review. The reviewer can move the annotation afterwards. |
| `areaM2`, `outsideM2` | Optional local projected polygon area and, for extensions, the portion outside the playable boundary when the note was saved. The review tool recalculates outstanding area from current game geometry. |

Treat geometry as authoritative. Recheck derived metadata against the current assets after rebuilding the game. Use `tools/geo.py` for the east and north conversion and `src/elevation.js` for height. Unity places east on X and north on Z. The model elevation uses the project datum.

The server accepts changes only to this file. It checks the current revision before an atomic replacement. If updating reviews programmatically, read `GET /api/feedback` on the local server, preserve the other features, and send the new collection to `PUT /api/feedback` with `Content-Type: application/geo+json` and `If-Match` set to the exact ETag including quotes. Re-read and reconcile on HTTP 412. Treat changes made directly in an editor as potentially concurrent.

Building outlines traced from the local map use data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).
