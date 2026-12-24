"""Playable coverage compiled from the survey and integrated review extensions.

Rings are GeoJSON order (east longitude, north latitude), without a duplicated
closing vertex. Only the chosen geometry is vendored. The editor's personal
review database is optional and never read or modified by a game build.
"""
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from shapely.ops import snap

SURVEY = [(39.90546,57.57835),(39.91082,57.57398),(39.92069,57.57757),(39.91697,57.58211)]
EXTENSIONS = {
    'dunayka': [
        (39.91741488,57.57637875),(39.91912498,57.57491068),
        (39.9216252,57.57641328),(39.92069,57.57757)
    ]
}

# Narrow transport links keep the full survey separable from the two
# connectors. The workshop needs its road centres. The physical Leskova
# stop sits 67 m beyond the original avenue edge.
# Keep this road fit separate so consumers can reproduce the marked area.
ROAD_LINKS = {
    'yaroslavskaya': [
        (39.91717987,57.57629327),(39.91896387,57.57475586),
        (39.91937539,57.57490393),(39.92171899,57.57634588),
        *reversed(EXTENSIONS['dunayka'][:3])
    ],
    'leskova': [
        (39.91160424,57.58035716),(39.91311808,57.58085169),
        (39.9122496,57.58161888),(39.91073576,57.58112435)
    ]
}

def compile_outline(xy, *, road_links=True):
    # Review snaps are stored to eight decimal places. Restore coincident
    # vertices along old edges before union to avoid a sub-mm internal seam.
    def project(coords):
        return Polygon([xy(lat,lon) for lon,lat in coords])
    source = project(SURVEY)
    merged = source
    known = {xy(a,b):(a,b) for b,a in SURVEY}
    rings = {**EXTENSIONS, **ROAD_LINKS} if road_links else EXTENSIONS
    for key,ring in rings.items():
        extension = project(ring)
        if not extension.is_valid:
            raise ValueError(f'Invalid extension {key}')
        known.update({xy(a,b):(a,b) for b,a in ring})
        outline = snap(merged, extension, .002)
        merged = outline.union(snap(extension, outline, .002))
        if merged.geom_type!='Polygon' or len(merged.interiors) or not merged.is_valid:
            raise ValueError(f'{key} must connect to the current playable land without holes')
    points=list(orient(merged,1).exterior.coords)[:-1]
    start=points.index(source.exterior.coords[0])
    points=points[start:]+points[:start]
    return [list(known[p]) for p in points], Polygon(points), source
