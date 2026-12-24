# Frunze · Evidence and limits

The original survey covers about 428,483 m² in Yaroslavl. The Dunayka extension adds 37,121 m². The [road connection](tools/bondarny_references.md#workshop-connection) adds another 5,801 m² and the [Leskova platform](tools/leskova_stop.md) adds 10,600 m². Together they bring the playable area to 482,005 m². Walking, jet flight, routes and the review map share this outline. Surrounding blocks provide a skyline. Buildings are exterior reconstructions. No street imagery or commercial map tiles are bundled with the game.

## Position and relief

* Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [site](https://www.openstreetmap.org/#map=17/57.57800/39.91300) was extracted on 23 December 2026. The source extract is in `tools/map.osm.json.gz`. The adapted geographic database and the map-derived layout in `assets/world.json.gz` are available here under the ODbL. Buildings retain way IDs. The extract includes roads beyond the movement boundary. The game infers many curb lines, planted areas, signs, parking spaces and minor paths.
* [Beyond the walkable area](tools/skyline.py), 499 background buildings come from a separate filtered OSM extract in `tools/horizon.osm.json.gz` dated 24 December 2026. It carries the same ODbL attribution. There are 247 tagged floor counts and 252 estimates. Road, tree and roof details there are distant approximations. The [ground colour masks](tools/outskirts.py) are generated from map geometry.
* Elevation adapted from Yufeng Ho and Tom Hengl, OpenGeoHub, [GEDTM30 v1.2.0](https://doi.org/10.5281/zenodo.18887460), 6 March 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Methods](https://doi.org/10.7717/peerj.19673) and [source raster](https://opentopography.s3.sdsc.edu/raster/GEDTM30/GEDTM30_be/gedtm_rf_m_30m_s_20060101_20151231_go_epsg.4326.3855_v1.2.tif). The cropped 144 × 79 window is `tools/GEDTM30-frunze.tif`. The original observations span 2006–2015. A 2026 update of a global model cannot locate individual kerbs or resolve recent excavations. [Copernicus GLO-30](https://registry.opendata.aws/copernicus-dem/) was a cross-check only.
* One arc-second here covers roughly 16.6 m east–west and 30.9 m north–south. `tools/heightfield.py` limits local spikes against a 3 × 5 median, smooths at a 28 m scale, grades Frunze Avenue and blends horizontal foundation pads into the slope. A metric 8 m interpolation grid drives both rendering and movement. Road and marking triangles are cut on the same diagonals. Millimetres are the storage precision. Physical accuracy depends on source resolution and modelling choices. The footbridge grade, channel bed, playground, residential landings and river banks use local geometric adjustments.
* The origin is 57.578° N, 39.913° E, 99 m above EGM2008. East = (longitude − 39.913) × 59826.91, north = (latitude − 57.578) × 111370.19. Blender uses east, north, up. Unity uses east, up, north. GeoJSON always uses longitude, latitude.

| Corner in boundary order | Latitude | Longitude | Processed ground near corner |
| --- | ---: | ---: | ---: |
| 1 | 57.57835 | 39.90546 | 100.54 m |
| 2 | 57.57398 | 39.91082 | 95.67 m |
| Frunze tie-in | 57.57629327 | 39.91717987 | 94.63 m |
| Junction west | 57.57475586 | 39.91896387 | 90.64 m |
| Junction south-east | 57.57490393 | 39.91937539 | 91.85 m |
| Yaroslavskaya Street | 57.57634588 | 39.92171899 | 94.45 m |
| Extension east | 57.57641328 | 39.92162520 | 93.73 m |
| 3 | 57.57757 | 39.92069 | 89.54 m |
| 4 | 57.58211 | 39.91697 | 98.16 m |
| Leskova east | 57.58085169 | 39.91311808 | 99.80 m |
| Leskova north | 57.58161888 | 39.91224960 | 100.47 m |
| Leskova west | 57.58112435 | 39.91073576 | 100.14 m |
| Leskova south | 57.58035716 | 39.91160424 | 99.35 m |

## Street and aerial checks

Gallery dates in the source notes generally identify publication, upload or cache times. The date of photography is often unknown. To check for changes, match fixed landmarks across independent views. For example, the [washer-fluid kiosk and former collection point](tools/architecture/washer_evidence.md) are visible from several directions. An image file dated 2026 repeats an older panorama from 2024. April 2025 imagery still shows the row of cabinets, while the May overhead image and the later shop photographs show open ground. The operator still lists the address and no replacement position could be established.

The [building gallery](https://frunze.pukhanov.ru/buildings/) pairs game renders taken at the same position before and after the architecture pass. Each of the 101 captions links to a photograph, panorama, house record or aerial map. The linked image can have a different angle or date. A source that establishes the plan may leave details of an entrance unknown. See the [shared index](tools/architecture/review/views.js) and the evidence for each address below.

The 16 comparison cameras in [reference.js](src/reference.js) include links to the original panoramas. Most are Yandex views from 2025, including the [front of No. 53](https://yandex.ru/maps/16/yaroslavl/?ll=39.916921%2C57.576658&panorama%5Bdirection%5D=67.88%2C16.99&panorama%5Bfull%5D=true&panorama%5Bpoint%5D=39.916921%2C57.576658&z=17). The PizzaFabrika view is from 2024. [Google Street View at No. 49](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=57.5790605,39.9140154&heading=56&pitch=7&fov=90) supplied a second perspective from 2019. Panorama services may replace the imagery at those coordinates. Two eastern views use closer game cameras to keep them inside the polygon.

The [Esri World Imagery reference](https://www.arcgis.com/apps/mapviewer/index.html?basemap=satellite&center=39.91035,57.577014&level=18) is a 22 May 2025 Vantor GE01 scene here. Its reported positional accuracy is about 8.47 m. The [25 October 2026 Sentinel-2 scene](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_37VED_20261025_0_L2A) was checked for district-scale changes. It lacks façade detail. [Late-2026 construction updates](https://realty.yandex.ru/yaroslavl/kupit/novostrojka/volga-park-538910/hod-stroytelstva/) were useful on the western skyline.

Detailed visual evidence is grouped by area. Each ledger explains what was seen, which dates were available and where estimation was necessary.

* [Dunayka extension, bridge, workshop, park and slope](tools/dunayka_references.md)
* [Focused building survey and source photographs](tools/architecture/EVIDENCE.md)
* [Frunze 45–51](tools/architecture/avenue_north_evidence.md)
* [Lebedevskaya and the school](tools/architecture/schools_evidence.md)
* [Leskova and Ilyinsky Lane](tools/architecture/leskova_evidence.md)
* [Ilyinsky Lane 25, November 2026 shopfronts, footprint and forecourt](tools/ilyinsky_references.md)
* [Ilyinsky Lane 20 and 22, buildings beyond the playable perimeter](tools/lane22_references.md)
* [Frunze 51 к4, 56В, 56Г, 56Д and 56И](tools/architecture/shops_evidence.md)
* [Yaroslavskaya workshop and the round utility building](tools/architecture/services_evidence.md)
* [Frunze Avenue blocks](tools/avenue_references.md)
* [Residential courtyards and Ilyinskaya](tools/courtyard_references.md)
* [Shops and service buildings](tools/retail_references.md)
* [The Bondarny car park and the route from the workshop](tools/bondarny_references.md)
* [Bus stop, spruces and parking frontage](tools/frontage_references.md)
* [Sudostroitel cooperative](tools/garage_references.md)
* [North](tools/north_references.md), [west](tools/west_references.md) and [east](tools/east_references.md) skyline

Rear elevations, window contents, building heights without surveyed dimensions, roof equipment, individual garage bays and tree species are estimates. Vehicles and pedestrians are simulated. Store names identify existing places. No affiliation is implied.

At Ilyinsky Lane 25, the eastern end of the row reaches beyond the playable edge. The [street view in the game](https://frunze.pukhanov.ru/#view=lane25) shows the reconstructed shopfronts from inside the district. The eastern entrance location, room fittings and obscured sides are estimates. The 56И service building has only map and overhead evidence for its massing. Its four shutters are an interpretation.

The 2025 [Leskova panoramas](tools/architecture/leskova_evidence.md) inform the inset bay, sign positions, sheet-metal hoarding and unfinished forecourt. In [frontages.py](tools/frontages.py), measured points on the reconstructed stairs anchor paths and aprons. Widths, surfaces, kerb positions and the distribution of gravel are estimated from the street and overhead references. Terrain checks against the interpolated raster measure consistency within the game. The source DEM cannot resolve individual steps or kerbs.

The yellow bus is an original model. A [local two-door Volgabus](https://fotobus.me/photo/3361421/), a [rear view](https://progorod76.ru/news/65945) and a [saloon reference](https://fotobus.msk.ru/photo/2904112/) informed its roof equipment, rear grilles, circular lights and passenger area. The [earlier exterior](https://fotobus.msk.ru/photo/3808141/) and [seating reference](https://fotobus.msk.ru/photo/3029153/) also informed the door arrangement, blue cushions and rails. Dimensions, fleet numbers, instruments, signage and trim are game artwork. None of these sources establishes the actual vehicle assigned to a particular run.

The [line 49 stop list](https://www.yargortrans.ru/config.php?rid=1095) provides the order of the stops and the two destinations. The [shelter evidence](tools/shelter_references.md) covers the steel frames, benches, yellow fascias and illuminated front panels. The game displays an estimate from the simulated vehicles. For a [trip in both directions](Unity/Transit.md#where-the-game-route-differs) within the district, the centre-bound Leskova stop now lies within about two metres of its map marker. The approach crosses the signalled junction. Windows and paint reflect renders of the district.

## Courtyards, people and night

The [courtyard evidence ledger](tools/courtyards/EVIDENCE.md) covers Ilyinskaya 30 and Frunze 49 к2, 51 and 53. It lists the sources for positions, paths and planting, including the portions hidden by apartment buildings or trees. The Blender kit uses original meshes for the slides, swings, rails, seats, bins, garden edging and planting. The construction, colour, wear and some equipment placements are estimates.

The [street life guide](Unity/StreetLife.md) describes the pedestrian paths and the lighting model. The clock, occupants, journeys, boarding events, window use and light levels are simulated. The scene uses the modelled posts, entrances and shop signs as lighting anchors. It uses no live location or timetable service.

## Materials, type and sound

[Poly Haven](https://polyhaven.com/license) provided CC0 surfaces and sky. The game uses resized, recompressed diffuse textures and the first eight corresponding OpenGL normal maps.

* [asphalt 02](https://polyhaven.com/a/asphalt_02)
* [concrete pavement](https://polyhaven.com/a/concrete_pavement)
* [leafy grass](https://polyhaven.com/a/leafy_grass)
* [gravelly sand](https://polyhaven.com/a/gravelly_sand)
* [grey plaster 02](https://polyhaven.com/a/grey_plaster_02)
* [concrete floor 02](https://polyhaven.com/a/concrete_floor_02)
* [rusty painted metal](https://polyhaven.com/a/rusty_painted_metal)
* [bark willow](https://polyhaven.com/a/bark_willow)
* [sparse grass](https://polyhaven.com/a/sparse_grass)
* [worn asphalt](https://polyhaven.com/a/worn_asphalt)
* [grass ground](https://polyhaven.com/a/grass_ground)
* [brown mud leaves 01](https://polyhaven.com/a/brown_mud_leaves_01)
* [kloofendal 48d partly cloudy puresky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)

The window and foliage atlases, signage, material variation and geometry are generated for this project. Ambient traffic and footsteps were synthesized for the game and edited into loops and one-shots. Jet audio responds to movement. The engine, tyre noise, door, horn, air brake and impact sounds are generated in [unity_sync.py](tools/unity_sync.py). Plates are fictional, and the unbranded vehicle shapes are original Blender models. Local reflections come from rendered views of this district. No location audio was recorded.

* [Manrope](licenses/manrope.txt) and [IBM Plex Mono](licenses/plex.txt) use the SIL Open Font License.
* The browser edition uses [Three.js](licenses/three.txt) under its MIT license. Its offline HTML contains these notices.
* Unity projects and Players use Unity's own [Editor Software Terms](https://unity.com/legal/editor-terms-of-service/software).
