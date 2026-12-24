"""The northbound Leskova landing, two crossings and the approaches at
Frunze 43/30 and 45А. Survey plane in metres. See leskova_stop.md.
"""
import math
from shapely import contains_xy
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from les43 import les43_footprint

# Each pair runs from the western to the eastern carriageway. The middle
# island is wide enough to wait on during a full second light cycle.
NORTH=((-79.893,295.075),(-59.761,307.861))
SOUTH=((-56.596,259.559),(-36.040,271.565))
DYADKOVO=((149.771,-61.900),(169.382,-48.357))


def crossings():
    """One lane per walking direction. Middle four marks are kerbs."""
    paths=[]
    for a,b in (NORTH,SOUTH,DYADKOVO):
        span=math.dist(a,b)
        d,e=(b[0]-a[0])/span,(b[1]-a[1])/span
        def mark(m,v):
            return [round(a[0]+d*m-e*v,3),round(a[1]+e*m+d*v,3)]
        edge=7.88 if a==DYADKOVO[0] else 6.81
        for sign in (1,-1):
            v=.68*sign
            paths.append([mark(-10.18+.71*sign,-7.31*sign),
                          mark(-9.65+.65*sign,v),
                          mark(-6.81,v),mark(6.81,v),
                          mark(span-edge,v),mark(span+edge,v),
                          mark(span+9.96+.63*sign,v),
                          mark(span+10.09+.69*sign,6.14*sign)])
    return paths


def front(block,i):
    a=block['outline'][i]
    b=block['outline'][i+1]
    span=math.dist(a,b)
    d,e=(b[0]-a[0])/span,(b[1]-a[1])/span
    def pt(u,v):
        return (a[0]+u*d-v*e,a[1]+u*e+v*d)
    def box(x1,y1,x2,y2):
        return Polygon([pt(x1,y1),pt(x2,y1),pt(x2,y2),pt(x1,y2)])
    return span,pt,box


def vestibule(blocks,solids,limits,solid):
    # Follow the open pocket in les43.py to the closed sliding doors.
    # The original gross outline still controls the roof, pad and map.
    store=next(b for b in blocks if b['id']==169317857)
    length,point,box=front(store,2)
    left,right=length-3.93,length-.49
    wall=Polygon(store['outline']).difference(box(left,-.05,right,1.30))
    assert wall.is_valid and wall.geom_type=='Polygon'
    k=limits.index('b169317857')
    solids[k]=[[round(a,3),round(b,3)] for a,b in list(wall.exterior.coords)[:-1]][::-1]
    solid(box(16,-1.54,23.16,.01),2.96)


def thresholds(block,ground):
    """Contacts for the two step-free entries. Caps are offsets from bare earth."""
    if block['id'] not in (169317857,95867642):return
    store=block['id']==169317857
    L,pt,box=front(block,2 if store else 3)
    def contact(x1,y1,x2,y2,h):
        here=ground(*pt(.5*(x1+x2),.5*(y1+y2)))
        return box(x1,y1,x2,y2),round(block['base']+.128+h-here,4)
    if store:
        yield contact(L-3.93,-.03,L-.49,1.30,0)
        return
    # Three risers and a parallel ramp lead to one shared landing. Centre
    # the ramp strips under the shoe by allowing for the walker's radius.
    for i in range(3):
        y=-1.252+i*.279
        yield contact(11.246,y,13.258-.276*i,y+.28 if i<2 else .01,(i+1)*.135)
    for i in range(24):
        x=6.635+4.205*i/24
        h=.006+.399*max(0,(x+.0876-.337-6.635)/4.205)
        yield contact(x,-1.052,x+4.205/24+.001,-.037,h)
    yield contact(11.155,-.694,11.247,-.037,.405)
    yield contact(10.84,-.694,11.157,-.037,.387)
    yield contact(6.635,-1.25,11.244,-1.004,1.155)
    yield contact(10.80,-1.10,10.95,-.862,1.155)
    yield contact(10.396,-1.592,10.856,-1.256,1.155)


def northern_avenue(centre,ways,road,side,dirt,bodies,blocks,trees,props,paint,
                    roadmap,prop,fence,solid,stripe,orientbox):
    x,y,yaw=centre
    c,s=math.cos(yaw),math.sin(yaw)
    def station(u,v):
        """Along the carriageway, then inland from the glass wall."""
        return (x-c*u-s*v,y-s*u+c*v)
    def path(pts,w):
        roadmap.append([w,[[round(a,3),round(b,3)]for a,b in pts],''])
        return LineString(pts).buffer(w*.5,cap_style=2,join_style=2)

    # Reconcile the old frontage drive only here, after parking placement.
    # The former line ran through the shop. Leave the collector at each end.
    shop=next(b for b in blocks if b['id']==169317857)
    old=Polygon(shop['outline'])
    shop.update(outline=les43_footprint(),kind='retail',name='ТЦ Лес')
    retail=Polygon(shop['outline'])
    assert retail.is_valid and retail.exterior.is_ccw
    bodies=bodies.difference(old).union(retail)
    drive=next(r for r in roadmap if len(r[1])==3 and r[1][1]==[-87.293,410.811])
    original=LineString(drive[1])
    drive[1]=[drive[1][0],[-95.461,411.359],[-70.895,373.060]]
    fresh=LineString(drive[1])
    frontage=fresh.buffer(drive[0]/2,join_style=2)
    other=unary_union([LineString(m).buffer(w/2,join_style=2)
                       for w,m,*_ in roadmap if w>=3 and m!=drive[1]
                       and LineString(m).distance(original)<6])
    road=road.difference(original.buffer(2.36,join_style=2).difference(other)).union(frontage)
    for lid in props['Manhole']:
        if math.dist(lid[:2],(-84.492,408.696))<.05:
            lid[:2]=[round(v,3)for v in fresh.interpolate(fresh.project(Point(lid[:2]))).coords[0]]
    apron=retail.buffer(1.68,join_style=2).union(
        LineString(shop['outline'][2:]+shop['outline'][:1]).buffer(3.08,cap_style=3,join_style=2))
    shopwalk=path([(-83.7,363.9),(-78.1,368.9),(-66.4,376.9),(-58.9,381.4)],3.18)

    # A short projecting ramp runs along the flower shop's front elevation.
    flowers=next(b for b in blocks if b['id']==95867642)
    flowers.update(address='45А',name='Камелия')
    flower=Polygon(flowers['outline'])
    ramp=flower.buffer(1.29,join_style=2).union(
        LineString(flowers['outline'][3:5]).buffer(3.65,cap_style=3,join_style=2))
    flowerwalk=path([(-28.6,335.9),(-36.2,332.7),(-43.4,329.0),(-54.87,324.65)],2.15)
    # Bent row of spaces on the south, with an open vehicle approach.
    parking=Polygon([(-35.75,311.28),(-30.55,330.10),(-26.56,334.99),
                     (-14.42,343.39),(-10.06,348.02),(-2.14,344.78),
                     (2.86,337.66),(-3.44,326.42),(-9.39,320.22),
                     (-19.24,314.55),(-29.06,309.92)])
    mouth=path([(-2.70,339.28),(-12.37,329.47),(-24.12,320.75),
                (-28.04,313.14),(-26.82,307.42)],6.79)
    out=path([(-4.32,336.83),(-4.16,329.48),(-1.17,323.24)],5.03)
    road=road.union(unary_union([parking,mouth,out]).difference(ramp)).difference(bodies)
    # The April views show a long concrete boarding area tapering back to
    # the narrower footway. It spans the approach of both sets of riders.
    landing=Polygon([station(u,v)for u,v in [
        (-26.4,-4.20),(-22.85,-7.94),(19.7,-7.94),(23.4,-4.6),
        (23.4,-.25),(20.68,1.54),(9.7,2.19),(6.2,3.41),(-6.7,3.41),
        (-11.5,1.68),(-22.6,1.69),(-26.4,-1.46)]])
    walkway=path([station(u,v) for u,v in [(-45,-3.18),(-25,-3.18),(22,-3.18),(33,-3.18)]],3.04)
    side=side.union(unary_union([apron,shopwalk,ramp,flowerwalk,landing,walkway]))

    # OSM way 118481757 is the northern crossing. The two kerb ramps
    # on the side street run nearly parallel to Frunze Avenue.
    cross0,cross1=NORTH
    alpha=math.atan2(cross1[1]-cross0[1],cross1[0]-cross0[0])
    dx,dy=math.cos(alpha),math.sin(alpha)
    crossings=[
        (*SOUTH[0],.562,12,0),(*SOUTH[1],.562,12,1),
        (*cross0,alpha,12,-1),(*cross1,alpha,12,0),
        (-78.140,266.553,-1.001,8,1),(-42.178,292.581,-.976,8,-1)]
    links=[]
    for a,b in (NORTH,SOUTH):
        links.append(path([(a[0]-11.25*dx,a[1]-11.25*dy),(b[0]+11.25*dx,b[1]+11.25*dy)],4.32))
    for X,Y,ang,*_ in crossings[-2:]:
        links.append(path([(X+i*math.cos(ang),Y+i*math.sin(ang))for i in (-9,9)],3.9))
    links.extend([path([(-89,289.35),(-83.32,279.44),(-78.14,266.553),(-66.13,253.81)],2.36),
                  path([(-50.53,313.64),(-42.18,292.58),(-27.93,276.72)],2.78)])
    # Catch the ends of marked lines in the verge and leave a paved path
    # behind each pole. All curb seams come from the same elevation sampler.
    side=side.union(unary_union(links))
    for X,Y,ang,N,direction in crossings:
        side=side.union(orientbox(X,Y,ang,20.9 if N==12 else 14,5.72))
    side=side.difference(road).difference(bodies)
    dirt=dirt.difference(road.union(side).union(bodies))

    # Keep the existing Dyadkovo bay and its lane guides. Replace the old
    # paired poles with one overhead face per traffic approach.
    def at_square(p):
        return -99<p[0]<-21 and 244<p[1]<322
    props['Crossing'][:]=[r for r in props['Crossing']if not at_square(r)]
    props['Signal'].clear()
    paint[:]=[r for r in paint if not at_square(r[0]) or not (
        r[2]>.23 or (r[2]==.13 and any(math.dist(r[0],q[:2])<9 for q in crossings)))]
    def crossing(X,Y,ang,n,direction,old=False):
        d,e=math.cos(ang),math.sin(ang)
        def xy(u,v):return (X+d*u-e*v,Y+e*u+d*v)
        width=6.85 if n>12 else 5.45 if n==12 else 3.90
        if not old:
            for j in range(n):
                u=(j-(n-1)*.5)*.9
                # Soft off-white and ochre reflect the thin paint at the junction.
                stripe(xy(u,-2.07),xy(u,2.07),.446,'d7d6ca' if j%4 else 'cccbbf')
                if j+1<n:stripe(xy(u+.45,-2.07),xy(u+.45,2.07),.391,'bda775')
            for sign in (-1,1):
                # Both signs of the eastern arm are on the inland side.
                # Its crossing begins less than a metre beyond the kerb.
                side=3.16 if n==8 and direction<0 else sign*3.16
                prop('Crossing',*xy(sign*(width+.87),side),ang if sign==1 else ang+math.pi)
        if not direction:return
        # Positive direction travels along the local Y axis. The right
        # shoulder supports an arm over the near lanes.
        # Approach from Leskova towards the avenue, with the pole at
        # the setback of mapped nodes 11070834098 and 11070834100.
        setback=(3.95 if direction>0 else 4.90) if n==8 else 3.48
        sx,sy=xy(direction*(width+1.02),-direction*setback)
        prop('Signal',sx,sy,ang if direction>0 else ang+math.pi)
        v=-direction*(setback+2.14)
        stripe(xy(-width+.19,v),xy(width-.19,v),.405,'deded2')
    for r in crossings:crossing(*r)
    crossing(*DYADKOVO[0],.571,12,-1,True)
    crossing(*DYADKOVO[1],.571,14,1,True)

    # Return the median rail around the grass, leaving the whole width
    # of the zebra open at both ends.
    for i in [1192602497,1192602493]:
        k=6 if i==1192602497 else -6
        a,b=(cross0 if i==1192602497 else cross1)
        p=(a+dx*k,b+dy*k)
        rail=LineString([(p[0]-dy*j,p[1]+dx*j) for j in (3.85,25,53,82.5)])
        fence(rail,'Cross rail')

    # Keep the open views from the two stops. The glazing and both doors
    # must be visible through the whole passenger exchange.
    clearing=Polygon([station(u,v)for u,v in [
        (-46,-8),(-46,29),(-20,33),(12,21),(29,9),(29,-9)]])
    islands=unary_union([LineString([(-55,252),(-86,309)]).buffer(24),
                         LineString([(-41,274),(-64,315)]).buffer(16)])
    zone=unary_union([clearing,retail.buffer(3.55),flower.buffer(2.2),
                      parking,shopwalk.buffer(.85),flowerwalk.buffer(.85),
                      frontage.buffer(.75),islands,landing.buffer(.55)])
    trees[:]=[r for r in trees if not contains_xy(zone,*r[:2])]
    # The median trees in the spring views have small pollarded crowns.
    # Keep the trunks in place and let a lane of windows show above them.
    trimmed={(-112.76,363.35):5.20,(-107.27,354.99):5.00,(-109.69,358.91):4.70}
    for tree in trees:
        key=tuple(tree[:2])
        if key in trimmed:tree[2]=trimmed[key]
    # The birch stands behind the northern edge of the shelter. The
    # neighbouring line opens at the footpath to the flower shop.
    for u,v,h,i in [(3.20,1.17,8.1,1),(21.8,1.26,9.37,1),
                    (-34.6,2.30,11.5,1),(14.24,17.45,7.74,0)]:
        a,b=station(u,v)
        point=Point(a,b)
        if min(point.distance(road),point.distance(retail),point.distance(flower))>.98:
            trees.append([round(a,2),round(b,2),h,i,round(abs(b)%6.28,2)])
    # Low flowering hedge beside the display in the summer gallery.
    # Leave a clear path from the shelter to the stair.
    for i in range(11):
        x=-43.15+i*.94
        y=331.94+.496*i+.105*math.cos(i*1.7)
        point=Point(x,y)
        if min(point.distance(side),point.distance(road))>.71:
            trees.append([round(x,2),round(y,2),round(1.12+.17*math.cos(i*1.87),2),4,
                          round((i*1.34)%6.28,2)])
    return road,side,dirt,bodies
