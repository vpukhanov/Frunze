# Street residents

## Where to look

In Play Mode, visit **Ilyinskaya Street**. A walker follows the quiet drive to the path by the lamp. Head east to the pavement beside the end of the parking bays. For a view of the conversation, stand near east 328.55 m, north −56.26 m, facing 326°. To see the walkers passing the pair, try (324.4, −58.7), facing 35°. The **Dunayka bridge** stop faces a pedestrian crossing the deck. Frunze Avenue has additional passing and waiting examples. In the expanded survey, both speakers, both passing walkers and the walker by the lamp start in the Ilyinskaya courtyard area. The bridge is a separate example. These people are fictional. Their clothing, interactions and placement are artistic choices.

## Integration

- `World/StreetLife.cs` owns the population. The existing People switch hides the pool and stops submission of distant instances. The same frozen delta time stops movement, gestures and facial animation on the pause screen. The edit preview uses only the instanced models.
- `World/Residents.cs` reads the active walk segments and bus stop placements. It selects the original courtyard by proximity. In the expanded survey this walk is absent. Local route hints read from the new one-metre footpath grid are checked every 25 cm against the active pavement mask and obstacles. The longest usable interval supplies the new court path. The bridge uses the arrival landmark and pavement mask. It uses the current district boundary, obstacles, routes and pavement elevations. No baked scene objects, installer, external downloads or packages are required.
- `ResidentMesh.cs`, `Clothing.cs` and `Portrait.cs` generate the original close and middle meshes on first use. Dimensions are in millimetres, converted to Unity metres once. The six outfits echo the project's own distant Walker meshes in `tools/people.py`. They use the existing district material, with display-space colour bytes and finish 0. The close versions range from 5,195 to 6,046 vertices and 9,870 to 11,522 triangles. Middle versions use 1,769 to 2,264 vertices and 3,320 to 4,204 triangles.
- `ResidentRig.cs` animates 17 root-relative joints. Transforms include the inverse bind offset, so mesh bind matrices are identity. Each vertex has at most two influences. Each walker keeps the contact point of each shoe in world space through stance, then rolls onto the toe. A two-link knee solve respects leg reach. Both rings of the outsole use `Pavement.Feet` to find support. The swing checks ahead for kerbs and the pelvis follows both soles. Both ankles are planned together. On a tight turn the swinging foot gives the planted foot room as the body moves across it. The lateral constraint keeps the ankle targets at least 112 mm apart on the reference rig. Torso counter-rotation, independent arms, eye closure, hand gestures, gaze, mouth and a watch check share a per-person clock.
- `FootTraffic.cs` steers toward the current destination and evaluates predicted closest approach. The player has priority even when overtaking. Local clearance tests include parked cars and walls via `ObstacleMap`. A 5.62 m buffer from each surveyed carriageway centre reserves three traffic lanes and room for buses. People stay out of this corridor even with traffic switched off. They do not attempt gap-based road crossings or modify the traffic simulation. The local steering can turn back at a sustained blockage.
- The main draw distance is 145 m in plan. Simulation continues to 165 m. Beyond that radius residents sleep. Fine detail keeps up to 12 skinned people within 32 m, with the most detailed mesh inside 11 m. Reduced detail uses 6, 19 m and 7 m respectively. Both levels use a one-metre exit margin. The nearest people get priority. Others use the existing six instanced meshes and shader animation. The pool and generated meshes are released when StreetLife is disabled.

## Play Mode checks

Open `Assets/Scenes/Frunze.unity` in a development copy, start Play Mode and run these commands from that copy. The scripts live outside Assets and run in memory. The first simulates a private crowd. The second bakes a temporary rig to measure the right shoe at 101 points through a stride. The third checks the moving shoes and pelvis during 26 seconds of turns and encounters per walker.

```sh
unity command script run -- --file AgentScripts/ResidentsTest.cs
unity command script run -- --file AgentScripts/ResidentStrideTest.cs
unity command script run -- --file AgentScripts/ResidentFootworkTest.cs --entry ResidentFootworkTest.Run
unity command script run -- --file AgentScripts/ResidentFootworkTest.cs --entry ResidentFootworkTest.Rates
```

### Current district

The 149-building district has 70 residents including six at rest. The population check exercised 38 walking paths and 28 encounters. The nearest walker pair was 0.69 m apart, with 0.76 m clearance from the standing player and 0.64 m in passing. None stalled in 13,200 samples.

The `Rates` check repeats four walks at 24, 30, 45, 60, 90 and 120 Hz. Across 21,931 flat-foot samples the lowest shoe vertex stayed within 0.01 mm of the planned 1 mm gap above the pavement. Maximum horizontal movement during stance was 13.2 mm. At 60 Hz, 3,567 samples showed no measurable drift. The straight stride test peaked at 63 mm of toe clearance. These figures cover the measured routes and frame rates.

### Earlier survey benchmarks

In the isolated Unity 6000.7.1f1 arm64 Editor on an Apple M3 Ultra, using the original 90-walk survey, the two 90-second simulations checked 8,400 positions and 24 walker runs. No tested walker stalled. Minimum centre distances were 0.69 m between residents, 0.93 m from a standing observer and 0.64 m across 16 player approaches including sprints. On one straight avenue stride the lowest shoe vertex was 1 mm above the surface in stance, with 63 mm peak swing clearance. These are sampled results. Uneven kerbs, turns and abrupt changes of direction can produce different contacts.

With the expanded 96-walk snapshot (154 buildings, 10 landmarks, 7 boundary points), the 58-person population passed four 90-second simulations covering the courtyard, avenue, bridge and Yaroslavskaya. Across 12,000 position samples and 34 walker runs, no tested walker stalled. Minimum distances were 0.69 m between people, 0.76 m from a standing observer and 0.64 m across 28 approaches. The pause and visibility checks also passed with the new survey.

In the expanded footwork test, 6,240 simulated frames yielded 3,563 flat-foot samples. The lowest vertex was within 0.01 mm of the intended 1 mm clearance above the sampled terrain during that part of the stride. The 95th percentile horizontal drift was below 1 mm. The largest correction during a sudden change of direction was 9.3 cm. The maximum vertical pelvis movement over one 60 Hz frame was 2.1 cm. This test covers the flat part of stance. It does not measure a shoe swinging past a kerb or guarantee contact with every rendered triangle.

A separate check on the expanded survey repeated the player approaches and footwork at simulated rates of 15, 24, 30, 45 and 90 Hz. Minimum separation from the moving observer was 0.60 m at 15 Hz and 0.64 m at the other rates. The greatest correction of a planted foot was 10.7 cm. The lowest sole point in the flat part of stance ranged from 8 mm below the sampled surface to 18 mm above it. These were simulation steps, independent of rendering frame rate.

A temporary stopwatch around the people call in StreetLife measured the CPU time for simulation, rig updates and draw submission. The first 60 frames were excluded and the next 300 measured at each stop, with the Editor at 640 × 480 and capped at 60 fps. Numbers exclude subsequent skinning and GPU work. Population counts are within the draw radius before camera culling. The 300-frame windows include any detail changes after warm-up. The first arrival frame is reported separately.

| Location and setting | Mean count | Mean CPU ms | p95 CPU ms | Mean fps |
| --- | ---: | ---: | ---: | ---: |
| Original courtyard, baseline | 3 | 0.018 | 0.021 | 59.7 |
| Original courtyard, fine | 12 | 0.175 | 0.214 | 59.4 |
| Avenue, baseline | 15 | 0.031 | 0.038 | 59.6 |
| Avenue, fine | 20 | 0.158 | 0.186 | 59.3 |
| Original courtyard, reduced | 14 | 0.158 | 0.185 | 59.3 |
| Expanded courtyard, fine | 12 | 0.159 | 0.191 | 59.3 |
| Dunayka bridge, fine | 15 | 0.102 | 0.122 | 59.3 |
| Expanded courtyard, reduced | 11.6 | 0.148 | 0.177 | 59.3 |

For managed allocations, a temporary [Unity ProfilerRecorder](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Unity.Profiling.ProfilerRecorderOptions.CollectOnlyOnCurrentThread.html) tracked the main thread's `GC.Alloc` events around the people call. A pair of test arrays in the warm-up registered as two events. The .NET byte counter failed this check and was discarded. First use of the expanded courtyard cost 7.95 ms and 454 events. One frame in its first 300-frame sample generated another 73 events. Two repeat samples of 300 frames each registered no events, as did the bridge and reduced courtyard samples. This is a count of events. It gives no byte total.

Switching people off during pause hid all active rigs and switching them back on restored the same stride phase and head orientation. At 85 m above ground no close rigs were active. These Editor checks do not establish browser or standalone player timings.

## References and licensing

All new geometry, weights and motion were authored for Frunze. No stock character, third-party model, photo texture, motion clip or source code from the references was imported. Survey attributions remain in the repository's SOURCES.md.

- [Unity Humanoid retargeting](https://docs.unity3d.com/6000.0/Documentation/Manual/Retargeting.html) supports sharing clips between compatible Avatars. The custom [Skinned Mesh Renderer](https://docs.unity3d.com/6000.0/Documentation/Manual/class-SkinnedMeshRenderer.html) approach here keeps the rig and gait independent of imported clips. [Two Bone IK](https://docs.unity3d.com/Packages/com.unity.animation.rigging@1.3/manual/constraints/TwoBoneIKConstraint.html) describes the target and bend direction used in a limb solve. The distant path uses [RenderMeshInstanced](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Graphics.RenderMeshInstanced.html).
- [Unity agent avoidance priority](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/AI.NavMeshAgent-avoidancePriority.html) and [van den Berg and colleagues on reciprocal avoidance](https://gamma.cs.unc.edu/ORCA/) informed player priority and the shared passing response. This is a local heuristic on surveyed walks, without a NavMesh bake or an ORCA solver.
- [Daily walking parameters in 8,429 adults](https://pubmed.ncbi.nlm.nih.gov/32378318/) informed the 1.30 m nominal stride and pace variation. [Gait assessment review](https://pmc.ncbi.nlm.nih.gov/articles/PMC9800936/) informed the 60% stance phase. [Interlimb coordination](https://pmc.ncbi.nlm.nih.gov/articles/PMC3946538/) informed reciprocal arm swing. These references guide plausible motion and do not describe the local population.
- Muybridge's walking sequences provide historical comparisons for human silhouettes and turns, including [plate 44 at the Library of Congress](https://www.loc.gov/item/92502807) and [plate 45 at the Smithsonian](https://www.si.edu/es/object/animal-locomotion-plate-45-female-walking-two-models-meeting-and-partly-turning%3Anmah_1883529). A [summer Yaroslavl street gallery](https://76.ru/text/gorod/2021/07/04/69997031/) provides broader city context.
- [Conversational formations](https://pmc.ncbi.nlm.nih.gov/articles/PMC4440729/) and [Moussaïd et al. on pedestrian groups](https://pmc.ncbi.nlm.nih.gov/articles/PMC2850937/) informed the angled pair, mutual gaze and space for passers-by.
