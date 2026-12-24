# Frunze in Unity

[Play on GitHub Pages](https://frunze.pukhanov.ru/) · [Driving](https://frunze.pukhanov.ru/#drive) · [Bus stop](https://frunze.pukhanov.ru/#bus) · [Passenger ride](https://frunze.pukhanov.ru/#ride) · [Bridge](https://frunze.pukhanov.ru/#bridge) · [Residents](https://frunze.pukhanov.ru/#residents) · [Building tour](https://frunze.pukhanov.ru/#view=packages)

![The avenue from the opening camera](Images/Avenue.jpg)

The interface starts in Russian. Select **Настройки → Язык → English** to use the English labels in this guide. See [languages and HUD text](Localization.md) for the source tables, fonts and checks.

Use **Start exploring** for the avenue or **Drive** to appear beside a parked vehicle. Walk up to a vehicle, face it and use **E**. Parked cars retain their location until a new session. When a moving vehicle is in view, use E to signal it. Wait for a safe stop and use E beside the vehicle to get in. You can request the seat during boarding. Stay close to the door to take over when the doors close. Use the normal movement controls to drive it away. Leaving a vehicle at speed starts a controlled stop. Press E again while stopping to cancel the exit. The player looks for a free place beside the vehicle and stays in the seat when both exits are blocked.

The [native Mac build](Mac.md) opens at Full quality. The Web player uses the same map and controls with its own graphics settings.

## Controls

| Action | Keyboard and mouse | Gamepad |
| --- | --- | --- |
| Walk or drive | WASD or arrows | Left stick |
| Look | Click to capture the mouse, or drag | Right stick |
| Run, accelerate faster or boost in flight | Hold Shift | Right trigger |
| Jump or rise | Space, or E while flying | A or right bumper in flight |
| Descend | Q or C | Left bumper |
| Toggle jetpack or land | J | Y |
| Flag down, get in or out | E | Right bumper |
| Find or hide a route to the avenue in a parked car | T | Left trigger |
| Wait for a bus or leave the queue at a departure stop | T | Left trigger |
| Change window seats on a bus | C | Y |
| Get off before departure with doors open | E | Right bumper |
| Brake and then reverse | Hold S | Stick down |
| Hard stop | Space | A |
| Cycle through follow, driver and bonnet views | C | Y |
| Horn | Q | Left bumper |
| Map and route | M | X or View |
| Street comparisons | V | D-pad up |
| Building tour on foot | B | Street comparisons → Building tour |
| Previous or next tour view | [ or ] | D-pad left or right |
| Reset walk, recover vehicle or return to departure stop | R | D-pad down |
| Hide interface | H | Right stick press |
| Menu, release pointer | Esc, Tab | Start, B |

Touch devices use the left stick to move, the right side to look and contextual buttons for the current activity. On a small screen, use landscape orientation. Press the map to set a pin. On foot the guide follows streets and paths. A bearing guides flight and driving. The district has a hard playable edge. The jetpack can cross the river and land on the banks, bridge or a suitable roof.

### Courtyards and time of day

Open **M → Courtyards & life** for ten neighbourhood destinations. Choose **Landmarks** for the original map list. A destination works with both **Route here** and **Go here**. In **Settings → Time of day**, choose the hour or enable **Day in 24 min**. The clock on the compass cycles presets when the pointer is free.

The [street life guide](StreetLife.md) includes morning, day, evening and night walks, what to look for and how to rebuild the routes and lamps.

[![Frunze Avenue after dark](Images/Night.jpg)](https://frunze.pukhanov.ru/#night)

### Building tour

Choose **Building tour** from Street references or press **B**. The arrows move through 101 viewpoints on 40 building footprints. Look around and move freely. The small camera on the tour bar returns you to the selected spot. Use **×** or press **B** again to dismiss the bar. Roof and upper-floor stops start the jetpack in hover. A [comparison](https://frunze.pukhanov.ru/buildings/#parcel49) opens at the same address through **Play this view**. Add a fragment such as `#view=parcel49` to a game link to start there directly.

### Finding the exit

At the [Bondarny car park](https://frunze.pukhanov.ru/#lot) press **E** beside the crossover. Use **T**, the left trigger or **Find exit** to show the route. Drive straight through the gate for about 40 m, then turn left. Try the [tyre workshop](https://frunze.pukhanov.ru/#shinko) for a tighter start. Steer right out of the yard and follow Yaroslavskaya Street to the junction.

Gold marks forward travel, coral marks reverse. The distance counts down to Frunze Avenue. The prompt changes when you need to change gear. **T** or the × next to the distance hides the guide. **R** returns an occupied car to its pickup spot when that spot is free.

The route starts near the original bay of each of the 500 parked vehicles. It works with the minimap enabled and no destination pin selected. Setting a pin replaces it. A large detour or reaching the avenue ends guidance. Watch for traffic, pedestrians and vehicles parked during the session. The [baked directions](../tools/drive/README.md) describe the starting layout.

### From the driver's seat

The follow camera lifts over parked cars, walls and fences at low speed. As you leave a bay, it settles back behind the vehicle. Use the mouse or right stick to look around.

Press **C** once after entering a car or bus. Steer to see the wheel turn. The instrument cluster shows road speed and gear. The screen shows your local map until reverse engages, when it shows the [space behind the rear bumper](Images/Reverse.jpg). The curves mark the path of the rear corners as you turn the wheel. You can turn your head with the mouse, the right stick or the right side of the screen. Press **C** again to move to the bonnet and once more to follow the vehicle from behind.

At parking speeds, watch below the speedometer for **Front** or **Rear**. This is the estimated travel remaining at the present steering angle until any part of your vehicle touches an obstacle. It includes the swing of the front bumper when reversing. The gauge appears within 2.6 m. It uses the current position of traffic, so check your mirrors for moving cars and pedestrians.

![A view from the driver's seat with the district reflected in the mirror](Images/Cabin.jpg)

### The street

The world streams from local assets. The Unity project has no linked Unity Cloud project, no player accounts and no game telemetry. The browser downloads the player from the host. Opening a map provider or street panorama is a separate user action. The project does not load the local review database when you play.

* **Vehicles.** Nine original Blender car models have a near model with glass, cabin, lamps, stamped panels and wheels, a street model and a distant silhouette. The active car uses a steering and wheelbase model, surface grade, traction, forward gears, reverse, braking, collision probes and camera clearance. Before the walk starts, the collision map replaces each generic parking space with the scaled footprint of the car there. Moving it updates walking obstacles and routes. The service brake, horn, doors, engine, road and impact sounds are synthesised locally.
* **Passengers.** An original seven-part Blender bus serves the [line 49 segment](Transit.md#riding-a-bus). Two of the four shelters display a countdown. The city-bound Leskova bus now crosses the junction to its [surveyed stop](../tools/leskova_stop.md). Each direction has a separate departure stop. A yellow symbol on the minimap marks the arrival platform. The route ends before the edge of the district.
* **Signals.** The Leskova and Dyadkovo junctions have separate traffic and pedestrian phases. Follow the changing lights when driving. Scheduled buses wait at red before approaching the platform.
* **Buses.** [Four scheduled stops](Transit.md) use walkable platforms, opening doors, boarding queues and returning vehicles. Follow the bus symbol on the minimap, pull up in the correct direction and hold the brake for parking assistance. The doors remain open until the passengers clear the steps. The simulated people and timetable illustrate street activity. They do not represent a live transit feed.
* **Residents.** The [resident system](Frunze/Assets/Frunze/Residents/README.md) combines articulated near pedestrians with cheaper distant models. They are fictional adults.
* **Buildings.** [Thirty-five fitted buildings](../tools/architecture/README.md) have separate close detail. The shopfronts let you see into furnished rooms. Courtyard paths and asphalt aprons connect 50 residential approaches and the west path at Ilyinsky Lane 21 to the street network. Building footprints are solid. The walk focuses on streets, courtyards, bridge approaches and accessible roofs.
* **Scale.** The playable district covers 482,005 m². The [source ledger](../SOURCES.md) covers map attribution, terrain processing, photographs and estimates.

![A liftback beside the service workshop](Images/Vehicle.jpg)

## Open the project

Open `Unity/Frunze` in Unity 6000.7.1f1 with Web Build Support. The URP scene is `Assets/Scenes/Frunze.unity`. Press Play. The saved scene, imported geometry and interface are already in the repository. Blender, Node and the GIS toolchain are needed only to regenerate their respective assets. Menu and touch layouts use uGUI with TextMesh Pro. Unity Input System bindings are shared across walking, flight and driving.

The local Web build uses gzip with matching HTTP headers. From the repository root, build and serve it with the installed Unity CLI.

```sh
unity build Unity/Frunze --profile "Assets/Settings/Build Profiles/WebGL.asset" \
  --output ../../WebPlayer --non-interactive --timeout 2400
python3 -B Unity/WebLauncher/serve.py --root WebPlayer --open
```

For Pages, use [the static player staging tool](../tools/pages.py). It creates a temporary project copy, enables Brotli compression with a JavaScript fallback and hashed file names, builds with the Web profile and stages a static site. Large data files travel as 8 MiB parts, with four requests in flight. The loader checks size, verifies SHA-256 when Web Crypto is available and retries a failed part up to twice. The offline packager verifies the hashes and puts the pieces back together.

The `gh-pages` branch holds the player and a [read-only building gallery](https://frunze.pukhanov.ru/buildings/). Its images load only if someone opens the gallery. The staging tool checks the public camera list against the Unity poses and copies only their paired renders and viewer code. The local review service and its annotations stay outside the site.

To generate a self-contained offline copy, package the staged site using the following commands. Open the resulting HTML file in a WebGL 2 browser. Save it to disk first on systems that display a file preview.

```sh
python3 tools/pages.py --out ../FrunzePages
python3 tools/offline.py --site ../FrunzePages --out "../Play Frunze.html"
```

## Rebuilding the scene

Use the Editor in **Edit mode** with the saved Frunze scene open. See [the courtyard kit](../tools/courtyards/README.md) for Blender regeneration and [pedestrian routes](StreetLife.md#how-the-systems-fit-together) for route rebaking. Save intentional manual edits before running the generators. Run only the steps needed for the change. Terrain, vehicle packet or source mesh changes start at the [shared rebuild instructions](../README.md#toolchain). The base scene generator runs before the architectural installer.

```sh
cd Unity/Frunze
run_scene_tool() {
  unity command --project-path "$PWD" script run --file "AgentScripts/$1.cs" \
    --entry "$1.$2" --timeout 150 --format json
}
unity command --project-path "$PWD" asset refresh
unity command --project-path "$PWD" script recompile --wait --timeout 140
run_scene_tool LocalPlayerSettings Apply
run_scene_tool InputBindings Apply
run_scene_tool BuildWorld Apply
run_scene_tool InstallArchitecture Apply
run_scene_tool VehicleMaterials Apply
run_scene_tool CourtyardMaterial Apply
run_scene_tool LampTest Bake
run_scene_tool ArchitectureTest Run
run_scene_tool ArchitectureTest Entries
run_scene_tool ArchitectureTest Shops
run_scene_tool StreetStepTest Run
run_scene_tool LocaleSetup Apply
run_scene_tool HudBuilder Apply
unity command --project-path "$PWD" scene save
```

`BuildWorld` resets the base building renderers, so reinstall the overlays afterwards. `VehicleMaterials` keeps instanced shader variants in Web builds. `HudBuilder` rebuilds the interface and audio bindings. Refresh local reflections with the [capture scripts](../tools/architecture/README.md#regenerate-local-reflections-or-comparisons) after changing a neighbourhood. The [verification log](Verification.md) describes the checks used for this version.
