# Frunze architecture

[Compare 101 views online](https://vpukhanov.github.io/Frunze/buildings/) · [Offline gallery](review/index.html) · [Start at the shops](review/index.html#restaurant) · [Editable Blender file](Buildings.blend) · [Game assets](../../Unity/Frunze/Assets/Frunze/Architecture)

Open `review/index.html` locally with its neighbouring `views.js` and JPEG pairs. The [map review tool](../../review/README.md#compare-the-buildings) uses the same catalog, grouped by OSM way in `review/sites.js` at the project root. Drag across each frame or tab to the image and use the arrow keys. The pairs use the same camera and sun on the expanded survey. They isolate the architecture changes, so other work on the streets, trees and people may differ in the final game.

Each caption links to a public reference for that angle. For example, [Frunze 51](review/index.html#entry51) opens a courtyard photo, [Ilyinsky Lane 21](review/index.html#laneentry) points to a street panorama and the [loading side of Лента](review/index.html#racks) opens a centred aerial map. These external sites load only on request. Aerials show roof outlines and setbacks but cannot verify the appearance of hidden walls or doors.

The first 17 comparisons cover the [avenue, courtyards and residential blocks](EVIDENCE.md). The following 22 isolate [five commercial buildings](shops_evidence.md). These views keep the existing residential work and district finish on both sides. All comparisons have been regenerated on the same ground.

| Commercial site | Way | Street and roof comparisons |
| --- | --- | --- |
| ПиццаФабрика, 56В | 894952980 | [Portal](review/index.html#restaurant), [north entrance](review/index.html#pizzanorth), [seating](review/index.html#seating), [playground side](review/index.html#dining), [roof](review/index.html#kitchen) |
| Dental offices and shops, 56Г | 1495438872 | [Front](review/index.html#clinicview), [stairs](review/index.html#label), [florist](review/index.html#petals), [rear](review/index.html#brickwork), [plant](review/index.html#cooling) |
| Tyre workshop, 51 к4 | 118481774 | [Front](review/index.html#tyres), [awning](review/index.html#tyres6), [barred windows](review/index.html#tyrewall), [washer fluid](review/index.html#washer) |
| Service building, 56И | 364446968 | [Estimated bays](review/index.html#four), [service end](review/index.html#reception) |
| Лента, 56Д | 481261831 | [Approach](review/index.html#tram), [entrance](review/index.html#doors), [pickup windows](review/index.html#lockers), [sliding doors](review/index.html#merchandise), [sign](review/index.html#sign), [loading yard](review/index.html#racks) |

The [source notes](shops_evidence.md) and [washer cabinet study](washer_evidence.md) distinguish observations from estimates. Only the roof, access and footprint of 56И could be checked from above. Back walls, rooftop equipment and furnishings throughout this set are approximate. Windows reveal shallow, furnished rooms for exterior viewing. The doors retain the original movement boundaries.

## Northern blocks and the Dunayka

The next 52 comparisons use the combined installation. All 35 buildings have an envelope and individual close detail. Nine also have transparent glazing. Frunze 51 belongs to both the original and northern groups, so the new group fits the same building once. Each gallery entry has a **Play this view** link into the game. All 101 positions are inside the playable perimeter. The game uses 58 on-foot and 43 hover positions. The gallery follows the modelling batches and the in-game tour follows the streets. The [pose table](review/poses.csv) and [camera definitions](../../Unity/Frunze/Assets/Frunze/Play/BuildingView.cs) share the same view IDs.

### Leskova junction

The last ten comparisons cover five buildings in the base model. They share the close detail, street materials and camera coordinates of the rest of the district. The earlier Leskova 21 pair also has a revised tower and courtyard.

| Address and survey | Two views in the gallery |
| --- | --- |
| [Frunze 43/30, ТЦ Лес](../les43_references.md) | [Roof](review/index.html#lescentre) · [Doors](review/index.html#lesdoors) |
| [Frunze 45А, Камелия](../les_flower_references.md) | [Florist](review/index.html#flowers) · [Ramp](review/index.html#ramp45) |
| [Leskova 28](../les28_references.md) | [Balconies](review/index.html#les28) · [Lift rooms](review/index.html#lifts28) |
| [Frunze 41](../house41_references.md) | [Street](review/index.html#rose41) · [Roof](review/index.html#crown41) |
| [Frunze 54Б](../volga54_references.md) | [Long elevation](review/index.html#volga54) · [End wall](review/index.html#end54) |
| [Leskova 21](../flower_backdrop_references.md) | [Tower](review/index.html#tall21) · [Entry](review/index.html#base21) |

The [junction notes](../leskova_stop.md) locate the crossing and landing. For the ten base comparisons, the earlier version of `Architecture.frmesh` is required as `Assets/BeforeLeskova.frmesh` in a disposable Editor copy. Use `ArchitectureReview.Platforms` for those five addresses and `ArchitectureReview.Tower` for Leskova 21. The camera transform and lens are identical on both sides of each pair.

| Area | Guide | Start here |
| --- | --- | --- |
| Frunze 45, 47, 49, 49 к2, 51 | [Avenue evidence](avenue_north_evidence.md) | [Shopping centre](review/index.html#roza), [tower](review/index.html#tower47), [balconies](review/index.html#balcony49), [entrance](review/index.html#entry51) |
| Lebedevskaya and the school grounds | [School and service buildings](schools_evidence.md) | [Blue stair](review/index.html#garden99), [apartment block](review/index.html#flat24), [ТП-849](review/index.html#tp849) |
| Leskova 21 and 23, Ilyinsky Lane and the unfinished building | [Courtyard evidence](leskova_evidence.md) | [Eastern wing](review/index.html#east23), [tower](review/index.html#tall21), [pickup point](review/index.html#shop23a), [mast](review/index.html#mast), [construction](review/index.html#building), [east portico](review/index.html#eastport) |
| Ilyinsky Lane 25 | [Pickup shops](../ilyinsky_references.md) and [opposite skyline](../lane22_references.md) | [Street](review/index.html#lane25), [shops](review/index.html#packages), [roof](review/index.html#pickuproof) |
| Yaroslavskaya and the Dunayka | [Workshop and wastewater building](services_evidence.md) | [Yard](review/index.html#yard), [bay](review/index.html#bay), [street](review/index.html#shinko), [pump](review/index.html#pump) |

## Install in Unity

The meshes, textures and materials are ready to use. The [installer](../../Unity/Frunze/AgentScripts/InstallArchitecture.cs) builds one local catalog from the live survey. Blender is only needed to edit or regenerate meshes.

Use Unity 6000.7.1f1 with the project already open in Edit mode. Point `P` at the intended Editor project. Save outstanding work before opening a scene or rebuilding. The examples use Unity CLI 1.4.0.

```sh
P="$(cd Unity/Frunze && pwd)"
frunze_command() {
    "$HOME/.unity/bin/unity" command --project-path "$P" "$@" --json
}
frunze_command asset refresh
frunze_command editor status
```

Wait for import and compilation to finish. Open the scene if needed. **Run the installer after every BuildWorld.Apply.** BuildWorld saves the base scene automatically and resets the architecture links. If the current survey has already been applied, begin with the installer.

```sh
frunze_command scene open --path Assets/Scenes/Frunze.unity
frunze_command script run --file AgentScripts/BuildWorld.cs --entry BuildWorld.Apply
frunze_command script run --file AgentScripts/InstallArchitecture.cs --entry InstallArchitecture.Apply
frunze_command script run --file AgentScripts/ArchitectureTest.cs --entry ArchitectureTest.Run
frunze_command script run --file AgentScripts/ArchitectureTest.cs --entry ArchitectureTest.Entries
frunze_command script run --file AgentScripts/ArchitectureTest.cs --entry ArchitectureTest.Shops
frunze_command script run --file AgentScripts/ArchitectureTest.cs --entry ArchitectureTest.Shaders
```

Inspect the result. The installer saves both building materials and `Assets/Frunze/Architecture/Building catalog.asset`, then leaves the open scene dirty for review. Keep the generated catalog, its Unity-generated `.meta` and the saved scene together. Save, reopen and check both modes before packaging.

```sh
frunze_command scene save
frunze_command scene open --path Assets/Scenes/Frunze.unity
frunze_command script run --file AgentScripts/ArchitectureTest.cs --entry ArchitectureTest.Run
frunze_command editor.playmode start
frunze_command editor status
```

When the Editor reports Play mode, run the checks and stop playback.

```sh
frunze_command script run --file AgentScripts/ArchitectureTest.cs --entry ArchitectureTest.Run
frunze_command script run --file AgentScripts/MotionTest.cs --entry MotionTest.Run
frunze_command script run --file AgentScripts/RoutesTest.cs --entry RoutesTest.Run
frunze_command script run --file AgentScripts/ExpansionTest.cs --entry ExpansionTest.Run
frunze_command editor.playmode stop
frunze_command console status
```

### What changes on a survey update

- Each install starts from a copy of `Survey/Architecture.frmesh` in its current order. New ways keep their source geometry and anchors and receive the shared material. The building pass never writes the imported source or changes the player boundary, routes, terrain or controls.
- The ways listed in `Anchors.csv` have fitted meshes. Their offsets follow source anchor changes in east, height and north. An edit guard checks vertex and index counts, bounds, finishes, UVs, index order and a weighted position sum. A mismatch keeps the revised survey mesh, disables old fittings and prints a warning. `ArchitectureTest.Run` deliberately flags any missed upgrade so the affected building can be inspected before release. Review substantially changed outlines and the order of their vertices before rebaking.
- The scene renderer, existing MeshCollider and `District.architecture` all point to the same installed envelope. The game still uses its original footprints, entrance and projection data for movement. Two optional children carry visual work. **Joinery and fittings** holds small details and **Exterior glazing** holds the transparent panes. Both are free of colliders. Repeated installs reuse these children and the single `BuildingLight` component.
- `ArchitectureTest.Entries` reports the lowest residential step centres in metres and their rise above nearby ground. A negative rise means the tread intersects the terrain. `ArchitectureTest.Shops` samples 18 thresholds on the five commercial sites and checks clearance 750 mm beyond each sample. Recheck these diagnostics whenever paths or terrain change.

## How it renders

[Envelope.shader](../../Unity/Frunze/Assets/Frunze/Architecture/Envelope.shader) reuses the district's URP lighting, atmosphere, texture arrays, terrain contact data, depth and shadow passes. Two shared materials follow the district's sun and detail controls. Each play session uses its own copies. Masonry, ceramic facing, mortar, metal, sealant and roof laps have different roughness, relief and weathering. Joint visibility falls with projected pixel size. Near-wall relief fades by 68 m on high detail.

- **Openings.** [openings.py](openings.py) cuts wall and facing layers together, preserves metric UVs and closes each reveal with a pane. At the four affected brick blocks, 1,041 windows move back 171 mm from their former position about 60 mm ahead of the wall. Frunze 53 already had deep reveals. Its balcony glazing now turns around the edges.
- **Glass.** [Glazing.hlsl](../../Unity/Frunze/Assets/Frunze/Architecture/Glazing.hlsl) intersects the view ray with an implied room and a separate curtain plane. This follows the principle of [Joost van Dongen’s interior mapping](https://www.proun-game.com/Oogst3D/CODING/InteriorMapping/InteriorMapping.pdf#page=1). Sixty-four original curtain, blind and plant arrangements mix with panes of different tint and angle. A Fresnel term increases reflection at a grazing angle. These are visual interiors only.
- **Reflections.** Sixty-two stations provide four lateral views each from the game itself. [The view selector](reflections.py) checks for intervening walls and matches the outer face of each sheet to a nearby street position. The [Unity importer](../../Unity/Frunze/Assets/Frunze/Editor/GlassAssignments.cs) reads the selection tables. Of 12,082 envelope panes, 11,970 have a direct view, as do 57 of 93 joinery panes. Others use the sky and ground response. Sky and sunlight respond live. Buildings and trees are captured, with approximate parallax. Moving people and vehicles do not appear in those captures. This avoids the repeated scene renders described in [Unity’s reflection probe performance guide](https://docs.unity3d.com/6000.0/Documentation/Manual/RefProbePerformance.html). Local reflections reach 170 m on high and 54 m on low. Interior depth fades out by 144 m and 76 m respectively. The 248 slices at 160 × 160 RGBA32 use about 32.3 MiB of GPU texture memory including mipmaps.
- **Shop windows.** [Storefront.shader](../../Unity/Frunze/Assets/Frunze/Architecture/Storefront.shader) blends one outward-facing sheet per opening over real room geometry. The sheet follows the opaque depth pass, receives light and uses separate tint, edge shading, rain film and a view-dependent reflection. All 537 transparent panes have a clear station. For the upper windows of Лента, both ends of the sightline must clear the lower roof. The 23 panoramic strips at 1024 × 176 in `Shopfront.frlayers` concentrate detail near eye level and in front of the main elevations. Each strip is assembled offline from four 768 × 768 in-game views. The resulting array occupies about 20.6 MiB of GPU memory with mipmaps. Like the residential reflections, it approximates parallax and excludes moving actors.
- **Materials and signs.** The commercial finish codes 44–59 are listed in [shops.py](shops.py). [Finishes.hlsl](../../Unity/Frunze/Assets/Frunze/Architecture/Finishes.hlsl) shades wood boards, folded panels, painted shutters, granite and metal. [shop_signs.py](shop_signs.py) draws the small signs and merchandise with Pillow. The Blender pass extrudes the large lettering. Both use the project's [OFL-licensed Manrope typefaces](../../licenses/manrope.txt). No street or aerial photographs are embedded.
- **Contact shadows.** [bake.py](bake.py) casts 80 distance-weighted hemisphere rays at eligible mesh vertices. [roof.py](roof.py) packs the separate roof levels into one 2048 × 2048 R8 map, about 5.33 MiB with mipmaps. Its 32 rays per covered texel resolve the contact of equipment on large roof faces. All these rays run offline. See [vertex occlusion baking](https://gamedev.net/blogs/701/entry-2260551-a-vertex-occlusion-baking-guide/).
- **Cost.** Fine fittings receive light and shadows and omit shadow casting. Their [LODGroup](https://docs.unity3d.com/6000.0/Documentation/Manual/class-LODGroup.html) culls below 40% screen height with a reference size clamped to 32–80 m. Main silhouettes, wall openings and roof landings remain on the envelope. The shop glass and its primary room surfaces stay in place when the small fittings disappear.

## Edit or regenerate

The following commands run from the repository root. Use Blender 5.3.1 for the mesh tools. On macOS, `BLENDER` can point to `/Applications/Blender.app/Contents/MacOS/Blender`. Use the pinned [Python dependencies](../requirements.txt) for the atlases and reflection tables.

### Edit a specific building in Blender

Start with a copy of [Buildings.blend](Buildings.blend). The **Inspection views** collection includes the 101 review cameras in the same order as the [comparison viewer](review/index.html). Each uses the survey coordinates and vertical field of view stored in the pose table with 1440 × 900 framing. The ten new street views range from 28° to 65.5°. Earlier views use 62°. Choose a camera in the Outliner, then use **View → Cameras → Set Active Object as Camera** in the 3D viewport. These viewpoints omit streets, vegetation and other buildings to keep the fittings accessible.

The following commands create a fresh copy from the installed mesh files if those have changed. The second command checks that the newly saved file has the same geometry as the source.

```sh
BLENDER="${BLENDER:-blender}"
OUT="$(mktemp -d)"
"$BLENDER" --background --factory-startup --python-exit-code 1 \
    --python tools/architecture/edit.py -- --new "$OUT/Buildings.blend"
"$BLENDER" --background --factory-startup "$OUT/Buildings.blend" --python-exit-code 1 \
    --python tools/architecture/edit.py -- --check
```

Open the resulting file in Blender. The three mesh collections are `Envelopes`, `Joinery` and `Storefronts`, with objects named by OSM way. Solid view previews baked vertex colours. Material Preview can show the packed shop artwork when `Panels.png` was present during import. Inspect the actual materials, depth and glass in Unity. Keep `Finish` as the byte colour point attribute, `Metres` as the active UV layer, the material `layer` values and the objects’ `asset`, `catalog`, `source_packet` and `initial_packet` properties. Apply any modifiers and save. Keep each envelope, its fittings and any glazing aligned.

```sh
"$BLENDER" --background --factory-startup "$OUT/Buildings.blend" --python-exit-code 1 \
    --python tools/architecture/edit.py -- --export "$OUT/exported"
```

The output directory must be new. `--check` compares the saved file to the source and fails when edits are present. `--export` preserves untouched packets and prints the changed object names. Both reject stale sources. Use `--directory` to point at a directory containing the three source catalogs. Review all three exports in an isolated project, keeping the existing asset GUIDs. Save any hand edits separately before a procedural rebake. Larger changes to walls or equipment should be made in the generator so that shading and roof contact are baked again. Recheck movement and landing data after changes to a collision surface.

### Rebuild the fitted meshes and atlases

Finish exporting the base city and synchronising the Unity survey before starting this pass. The bake checks that neither input changed while it was working. Use `--check-anchors` to compare each source building with the stored geometry and finish signatures before installation.

```sh
"$BLENDER" --background --factory-startup --python-exit-code 1 \
    --python tools/architecture/bake.py -- --out "$OUT/baked" --rays 80
"$BLENDER" --background --factory-startup --python-exit-code 1 \
    --python tools/architecture/bake.py -- --out "$OUT/baked" --check-anchors
python3 tools/architecture/interiors.py "$OUT/baked"
python3 tools/architecture/shop_signs.py "$OUT/baked/Panels.png"
python3 tools/architecture/reflections.py --folder "$OUT/baked"
```

The generator reads `assets/world.json.gz`, the original `Unity/Frunze/Assets/Frunze/Survey/Architecture.frmesh` and the project's modelling functions in [model.py](../model.py) and [avenue_blocks.py](../avenue_blocks.py). Use matching world and source geometry from the same revision. Review `Envelopes.frmesh`, `Joinery.frmesh`, `Storefronts.frmesh`, `Anchors.csv`, `Deck.png`, `Curtains.png`, `Panels.png`, `GlassViews.csv` and `GlassViews.hlsl` together. Copy these nine files into `Assets/Frunze/Architecture` in a test project, retain the existing `.meta` files, refresh, install and retest.

### Add another building

1. Add its way number to `bake.TARGETS` and choose its generator in `retrofit(b,p,uv,col,norm,offsets,starts,tri)`. Preserve that signature. Return the base shell and a separate detail form, which may be empty. Set `shell.storefront` only for a nonempty transparent layer. Use survey metres with east, north and height above the building base. The writer applies the base height.
2. For each flat membrane use finish 34, upward winding and a single consistent metric UV grid across the triangles at that elevation. [roof.py](roof.py) reserves the original 11 sites, packs new levels with room to dilate their edges and marks the baked surfaces with 39. Slopes keep their original UVs. Avoid assigning 39 by hand. If the atlas fills, update both `SIZE` and `METRES` at 6.4 pixels per metre, keep the scale in [Envelope.hlsl](../../Unity/Frunze/Assets/Frunze/Architecture/Envelope.hlsl) aligned and check the Unity import size.
3. Rebuild the catalogs and roof map in one pass, regenerate the Blender file from those catalogs and install after rebuilding the survey scene. Verify new landings, sill heights and nearby routes. Review the projection and station selection before reusing the transparent material far from these windows.

### Regenerate local reflections or comparisons

Use a scratch project with the installed scene saved and open in Edit mode. Set `P` to that project for the CLI function above. Copy the optional editor helpers from this directory into its `AgentScripts` directory. Neither helper belongs in the player.

```sh
cp tools/architecture/CaptureReflections.cs tools/architecture/ArchitectureReview.cs "$P/AgentScripts/"
frunze_command script run --file AgentScripts/CaptureReflections.cs --entry CaptureReflections.Bake
frunze_command script run --file AgentScripts/CaptureReflections.cs --entry CaptureReflections.Shops
frunze_command script run --file AgentScripts/CaptureReflections.cs --entry CaptureReflections.Vehicles
frunze_command asset refresh
frunze_command script run --file AgentScripts/ArchitectureReview.cs --entry ArchitectureReview.Pairs
frunze_command script run --file AgentScripts/ArchitectureReview.cs --entry ArchitectureReview.Shops
frunze_command script run --file AgentScripts/ArchitectureReview.cs --entry ArchitectureReview.Areas
frunze_command script run --file AgentScripts/ArchitectureReview.cs --entry ArchitectureReview.Timings
frunze_command script run --file AgentScripts/ArchitectureReview.cs --entry ArchitectureReview.ShopTimings
```

`CaptureReflections.Bake` replaces the scratch copy of `Assets/Frunze/Architecture/Reflections.frlayers`. `CaptureReflections.Shops` writes `Shopfront.frlayers` separately. `CaptureReflections.Vehicles` takes four views at each of 12 stations and writes the vehicle reflections to `Assets/Frunze/Rendering/Resources/Frunze/Lanes.frlayers`. Rerun the affected capture after a major neighbourhood change. Run `python3 tools/architecture/reflections.py --check` from the repository root to check the installed tables. After a manual Blender export or changes to the capture locations, regenerate both tables against the exported packets before importing them in Unity. `ArchitectureReview.Pairs` alternates the source and fitted architecture with a 62° camera and writes 21 pairs of 1440 × 900 game renders into `$P/ArchitectureReview/`. The [offline viewer](review/index.html) uses 17 of those pairs and all 22 from `ArchitectureReview.Shops`. The latter switches only these five buildings and their child layers. `ArchitectureReview.Areas` adds the other 52 pairs. Refresh the corresponding filenames under `review/` to update it.

`ArchitectureReview.Timings` compares five of the same viewpoints with the dynamic street preview disabled. It alternates render order, warms both states, synchronises with a single-pixel readback and reports medians of 24 samples per state and view. On an M3 Ultra in the Metal Editor at 1440 × 900, three consecutive passes produced a median change of +0.053 ms across the 15 paired comparisons. The individual changes ranged from −0.503 ms to +0.750 ms. `ArchitectureReview.ShopTimings` uses the same method on six commercial views. Across three passes on the same device, the median change over 18 comparisons was +0.009 ms, ranging from −0.881 to +0.240 ms. The variation between samples exceeded that median change. These diagnostics include driver overhead and readback. Use a player build to measure actual frame rates.

For an optional Play mode rendering check, copy [TrimProof.cs](TrimProof.cs) into the scratch project's `AgentScripts` directory and run `frunze_command script run --file AgentScripts/TrimProof.cs --entry TrimProof.Run` during a walk. It compares normal rendering of Frunze 53 against forcing the fittings on and off in the same frame. At the tested LOD bias of 2, the 37 m image matched full detail and the 295 m image matched hidden fittings. Distances are measured from the centre of the fittings' bounds.

[ShopProof.cs](ShopProof.cs) is a separate optional Play mode test. Copy it into the scratch project's `AgentScripts` directory and run `frunze_command script run --file AgentScripts/ShopProof.cs --entry ShopProof.Run`. It lands the player on all five commercial roofs, checks the visible contribution of transparent panes and switches through all six light and detail combinations at the supermarket. It restores the original camera, renderers and settings. The five street images appear in `$P/ShopProof/`.

## Combined installation

The common Blender pass checked 3,386 window openings and 537 transparent panes at five points each. The 19,615 rays test depth, containment and the expected material. Additional local probes are described in the site notes. The current mesh library reopened with zero changed packets. Running the installer twice produced the same 35 shells, 35 sets of joinery and nine glass objects, with 114 other envelopes unchanged. The 149 installed main meshes contain 735,710 triangles. Joinery has 541,558 triangles and separate culling. The nine transparent objects add 1,074 triangles.

### Ground and entrances

The integrated survey uses [frontages.py](../frontages.py) to build courtyard paths, driveways and the Leskova parking bay. The positions and directions of 50 bottom steps come from the imported models. A separate path to the west of Ilyinsky Lane 21 remains open after removing the unsupported second doorway. The path lengths, kerbs and asphalt widths are estimates. The [connectivity test](../check_entrances.py) checks the finished paving against each approach and parked car in the two editions. The Editor measured the first visible treads 29–177 mm above the surface and the 21 commercial approaches 14–169 mm above it. The movement check in [StreetStepTest](../../Unity/Frunze/AgentScripts/StreetStepTest.cs) covers 33 approaches at two speeds and four frame rates. It includes the Frunze 45 pharmacy landing, the external flight of stairs at Leskova 23A and the individual steps at Ilyinsky Lane 21, Leskova 21 and 23 and Frunze 49 and 51.

To list fitted OpenStreetMap ways on a clean clone, run `python tools/architecture/survey.py`. Supply a saved local polygon ID and `--margin 0` to check just that area, including buildings it partly intersects. No private review file is needed to run the game or regenerate the meshes.

## Validation record for the 16-site review

These figures cover the 11 original sites and five commercial sites in the viewer, before subsequent integrations. Tests used an isolated Apple Silicon Unity 6000.7.1f1 URP project with the expanded survey of 154 buildings. Rebuilding the world, installing twice, saving and reopening preserved every address, mesh and anchor. The same checks passed in Play mode on Metal.

| Check | Result |
| --- | --- |
| Source and installed meshes | 138 unchanged, 16 fitted, 16 independent sets of close detail and five glazed frontages |
| Main triangles | 495,458 source → 561,211 with the first 11 sites → 577,329 with all 16 (+16,118 for these shops) |
| Optional fittings | 138,621 triangles combined before LOD culling, plus 886 always available for transparent glazing |
| Collision | 49 near buildings verified, 17 roof rays within 12 mm of movement heights, 5.81 m split at Frunze 53, 4.14 m headroom at the workshop probe |
| Simulated anchor shift | Moving way 95867660 east 52 mm, up 512 mm and south 149 mm in memory produced less than 0.003 mm of drift over two installs |
| Window occlusion | 5,205 residential ray checks, 2,215 interior probes through 443 commercial panes |
| Lighting and movement | Both detail settings, three sun presets, 10 stops, 16 views, 90 walking routes, 90 flight paths and the seven-point boundary checked |
| Shader compilation | Five keyword sets on Metal vertex and fragment and linked GLES3x for WebGL 2, 30 successful compilations across both shaders, at most 11 texture bindings |
| Edit round trip | An unchanged Blender export of 37 objects matched all three mesh catalogs byte for byte. All 22 previous mesh packets matched after accounting for the expanded roof UV range. The original roof pixels were unchanged. |
| Commercial approaches | All 18 clear, with threshold rises from 3 to 77 mm. |

The first terrain check found a south entrance tread at Frunze 51 к3 (east 374.278, north −19.104 m) 14 mm below grade. The integrated survey carries the foundation landing farther across this slope. Rerunning `ArchitectureTest.Entries` measured a 144 mm first step there, with all 18 checked first treads now 105–200 mm above the adjacent ground. Recheck after path or terrain edits. See the [entrance and roof tests](../../Unity/Frunze/AgentScripts/ArchitectureTest.cs).
