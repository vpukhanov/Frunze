# A day around Frunze

[Morning walk](https://frunze.pukhanov.ru/#morning-gate) · [Playground](https://frunze.pukhanov.ru/#day-playground) · [Evening](https://frunze.pukhanov.ru/#sunset) · [Night drive](https://frunze.pukhanov.ru/#night-lot)

**Куда пойти.** Нажмите **M**, выберите **Дворы и люди**, затем место. Нажмите **Перенестись** для быстрого перехода или **Маршрут**, чтобы дойти пешком. Для прогулки по вечернему городу откройте **Настройки → Время суток**. Включите **Сутки за 24 мин**, и пока вы гуляете, каждая секунда будет соответствовать одной минуте на часах.

**In English.** Choose **Настройки → Язык → English**. Open **M → Courtyards & life**, choose a destination and select **Go here** or **Route here**. The other tab, **Landmarks**, retains the original ten places. Click or tap the clock under the compass to move between the four presets when the pointer is free.

## Pick an hour

The default is a fixed 14:00. In **Settings → Time of day**, the four buttons select 08:00, 14:00, 19:00 and 23:00. The slider sets the clock in five-minute steps. Enable **Day in 24 min** to run a full cycle while exploring. Opening menus pauses the cycle. Adjusting the clock changes light and pedestrian routines. Buses keep running on their own simulation time, so selecting a new hour during a ride leaves the vehicle where it is.

The time and the journeys are simulated. These are summer lighting choices and invented residents, independent of the device clock, real people and public timetables.

| Time | A short walk |
| --- | --- |
| [08:00 · Blue gate](https://frunze.pukhanov.ru/#morning-gate) | Look along the footpath. Families approach the blue gate, pass through together and continue towards the kindergarten. |
| [14:00 · Ilyinskaya 30](https://frunze.pukhanov.ru/#day-playground) | Walk between the low rails. Look past the slide towards the swings for a family with a ball. The seats beside the path are used for rest stops. |
| [14:00 · Frunze 51](https://frunze.pukhanov.ru/#day-swings) | Walk around the tiled play area, then follow the verge to the entrances. There are two other sites by the [field](https://frunze.pukhanov.ru/#eastyard) and [kindergarten](https://frunze.pukhanov.ru/#nursery). |
| [20:45 · Leskova](https://frunze.pukhanov.ru/#sunset-parcels) | Watch the pickup point and walk along the street. Returning shoppers carry parcels or bags. |
| [23:00 · Frunze Avenue](https://frunze.pukhanov.ru/#night) | Start 11 m above the avenue. Compare the lit windows with the [same district at dusk](https://frunze.pukhanov.ru/#sunset), then look at the [Dunayka courtyard](https://frunze.pukhanov.ru/#night-windows). |
| [23:00 · Car park](https://frunze.pukhanov.ru/#night-lot) | Take the wheel with **E**, switch cameras with **C** and use **T** for guidance to the avenue. Watch the beams cut off at parked vehicles. |
| [23:00 · Line 49](https://frunze.pukhanov.ru/#night-ride) | Wait for a bus, board and use **C** to try another seat. Late service continues even after most residents have gone home. |

| [Morning gate](https://frunze.pukhanov.ru/#morning-gate) | [Afternoon play](https://frunze.pukhanov.ru/#day-playground) |
| --- | --- |
| ![Families approach the gate](Images/Gate.jpg) | ![A child and adult by the play structure](Images/Children.jpg) |
| [Driving after dark](https://frunze.pukhanov.ru/#night-lot) | [Riding at night](https://frunze.pukhanov.ru/#night-ride) |
| ![Road illuminated from the driver's seat](Images/Headlights.jpg) | ![View past the handrails to the shelter](Images/NightBus.jpg) |

The street keeps moving between visits. You may find someone already walking home. A jump across the district lets the new shift appear immediately. When the player stays in one place, a change of hour lets nearby residents complete the trip in view.

## How the systems fit together

- [Outings](Frunze/Assets/Frunze/World/Outings.cs) supplies the ten extra camera positions to the map and Web launcher. A bare place link preserves the current time. Prepend `dawn-`, `morning-`, `day-`, `sunset-` or `night-` for 04:51, 08:00, 14:00, 20:45 or 23:00. A prefix on its own opens the elevated avenue view.
- [Courtyard geometry](../tools/courtyards/README.md) replaces 37 existing props. The 48 collision outlines are also added to pedestrian routing. Four playgrounds, 13 seats with bins, three waste areas and 16 approaches were fitted to the terrain. The [evidence notes](../tools/courtyards/EVIDENCE.md) distinguish survey positions and visible details from inferred equipment and planting. The equipment is scenery. People use the benches and play areas.
- [ResidentDay](Frunze/Assets/Frunze/Residents/ResidentDay.cs) assigns four daily schedules to walkers. [ResidentRoutine](Frunze/Assets/Frunze/Residents/ResidentRoutine.cs) coordinates parents and children, approaches to seats and doors, actions, items and return journeys. A waiting commuter may use a phone. The boarding queue and onboard passengers use the [transit simulation](Transit.md). The two populations do not track a passenger's identity across a trip.
- [ResidentRoutes](Frunze/AgentScripts/ResidentRoutes.cs) bakes 40 routes using the pedestrian grid, building approaches, traffic and seat clearances. After a geometry change, run `ResidentRoutes.Run` in Edit mode with the saved scene open and recompile the generated map before testing.
- [SkyState](Frunze/Assets/Frunze/World/SkyState.cs) blends the sun, atmospheric colour, moon and occupancy. [StreetLights](Frunze/Assets/Frunze/World/StreetLights.cs) derives light pools from the existing posts and platform positions. The [architecture installer](Frunze/AgentScripts/InstallArchitecture.cs) reads door and sign positions from the fitted buildings. Run `LampTest.Bake` after editing the meshes to update the stored fittings.
- [MotorLights](Frunze/Assets/Frunze/World/MotorLights.cs) projects dipped beams, rear lights and cabin lighting into a small moving texture shared by the main and mirror cameras. The player's beams use the collision map and moving traffic. Other vehicles use simplified occlusion. Lamp pools, shop illumination and apartment windows are approximations. Individual streetlights do not each cast a separate dynamic shadow.

See [verification](Verification.md) for camera, obstacle, animation, shader and route checks.
