"""Fit local reflections to the *outside* of individual window panes.

Run after baking the three facade catalogs and before the Unity capture.
Only the Unity importer uses selection ranges. Artist meshes and the
Blender round trip retain the original surface numbers and corner UVs.
"""
import argparse
import gzip
import json
from math import cos, radians, sin
from pathlib import Path
from runpy import run_path

import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.strtree import STRtree

from packets import mesh_loops

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / 'Unity/Frunze/Assets/Frunze/Architecture'

# Fixed survey positions, in east / elevation / north metres. Start with
# visible candidates on a 7 m grid and along outward normals. Prefer short
# unoccluded views, with clearance from tree crowns and neighbouring walls.
# The resulting set stays stable across local mesh edits and grades.
HOMES = [
    (192, 9.94, 228), (227, 9.18, 340), (-158, 10.51, 165),
    (143, 8.37, 375), (311, 7.41, -24), (87, 8.38, 305),
    (220, 7.14, 25), (-186, 10.58, 179), (199, 7.49, 4),
    (101, 8.86, 151), (73, 8.52, 340), (-116, 10.37, 165),
    (395, 3.49, 46), (122, 9.2, 179), (297, 7.13, 4),
    (220, 6.42, 109), (157, 8.43, 354), (318, 6.86, -101),
    (-144, 10.69, 109), (199, 8.22, 438), (425, 2.64, 90),
    (24, 8.63, 256), (246, 6.2, 177), (339, 5.89, 46),
    (45, 8.61, 277), (437, 2.32, 53), (171, 7.6, 46),
    (219, 6.6, 144), (276, 7.7, 368), (199, 8.56, 396),
    (-207, 10.16, 116), (31, 9.17, 326), (108, 8.3, 354),
    (374, 2.86, 88), (66, 8.61, 186), (248, 9.22, 305),
    (213, 7.37, -38), (192, 7.34, 67), (227, 8.41, 417),
    (409, 5.91, -10), (122, 9.68, 242), (-11, 9.32, 270),
    (325, 7.46, -59), (157, 9, 130), (136, 9.07, 109),
    (241, 7.27, -24), (-158, 10.51, 137), (253, 6.09, 137),
    (122, 8.55, 326), (220, 8.55, 368), (-144, 10.53, 207),
    (367, 6.16, -10), (269, 9.13, 284), (311, 4.38, -164),
    (87, 8.98, 207), (-221, 10.44, 158), (185, 9.94, 256),
    (206, 7.12, 179), (213, 9.63, 305), (255, 6.54, -136),
    # Side glazing along Ilyinsky Lane and the notch at Frunze 51 к3.
    (284, 8.4, 342), (330, 8.0, 59),
]

# Directional resolution around a shop entrance is especially valuable.
# The last column is the horizontal bearing of the centre of each panorama.
SHOPS = [
    (57, 3.1, -1, 60),
    (-22, 3.3, -13, 143.4),
    (110, 3.4, -61, 90),
    (91, 3.3, -46, 0),
    (90, 3.4, -76, 180),
    (146, 3.4, -115, 90),
    (140, 4, -94, 54.9),
    (47, 3.3, -242, 57.5),
    (250.3, 2.03, 416.8, 332),
    (462.1, -4.4, -228.5, 130),
    (269, 2.41, 413, 62),
    (443.3, -4.2, -218.4, 310),
    (55, 2.5, -21, 150),
    (-34, 3, 6, 323),
    (-18, 3, 8, 53),
    (113, 4, -114, 270),
    # High glazing behind the low entrance canopy at Frunze 56Д.
    (38.42, 7.60, -248.28, 57.5),
    (-17.3, 4.6, 279, 237.3),
    (-8, 4.9, 261, 237.3),
    (-16, 5, 297, 327.3),
    (15.5, 4.1, 259.2, 147.3),
    (213.6, 0.02, 107.3, 149.1),
    # The south end of the market row has its own pickup window.
    (70.3, 3.26, -277.9, 57.5),
]


def select(points, normals, cameras, obstacles, shop, heights=None, tops=None):
    centers = np.asarray(cameras)[:, [0, 2]]
    delta = centers[None, :, :] - points[:, None, :]
    distance = np.linalg.norm(delta, axis=2)
    projection = np.einsum('ijk,ik->ij', delta, normals)
    # A camera on the other side of a wall cannot represent the outside
    # view. Reject lines through buildings, allowing for recessed sashes.
    rows, cols = np.where((distance < (44 if shop else 70)) & (projection > .34))
    lines = shapely.linestrings(np.stack((points[rows] + normals[rows]*.93, centers[cols]), axis=1))
    visible = np.ones(len(rows), dtype=bool)
    ray,wall = obstacles.query(lines, predicate='intersects')
    if heights is not None:
        ends = np.asarray(cameras)[cols[ray],1]
        # A low strip of roof cannot obstruct a ray wholly above it.
        # Reject crossings conservatively if either endpoint is too low.
        ray = ray[np.minimum(heights[rows[ray]], ends) <= tops[wall]]
    visible[ray] = False
    ok = np.zeros_like(distance, dtype=bool)
    ok[rows[visible], cols[visible]] = True
    # Prefer the same panorama across a row of shop panes. A bearing
    # mismatch adds the horizontal distance of a normal storefront.
    cost = .7*distance + .41*(distance-projection)
    if shop:
        front = np.asarray([(sin(radians(a)), cos(radians(a))) for *_,a in cameras])
        cost += 22 * (1 - normals @ front.T)
        if heights is not None:
            cost += 2 * np.abs(heights[:,None]-np.asarray(cameras)[None,:,1])
    else:
        cost += .45*np.maximum(0, 8-projection)
    cost[~ok] = np.inf
    chosen = np.argmin(cost, axis=1)
    samples = distance[np.arange(len(points)), chosen]
    chosen[~ok.any(axis=1)] = -1
    return chosen, samples


def shader():
    # Avoid an expensive spatial search or a station uniform upload on
    # every frame. The vertex colour alpha carries the imported station.
    def hlsl(data):
        return ',\n'.join('    float3('+','.join(str(x) for x in (a,b,h))+')'
                          for a,h,b,*_ in data)
    forward = ',\n'.join(f'    float2({sin(radians(a)):.7f},{cos(radians(a)):.7f})'
                           for *_,a in SHOPS)
    return f'''// Generated by tools/architecture/reflections.py. East, north, elevation.
#if defined(FRUNZE_SHOP_WINDOW)
static const float3 ViewOrigin[{len(SHOPS)}] = {{
{hlsl(SHOPS)}
}};
static const float2 ViewForward[{len(SHOPS)}] = {{
{forward}
}};
#else
static const float3 ViewOrigin[{len(HOMES)}] = {{
{hlsl(HOMES)}
}};
#endif
'''


def bake(folder):
    assert len(HOMES) <= 64 and len(SHOPS) <= 32
    world = json.load(gzip.open(ROOT / 'assets/world.json.gz'))
    # A recessed landing can sit behind the roof outline. Use the wall
    # footprint at walking level wherever the survey has cut an opening.
    shopfront = max((Polygon(p) for p,k in zip(world['solids'],world['limits'])
                     if k=='b99779099'), key=lambda p:p.area)
    walls = [shopfront if b['id']==99779099 else Polygon(b['outline'], b['holes'])
             for b in world['buildings']]
    # The hypermarket's front windows sit at two depths and its three
    # levels share one address. Use the same decks as the Blender passes.
    market = run_path(str(ROOT/'tools/lenta.py'))['Market']
    pieces, tops = [], []
    for b, wall in zip(world['buildings'],walls):
        if b['id'] == 481261831:
            for rim,deck in market(b['outline']).decks():
                pieces.append(Polygon(rim))
                tops.append(b['base']+deck+.31)
        else:
            pieces.append(wall)
            tops.append(np.inf)
    obstacles = STRtree([p.buffer(-.43) for p in pieces])
    tops = np.asarray(tops)
    rows = ['kind,id,east_or_start,height_or_end,north_or_vertices,bearing_or_station']
    for group,stations in [('Home',HOMES),('Shop',SHOPS)]:
        for j,(x,h,y,*heading) in enumerate(stations):
            if any(poly.contains(shapely.Point(x,y)) for poly in walls):
                raise ValueError(f'{group} station {j} is inside a building')
            rows.append(f'{group},{j},{x},{h},{y},{(heading or [0])[0]}')
    for catalog in ('Envelopes', 'Joinery', 'Storefronts'):
        shop = catalog == 'Storefronts'
        cameras = SHOPS if shop else HOMES
        active = set()
        hits, missed = [], 0
        for key,p,_,col,no,offsets,_,_ in mesh_loops(folder/(catalog+'.frmesh')):
            tags = col[offsets[:-1],3]
            ids = np.flatnonzero(np.isin(tags,(51,52,53) if shop else (12,14)))
            if not len(ids):
                continue
            centers = np.asarray([p[offsets[i]:offsets[i+1],:2].mean(axis=0) for i in ids])
            normals = no[offsets[ids],:2].astype(float)/127.
            heights = np.array([p[offsets[i]:offsets[i+1],2].min() for i in ids]) if shop else None
            chosen, distances = select(centers, normals, cameras, obstacles, shop, heights, tops)
            misses = np.count_nonzero(chosen < 0)
            if misses:
                print(f'  {key} · {misses} sheltered panes use sky and ground')
            missed += misses
            hits.extend(distances[chosen >= 0])
            # Coalesce contiguous regions. The importer only changes glass.
            cuts = np.r_[0, 1+np.flatnonzero(np.diff(chosen)), len(chosen)]
            for a,b in zip(cuts, cuts[1:]):
                index = int(chosen[a])
                if index < 0:
                    continue
                active.add(index)
                start,end = offsets[ids[a]],offsets[ids[b-1]+1]
                rows.append(f'{catalog},{key},{start},{end},{len(p)},{index}')
        if hits:
            print(f'{catalog}: {len(hits)} of {len(hits)+missed} panes, {len(active)} stations, '
                  f'median {np.median(hits):.1f} m, 90th percentile {np.quantile(hits,.90):.1f} m')
            if catalog != 'Joinery' and len(active) != len(cameras):
                print('  unused', sorted(set(range(len(cameras)))-active))
            if shop and missed:
                raise ValueError('A shop pane has no local view. Add a matching street position.')
    return {'GlassViews.csv': '\n'.join(rows)+'\n', 'GlassViews.hlsl': shader()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--folder', type=Path, default=DEFAULT)
    parser.add_argument('--check', action='store_true', help='Verify existing tables, leave all files untouched')
    args = parser.parse_args()
    for name,content in bake(args.folder).items():
        path = args.folder/name
        if args.check:
            if path.read_text() != content:
                raise ValueError(f'Stale glass table {path}')
        else:
            path.write_text(content)
