# Northern Frunze Avenue

[Blender overlay](avenue_north.py) · [Apartment references](../avenue_references.md) · [Courtyard references](../courtyard_references.md) · [Shop references](../retail_references.md)

The five models follow the survey footprints and the existing game entrances. I used the available 2025 street panoramas, exterior photographs and address records to check the façades. The gallery photographs have no reliable capture date and show different tenant signs. The scene combines observations from different dates. It contains original geometry and lettering and needs no street photographs at runtime.

## Frunze 45 · [99779099](https://www.openstreetmap.org/way/99779099)

[Роза ветров corner](https://avatars.mds.yandex.net/get-altay/15709664/2a0000019750b7de9e0beccdb06c5eb3beb1/XXL_height) · [Avenue elevation](https://avatars.mds.yandex.net/get-altay/17753003/2a0000019d447a63125388d171fcd8501499/XXL_height) · [Пятёрочка entrance](https://avatars.mds.yandex.net/get-altay/2057543/2a0000016e73e0c69f9a563eb8a57f7da40d/XXL_height) · [Building directory](https://yandex.com/maps/16/yaroslavl/house/prospekt_frunze_45/Z0AYfwZjSEcAQFttfXl5cXlqbA%3D%3D/inside/)

The photos show a tall corner recess, a red stair bay on the Leskova side, narrow windows set behind the light cladding, barred basement windows in split stone, a ramp and a flight of steps. Three wall lights follow the red band above the ramp. The avenue view shows the promotional strip, vertical ШТОРЫ sign and projecting pharmacy cross. The overlay cuts both the cassettes and their backing sheets, sets the windows behind metal returns and supports the steps down to grade. The left vestibule door, counter signs, price graphics, access hoods and roof plant are interpretations. Prices and small directories are decorative.

## Frunze 47 · [94511643](https://www.openstreetmap.org/way/94511643)

[Street panorama](https://yandex.com/maps/16/yaroslavl/house/prospekt_frunze_47/Z0AYfwZjT00DQFttfXl5cX9gbA==/) · [Street photograph](https://yandex.com/maps/16/yaroslavl/house/prospekt_frunze_47/Z0AYfwZjT00DQFttfXl5cX9gbA==/gallery/) · [Building record](https://yaroslavl.cian.ru/dom/yaroslavskaya-oblast-yaroslavl-prospekt-frunze-dom-47-1754120/)

The avenue elevation shows three red storeys below the pale brick, two more above and a raised enclosure with dark vents. The red balcony stacks turn around the sides of the wide pale bay. The overlay adds folded edges to the faceted bays, low string courses, sill and compressor fittings, roof flashing and lift-room cap joints. The single courtyard lobby and its hardware are inferred. The model follows the twelve visible residential rows and keeps the lift enclosure separate.

## Frunze 49 · [95867670](https://www.openstreetmap.org/way/95867670)

[Panorama](https://yandex.com/maps/16/yaroslavl/house/prospekt_frunze_49/Z0AYfwZkQEMOQFttfXl2eHhhZQ==/) · [Gallery](https://yandex.com/maps/16/yaroslavl/house/prospekt_frunze_49/Z0AYfwZkQEMOQFttfXl2eHhhZQ==/gallery/) · [PhotoBuildings](https://photobuildings.com/object/317416/) · [Construction record](https://jkhdom.com/dom/yaroslavskaya-oblast/yaroslavl/7234245)

The northern pair of sections projects beyond the southern four. The road side has triple window stacks, narrow beige infill, paired angled loggias with mixed glazing and a dark plinth. The 1990 panel building now has ceramic facing, repaired gable joints, galvanized and painted balcony aprons, open rails and folded caps. Each courtyard entrance has a fitted door and intercom. The positions of the replacement panels, house plates, small fittings and individual roof vents are estimates.

## Frunze 49 корпус 2 · [95867655](https://www.openstreetmap.org/way/95867655)

[Street panorama](https://yandex.com/maps/16/yaroslavl/house/prospekt_frunze_49k2/Z0AYfwZnSUQAQFttfXl2eH9kZg==/) · [Courtyard photograph](https://img.dmclk.ru/q80/9e/90/9e901e77cad981389b0f3b257e692a16d0b5cf03.jpg) · [Shop corner](https://avatars.mds.yandex.net/get-altay/15439859/2a00000197615992fdaa3d0d3827658fa613/XXL_height) · [Alternate approach](https://avatars.mds.yandex.net/get-altay/11748256/2a00000190b20df3554d25f0ed5bade064ed/XXL_height) · [Pickup listing](https://punkty-vydachi.ru/pvz/ozon-337244/)

The courtyard has light brick lift towers with paired square windows, shallow curved entry hoods and ochre faceted loggias. The overlay cuts 390 apartment and landing windows through the brick and its accent panels. On the opposite corner, photos show a common stair, a white side sign, a blue fascia, hanging pickup signs, a yellow pipe and repairs above the red plinth. The model uses the two-brand configuration with white and pink-blue lettering. The geometry of the signs, repairs, hood ribs, satellite dishes and roof equipment is estimated.

## Frunze 51 · [94511646](https://www.openstreetmap.org/way/94511646)

[2025 avenue panorama](https://yandex.ru/maps/16/yaroslavl/house/prospekt_frunze_51/Z0AYfwZmTEAHQFttfXl2eXxkZA==/panorama/?panorama%5Bdirection%5D=64.4%2C10&panorama%5Bfull%5D=true&panorama%5Bpoint%5D=39.915550%2C57.577813&panorama%5Bspan%5D=111.412415%2C60) · [Gallery](https://yandex.com/maps/16/yaroslavl/house/prospekt_frunze_51/Z0AYfwZmTEAHQFttfXl2eXxkZA==/gallery/) · [PhotoBuildings](https://photobuildings.com/object/317417/?lang=en)

This 1993 P-44 building has four aligned sections and two stepped sections near the stop. The previous ceramic-facing and balcony finish assignments stay in place. The overlay corrects reversed balcony fronts on both P-44 buildings, adds outward-facing frames, pressure plates, rail supports, basement grilles, canopy fixings and rooftop details. Individual loggia enclosures and courtyard finishes vary by household and are reconstructed.

## Geometry checks

The isolated Blender 5.3.1 test ran the actual exported survey through the common architecture pass and this overlay. All five roofs retained their original top surfaces and packed into the deck atlas. The mesh checks covered finite coordinates and UVs, nondegenerate triangles and preserved face indices. Each new residential opening passed five rays, 1,950 in total. Of 168 recessed retail pane centres, 159 reached glass directly and nine reached the intended signs. A further 25 probes checked steps, landings and the ramp against the underlying relief grid. The smallest clearance measured at those probes was 0.147 m. Small exterior fittings use the existing detail level. The overlay leaves gameplay collision and the terrain unchanged.
