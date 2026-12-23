"""Report OSM distances to the approved detail polygon, in survey metres."""
import gzip
import json
import argparse
from math import dist
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
def approved():
    """List installed overlays on a clean clone without private annotations."""
    source=ROOT/'Unity/Frunze/Assets/Frunze/Architecture/Anchors.csv'
    return {int(row.split(',')[0]) for row in source.read_text().splitlines()[1:] if row}


def buildings():
    with gzip.open(ROOT / "assets/world.json.gz") as f:
        return {b["id"]: b for b in json.load(f)["buildings"]}


def edges(points):
    return zip(points, points[1:] + points[:1])


def dot(u,v): return u[0]*v[0]+u[1]*v[1]
def sub(a,b): return a[0]-b[0], a[1]-b[1]


def distance(a, b):
    def inside(p, shape):
        x,y = p
        return sum((v>y)!=(w>y) and x<u+(y-v)*(t-u)/(w-v)
                   for (u,v),(t,w) in edges(shape)) % 2
    def side(p,u,v):
        x,y = sub(v,u)
        s,t = sub(p,u)
        return x*t-y*s
    def nearest(p,u,v):
        x,y = d = sub(v,u)
        t = min(1,max(0,dot(sub(p,u),d)/max(1e-9,dot(d,d))))
        return dist(p,(u[0]+t*x,u[1]+t*y))
    if inside(a[0],b) or inside(b[0],a):
        return 0
    for p,q in edges(a):
        for u,v in edges(b):
            if side(p,u,v)*side(q,u,v)<0 and side(u,p,q)*side(v,p,q)<0:
                return 0
    return min(nearest(p,u,v) for x,y in [(a,b),(b,a)] for p in x for u,v in edges(y))


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('area',nargs='?',help='local review polygon ID, omit for all fitted ways')
    parser.add_argument('--margin',type=float,default=38,help='also list nearby ways in metres')
    opts=parser.parse_args()
    if opts.area is None:
        fitted=approved()
        for key,b in buildings().items():
            if key in fitted:print(f"{key:10d}  base {b['base']:+6.3f}  {b['street']} {b['address']} {b['name']} {b['kind']}")
        raise SystemExit()
    path=ROOT / 'review/data/feedback.geojson'
    if not path.is_file():parser.error('Save an area in the local review tool before querying a polygon.')
    data = json.loads(path.read_text())
    ring = next((f['geometry']['coordinates'][0] for f in data['features']
                 if f['id']==opts.area and f['geometry']['type']=='Polygon'),None)
    if not ring:parser.error(f'No current review polygon {opts.area}')
    polygon = [((lon-39.913)*59826.91,(lat-57.578)*111370.19) for lon,lat in ring[:-1]]
    for key,b in buildings().items():
        d = distance(b['outline'],polygon)
        if d <= opts.margin:
            print(f"{key:10d} {d:7.2f} m  base {b['base']:+6.3f}  {b['street']} {b['address']} {b['kind']}")
