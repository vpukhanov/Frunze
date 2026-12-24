# The Bondarny entrance and the workshop connection

[Start in the car park](https://vpukhanov.github.io/Frunze/#lot) · [Start by the tyre workshop](https://vpukhanov.github.io/Frunze/#shinko)

![Unity reconstruction of the entrance from 2nd Bondarny Lane](../Unity/Images/Bondarny.jpg)

## 2-й Бондарный переулок

OpenStreetMap records a [fenced, fee-paying surface lot](https://www.openstreetmap.org/way/118481775) next to the [driveway on 2nd Bondarny Lane](https://www.openstreetmap.org/way/364446967). The source ring closes completely. Applying the same collision to all four sides left 27 cars sealed inside, even after removing every other vehicle from the reachability test.

Three overhead views inform the approach.

* [1 August 2016](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/25521/18/79531/160135) and its [capture record](https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2018_r13/MapServer/identify?geometry=39.9124679,57.5779586&geometryType=esriGeometryPoint&sr=4326&mapExtent=39.91147,57.57696,39.91347,57.57896&imageDisplay=290,290,96&tolerance=1&returnGeometry=false&f=json)
* [8 October 2021](https://wayback.maptiles.arcgis.com/arcgis/rest/services/world_imagery/wmts/1.0.0/default028mm/mapserver/tile/10321/18/79531/160135) and its [capture record](https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2022_r12/MapServer/identify?geometry=39.9124679,57.5779586&geometryType=esriGeometryPoint&sr=4326&mapExtent=39.91147,57.57696,39.91347,57.57896&imageDisplay=290,290,96&tolerance=1&returnGeometry=false&f=json)
* [22 May 2025](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=39.91081035,57.57688660,39.91542366,57.57936482&bboxSR=4326&imageSR=3857&size=1260,1260&format=jpg&f=image) and the [GE01 source metadata](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/identify?geometry=39.913,57.578&geometryType=esriGeometryPoint&sr=4326&mapExtent=39.911,57.577,39.915,57.579&imageDisplay=800,800,96&tolerance=1&returnGeometry=false&f=json). Resolution is 0.46 m, with stated positional accuracy of 8.47 m.

The paved approach appears near the eastern end of the street frontage. Trees, parked vehicles and image registration limit the precision. The map extract has no tagged gate node. The [model](bondarny.py) places its centre 36.08 m from the western corner along the front fence. Two 39 cm footings leave a 6.63 m clear gap. The sliding leaf, motor, guide rollers, photocells, paint and reflectors are illustrative. The gate remains open in the game.

The new layout keeps 29 vehicles in perimeter and centre rows. This count includes two vehicles moved off the approach. The parking pattern is simulated. The player arrives beside a crossover pointing through the entrance. The posts, retracted leaf, motor and fence have separate collision geometry.

## Workshop connection

The marked Dunayka polygon included the [tyre workshop](architecture/services_evidence.md) but stopped short of the road centres. Three parked cars could reach the avenue only by crossing a long strip of soft ground. The new playable strip follows [Yaroslavskaya Street](https://www.openstreetmap.org/way/45737556) to its junction with the [inbound carriageway of Frunze Avenue](https://www.openstreetmap.org/way/1192602491). Both roads were already rendered.

The original four corners, the 37,121 m² Dunayka extension and the additional 5,801 m² road strip remain separate in [playable.py](playable.py). The game uses their union. The [local comparison](http://127.0.0.1:48377/#coverage) shows the marked extension in teal and the road strip in amber. The entrance apron still has patches of compacted earth, as in the [workshop references](dunayka_references.md).

See [the route test](drive/README.md) for the geometry, vehicle controls and limits of the check.
