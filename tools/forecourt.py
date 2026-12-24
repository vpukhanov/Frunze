"""Visible approaches to the family restaurant and Leskova pickup point.

The local map uses metres east and north. Placements follow the gallery
references in architecture/shops_evidence.md and schools_evidence.md.
Car models, individual paint colours and stall occupancy vary in real life.
"""
from math import atan2, cos, hypot, pi, sin
from random import Random

from shapely import prepare
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union


def restaurant(road,side,dirt,blocks,cars,prop,solid,stripe,stall):
    # Remove the slanting lot edge that previously sliced through the
    # landing. Separate the two walk-up doors from the parking spaces.
    parking=Polygon([(54,-50.1),(56.2,-33.2),(63,-29.7),(72,-22.4),
                     (86,-24.3),(98,-31.1),(101,-40.2),(101.6,-48.4),
                     (65,-50.1)]).buffer(.43,quad_segs=3)
    verge=Polygon([(97.2,-25.61),(103.4,-25.49),(116.4,-46.62),
                   (115.8,-49.07),(104.04,-49.073),(101.6,-41.42),
                   (99.8,-35.8),(98.75,-30.14)]).buffer(.76,quad_segs=4)
    walk=box(65.25,-51.3,102.47,-47.93).buffer(.52,quad_segs=3)
    islands=unary_union([
        # Rounded kerbs visible at the foot of the 2023 north elevation.
        LineString([(72,-26.8),(70.18,-31.24)]).buffer(.94,quad_segs=4),
        LineString([(97.19,-31.38),(95.38,-27.17)]).buffer(1.03,quad_segs=4),
    ])
    walk=walk.union(islands).difference(blocks)
    road=road.union(parking).difference(verge).difference(walk).difference(blocks)
    side=side.difference(parking).difference(verge).union(walk).difference(road)
    dirt=dirt.difference(side.union(road))
    # The aisle aligns with six visible bay lines. Continue the same pitch
    # west of the entrance, leaving a marked walking gap opposite the door.
    for x in [66+i*2.746 for i in range(13)]:
        stripe((x,-47.105),(x,-42.015),.095,'c4c3ae')
    for i in range(4):
        x=79.97+i*.634
        stripe((x,-45.24),(x+.385,-44.71),.091,'c8c8b5')
    for i in range(4):
        x=73.18+i*2.781
        stripe((x,-30.9),(x-.05,-25.68),.082,'b6b3a5')
    for i in range(4):
        x=83.42+i*2.781
        stripe((x,-32.67),(x-.08,-27.89),.082,'b8b6a7')
    def park(kind,x,y,angle,tint,height,size=1):
        body=stall(x,y,angle,4.55,1.83)
        assert road.contains(body.buffer(.121)),(kind,x,y,'off lot')
        assert all(c.distance(body)>.43 for _,_,c in cars),(x,y,'gap')
        cars.append((x,y,body))
        solid(body,round(height*size,3))
        prop(kind,x,y,angle,size,tint)
    # One door stops short of this row. Vehicles can leave in either
    # direction along the transverse lane without mounting the kerb.
    north=pi*.5
    park('City',67.412,-44.65,north+.027,'eee9e1',1.53)
    park('SUV',70.207,-44.48,north-.031,'b85e2d',1.76,.982)
    park('Wagon',75.646,-44.56,-north+.018,'364149',1.53)
    park('Estate',78.33,-44.67,north-.019,'9ea6ac',1.53)
    park('Crossover',89.383,-44.43,north+.048,'9c382f',1.75)
    park('Compact',94.881,-44.56,-north-.027,'a5b4bd',1.52)
    park('Liftback',74.542,-28.33,-north+.062,'eceae4',1.46)
    park('City',77.391,-28.251,north+.011,'ddd9c8',1.53)
    park('Saloon',84.765,-30.252,north+.03,'69727b',1.44)
    return road.buffer(0),side.buffer(0),dirt.buffer(0)


def edges(road,side,dirt,buildings,trees,blocks,parking):
    # The lowest two branches of the solitary pine clear the guardrail
    # at the left edge of the landing. The car stops stand on a gravel apron.
    shop=next(b for b in blocks if b['id']==432077750)
    a,b=shop['outline'][3],shop['outline'][0]
    angle=atan2(b[1]-a[1],b[0]-a[0])
    c,s=cos(angle),sin(angle)
    def local(u,v):
        return a[0]+c*u-s*v, a[1]+s*u+c*v
    yard=Polygon([local(u,v) for u,v in [
        (-.78,-.97),(.87,-.53),(5.95,-.34),(5.97,8.87),(9.53,9.57),
        (10.02,3.18),(11.07,-.52),(9.76,-4.27),
        (8.62,-7.28),(7.01,-8.23),(5.52,-8.31),(3.94,-8.18),
        (1.88,-7.58),(-.62,-7.96),(-3.81,-8.14),(-4.73,-7.47),
        (-4.81,-5.06),(-4.22,-3.73),(-2.96,-3.46),(-1.32,-3.19)]])
    # The broken edge of the gravel meets the drive at a shallow angle.
    # Keep its kerb-height channel continuous under the two visible wheels.
    jitter=Random(232359)
    def irregular():
        for x,y in list(yard.segmentize(.32).exterior.coords)[:-1]:
            yield x+jitter.uniform(-.119,.119),y+jitter.uniform(-.111,.111)
    yard=Polygon(list(irregular())).buffer(0).difference(buildings)
    # Leave the approach apron and its tactile boundary below the stairs.
    side=side.difference(yard)
    road=road.difference(yard)
    dirt=dirt.union(yard).difference(road.union(side))
    X,Y=local(.886,-2.249)
    assert parking.distance(Point(X,Y))>1
    trees.append([round(X,2),round(Y,2),7.68,7,.73])

    r=Random(231434)
    mask=unary_union([buildings.buffer(1.87),road.buffer(.57),side.buffer(.56),
                      dirt.buffer(.36),parking.buffer(1.05)])
    prepare(mask)
    def sapling(x,y,height,species):
        if mask.contains(Point(x,y)):
            return
        if any(abs(x-u)<5 and abs(y-v)<5 and
               hypot(x-u,y-v)<max(1.57,(h+height)*.143) for u,v,h,*_ in trees):
            return
        trees.append([round(x,2),round(y,2),height,species,round(r.uniform(0,2*pi),2)])
    # Trees immediately beyond the play terrace. The crown line appears
    # above the roof in both summer and winter forecourt photographs.
    for x,y,h,k in [(65.7,-76,14.12,1),(69.2,-80,12.74,0),(77,-79.2,13.84,1),
                    (84.52,-77.5,14.34,1),(88.21,-80.3,12.39,1),
                    (93.5,-81.13,10.19,0),(96.62,-77.13,12.52,1),
                    (54.61,-63.81,11.7,0),(48.92,-55.36,12.4,1),
                    (42.21,-40.15,14.8,1),(37.85,-51.31,13.91,0),
                    (41.94,-62.99,13.02,1),(111.71,-51.18,8.58,1)]:
        sapling(x,y,h,k)
    for _ in range(31):
        u,v=r.uniform(10.1,13.96),r.uniform(-2.38,10.48)
        sapling(*local(u,v),round(r.uniform(.47,1.49),2),4)
    return road.buffer(0),side.buffer(0),dirt.buffer(0)
