# Pedestrian detail in the Frunze courtyards

A local Blender kit replaces 37 existing props at their survey positions. It covers four play areas, 13 seats with bins, three waste sites, 34 existing lamp bases, 16 paved approaches at five buildings and the surrounding paths and planting. [Evidence and limits](EVIDENCE.md) distinguishes observed, map-derived and estimated details.

## Integration

The [Courtyards](../../Unity/Frunze/Assets/Frunze/Courtyards) resources are part of the Unity project. [CourtyardMaterial](../../Unity/Frunze/AgentScripts/CourtyardMaterial.cs) binds the shared albedo array, [CourtyardTest](../../Unity/Frunze/AgentScripts/CourtyardTest.cs) verifies geometry and paths, and [CourtyardProof](../../Unity/Frunze/AgentScripts/CourtyardProof.cs) captures matching camera views. Run these in an open project. The existing scene supplies the street observer and material.

### The three shared files

| File below Assets/Frunze | Change |
| --- | --- |
| World/StreetLife.cs | Read the yard at preparation, preserve the source count, skip the exact matching render rows, draw once beside the street and clear the reference on disable. |
| Motion/ObstacleMap.cs | Add the 48 polygons to the existing spatial index with their local heights. These cover stairs, the stepped slide clearance, canopy, swing frames and fence spans. |
| Motion/FootpathAtlas.cs | Apply the same polygons once to the existing occupancy count before subscribing to moving vehicle changes. The baked graph stays untouched. |

If both data resources are absent, the original street props remain active. The two resources belong together. [traffic.py](traffic.py) samples the recorded vehicle hulls five times per steering arc, trims rail ends near turning cars and rejects remaining conflicts. The service lane at node 10921786729 stays open for bay 203. Each suppression requires the source kind, position and yaw. The 37 source rows and their existing collision, seating and simulation data stay in the survey. The planter and wear surfaces have no new obstruction. The generator rejects a new hard obstacle within 53 cm of a resident walk. Every new rail is also checked against existing walls, roads, pedestrian approaches, seats, bins and trees.

## Regeneration

Use the project's [pinned Python packages](../requirements.txt) with Python 3.12 and Blender 5.3.1. Run from the repository root. Set `BLENDER` to the installed Blender executable. The output directory below is disposable.

```sh
mkdir -p Builds/work/courtyards
python3 -B tools/courtyards/plan.py --out Builds/work/courtyards/plan.json
"$BLENDER" --background --factory-startup --python-exit-code 1 \
  --python tools/courtyards/make.py -- \
  --plan Builds/work/courtyards/plan.json \
  --library Builds/work/courtyards/Courtyards.blend
```

[plan.py](plan.py) reads the bundled map, terrain, street survey and [tread coordinates](../frontages.py). It uses the ground builder's own cell and diagonal cuts. [landscape.py](landscape.py) clips paving and beds to the correct side of each kerb. [play.py](play.py), [furniture.py](furniture.py), [planting.py](planting.py), [surfaces.py](surfaces.py) and [distance.py](distance.py) provide original geometry. [make.py](make.py) exports the existing Frunze mesh format and a compact plan under `Assets/Frunze/Courtyards/Resources`. It never generates a Unity material, scene or metadata file by hand.

The optional Blender file shows linked instances at their surveyed positions in metres. The source meshes keep local origins in hidden Furniture, Play, Plants and Distant collections. Editing a linked mesh in Edit mode updates its occurrences. Edit placement and footprint coordinates in the plan source. Moving a display instance alone has no effect on the export. Preserve the source object’s `asset` name, `Finish` point colours, active UV map and material `layer` numbers. For a mesh-only edit, use the corresponding plan and run the Blender command with `--from-library Builds/work/courtyards/Courtyards.blend` in place of `--library …`. A clean library round trip reproduced both Unity data resources byte for byte.

## Seats, lights and movement

`CourtyardTest.Anchors` writes `CourtyardProof/anchors.csv` under the Unity project. It contains all 13 seat centres, 34 lamp lenses and 8 play centres. Use the target columns in **Unity world XYZ metres**, with Y up. Heading is clockwise from north. Equipment centres are visual points, so route to the approaches rather than into a collision polygon. None of the runtime code reads the CSV.

- A bench runs along local X, the sitter faces local −Z and the slat surface at the centre is local (0, 0.460, −0.006). For standing, advance 0.92 m along the facing direction from the base. All 13 approaches are clear. At Ильинская, 30 the bases are (341.90, −98.80) facing 147.91° and (331.40, −118.45) facing 58.53° in plan XZ.
- Reuse each existing `Lamp` row. Apply its actual street transform to local (1.35, 7.10, 0) for the lens underside. The only new lamp geometry is a small foot, rim and maintenance cover. No additional emitters or independent night switch are present.
- The first playground’s slide and swing anchors are (333.90, −111.40) and (346.20, −105.00). Clear viewing points include (327.50, −112.30), (343.00, −111.00) and (345.00, −101.60). The control view at (280, −93) verifies that the service lane stays open. These pairs are XZ metres.

## Rendering

The kit uses the existing project material and instanced street submission. The geometry uses the district’s existing surface codes. Distance models for the tower, swing, seat and bin use the same pivot as the close geometry and mutually exclusive ranges. Second sets of near fittings end earlier. The 3D distance tests also apply in flight. The custom wear shader modulates the already lit ground with the existing albedo array, so shadows and changes of daylight carry through it. There is no camera copy, depth texture request, screen pass or light. The glass and signal layers stay separate.

## Local validation

From the Unity project directory use the local Unity CLI with an already running isolated Editor. The following shell function passes the project explicitly. Run the checks in the loaded Frunze scene. For a batch Editor, enable temporary auto-tick for Play mode and confirm the frame counter advances.

```sh
frunze_yard_command() {
  unity command --project-path "$PWD" --format json "$@"
}
frunze_yard_check() {
  frunze_yard_command script run --file "AgentScripts/$1.cs" --entry "$1.$2"
}
frunze_yard_command asset refresh
frunze_yard_command script recompile_status
frunze_yard_check CourtyardMaterial Apply
frunze_yard_check CourtyardMaterial Shaders
frunze_yard_check CourtyardTest Run
frunze_yard_check CourtyardTest Anchors
frunze_yard_check CourtyardTest Budget
frunze_yard_check RoutesTest Run
frunze_yard_check ExpansionTest Run
frunze_yard_check ArchitectureTest Run
frunze_yard_command editor set_auto_tick --enabled true --persist false
frunze_yard_command script eval --code 'UnityEditor.SessionState.SetBool("Frunze.SilentTest",true);return true;'
frunze_yard_command editor.playmode start
frunze_yard_command job wait -- --condition '{"member":"UnityEngine.Time.frameCount","op":"changed"}' --timeout 12
frunze_yard_check CourtyardTest Run
frunze_yard_command script run --file AgentScripts/CourtyardProof.cs --entry CourtyardProof.Run --args '["after"]'
frunze_yard_check StreetStepTest Run
frunze_yard_check ResidentsTest Run
frunze_yard_check DrivingTest Parking
frunze_yard_check BuildingViewTest Run
frunze_yard_check RoadTest Run
frunze_yard_command editor.playmode stop
frunze_yard_command editor set_auto_tick --enabled false --persist false
frunze_yard_command console status
```

For comparisons, run the same proof with `["before"]` in an isolated baseline copy with the original street props. Put both output folders under `Unity/Frunze/CourtyardProof`. From the repository root, `python3 -B tools/courtyards/review.py` checks the 31 paired PNG dimensions and writes a local `index.html` beside the captures. The views are real frames from Unity Play mode with the same pose and quality per pair. Moving vehicles and walkers may shift. Review files sit outside Assets and do not ship in a player.

### Recorded checks

| Check | Result in the isolated 6000.7.1f1 Editor |
| --- | --- |
| Mesh library | 74 meshes, 105,305 unique triangles, 1,149 placement records including mutually exclusive levels, about 2 MB compressed |
| New collisions and seats | 48 polygons, 13 unobstructed seat fronts, maximum tested support difference 11.8 mm |
| Local routes | 25 paths, 315 links over 5.61 km, maximum movement discrepancy 2.39 mm |
| District and flight | 380 directed walking routes in the combined project and 90 original flight routes. All 101 building tour views passed, including 43 airborne views |
| Steps, residents and vehicles | 264 step trials, 73 residents sampled 13,200 times with none stuck, all 500 parking checks and all 500 recorded drives to the avenue over 62,822 arcs |
| Coverage | 31 image pairs at 1344 × 840, all camera placements unchanged |
| Shader | Six compilation checks covering WebGL GLES3 and macOS Metal with and without instancing. At most one texture binding |
| Submission estimate | Across seven sampled ground positions, at most 43 batches and 80,505 triangles in full mode, 31 batches and 57,338 triangles in fast mode. These are conservative distance estimates before frustum rejection, excluding shadow passes. They do not measure frame time |

See [combined player checks](../../Unity/Verification.md) and [Mac performance](../../Unity/Mac.md#native-player-checks).
