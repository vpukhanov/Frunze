"""Service yards at Leskova and Lebedevskaya, in survey metres.

The roof and entrance notes in architecture/schools_evidence.md distinguish
the photographed features from estimated ground materials and clearances.
"""
from math import atan2, cos, sin, hypot


def approach(blocks,road,side,dirt,shells,cars,trees,props,barriers,prop,solid,fence):
    from shapely.geometry import Polygon, Point, LineString
    from shapely.ops import unary_union

    def frame(key,i):
        p=next(b for b in blocks if b['id']==key)['outline']
        a,c=p[i],p[(i+1)%4]
        angle=atan2(c[1]-a[1],c[0]-a[0])
        dx,dy=cos(angle),sin(angle)
        def at(u,v):return a[0]+dx*u-dy*v,a[1]+dy*u+dx*v
        def local(x,y):return (x-a[0])*dx+(y-a[1])*dy,(y-a[1])*dx-(x-a[0])*dy
        def pad(*uv):return Polygon([at(*q) for q in uv])
        return at,local,pad,angle

    at,local,pad,angle=frame(95867666,2)
    # Replace only the fence spans immediately flanking the existing opening.
    # Preserve their remote anchors. The two leaves are swung into the yard.
    def adjacent(x,y):
        u,v=local(x,y)
        return 26.78<u<62.19 and 6.18<v<6.87
    ends=[line for line in barriers if len(line)==2 and
          adjacent((line[0][0]+line[1][0])/2,(line[0][1]+line[1][1])/2)]
    ends.sort(key=lambda line:local(*line[0])[0])
    assert len(ends)==2,'Check the mapped Lebedevskaya fence'
    for line in ends:barriers.remove(line)
    # The brick rear wall itself closes this part of the perimeter.
    # Remove the superimposed rails and their redundant line collider.
    def rear(x,y):
        u,v=local(x,y)
        return 0<u<26.74 and 6.46<v<6.87
    barriers[:]=[line for line in barriers if len(line)!=2 or not
                 (rear(*line[0]) and rear(*line[1]))]
    props['Fence'][:]=[t for t in props['Fence'] if not
                       (adjacent(*t[:2]) or rear(*t[:2]))]
    u,v=37.81,6.534
    fence(LineString([ends[0][0],at(u-2.33,v)]),'Nursery rail')
    fence(LineString([at(u+2.33,v),ends[1][1]]),'Fence')
    prop('Blue entrance gate',*at(u,v),angle)
    for sign in (-1,1):
        hinge=at(u+sign*2.33,v)
        tip=at(u+sign*2.81,v-2.22)
        solid(LineString([hinge,tip]).buffer(.106,cap_style=3),1.84)
    # The board sits over the fixed section of fence, outside the opening.
    solid(pad((34.45,6.38),(35.52,6.38),(35.52,6.71),(34.45,6.71)),2.44)
    prop('Screened bin',*at(29.49,14.55),angle)
    solid(pad((28.392,13.336),(30.588,13.336),(30.588,15.729),(28.392,15.729)),1.32)

    # Keep the original drive at both ends and turn across the corrected gate.
    connector=pad((34.78,-3.82),(36.04,4.1),(35.39,8.42),
                  (34.06,13.1),(35.04,15.47),(39.09,18.72),
                  (41.08,20.48),(42.63,18.09),(42.63,13.45),
                  (40.14,7.69),(40.15,5.34),(42.71,-.83),(43.03,-4.61))
    apron=pad((14.73,-6.33),(16.08,-8.43),(24.58,-8.34),
              (29.45,-11.6),(32.49,-12.78),(36.13,-11.64),
              (40.4,-8.23),(41.28,-.42),(35.18,.66),
              (32.35,1.86),(29.64,1.82),(27.19,.1),(14.51,.15))
    grit=pad((27.58,14.12),(28.61,11.86),(31.92,11.24),(33.53,10.77),
             (36.02,10.75),(40.47,15.76),(41.04,23.36),
             (25.97,23.05),(25.73,17.34))
    remove=pad((35.32,-1.6),(43.42,-1.6),(43.42,12.94),(35.32,12.94))
    road=road.difference(remove.difference(cars)).union(connector.difference(shells))
    side=side.union(apron.difference(shells)).difference(road)
    dirt=dirt.union(grit.difference(shells)).difference(road.union(side))

    # Keep the gate, door run and bare apron clear of procedural trunks.
    # The spruce is visible in both entrance photographs. Existing birches
    # remain at the outer corner and behind the far half of the service wing.
    grove=pad((26.52,-12.64),(36.97,-15.01),(42.6,-11.81),
              (42.78,12.66),(37.1,21.85),(31.67,21.5),(26.41,14.33))
    landing=pad((23,-17.4),(32,-17.4),(34,-10.3),(25,-8.5))
    reset=unary_union([grove,grit,apron,connector,landing])
    displaced=[t for t in trees if reset.contains(Point(*t[:2]))]
    for t in displaced:trees.remove(t)
    def plant(u,v,h,i,az):
        x,y=at(u,v)
        trees.append([round(x,2),round(y,2),h,i,az])
    plant(34.22,-15.31,12.66,6,1.73)
    for j in range(5):
        plant(28.03+j*1.22,1.92+.08*(j%2),1.06+.09*(j%3),4,j*1.62)
    # Re-use taller crowns as the line of canopy visible beyond the shed.
    # Leave the two existing paths through that belt unobstructed.
    bay,_,bp,_=frame(95867617,3)
    clear=unary_union([shells.buffer(1.5),side.buffer(.57),road.buffer(.54),dirt.buffer(.5)])
    for t in [t for t in displaced if t[2]>4][:8]:
        for a,c in ((1.17,15.1),(5.64,19.17),(10.37,15.6),(14.17,20.79),
                    (17.54,16.2),(21.97,18.03),(26.37,16.18),(11.9,22.8),
                    (6.77,14.92),(21.82,22.83),(2.1,23.56)):
            x,y=bay(a,c)
            if clear.contains(Point(x,y)):continue
            if any(abs(x-X)<4.8 and abs(y-Y)<4.8 and
                   hypot(x-X,y-Y)<max(1.87,min(4.7,(t[2]+h)*.162))
                   for X,Y,h,*_ in trees):continue
            trees.append([round(x,2),round(y,2),*t[2:]])
            break

    # Dark end of the Leskova outbuilding. The aerial shows the continuous
    # apron on the west half and a grass strip by the eastern end.
    east=bp((-.67,-1.59),(.05,-5.85),(3.26,-8.65),
            (9.19,-8.71),(11.41,-6.45),(11.21,-1.94),(4.45,-1.44))
    road=road.difference(east.difference(cars.buffer(.35)))
    west=bp((12.15,-10.32),(26.9,-10.07),(29.32,-6.05),
            (27.67,2.13),(25.15,3.46),(23.14,-.08),(12.91,-.18))
    # The Leskova transformer has an open rectangular drive in front.
    station,_,tp,_=frame(95867592,2)
    fore=tp((-.34,-.31),(-.39,-7.11),(-1.88,-11.73),(-4.11,-15.11),
            (5.23,-14.37),(5.52,-11.75),(8.43,-8.43),(9.95,-3.61),(9.13,-.31))
    # Retain the lamp and its foundation at the corner of the forecourt.
    for t in trees:
        if fore.contains(Point(*t[:2])):
            x,y=station(-3.42,-7.74)
            t[:2]=[round(x,2),round(y,2)]
    # The pale building beside Lebedevskaya 24 looks straight across
    # continuous hard standing in the 2025 view through the gate.
    _,_,gr,_=frame(109830384,0)
    court=gr((-.52,-.36),(-1.87,-2.87),(-2.3,-9.16),(.64,-13.01),
             (6.24,-11.24),(7.26,-6.23),(7.5,-.37))
    hard=unary_union([west,fore,court]).difference(shells)
    road=road.union(hard)
    side=side.difference(road)
    dirt=dirt.difference(road.union(side))
    return road.buffer(0),side.buffer(0),dirt.buffer(0)


def street_mesh(name,Form):
    f=Form()
    if name=='Nursery rail':
        # Thin diagonal braces and concrete jambs by the service wing.
        for x in (-1.47,1.47):
            f.box(x,0,-.31,.118,.139,1.96,'938f86',5)
            f.box(x,0,1.65,.127,.148,.039,'8c8883',5)
        for z in (.165,1.315,1.564):
            f.box(0,0,z,2.86,.044,.038,'747e7f',19)
        for j in range(12):
            f.box(-1.342+j*.244,0,.17,.022,.027,1.156,'667172',19,15)
        for x in (-1.393,1.393):
            f.tube((x,0,1.565),(0,0,1.333),.016,'6f7776',19,4)
        return f
    if name=='Blue entrance gate':
        # Ground falls towards the northern jamb. Both inner leaves open
        # beyond 90 degrees, leaving the entire public approach passable.
        blue='225890'
        edge='26517a'
        for sign in (-1,1):
            x=sign*2.33
            h=2.45 if sign<0 else 1.91
            f.box(x,0,-.33,.126,.134,h+.33,blue,19)
            f.box(x,0,h,.158,.169,.041,'718491',19)
            f.box(x,0,-.369,.244,.245,.497,'777974',5)
            for z in (.27,1.441):
                f.tube((x,-.08,z),(x,-.08,z+.125),.046,'4d6572',19,8,caps=True)
            f.frame(x,-.072,atan2(-2.15,sign*.48))
            for z in (.237,.714,1.61):
                f.box(1.105,0,z,2.238,.05,.066,edge,19)
            for j in range(15):
                f.box(.042+j*.152,0,.279,.023,.025,1.345,'254f6e',19,15)
            for u in (0,1.097,2.195):
                f.box(u,0,.208,.062,.064,1.489,blue,19)
            f.box(.453,.003,1.026,.238,.044,.239,'d3cfc6',5)
            for q in (-1,1):
                f.box(.453,.026*q,1.219,.229,.006,.033,'945950',19)
            f.frame()
        # A small illustrated board above the fixed fence. Graphics are
        # independent coloured shapes, with no names or photographic texture.
        x=-2.806
        f.box(x,.094,1.831,1.02,.063,.684,edge,19)
        f.panel(x,.128,1.861,.957,.623,'77c8e3',19,reverse=True)
        f.panel(x,.132,1.869,.952,.116,'7fa757',19,reverse=True)
        f.tube((x+.304,.133,2.314),(x+.304,.144,2.314),.084,'efdc76',19,12,caps=True)
        for j,(dx,h,c) in enumerate(((-.342,.165,'d87e58'),(-.246,.228,'e8cb7b'),(-.149,.185,'8cb36e'))):
            f.box(x+dx,.137,1.968,.087,.012,h,c,19)
            f.face([(x+dx-.043,.144,1.968+h),(x+dx,.144,2.05+h),(x+dx+.043,.144,1.968+h)],'f4e6b2',19)
        for u,z,width in ((-.115,2.319,.545),(.076,2.199,.319),(.156,2.127,.438)):
            f.panel(x+u,.149,z,width,.024,'315979',19,reverse=True)
        return f
    if name!='Screened bin':raise ValueError(name)
    # Only the bright orange wheeled container and the adjacent visible
    # return of the blue enclosure are resolved from the exterior photo.
    f.box(1.034,0,-.205,.047,2.314,1.295,'2860a2',19)
    f.box(0,-1.121,-.156,2.095,.054,1.273,'335e90',19)
    for u,v in ((1.049,1.122),(1.049,-1.111),(-1.037,-1.111)):
        f.box(u,v,-.247,.075,.073,1.569,'405e72',19)
    for j in range(15):
        f.box(1.057,-1.052+j*.147,.011,.025,.022,1.109,'3268a8',19,15)
    for j in range(3):
        f.box(1.073,.42+j*.17,.476,.008,.147,.251,'c2c3b4',19)
    # The tapered container stands on four steel forks and rubber rollers.
    x,y=.149,.304
    for u in (-.498,.498):
        for v in (-.342,.342):
            f.box(x+u,y+v,.123,.077,.058,.126,'61655d',19)
            f.tube((x+u-.048,y+v,.113),(x+u+.048,y+v,.113),.099,'393b39',19,8,caps=True)
    f.box(x,y,.209,1.161,.837,.076,'824f3d',19)
    for j in range(4):
        def corner(i,z,scale):return (x+(-1,1,1,-1)[i%4]*.681*scale,y+(-1,-1,1,1)[i%4]*.495*scale,z)
        f.face([corner(j,.274,.837),corner(j+1,.274,.837),corner(j+1,1.197,1),corner(j,1.197,1)],'dc7635',19)
    f.box(x,y,1.187,1.432,1.051,.067,'f28b39',19)
    f.box(x,y,1.254,1.285,.948,.013,'724d3b',19)
    f.box(x,y+.505,1.146,.381,.022,.074,'272e2c',19)
    for u in (-.51,-.234,.245,.511):
        f.box(x+u,y+.501,1.009,.055,.034,.176,'ce6c32',19)
    return f
