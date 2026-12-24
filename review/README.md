# Frunze map review

На Mac откройте **Start Review.command** и перейдите на [карту замечаний](http://127.0.0.1:48377/#reviews/active). Через поле **Адрес или координаты** можно найти «Фрунзе 51», «Frunze 51» или указать пару координат, например `57,57672; 39,91910`. Для точной копии файла с заметками выберите **Действия с заметками → Экспорт GeoJSON**. Заметки хранятся на этом компьютере. Доступ к локальной карте из интернета закрыт.

Double-click **Start Review.command** on this Mac. Open [the local review map](http://127.0.0.1:48377/) if your browser does not open automatically. If the same map server is already running, the launcher opens that instance. Keep its Terminal window open during review. Control-C stops a server you launched there.

Alternatively, run this from the Frunze project folder with Python 3.9 or later on macOS or Linux.

```sh
python3 -B review/server.py --open
```

The Python standard library is enough. The server binds only to 127.0.0.1 on this device. The map works independently of the Unity game on port 48375 and the standalone browser edition on port 48376. If another application occupies the review port, choose another with `--port 48379`.

## Compare the expansion

Choose [**Added land**](http://127.0.0.1:48377/#coverage) at the lower left. Teal shows the marked Dunayka extension (37,121 m²). Amber marks another 5,801 m² for the paved connection from Yaroslavskaya Street to Frunze Avenue. Blue adds 10,600 m² for the city-bound Leskova stop and its street approaches. The dashed line marks the old edge and the solid purple outline is the playable perimeter. This view temporarily hides reviews. Choose **Done** or press **Esc** to restore them. Select **Mapped area** for the current coordinates and area change. The comparison uses the compiled survey, so deleting or moving a comment never removes playable land.

## Verify a group of reviews

Open [Unresolved reviews](http://127.0.0.1:48377/#reviews/active) to see open and in-progress notes, with high priority first. [All reviews](http://127.0.0.1:48377/#reviews) also shows resolved notes. Neither link contains review text or coordinates. Reloading with a draft restores the draft first.

Look for the thumbnail, building names and number of available views under each comment. Search by address, building name, OSM way, comment or review ID. The filters select whole reviews. For example, finding a building inside a saved area keeps the other buildings in that area together.

Choose **Compare** at the top of the results. The viewer follows the filtered reviews in order, skips duplicate buildings and starts at the saved angle when available. It covers fitted models with comparison images. Unmatched notes still appear in the list. To check just one outline, open the individual review instead. Browsing keeps the original notes and their statuses intact.

## Compare the buildings

Choose **Buildings** or press **B** to browse [all 40 detailed building footprints](http://127.0.0.1:48377/#buildings). The comparison uses paired renders from the game. Reload the page after a rebuild to see newly added views. The server only offers complete before and after pairs. Drag the divider to see the original on the left and the current model on the right. Use up and down to change buildings and left and right to switch angles. When the divider has focus, left and right move it. On phones, use the selectors above and below the picture.

* **Inspect an area.** Open a saved polygon and choose **Compare buildings** to see the fitted models it intersects, including partially covered wings. Dragging the corners updates the selection. The button also appears when you inspect one of those buildings or mark a pin on it.
* **Flag a detail.** Choose a view and press **Comment on building**. This starts a separate local note that follows the model footprint. Add your comment and choose **Save review**. The note stores the OSM way and comparison ID. Open that note again and choose **Use this view** to change its reference. Save to keep the new angle.
* **Check the location.** Choose **On map** to inspect the footprint, or **In game** to open the local Unity player at that exact camera. The game’s **B** key toggles the 101-view tour. Use **[** and **]** or the on-screen arrows to move between stops. For example, [Ilyinsky Lane 25](http://127.0.0.1:48375/#view=packages) starts at the parcel shops.
* **Check the reference.** The link beside **In game** follows the selected angle. It opens a photograph, panorama, listing or aerial map in a new tab. The two comparison images are game renders. Photo dates indicate upload or publication. The real camera can be in a different position, and hidden elevations and some fittings are estimates. Switching views does not contact those sites.
* **Link to a view.** A link such as [Leskova construction site](http://127.0.0.1:48377/#buildings/920041902/skeleton) contains a public building and view identifier. It contains no annotations. Opening and closing the comparison leaves the current edit untouched.

## Mark a location

1. Drag to pan, scroll or pinch to zoom, and use the focus button to return to the playable area. Search in English or Russian, by a building’s OSM way ID, or by a coordinate pair such as `57.5803425, 39.9136245`.
2. In **Pan**, select a building to inspect its address, model ID, terrain elevation and available street panorama. Choose **Add pin here** or **Use building outline**. Turn on **Model footprints** or **Scene objects** in Layers to inspect project geometry. Zoom in to select individual objects.
3. **Pin** marks a point. **Area** outlines a review polygon. **Extension** marks land to add to the game in dashed teal. Place three or more corners, then choose **Finish** or tap the first corner. Extension corners snap to the current boundary. Hold Alt or Option to place one freely.
4. Write a comment, choose priority and status, then **Save review**. The editor shows the amount of new land and recognizes extensions already present in the game. Use **Copy reference** to request the terrain, structures and route update in Codex. Reload this map after the build. The label **Included in this map** and copied instructions then reflect the current coverage, even for older reviews.
5. Select a saved mark or open **Reviews**. Drag its pin or corners, use **+** on an edge to insert a corner, or enter precise values under **Pin coordinates** or **Edit corners**. Save changes when finished. On smaller screens, scroll within the lower panel to reach extra controls.

The purple line follows the current game survey in `assets/world.json.gz`. The three additions bring the playable area to 0.482 km². The coordinate display uses latitude first. The saved GeoJSON uses longitude first. Local distances and areas use the project’s metre grid, most accurate near the district.

| Key | Action |
| --- | --- |
| B | Compare buildings |
| V, P, A, E | Pan, Pin, Area, Extension |
| / | Search |
| F, +, − | Fit mapped area, zoom in, zoom out |
| Backspace, Enter | Undo a corner or finish a shape while drawing |
| Command-Enter or Control-Enter | Save the current review |
| Esc, ? | Close or cancel, show help |

## Visit a review in Unity

Run **Play Frunze.command** from the neighbouring **Frunze Web** folder to start the optional [local Unity player](http://127.0.0.1:48375/). Select a saved pin or inspect any location within the playable outline and choose **Visit in game**. The game finds nearby clear ground.

**Fly over area in game** opens a saved polygon from above. If an area comment crosses the boundary, **Fly over mapped part** opens a viewpoint inside the overlap when one is available. The label shows the mapped percentage and how much remains outside. The full outline stays on the review map. An **Extension** gets a game link once its entire outline is playable. Save edits before visiting the updated shape.

The review server checks the local player’s health on request. The location stays in the browser fragment as latitude, longitude and viewing radius. It carries no comment text, status, priority or ID. The review map works independently when the game is closed.

## Share work with another project chat

After saving, choose **Copy reference** or open the saved item and select **Copy reference for Codex**. Paste it into a chat working in this checkout. For the whole list, use **⋯ → Copy prompt for Codex** or ask directly.

> Read `review/data/feedback.geojson`. Start with high-priority open and in-progress reviews. Incorporate extensions into the playable map, including terrain, models, collision and routes. Verify the expanded boundary in the game and review map.

The map never sends a message or changes game files. [The data guide](data/README.md) describes the fields and revision checks.

## Local storage and backups

Save submits a note to the server. The server stores `review/data/feedback.geojson` in the [local review folder](data/README.md), checks for concurrent edits, and replaces the file atomically. Other tabs update automatically. If someone edits the same note, choose **Load latest** or **Save as new** to preserve both versions. During a disconnect, restart the server and retry saving. The browser keeps an unsaved draft in tab session storage across reloads when available. Save before closing your tab.

**⋯ → Export GeoJSON** downloads all saved reviews. **Import GeoJSON** merges new feature IDs after confirmation and skips existing IDs. It accepts Point and simple Polygon features in WGS84 near Frunze, individually or in a FeatureCollection. A polygon must have one closed ring without crossings or holes. A missing kind defaults to pin or area. Use `properties.kind` equal to `extension` for playable extensions. Reviews are limited to 5,000 features, 10,000 vertices per polygon, 10,000 characters per comment and 8 MiB total. The review file is ignored by Git.

## Maps and privacy

The comparison images are local Unity renders from `tools/architecture/review/`. The map only loads an external reference when you open a source link. The default map renders the project’s `tools/map.osm.json.gz` extract locally. A faint grid indicates incomplete coverage beyond the extract. The server also reads `assets/world.json.gz` and the project fonts. Model footprints and object locations describe the reconstruction. They may differ from current street conditions. If the model file is unavailable, local street review still works.

To plan beyond the extract, enable **Layers → Online street map**. Only then does the browser request visible tiles directly from OpenStreetMap. This reveals the viewed map region to the tile service. The app sends no comments with those requests. Network failure returns to the local layer. There is no tile prefetching, archival download, account, or telemetry. External panorama and map links open only when selected.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). The optional online layer uses the [OpenStreetMap tile service](https://operations.osmfoundation.org/policies/tiles/).

## Tests

Run these commands from `review/`. Tests use private temporary files under `.scratch/`. The browser suites require Playwright with the corresponding browser installed and available to Node. They block all external requests.

```sh
python3 -B test_server.py -v
node test_geo.mjs
python3 -B test_server.py --browser chromium
python3 -B test_server.py --browser webkit
```

For a separate manual test map that persists across restarts, run `python3 -B server.py --scratch --port 48378` and visit [the scratch map](http://127.0.0.1:48378/). This mode uses `.scratch/feedback.geojson` and shows **Test data** in the header.
