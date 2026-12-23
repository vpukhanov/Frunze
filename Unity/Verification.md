# Frunze verification

The reference build uses Unity 6000.7.1f1 on Apple Silicon with URP and a separate Web player. These are development checks on this district. Performance depends on the browser, device, resolution and graphics driver.

## Reproduce the checks

Use the `run_scene_tool` helper in the [Unity guide](README.md#rebuilding-the-scene) with the Frunze scene open. In Edit mode run the architecture and shader checks. For the gameplay scripts, enter Play mode, let the world finish loading and run one script at a time. The tests move the player and may move vehicles. Restart Play mode between tests for independent runs. Leave Play mode without saving simulated changes.

| Check | Observed result |
| --- | --- |
| ArchitectureTest.Run, Entries, Shops and Shaders | 35 fitted shells and 35 detail sets, six glass meshes. 41 roof points matched the model colliders. All 51 residential and 19 commercial approaches were clear. 119 other envelopes retained. Checked material variants on Metal and GLES3. |
| DrivingTest.Parking | Checked all 483 parked vehicles from an on-foot approach. Each can move at least a metre in one direction and offers an exit. |
| DrivingTest.Run | A liftback travelled 29.72 m, steered, stopped, reversed, switched view, let the driver out and accepted the driver again. |
| DrivingTest.Hail | Signalled a moving liftback from the kerb. It stopped in 3.1 s, with a 2.49 m gap to the following vehicle. Drove away, then dismounted. |
| DrivingTest.Route | Served two stops using the brake. The test held the vehicle during the 10 s first exchange and drove the remaining 260.44 m to the second stop. |
| DrivingTest.Bus | Two people got off and two boarded the first bus. The test waited for the door to clear, took over the bus, drove 12.84 m, exited and re-entered. |
| TransitTest.Run | A six-minute simulation served four stops with 42 arrivals, 65 boardings and 66 alightings. The result depends on when the simulation starts. |
| RoutesTest.Run | 90 walking routes with 2,117 links over 38.4 km and 90 flights were exercised on the extended perimeter. |
| Browser | Tested the compressed Web player under a project subdirectory. Confirmed rendered vehicle bodies in Chromium and touch-mode WebKit, as well as movement, view changes and exit. The single-file edition also ran offline in both engines. |

The [building comparison](../tools/architecture/review/index.html) uses 70 pairs of views from matching positions. It checks the visual change against the earlier game. The [source ledger](../SOURCES.md) distinguishes observed details from inferred sides, interiors and heights.

## Visual review

These are a self-assessment of the release captures on a five-point scale. Five means a strong result for the intended street exploration, with remaining limits noted separately.

| Criterion | Score | Evidence and limits |
| --- | ---: | --- |
| Palette discipline | 4 | A common warm action colour, neutral panels and cool glass in the [avenue view](Images/Avenue.jpg). Tree greens are quite saturated. |
| Style uniformity | 4 | Shared surface shading, scale and signs tie the [street and vehicles](Images/Vehicle.jpg) together. Peripheral buildings have simpler surfaces. |
| Lighting depth | 4 | Contact shading, cast shadows, window recesses and sky reflections are visible in the [yard](Images/Driving.jpg). Glass uses approximated reflections. |
| Silhouette | 4 | Balconies, roof furniture, wheels and cabin shapes read from street height. Distant trees and cars have fewer contours. |
| UI intentionality | 4 | The [start view](Images/Avenue.jpg) offers a direct choice of walking, mapping and driving. The touch layout works best in landscape. |
| Feedback visibility | 4 | A vehicle prompt becomes a speed and gear readout, with an exit action in the same location. Transfer waits and obstructions have status messages. |

## Stage for GitHub Pages

Run from the repository root with Python 3.9 or later and a configured Unity CLI. Choose an empty directory outside the source checkout.

```sh
python3 tools/pages.py --out ../FrunzePages
python3 -m http.server 8000 --bind 127.0.0.1 --directory ../FrunzePages
```

For a previously built player that already uses hashed filenames and decompression fallback, add `--from-build <build-folder>`. Verify loading, then test `#drive`, `#bus` and `#bridge`. The static tree includes credits, type licences and a `.nojekyll` file. Only this tree is served on Pages. The map editing service and its local feedback file are separate from the game.
