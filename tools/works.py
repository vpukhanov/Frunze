"""Leskova works yard. Coordinates follow the local entrance axis.

See architecture/leskova_evidence.md. The 2025 orthophoto constrains the
positions of worn tracks, storage rows and tree clumps, not the contents of
individual loads. Keep a continuous walking line to both sets of steps.
"""
from math import atan2, cos, hypot, pi, sin
from random import Random
from shapely import contains_xy, prepare
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union


def placement(polygon, blocks, prop, solid, trees, roads, side, dirt, box):
    """Add storage, ground contact, pioneer growth and paired wheel paths."""
    rng = Random(920041902)
    b = next(b for b in blocks if b['id'] == 920041902)
    p, q = b['outline'][9:11]
    x, y = (p[0]+q[0])*.5, (p[1]+q[1])*.5
    a = atan2(q[1]-p[1], q[0]-p[0])
    ca, sa = cos(a), sin(a)

    def xy(u,v):
        return x+ca*u-sa*v, y+sa*u+ca*v

    def line(points):
        return LineString([xy(*p) for p in points])

    def ring(points):
        return Polygon([xy(*p) for p in points])

    # Worn paired tracks and a fan where vehicles diverge into the work area.
    # Bend around the old storage row, leaving the front stair accessible.
    paths = [
        (3.36, [(-51,-80),(-50,-68),(-47.5,-55),(-45,-41),(-44,-30),(-45,-11),
                 (-45,10),(-43.3,28),(-43.1,53),(-42,73),(-41.8,98),(-41.3,118),
                 (-39,123),(-32,126),(-15,129)]),
        (2.8, [(-45,-18),(-44,-22),(-40.3,-24),(-34,-24.1),(-13,-25),
               (-2,-25),(10,-25.7),(20,-24.1),(25,-18),(26,-8)]),
        (3.35, [(-14,102),(-17,106),(-15,111),(-16,118),(-14,125),
                (-6,126.4),(10,125),(20,124),(27,125),(39,132)]),
        (2.76, [(23,124),(27,127),(28,133),(31,148),(35,153),(40,155)]),
        (2.92, [(-36,105),(-26,107),(-20,109),(-15,108)]),
        (2.57, [(-17,91),(-18,99),(-17,107)]),
        (2.38, [(-22,-24),(-17,-20),(-13,-15),(-8,-12),(-2,-11),(2,-11)]),
    ]
    alignments = [line(points) for _,points in paths]
    tracks = unary_union([way.offset_curve(d,quad_segs=3,join_style=1)
                          .buffer(.213,quad_segs=3) for way in alignments
                          for d in (-.825,.825)])
    compact = unary_union([way.buffer(width*.5,quad_segs=3)
                           for (width,_),way in zip(paths,alignments)])
    # Break up the previously straight edges of the bare foundation pad.
    # Maximal cut depth stops short of the approach and the surveyed stoop.
    open_ground = ring([(-41,-42),(41,-42),(41,-9),(29,-7.6),(23,-9.4),
                        (19,-6.4),(13,-5.8),(8,-9.2),(7,-13),(2,-14.7),
                        (-5,-14.1),(-9,-12.2),(-13,-8.3),(-19,-6.8),(-24,-9.4),
                        (-30,-8.7),(-33,-7.1),(-39,-8.1)])
    dirt = dirt.difference(open_ground)
    envelope = Polygon(b['outline'])
    route = line([(0,-23),(0,-14),(0,-8),(0,-.5)]).buffer(4.28)
    route = route.union(line([(31,45),(45,45)]).buffer(5.11))
    hard = roads.union(side)
    out = envelope.buffer(.08).union(hard)
    dirt = dirt.union(compact.difference(out)).buffer(0)
    tracks = tracks.intersection(dirt)
    props = []

    def store(name,u,v,angle,width,depth,height,tint):
        X,Y = xy(u,v)
        rot = a+angle
        footprint = box(X,Y,rot,width,depth)
        assert polygon.contains(footprint.buffer(.2))
        assert not footprint.intersects(route) and footprint.distance(envelope) > 2
        assert footprint.disjoint(hard) and footprint.disjoint(compact), (name,u,v,footprint.distance(hard),footprint.distance(compact))
        assert all(footprint.distance(part) > .42 for part in props), (name,u,v)
        prop(name,X,Y,rot,1,tint)
        solid(footprint,height)
        props.append(footprint)

    # Rust-red group inside the blue run and the longer pair at the return.
    # A second group is visible beside the NW corner in the overhead view.
    for u,v,rot,tint in [(-36.0,-61.2,.033,'d7a28c'),(-30.9,-61.4,-.016,'bd7362'),
                         (-25.4,-60.9,.016,'dea46f'),(-19.7,-61.1,-.044,'b07862'),
                         (-58.5,-59.4,.023,'bf8978'),(-58.3,-69.4,-.039,'da8460'),
                         (-58.2,-77.3,.013,'b18571'),(-42.2,153.3,-.044,'b88472')]:
        store('Works store',u,v,rot+pi*.5,6.34,2.59,2.514,tint)
    for u,v,rot,tint in [(39,-18.8,.07,'9f7c66'),(34.2,-18.6,-.013,'c49373'),
                         (36.6,-23,.016,'a58561'),(-10,-54.6,.02,'656962'),
                         (19.8,-39,.11,'64605e'),(-33,-42,.11,'595959'),
                         (-31.4,-46.8,.07,'737176')]:
        store('Stacked shutters',u,v,rot,3.68,2.38,1.149,tint)
    # Pale rectangular loads below the southern wall and in the rear court.
    for u,v,rot,tint in [(-35.1,39.4,-.014,'f0e8df'),(-35.1,44,-.033,'d1ccc3'),
                         (-35.2,49.4,.04,'f3ede2'),(-37.68,42.3,.03,'b6afa5'),
                         (-15.6,-12.8,.23,'e3d2bc'),(-18.1,-13.6,-.04,'fffdf9'),
                         (-21.1,100,-.044,'e4e1d7'),(-20.7,104,.14,'d7cdc6'),
                         (-23.8,101.7,.18,'e8e0d4'),(-37.1,135,.51,'dfd8d2')]:
        store('Stacked slabs',u,v,rot+pi*.5,3.154,1.47,.981,tint)

    footprint = unary_union(props)
    dirt = dirt.union(footprint.buffer(.73,quad_segs=2).difference(out)).buffer(0)
    margin = polygon.buffer(-.72)
    # Outside the camera's direct line to the portico and the existing
    # entrance approaches. Preserve existing trees on the far verges.
    forbid = unary_union([footprint.buffer(.58),route,envelope.buffer(1.35),
                           compact.buffer(.36),hard.buffer(.48)])
    setback = footprint.buffer(.14)
    for layer in (setback, forbid, margin, dirt):
        prepare(layer)
    assert all(not contains_xy(setback,t[0],t[1]) for t in trees)
    start = len(trees)
    nearby = [t[:3] for t in trees if abs(t[0]-x)<185 and abs(t[1]-y)<185]
    def plant(u,v,h,kind=4):
        X,Y = xy(u,v)
        pt = Point(X,Y)
        if not margin.contains(pt) or forbid.contains(pt):
            return False
        if h>2.9 and (pt.distance(envelope) < h*.263+.284 or
                      pt.distance(footprint) < h*.191+.52 or
                      pt.distance(polygon.boundary) < 1.38 or
                      pt.distance(compact) < 1.1):
            return False
        if any(abs(X-tx)<6 and abs(Y-ty)<6 and
               hypot(X-tx,Y-ty)<max(1.12,(ht+h)*.139)
               for tx,ty,ht in nearby):
            return False
        trees.append([round(X,2),round(Y,2),round(h,2),kind,round(rng.uniform(0,6.283),2)])
        nearby.append(trees[-1][:3])
        return True

    # The tall slim crowns just clear the hoarding in the panorama.
    for u,v,h,k in [(39,9,8.7,1),(41,16.2,5.1,0),(38,21,6.9,1),
                    (39.8,-2,6.5,0),(40.4,63.3,6.4,1),(40,71.2,4.42,1),
                    (-36.45,-21,8.25,1),(-40,-16,6,0),(15.7,-18,4.1,1),
                    (-38,16,4.5,0),(-43,-49,4,1),(18.65,-69,4.3,0)]:
        plant(u,v,h,k)
    for u,v,s,n in [(39,3,7,18),(41,20,12,12),(39,63,8,13),(-37,-14,7,14),
                    (-27,-41,6,12),(18,-16,6,13),(-8,-61,5,11),(-50,-35,8,11),
                    (-38,23,11,11),(-34,55,9,8),(-31,145,8,11),(13,100,9,12),
                    (16,144,8,9),(-3,24,8,9),(-6,68,12,11)]:
        for _ in range(n):
            plant(u+rng.uniform(-s,s),v+rng.uniform(-s,s),rng.uniform(.67,2.52))
    # Low vegetation beside the temporary steel fence, not collision objects.
    sites = []
    for i in range(330):
        if i<113:
            u,v=rng.uniform(-62,41),rng.uniform(-80,-77)
        elif i<196:
            u,v=rng.uniform(41.7,44.5),rng.uniform(-77,89)
        elif i<268:
            u,v=rng.uniform(-40,39),rng.uniform(-21,-4)
        else:
            u,v=rng.uniform(-42,-33),rng.uniform(7,103)
        X,Y = xy(u,v)
        pt = Point(X,Y)
        if not margin.contains(pt) or forbid.contains(pt) or dirt.contains(pt):
            continue
        if any(hypot(u-r,v-s)<1.2 for r,s in sites):
            continue
        size = rng.uniform(.61,1.38)
        prop('Rosebay' if i%3 else 'Bent grass',X,Y,rng.uniform(0,pi*2),size,
             rng.choice(['efe6bb','c1be8b','e5e6cd','b9c184','ead38b']))
        sites.append((u,v))
    print('Leskova yard',len(props),'loads and stores,',len(trees)-start,
          'trees and shrubs,',len(sites),'verge clusters')
    return dirt, footprint, tracks
