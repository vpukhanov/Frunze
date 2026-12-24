"""Check paved pedestrian access to the measured residential entrances.

Run 'python tools/check_entrances.py' in the project root after layout.py.
The Editor separately checks the height of each actual Blender doorstep.
"""
import copy
import gzip
import json
from pathlib import Path
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union
from shapely import prepare

from frontages import ENTRIES, SIDE_PATHS
from fleet import MODELS, prepare as prepare_fleet, rect


def surface(rows):
    for points, _, rings in rows:
        parts=[]
        for n in rings:
            parts.append(points[:n])
            points=points[n:]
        yield Polygon(parts[0],parts[1:]).buffer(0)


def test(w):
    steps=[]
    for way, entries in ENTRIES.items():
        for x,y,u,v,_,_ in entries:
            steps.append((way,Point(x+.71*u,y+.71*v)))
    links=[(way,Point(x+.71*u,y+.71*v))
           for way,paths in SIDE_PATHS.items() for x,y,u,v,_,_ in paths]
    # Use the same pavement, carriageway and compacted earth channels as
    # the walk. Close rounding seams before allowing for a pedestrian.
    region=Polygon(w["area"])
    hard=unary_union([g for i in (1,2,3) for g in surface(w["surface"][i])])
    hard=hard.intersection(region).buffer(.02)
    base=[Polygon(b["outline"],b["holes"]) for b in w["buildings"]]
    base.extend(LineString(p).buffer(.075,quad_segs=2) for p in w["walls"])
    base.extend(Point(x,y).buffer(.23,quad_segs=2)
                for x,y,h,*_ in w["trees"] if h>2.9 and region.contains(Point(x,y)))
    for label,data in [("walk",w),("Unity",copy.deepcopy(w))]:
        if label=="Unity":
            prepare_fleet(data)
        lots=[Polygon(rect(*p[:3])) for k in MODELS for p in data["props"].get(k,[])]
        parking=unary_union(lots)
        blocks=unary_union(base+[Polygon(s).buffer(0) for s in data["solids"]])
        clear=hard.difference(blocks).buffer(-.31,quad_segs=2)
        network=max(clear.geoms,key=lambda a:a.area)
        prepare(network)
        failures=[]
        for way,p in steps+links:
            if not network.contains(p) or parking.distance(p)<.65:
                failures.append((way,round(p.x,2),round(p.y,2)))
        if failures:
            raise ValueError((label,"disconnected or obstructed approaches",failures))
        print(f"{label} · {len(steps)} steps and {len(links)} side path on the same paved network, {len(lots)} cars, "
              f"closest parked body {min(parking.distance(p) for _,p in steps):.2f} m")


if __name__=="__main__":
    root=Path(__file__).resolve().parents[1]
    with gzip.open(root/"assets/world.json.gz") as f:
        test(json.load(f))
