# Finding an exit from a parking space

[Try the Bondarny car park](https://vpukhanov.github.io/Frunze/#lot) · [Try the workshop](https://vpukhanov.github.io/Frunze/#shinko) · [Geometry and sources](../bondarny_references.md)

The game has 500 parked vehicles with nine body types. Each one has a route from its original bay to a lane of Frunze Avenue. Get in with **E** and use **Find exit**, **T** or the left trigger. The gold line means drive forward. A coral section and **REVERSE** tell you when to back up. There is no automatic steering. Keep watching the road for people and vehicles.

The guide is available near the original parking space with the minimap enabled. **T** hides the line. A map pin takes priority. The route ends on the avenue or after a detour of about 11 m. **R** returns you to your pickup spot if it is clear. Vehicles moved during play, passing traffic and buses have no preset departure at their new positions.

## Building the routes

Ordinary Web and Mac builds use the survey already committed to the project. Recompute the routes after moving buildings, changing obstacles, changing car geometry or moving parked cars. Use a C++20 compiler, Node, Python and the [asset tool dependencies](../requirements.txt). From the repository root run

```sh
python tools/unity_sync.py --keep-audio
python tools/drive/generate.py --workers 4
python tools/unity_sync.py --keep-audio
```

The first sync writes the positions, walls and channels into the Unity survey. The second packs the new directions. The Python tool works in a temporary folder and replaces `exits.txt` after every route is present. Use `--output` to compare a candidate separately. Set `CXX` to choose a compiler.

* [generate.py](generate.py) reconstructs the initial car hulls, scenery, street furniture, fencing, water and playable edge. It samples clearance every 0.2 m and prepares a 0.4 m cost grid that favours roads, paved lots, wider clearances and the approach from Yaroslavskaya.
* [plan.cpp](plan.cpp) works back from both carriageways to estimate the remaining cost. A hybrid A* search then drives a full oriented hull forward and backward. It uses the car's wheelbase and five steering curvatures. Each motion follows a rear-axle arc. The solver samples turns more densely than straight lines and checks the chosen sequence a second time. The search favours fewer steering changes and fewer gear changes. The goal requires forward motion aligned with the carriageway and an endpoint beyond the workshop connection.
* [exits.txt](exits.txt) stores one line per bay with the index, model, start east and north, angle, half wheelbase, step length, target east and north, arrival angle and a string of commands. Angles increase from east towards north in radians. Digits 0–4 are forward and 5–9 are reverse. Each group runs from right lock through straight to left lock. These paths are specific to the Frunze survey. Update the grid span, obstacles, lane direction, join threshold and vehicle dimensions if the district or fleet changes.
* [ExitGuide.cs](../../Unity/Frunze/Assets/Frunze/Play/ExitGuide.cs) reconstructs the selected line on demand. It follows the nearest part of a short window along the route. The game runs no path search while the player is driving.

The 0.4 m grid guides the search. For final alignment, the solver projects the unrounded car centre onto the directed segments in the selected carriageway. It accepts forward approaches within 42 cm and 6.8° of the local tangent. The Unity integration check allows 50 cm after simulating every steering input.

## Verifying the result in Unity

In fresh Play mode use the [scene helper](../../Unity/README.md#rebuilding-the-scene) with `run_scene_tool RoadTest Shortcuts` and `run_scene_tool RoadTest Run`. The second test disables traffic and pedestrians temporarily. It approaches and enters each car, drives with the same throttle, braking and steering controls as the player, checks the guidance and arrival, then uses the normal recovery and exit actions. It fails on a collision, excessive deviation, incorrect gear prompt or wrong-way finish.

All 500 departures passed over 62,822 segments and 100.07 km of rear-axle travel. The largest measured deviation at a segment boundary was 4.91 cm. Every car finished within 43 cm of its lane centre. The median plan used 17 groups of steering and gear inputs. The separate shortcut test drove the crossover 43.38 m through the gate with people and traffic enabled.

These are game routes. Some cross dirt aprons, parking lots and unmarked verges. Their purpose is to establish a way out of the game geometry. They carry no real-world access or road-rule information.
