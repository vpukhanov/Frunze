# Bus service on Frunze Avenue

Choose **Start exploring**, look left towards the carriageway and walk towards the yellow Дядьковская shelter. The first bus reaches the kerb about six seconds into the walk. The best view of both doors is just before the shelter, a few steps back from the kerb. People leave through the middle door and board through the front. The bus closes its doors and pulls away at about 15 seconds. To drive that bus, request the seat with **E** and stay near the front door.

## Riding a bus

Choose [Dyadkovo to Leskova](https://vpukhanov.github.io/Frunze/#ride) or [Leskova to Dyadkovo](https://vpukhanov.github.io/Frunze/#ride-back) to join the queue. In the street, look for **Ride to Leskova** or **Ride to Dyadkovo** beside a departure shelter. Press **T**, use the left trigger or tap that button. You can leave the queue with the same control or by walking away. Choose **E** instead if you want to drive.

When the doors open, the view changes to a window seat. Use the mouse, right stick or a swipe to look around. Press **C**, use **Y** or tap the seat control to switch sides. Press **E** to step off again before the doors close. The minimap and distance display show where you will get off. At the next stop the doors open and you step onto the pavement automatically. The driver continues the route.

Each carriageway has two mapped stops. These single-stop trips cover 267 m and 433 m. Only the departure side offers a ride within the mapped area. The two links above lead to different shelters. If you see **Stop blocked**, a vehicle you left near a platform prevents access. Move it clear of the approach and departure lanes to restore the service. You can return to the departure point with **R** or the D-pad down button while travelling. If you turn off traffic in the settings, the trip ends at that point too.

## Driving a bus

![A bus in follow view with the next stop marked on the minimap](Images/DriveBus.jpg)

Visit [the first stop](https://vpukhanov.github.io/Frunze/#bus). When a bus arrives, press **E** beside it. If a transfer is underway, the seat request waits until the door closes. Press **E** again or step away to cancel. The controller uses the right bumper and touch uses the vehicle action at the bottom of the screen.

The yellow bus on the rotating map points to a stop on your carriageway. You can pass it or stop alongside the kerb. Aim parallel to the platform and hold **Space**, the controller's **A** button or **Brake** on touch when the speed display reads **Hold brake**. The bus aligns with the stop if the remaining distance is clear. The chase camera shows the doors, and the instrument panel counts passengers. Use **C** to switch between chase, driver and bonnet views. Accelerate when the doors have closed. There is no score or required route.

![The bus cabin looking along Frunze Avenue](Images/BusCabin.jpg)

## Where the game route differs

Three of the four stop markers lie inside the walkable district. The [centre-bound Leskova stop](https://yandex.ru/maps/16/yaroslavl/stops/stop__10079991/) at 57.58113039, 39.91182443 is about 67 m outside the northern edge. The [14 April 2025 panorama](https://yandex.ru/maps/16/yaroslavl/?ll=39.911676%2C57.581077&panorama%5Bfull%5D=true&panorama%5Bid%5D=1311824245_653423353_23_1744634806&panorama%5Bpoint%5D=39.911676%2C57.581077&panorama%5Bdirection%5D=56.4%2C4&z=18) shows the shelter there. [OSM stop 542902941](https://www.openstreetmap.org/node/542902941) marks the same stretch of road.

To allow a playable trip in both directions, the centre-bound service uses a game stop about 152 m southeast of the real one. The [real verge at this position](https://yandex.ru/maps/16/yaroslavl/?ll=39.912992%2C57.579963&panorama%5Bfull%5D=true&panorama%5Bid%5D=1311832093_653435724_23_1744634747&panorama%5Bpoint%5D=39.912992%2C57.579963&panorama%5Bdirection%5D=86.1%2C4&z=18) has no shelter. The opposite [outbound Leskova stop](https://yandex.ru/maps/16/yaroslavl/stops/stop__10079992/) lies inside the district. Its game shelter is about 9 m from the listed pin. Travel distances, headways and passenger numbers describe this simulation.

## Service and traffic

The simulation projects the two Дядьковская and two Улица Лескова shelters onto the two directional carriageways in the active survey. It uses the adjacent road width to place each stop. The starting stop already has a wide paved area. Three narrower sites have a graded boarding area over the grass verge. Locations come from the [district survey](../SOURCES.md) and [frontage notes](../tools/frontage_references.md). Platform dimensions, vehicle frequency, destinations and passenger movements are illustrative. There is no connection to a live timetable.

* In this survey each direction has three lanes with ten vehicles each. Five buses share each outer lane with cars. Vehicle slots retain their indices when a player takes one. Service continues with the remaining fleet. The timetable starts with the first walk, independently of time spent looking at the welcome panorama.
* Buses signal, ease towards the kerb, decelerate and stop tangent to the platform. They lower the body by 57 mm while the axles stay on the road. The doors move inward. A typical exchange moves one or two people each way in staggered groups. Each bus remembers the appearances of the riders it takes to the next stop. Walkers leaving the bus continue down the pavement, loop behind the shelter and can later join another queue.
* Each simulation step is at most 50 ms. Vehicles plan together before any of them move. Following uses bumper clearance and the speed of the vehicle ahead. A parked obstruction can cause a small lateral shift or a signalled lane change. The manoeuvre checks the sweep of the body and space in the neighbouring lanes. A car left in front of a queue may require the lead vehicle to ease back at walking speed. A vehicle or person behind it can prevent that movement.
* A bus bypasses an obstructed bay when it can safely pass. If the landing is blocked, the bus waits briefly and can leave without exchanging passengers. A person on the pavement can watch from close by. Standing directly in a doorway, blocking all lanes or deliberately holding a vehicle in the path can interrupt service. Vehicles use the mapped carriageways and wrap beyond the main walk. They do not plan routes through side streets.

## Rendering

[BusBody](Frunze/Assets/Frunze/World/BusBody.cs) and [BusTrim](Frunze/Assets/Frunze/World/BusTrim.cs) adapt the project's [original bus](../tools/props.py) in memory. The near variant keeps the original roof, tyres, Cyrillic sign and plate artwork. [BusSaloon](Frunze/Assets/Frunze/World/BusSaloon.cs) adds a hollow passenger compartment, blue seats, rails and the driver's station. The seven shared meshes separate the body, door leaves, brake lights, indicators, axles and two sets of glazing. At 105 m the original closed bus takes over. The source mesh must remain readable.

[VehiclePassengers](Frunze/Assets/Frunze/World/VehiclePassengers.cs) seats nearby drivers and uses the bus's two passenger slots. Boarding and alighting update the visible seats as riders cross the steps. The simulation tracks a small sample of passengers. [RearView](Frunze/Assets/Frunze/World/RearView.cs) renders a single rear view into alternating 480 × 160 buffers while the cabin camera is active. The mirrors show sections of that shared view. The reversing display shows parking guides. At normal detail the view updates about ten times a second and more frequently in reverse.

[TransitRiders](Frunze/Assets/Frunze/World/TransitRiders.cs) reuses the [resident wardrobe and rig](Frunze/Assets/Frunze/Residents/README.md). Stride follows distance along rounded paths. Footfalls straddle the gap at the sill. A temporary plane fits the deck and pavement under the heel and toe as each shoe rolls. The same foot solver handles the rest of the path. Six pavement rigs and six step rigs are pooled on demand. Fine detail uses the closest mesh inside 14 m and articulated bodies to 34 m. Reduced detail uses 8 m and 21 m. The outer range uses the six instanced walkers up to 95 m. A one-metre margin reduces repeated detail changes.

No passenger character, motion clip, street photograph or vehicle asset was imported from another publisher. The existing [source ledger and licences](../SOURCES.md) apply.

## Runtime integration

The owner creates one `Traffic` per prepared `District`. Keep the observer camera as the eye passed to `Draw`, including in chase view. Pass a zero delta during pause. The original constructor and draw signature are unchanged. All positions below are east and north in metres. Yaw follows `Survey.Yaw` with local +X forward.

| Call | Contract |
| --- | --- |
| `VehicleCount`, `TryGetVehicle` | The count includes claimed slots. A valid available slot returns the original mesh key, centre, yaw, paint and signed speed in m/s. Claimed or invalid indices return false. |
| `TakeVehicle(index)` | Unlinks a vehicle from its lane and releases its stop. Returns false during an active exchange. The driving system renders and controls a successful claim. |
| `SetDriver(point, yaw, halfLength, halfWidth)` | Use the actual driven vehicle centre and half extents. Pass a null position when walking. |
| `SetParked(list)` | Retains a shared list of `(Vector2 point, float yaw, float halfLength, float halfWidth)` for vehicles left by the player. Update its contents between frames. |
| `PassengerNear(point, radius)` | Tests visible passenger centres. Query several points along a long vehicle. Hidden passengers do not obstruct the player. |
| `ShowPassengers`, `PassengersVisible` | Follow the People toggle and include the submitted passenger count in the street total. The schedule continues when people are hidden. |
| `Hide()`, `Dispose()` | Hide active rigs when traffic is off. Dispose before replacing traffic on a survey reload and on street teardown. Disposal is safe to repeat. |
| `OnPlatform(point)` | Exclude these positions when generating meadow blades, alongside the pavement mask check. |

The driving renderer can reuse `BusBody` for a claimed or parked vehicle. Call `Clear()`, then `Add(position, rotation, metres, braking, signal, clock)` for each body, followed by `Submit(material, glazing)`. The signed travel distance rotates the axles. Signal values are −1 for left, 0 for off and 1 for right. Dispose the shared model on teardown.

## Checking the service

Use a development copy of the project with the Frunze scene open. From its project root in Play Mode or Edit Mode, run the two in-memory tests. Both exercise private traffic simulations.

```sh
unity command --project-path "$PWD" script run --file AgentScripts/TrafficTest.cs --entry TrafficTest.Run
unity command --project-path "$PWD" script run --file AgentScripts/TransitTest.cs --entry TransitTest.Run
```

In the isolated Unity 6000.7.1f1 Apple Silicon Editor, the six-minute test with the expanded survey counted the following events. Three buses were still at their stops when the test ended.

| Survey order | Arrivals | Departures | Boarded | Alighted |
| --- | ---: | ---: | ---: | ---: |
| Дядьковская, opening side | 13 | 12 | 20 | 20 |
| Дядьковская, opposite side | 9 | 8 | 13 | 13 |
| Улица Лескова, first side | 8 | 8 | 13 | 13 |
| Улица Лескова, second side | 12 | 11 | 19 | 20 |
| Total | 42 | 39 | 65 | 66 |

* The longest observed interval between arrivals was 53.4 seconds. Stops lasted 9.2 to 10.0 seconds. At 10, 15, 24, 30, 45, 60, 90 and 120 Hz, the first bus reached its berth in 5.80 to 5.83 seconds. Peak normal braking was 1.55 m/s².
* Across 61,014 passenger position samples, the closest pair at a platform stayed 0.83 m apart. The four standing-observer tests measured a minimum of 0.648 m after giving the queue one second to adjust. The smallest longitudinal bumper gap in normal service was 1.95 m.
* Six obstructed-road trials included angled parking, a parked bus, two parked cars and a driver waiting for 60 seconds before exiting in each lane. Oriented rectangles checked every 100 ms showed at least 0.22 m clearance from parked vehicles and 0.20 m between moving vehicles. The longest continuous wait after a driver exited was 10.1 seconds. These sampled cases assume initially separate vehicles and a passable road.
* In both Editor modes the test took all 60 vehicles in four different orders. It checked the front and rear links of all remaining vehicles after each claim, for a total of 7,080 checks per mode. Every emptied route ran for another two minutes without a stranded bus at a stop.
* A separate temporary test transformed the actual outsole vertices by the moving shoe joints during the first exchange at each stop. At 15, 24, 30, 45, 60 and 90 Hz the 95th percentile absolute error during flat-foot stance was at most 8 mm against the sampled pavement and deck planes. The largest downward crossing of the deck plane during the complete stride was 17 mm at 15 Hz. This measurement excludes individual raised tread strips.

## Editor performance and lifecycle

A temporary timer around `Traffic.Draw` in its normal `LateUpdate` measured simulation, pose updates and draw submission on an Apple M3 Ultra. A 1280 × 720 camera watched the starting stop at 60 simulation steps per second. A main-thread Unity ProfilerRecorder counted managed allocation events. Two test arrays registered two events. The table excludes later rendering, skinning and GPU work. Allocation counts are events without a byte total.

| Sample | Frames | Mean CPU ms | p95 CPU ms | Allocation events |
| --- | ---: | ---: | ---: | ---: |
| First use of the detailed bus and passengers | 1 | 12.925 | — | 924 |
| First approach and new rider meshes | 599 | 0.240 | 0.306 | 470 |
| Repeated transfer, fine | 300 | 0.278 | 0.317 | 0 |
| First transfer after switching to reduced | 300 | 0.255 | 0.292 | 40 |
| Repeated transfer, reduced | 300 | 0.252 | 0.295 | 0 |

After 800 warm-up steps, the traffic simulation alone averaged 0.039 ms per step in regular service. With two parked cars and one player vehicle in the road, it averaged 0.067 ms. Each sample comprised 10,800 fixed steps at 60 Hz and registered zero managed allocation events.

A separate 1,085-frame Play Mode check started in the welcome view and entered the street. The first arrival was 348 frames after starting the walk. The timetable, door angle, rider clock and rider position stayed unchanged through 60 paused frames. The test exercised both visibility controls through the public traffic API, switched detail levels and completed a two-person transfer in each direction. Double disposal released all 23 tracked meshes, scene objects and temporary textures. Recreating the service worked without console warnings or errors.

These historical Editor measurements cover the original five-part bus on the expanded 96-walk survey, before adding the cabin and mirrors. Profiles include no player build timings. The [project verification notes](Verification.md) cover integration with the driving controls and packaged game.
