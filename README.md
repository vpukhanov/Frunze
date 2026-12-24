# Frunze · Yaroslavl

[**Play Frunze in your browser**](https://vpukhanov.github.io/Frunze/) · [Compare buildings](https://vpukhanov.github.io/Frunze/buildings/) · [Offline download](https://github.com/vpukhanov/Frunze/releases/latest) · [Start beside a car](https://vpukhanov.github.io/Frunze/#drive) · [Visit the bus stop](https://vpukhanov.github.io/Frunze/#bus) · [Ride a bus](https://vpukhanov.github.io/Frunze/#ride) · [Cross the Dunayka](https://vpukhanov.github.io/Frunze/#bridge)

Explore **0.4656 km²** of Yaroslavl around Prospekt Frunze. Walk along the avenue, take a car out of the service yard or fly over the rooftops. The seven-sided boundary includes the footbridge and an extra 37,121 m² east of the original walk. One game unit is one metre.

![Driving in the service yard](Unity/Images/Driving.jpg)

**First visit** · The Unity Web player downloads about 113 MB. Use a recent WebGL 2 browser and give the game focus. On a phone, turn the screen sideways. To play without a connection, extract the offline ZIP and open **Play Frunze.html** in a desktop browser.

* **Walk and fly.** Use WASD or the arrow keys to move. Hold Shift to move faster. Press J to switch on the jetpack, rise with Space or E and descend with Q or C. Press J again to land.
* **Drive.** Face moving traffic and press E to flag down a vehicle. Stand beside a slow or stopped vehicle and press E to take the wheel. Use W to accelerate, A and D to turn, S to brake and then reverse, Space for a hard stop, Q for the horn and C to cycle through chase, driver and bonnet views. Select reverse to see the camera guides bend as you steer. At parking speeds, a Front or Rear reading estimates how much farther you can travel at that steering angle. Press E again to pull up and get out. If passengers are boarding, press E to request the seat. Stay beside that bus until the doors clear, or press E again to cancel.
* **Ride as a passenger.** At a departure stop, press **T** to wait for the next bus. It opens its doors and takes you to the next stop. Look around, press **C** to switch sides and watch the distance count down. Try [Dyadkovo to Leskova](https://vpukhanov.github.io/Frunze/#ride) or the [return trip](https://vpukhanov.github.io/Frunze/#ride-back).
* **Serve a stop.** In a bus, follow the yellow stop marker on the minimap. Pull up parallel to the kerb and hold the brake at the stop. When both doors close you can continue along the avenue. See the [transit guide](Unity/Transit.md).
* **Explore.** M opens the map. V opens the street comparisons. H hides the interface, R resets the walk or returns a vehicle to its pickup position, and Esc opens the menu. See the [Unity guide](Unity/README.md) for gamepad and touch controls.
* **Inspect the buildings.** Press **B** on foot to start the building tour, then **[** or **]** to switch views. Or browse [91 matched comparisons](https://vpukhanov.github.io/Frunze/buildings/) without loading the game. Drag the handle and choose **Play this view** to explore that spot. Try [the Wildberries stairs](https://vpukhanov.github.io/Frunze/#view=shop23a), [the restaurant entrance](https://vpukhanov.github.io/Frunze/#view=pizzanorth), [the pharmacy](https://vpukhanov.github.io/Frunze/#view=pharmacy), [Ilyinsky Lane 25](https://vpukhanov.github.io/Frunze/#view=packages), [the construction site](https://vpukhanov.github.io/Frunze/#view=eastport) or [the tyre workshop](https://vpukhanov.github.io/Frunze/#view=shinkoin). See [references and reconstruction limits](SOURCES.md).
* **Leave local notes.** Run [the review tool](review/README.md), then open [the map](http://127.0.0.1:48377/). Use a pin for a location, an area for a group of buildings or an extension to propose more walkable land. Saved notes stay on your computer and are excluded from Git and Pages. Press **B** to compare the [35 buildings](http://127.0.0.1:48377/#buildings) or open a saved outline to compare just the models inside it. Select **Comment on building** to include the footprint and viewing angle in a new review.

| [Take the wheel](https://vpukhanov.github.io/Frunze/#drive) | [Catch the next bus](https://vpukhanov.github.io/Frunze/#bus) |
| --- | --- |
| ![Liftback in driver view](Unity/Images/Cabin.jpg) | ![Passengers at the stop](Unity/Images/Boarding.jpg) |

## Inside the project

| Work | Location |
| --- | --- |
| Unity game | `Unity/` |
| [Standalone comparisons](tools/architecture/review/index.html) | Open the HTML from a local clone with its neighbouring images and script. |
| Blender files | [District](models/Frunze.blend), [35 building overlays](tools/architecture/Buildings.blend), [Nine vehicle interiors and bodies](models/Coachwork.blend) |
| Local map comments and playable extensions | `review/` |
| Shared geographic data, meshes, imagery and audio | `assets/` |
| Survey, projection, terrain, OSM, Blender builders and photo references | `tools/` |
| Standalone browser game | `src/`, `tools/build.mjs` |

## Parallel chats

Start new local chats in this Frunze project. Use distinct areas for concurrent edits. Changes on disk are shared, chat messages are separate. Tell another chat to read `review/data/feedback.geojson` for the saved requests. Read high-priority active notes first. An **extension** requests new playable territory, including when its comment is empty. Merge it with the existing coverage and rebuild terrain, buildings, visuals, movement, navigation and review geometry together. Walk and fly across the former edge. Keep the user's feedback file and statuses separate from the compiled coverage.

The coordinates in the review file are GeoJSON pairs in longitude, latitude order. The Blender and browser plane uses X east and Y north relative to 57.578° N, 39.913° E. Unity uses X east, Y up and Z north. See `tools/geo.py` and `src/elevation.js` for the shared conversion and height interpolation.

## Standalone browser edition

The Unity Web player includes the latest architectural detail and articulated pedestrians. The separate Three.js edition shares the terrain, new boundary, bridge, navigation and base Blender models. It retains simpler building and character rendering.

For the original walking edition, use Node 22.13+ and run `npm ci`, `npm test`, then `npm run dev` from this folder. `npm run build` packs the entire world for offline use. The editable base scene is [models/Frunze.blend](models/Frunze.blend).

## Editing the shared reconstruction

Use [SOURCES.md](SOURCES.md) for the evidence behind the relief, map data and building designs. [Unity/Design.md](Unity/Design.md) records the visual and movement direction.

* **Shape or material change in Blender.** Edit the object in collection 01, 02 or 03 of a copy of the provided file. Keep its `asset` property, active UV layer, point colour attribute named `Finish` and material `layer` property. Apply modifiers before export. Run the command below with `--check` to compare the saved mesh bytes, then `--write` when the changes are intentional. The exporter preserves the key order and rejects missing or duplicate keys. Do not run a full procedural rebake over hand edits.
* **Footprints or terrain.** Use `tools/playable.py` for the perimeter, `tools/geo.py` for projection and the map extract, `tools/layout.py` for placement, `tools/heightfield.py` for the surface and `tools/ground.py` for the geometry. All coordinates are metric. The 8 m triangulation shares the same diagonal with the height sampler. Make any collision changes in the layout too.
* **Architectural details.** The Blender dispatcher in `tools/bake.py` selects the file for each OSM ID, with separate builders for the avenue, courtyards, retail sites, industrial areas, garages, construction and skyline. `tools/model.py` holds the mesh and binary export routines. `tools/graphics.py` can rebuild the sign, foliage and window atlases with a bold Cyrillic TrueType font supplied in `SIGN_FONT`. All source assets required to run and build the game are included.
* **Detailed Unity façades.** Use the [building library](tools/architecture/Buildings.blend) and [fitting instructions](tools/architecture/README.md). The extra detail is installed on top of the matching base meshes.
* **Another district.** Extend the OSM and elevation sources if existing data does not cover the new perimeter. Check the 970 m land margin, 1,120 m detail mask, 1,280 m minimap and 2 km elevation span in the generators. Revisit the site-specific placements, viewpoints and points of interest for the new extent.

### Toolchain

Use Python 3.12 in a virtual environment for data preparation and Blender 5.3 for geometry. Install the pinned tools with `python -m pip install -r tools/requirements.txt`. They operate on the bundled local sources. Playing the game and opening the Unity scene require no Python imaging packages. The Blender scripts use its bundled NumPy. Run these commands from the project folder using the appropriate Blender executable on your system.

```sh
# Manual model edits only. --check is read-only and fails if any catalog has changed.
blender --background models/Frunze.blend --python-exit-code 1 --python tools/export_edits.py -- --check

# OR a full regeneration from the geographic inputs and procedural model sources.
python tools/layout.py
python tools/check_entrances.py
blender --background --factory-startup --python-exit-code 1 --python tools/bake.py
blender --background --factory-startup ../Frunze.blend --python-exit-code 1 --python tools/finish_scene.py

# Near-distance vehicles for Unity
blender --background --factory-startup --python-exit-code 1 --python tools/coachwork.py
node tools/instruments.mjs

# After a layout or mesh update
npm run navigation
npm test
npm run build
python tools/unity_sync.py
```

`tools/frontages.py` joins entrance treads to paths and vehicle aprons. Remeasure them with `ArchitectureTest.Entries` when changing the location of a building or stair. To export another editable copy of the cars, add `-- --library ../Fleet.blend` to the coachwork command and choose an unused filename.

After syncing the survey, follow [the Unity rebuild order](Unity/README.md#rebuilding-the-scene) to regenerate the base scene, reinstall the fitted buildings, rebuild the controls and verify the playable edge.

For live Blender MCP use, run `runpy.run_path("/absolute/path/to/tools/bake.py")["bake"]("all", True)` after importing `runpy`. This builds an isolated scene and writes the adjacent Blender library. Use the background finish step once to add the workspace and initial view. The current Blender session keeps its own scene.

The geographic source and all compiled meshes are already in the repository. Normal browser development needs Node only. To regenerate the Poly Haven layers, `node tools/materials.mjs <dir>` takes the 1K JPEG files named `<asset>_Diffuse.jpg`, `<asset>_nor_gl.jpg` for the first eight and the tonemapped sky named `kloofendal_48d_partly_cloudy_puresky.jpg`. [See the asset links](SOURCES.md).
