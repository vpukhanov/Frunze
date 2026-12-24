# Frunze verification

The reference build uses Unity 6000.7.1f1 on Apple Silicon with URP and a separate Web player. These are development checks on this district. Performance depends on the browser, device, resolution and graphics driver.

## Reproduce the checks

Use the `run_scene_tool` helper in the [Unity guide](README.md#rebuilding-the-scene) with the Frunze scene open. In Edit mode run the architecture and shader checks. For the gameplay scripts, enter Play mode, let the world finish loading and run one script at a time. The tests move the player and may move vehicles. Restart Play mode between tests for independent runs. Leave Play mode without saving simulated changes.

| Check | Observed result |
| --- | --- |
| GlazingTest.Run | Verified the [Dunayka camera](https://frunze.pukhanov.ru/#windows) and the on/off contrast of all five signal lenses. Across the two visible façades, none of the 130 and 167 sampled windows was flat white on Mac, Chromium or WebKit. |
| [Russian and English](Localization.md) | Both tables were complete. A live language change preserved the route. The two languages passed the layout checks. |
| ArchitectureTest.Run, Entries, Shops and Shaders | 35 fitted shells and 35 detail sets, nine glass meshes. 47 roof probes matched the model colliders. This includes all three levels at Лента and its two raised plant banks. The loading yard passed 1,890 clearance checks and six dock edges blocked entry. All 50 residential and 21 commercial approaches were clear. 114 other envelopes retained. Checked material variants on Metal and GLES3. |
| BuildingViewTest.Run | All 101 viewpoints loaded. 58 are on foot and 43 use hover. Maximum displacement from the requested position was under 0.004 mm. |
| StreetStepTest.Run | Walked and sprinted up and back down 33 approaches over 264 trials. This includes the raised pharmacy, the restaurant, the staircase at Ilyinsky Lane 21, all twelve courtyard entrances at Frunze 49 and 51, and both entrances at Leskova 23A. |
| LeskovaTest.Run | All 30 walking and running trials reached the doors at 43/30 or the stairs and ramp at 45А. Checked at 24, 30, 60, 90 and 144 Hz. |
| ResidentsTest.Run | 70 residents including six idle, 13,200 samples over 38 paths. None stalled. Minimum distance between people was 0.69 m. |
| ResidentFootworkTest.Rates | Tested four walkers over turns, encounters and kerbs at 24, 30, 45, 60, 90 and 120 Hz. In 21,930 flat-foot samples the lowest outsole vertex was within 0.01 mm of its intended 1 mm clearance. Maximum lateral drift was 13.2 mm. |
| DrivingTest.Parking | Approached and entered 500 parked vehicles. In 10 cm increments, 484 had a clear metre in both directions, ten forwards only and six backwards only. |
| FleetTest.PullAway | With traffic and pedestrians temporarily disabled, drove at least eight metres from all 500 bays. 393 vehicles had a straight path, 89 needed a turn and 18 needed a shunt. |
| FleetTest.Ranging | In 3,000 static trials at low speed, tested both directions with the wheels straight, fully left and fully right. The guide detected 866 obstructions. At the first blocked step the largest error in estimated travel was 4.30 mm. |
| ChaseTest.Run | Entered each parked car at fields of view of 50°, 66° and 88°. All 1,500 views kept both bumper centres in frame. The 145,500 samples along the rays from the lower rear bumper to the camera cleared the mapped obstacles. |
| RoadTest.Run | Entered all 500 parked cars and followed the guides for 62,822 segments. Over 100.07 km of rear-axle travel, the largest drift from a planned segment endpoint was 4.91 cm. Every car finished in the correct direction within 42.5 cm of the lane centre. |
| RoadTest.Shortcuts | With street life on, tested the 160 m Bondarny and 374 m workshop shortcuts, a custom pin, recovery and a straight drive through the gate. |
| ExpansionTest.Run | The original footprint and all of Dunayka remain playable. All 797 centreline samples from Yaroslavskaya Street around the junction to Frunze Avenue are clear and on pavement. |
| FleetTest.TrafficKeys | Signalled, took over, moved at least 2.5 m and got out of all 60 road vehicles, including ten buses. The slowest response took 5.7 s. Run this check last in its own Play mode session as it removes the vehicles from traffic. |
| DrivingTest.Run | A liftback travelled 29.72 m, steered, stopped, reversed, cycled through all three cameras, let the driver out and accepted the driver again. |
| DrivingTest.Hail | Signalled a moving SUV from the kerb. It stopped in 3.1 s, with a 2.49 m gap to the following vehicle. Drove away, then dismounted. |
| DrivingTest.Route | The driver waited through a 10 s exchange, drove 410.68 m to the second stop and spent 9.18 s waiting for a green signal. Checked both transfers. |
| DrivingTest.Bus | Two people got off and two boarded the first bus. The test waited for the door to clear, took over the bus, drove 12.85 m, exited and re-entered. |
| RiderTest.Run | Followed both directions at 15, 30, 60 and 120 Hz. Each of eight trips covered the full 417.61 m or 432.97 m between platforms. Switched seats, arrived on clear pavement with the doors open and verified that the same bus continued in service. |
| RiderTest.Interruptions | Checked both terminal stops, cancelled the queue, stepped off before departure, paused, changed traffic visibility and left for other locations. The player stayed aboard while the bus was moving. |
| RiderTest.Obstruction | Run directly after DrivingTest.Bus. Its bus is parked just past the opening stop. The game warned the passenger, skipped the blocked platform and served the next platform three times over 90 s. |
| SeatTest.Rig and Aisle | 1,014 frames on six passenger rigs and 120 aisle walks at four frame rates. The nearest rail was 37 cm from a walking centre. Supporting shoes stayed within 5 mm of the floor. |
| ArrivalTest.Run | Two southbound display boards showed the next bus, transfer state and service interruptions. Forecasts were within 1 s of arrival in unobstructed runs. |
| SignalTest.Run | Across four runs at 15, 30, 60 and 120 Hz, 477 simulated vehicles passed the stop lines without entering on red. |
| CrosswalkTest.Run | Of 78 crossing attempts, 74 completed and four were interrupted by hiding pedestrians. Minimum measured gap to a vehicle was 1.73 m. |
| `python tools/check_transit.py` | 68,397 bus footprints across six traffic lanes were clear of fixed obstacles. Minimum clearance was 49 cm. |
| TransitTest.Run | A six-minute simulation served four stops with 39 arrivals, 60 boardings and 64 alightings. The result depends on when the simulation starts. |
| RoutesTest.Run | 90 walking routes with 2,074 links over 38.31 km and 90 flights were exercised on the extended perimeter. |
| `python tools/check_entrances.py` | All 50 landings and one west courtyard path connected to the same paved network in both editions. The closest parked body was 1.43 m from a measured approach. Unity measured bottom steps of 29–177 mm and commercial thresholds of 14–169 mm. |
| `npm test` | Checked 463,739 ground triangles against the interpolated height field. Maximum difference was 0.006 mm. 386,899 clear grid points connected to the starting stop. |
| `python3 tools/test_pages.py` | Verified the public file list, hashed data parts, reassembly, refusal to package a damaged or missing part and single-HTML fallback. A WebKit test truncated one part and corrupted another twice. The player retried only the affected requests and finished loading. A longer interruption showed the retry button. |
| `node --test tools/test_loader.mjs` | A 101 MiB test payload arrived in order through 13 pieces. Cancellation released the remaining buffers. Concurrent instances, the unmodified global fetch function and ordinary single-file downloads were checked separately. |
| Browser | Tested the compressed player under a project subdirectory, both bus directions, flight, the tour, driving, camera changes, exit and landscape touch entry. Chromium and WebKit opened both the staged site and the extracted offline game. Neither game requested external resources. |
| [Local map tests](../review/README.md) | All eight server checks passed. The browser suites exercised pins, area and extension geometry, GeoJSON, two-tab edits, touch, street comparisons and boundary-straddling areas using scratch data. A separate read-only pass opened all four active areas in Unity from each browser. |

[Mac verification](Mac.md) covers the native Metal build with Full quality selected. The frame times below are from the earlier Web player.

At 1,600 × 900 on the M3 Ultra, Chromium using ANGLE Metal delivered 60 animation callbacks per second in four-second samples from chase and driver views. The 95th percentile interval was 16.8 ms. This measures browser animation callbacks, which can include repeated game frames. WebKit touch emulation reported the optional polygon mode extension and unavailable fullscreen. The game stayed playable inline.

The [building comparison](../tools/architecture/review/index.html) uses 101 pairs of views from matching positions. Each pair compares the new model with the earlier game. The link beside each caption opens a separate photo, panorama, house record or aerial view on request. Both browser engines loaded all the pairs and checked every link target at desktop and phone widths. The [source ledger](../SOURCES.md) distinguishes observed details from inferred sides, interiors and heights.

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

The 1.5.1 district data exceed 100 MiB. In WebKit, a single blob URL failed after all parts had downloaded. The [loader wrapper](../tools/web_loader.js) gives Unity a stream of byte arrays with an exact content length. The [downloader](../tools/web_parts.js) checks part lengths, verifies SHA-256 where Web Crypto is available and retries individual requests. To make the offline edition, run `python3 tools/offline.py --site ../FrunzePages --out "../Play Frunze.html"`. Open that file without a server to verify it.
