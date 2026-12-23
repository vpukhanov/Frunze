# Lebedevskaya and the Leskova courtyard

[schools.py](schools.py) builds seven exterior meshes and their close-up fittings in Blender. The plans and relative roof levels follow the supplied survey and [OpenStreetMap](https://www.openstreetmap.org/copyright). The roof check used the [22 May 2025 Esri aerial view](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=39.903,57.573,39.923,57.583&bboxSR=4326&imageSR=3857&size=2000,1868&format=jpg&f=image). The two Yandex panorama identifiers below date to 21 April 2025. Gallery photo dates are unconfirmed. No reference photographs are embedded in the meshes.

## Lebedevskaya 26

**Kindergarten No. 99 · [95867595](https://www.openstreetmap.org/way/95867595).** The [school’s current directory](https://ok11-yar.edu.yar.ru/svedeniya_ob_obrazovatelnoy_40/osnovnie_svedeniya/index.html) lists this address and the No. 99 kindergarten within Education Complex No. 11. The [entrance photograph](https://avatars.mds.yandex.net/get-altay/1903890/2a0000016e6e53a481e9f604ba585390b1a4/XXL_height) in the [gallery](https://yandex.com/maps/org/detsky_sad_99/1120396306/gallery/) shows pale blue infill, deep light-coloured piers, a shallow upper band, broad classroom windows and a narrow blue stair rising to the right across a three-panel end. The [street panorama](https://yandex.ru/maps/16/yaroslavl/?ll=39.917055%2C57.580363&panorama%5Bid%5D=1311856334_653431288_23_1745241821&panorama%5Bpoint%5D=39.917055%2C57.580363&panorama%5Bdirection%5D=230.8%2C10&panorama%5Bfull%5D=true&z=18) is partly screened by trees.

The west stair follows the short end of the northern classroom wing, edge 7. Its 4.35 m run and 3.94 m landing are estimated from the photo and footprint. Four ground collision polygons are listed in `EXTRA_SOLIDS`. The other three stairs and five entrances retain their existing gameplay positions. Their exact locations and the sign design are inferred. Rows of roof vents follow light marks on the aerial view. Their shapes and sizes are estimates.

**Service wing · [95867666](https://www.openstreetmap.org/way/95867666).** The right side of the same entrance photo shows a low red brick wing, an almost blank short end with a utility box, a raised parapet and a dark cap. The five pairs of steel doors follow the earlier model on the obscured side. Their colours, hinges, roof vents and masonry repairs are interpretations.

## Lebedevskaya 24

**Apartment block · [95867673](https://www.openstreetmap.org/way/95867673).** The [street view looking east](https://yandex.ru/maps/16/yaroslavl/?ll=39.916774%2C57.580599&panorama%5Bid%5D=1311854657_653428665_23_1745241827&panorama%5Bpoint%5D=39.916774%2C57.580599&panorama%5Bdirection%5D=80.1%2C10&panorama%5Bfull%5D=true&z=18) shows pale straw brick, a red rendered plinth, closely spaced glazed loggias, a wall-mounted compressor and cream aprons with a chamfered perimeter and a second elongated relief. Both profiles are modelled. The [housing register summary](https://ossdoc.ru/mkd/yaroslavskaya-oblast/yaroslavl/ul-lebedevskaya-24) records five floors and completion in 1993. The long runs repeat the visible frontage. Six courtyard entrances and the ground-floor projections retain the survey collision footprints. The rear loggias, door styles and ventilation stacks are estimates.

**ГРП-68 · [109830384](https://www.openstreetmap.org/way/109830384).** The name, one level, function, address and flat roof come from the map. The small flat block can be seen in the courtyard from above. The yellow service pipe, buff brick, weathered metalwork and stencilled plaque are representative. There is no verified close view of its walls.

## Behind Leskova 23

**ТП-849 · [95867592](https://www.openstreetmap.org/way/95867592).** The original map labels this single-storey building ТП-849. The dark roof and service-lane orientation follow the aerial view. The [2023 view of nearby ТП-848](https://yandex.ru/maps/16/yaroslavl/?ll=39.916430%2C57.577120&panorama%5Bdirection%5D=74%2C4&panorama%5Bfull%5D=true&panorama%5Bid%5D=1311850829_653465814_23_1692186889&panorama%5Bpoint%5D=39.916133%2C57.577254&panorama%5Bspan%5D=36.975289%2C15&z=17) informed the pale masonry, steel doors, warning marks and high vents. Door arrangement and sign placement are estimated.

**Long service building · [95867617](https://www.openstreetmap.org/way/95867617).** The map and aerial view establish a single level, dimensions of approximately 25 × 12 m, brown roof and a long face along the service lane. A [June 2026 maintenance notice](https://zakupki.kontur.ru/32616118177) identifies a district heating building at Leskova 23. It does not establish which footprint is that building. The mesh has high screened windows, brick piers and service doors, with no guessed name or sign.

**Two-storey outbuilding · [432077750](https://www.openstreetmap.org/way/432077750).** The map supplies the 10 × 6 m plan and two levels. The aerial view shows a light roof beside the courtyard drive. The paired ground-floor doors, upper glazing, metal seams and roof fittings are inferred. Its use is unconfirmed.

## Geometry checks

The wall openings have 171 mm returns and use the shared glazing shader. Blender tests cast five rays into each structural window, compare deck XYZ positions to the source triangles and pack contact lighting into the shared roof atlas. The 11 stepped entries retain the original landing footprints. Ground tests use the survey’s triangle interpolation and the blue kerb channel. Elevations, pane count, door alignment and the four additional collision shapes should be checked again after changing the footprint order or entrance spacing.
