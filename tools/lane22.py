"""Ilyinsky Lane 20 and 22. Use the same two structures in both engines.

The layout function runs after the common vegetation pass to avoid changing
random choices on other streets. Only it needs Shapely. The model functions
use the shared Blender Form namespace. See lane22_references.md.
"""

# Stable local keys originally attached to the two houses at the building
# sites. The replacement outlines are estimates, not new OSM survey data.
_ln22_home, _ln22_site = 95867674, 95867602
_ln22_specs = {
    # local centre, length along Ilyinsky Lane, depth, orientation in degrees
    _ln22_home: (296.48, 426.20, 32.98, 15.82, -63.80),
    _ln22_site: (322.87, 359.11, 49.48, 14.08, -64.45),
}
# Small structures across No. 22 and the building lots to its south.
_ln22_cleared = {110242163, 1148487779, 305704254, 1148487789, 95867586}


def _ln22_outline(spec):
    from math import radians, sin, cos
    x, y, length, width, degrees = spec
    c, s = cos(radians(degrees)), sin(radians(degrees))
    a, b = length*.5, width*.5
    return [[round(x+u*c-v*s, 3), round(y+u*s+v*c, 3)]
            for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))]


def replace_lane_blocks(ways, blocks, solids, limits, trees, area, bodies):
    """Call just after ilyinsky.locale. Keep the rest of the layout intact."""
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    changed = set(_ln22_specs) | _ln22_cleared
    old = unary_union([ways[i][0] for i in changed])
    outlines = {i: _ln22_outline(v) for i,v in _ln22_specs.items()}
    shapes = {i: Polygon(loop) for i,loop in outlines.items()}
    new = unary_union(list(shapes.values()))
    assert old.disjoint(area) and new.disjoint(area)
    assert all(shape.exterior.is_ccw for shape in shapes.values())
    for key in _ln22_cleared:
        del ways[key]
    blocks[:] = [b for b in blocks if b['id'] not in _ln22_cleared]
    for b in blocks:
        key = b['id']
        if key not in shapes:
            continue
        home = key == _ln22_home
        b.update(outline=outlines[key], holes=[], levels=9, street="Ильинский переулок",
                 address="22" if home else "20", kind="apartments" if home else "construction",
                 name="Ильинский переулок, 22" if home else "Атлас · стройка · Ильинский, 20",
                 near=shapes[key].distance(area)<32)
        ways[key] = shapes[key], {'addr:street': b['street'], 'addr:housenumber': b['address'],
                                  'building': b['kind'], 'building:levels': '9', 'name': b['name']}
    drop = {'b'+str(i) for i in _ln22_cleared}
    patch = {'b'+str(i): loop for i,loop in outlines.items()}
    assert all(limits.count(k) == 1 for k in patch)
    kept = [(patch.get(k, loop), k) for loop,k in zip(solids,limits) if k not in drop]
    solids[:], limits[:] = zip(*kept)
    # Shrubs planted near the former cottage foundations should not grow
    # through a new wall or the 1.5 m deep loggias.
    footprint = new.buffer(1.85, join_style=2)
    trees[:] = [t for t in trees if not (275 < t[0] < 347 and 328 < t[1] < 451
                 and footprint.contains(Point(t[0],t[1])))]
    return bodies.difference(old).union(new).buffer(0)


def lane_yard(side, road, dirt, bodies, area, trees):
    """Only the paved east court at No. 22, seen over the north wall."""
    from math import radians, sin, cos
    from shapely.geometry import MultiPolygon, Polygon, Point
    from shapely.ops import unary_union
    x, y, length, width, degrees = _ln22_specs[_ln22_home]
    c, s = cos(radians(degrees)), sin(radians(degrees))
    def point(u,v):
        # u increases south from the north end. v increases into the yard.
        a, b = u - length*.5, v - width*.5
        return (round(x+a*c-b*s,3), round(y+a*s+b*c,3))

    # Keep the Leskova sidewalk, the grass beneath the birches and the
    # uncertain house at No. 17. Stop the paving at the end of the façade.
    patch = Polygon([point(u,v) for u,v in [
        (-2.51,15.49), (-.09,15.49), (-.09,15.82),
        (32.92,15.82), (32.92,24.54), (-2.51,24.54)]])
    assert patch.disjoint(area)
    court = patch.difference(bodies).difference(road).difference(dirt)
    for u,v,h,a in [(-1.53,14.48,12.85,2.16),(-1.26,11.64,11.75,4.42)]:
        p = point(u,v)
        if Point(p).distance(side)>.32 and Point(p).distance(court)>.32:
            trees.append([*p,h,1,a])
    # Avoid reordering remote kerbs when overlaying this small court.
    pieces = list(getattr(side,'geoms',(side,)))
    touched = [k for k,ring in enumerate(pieces) if ring.intersects(court)]
    if not touched:
        return side.union(court)
    joined = unary_union([court]+[pieces[k] for k in touched])
    for k in reversed(touched):
        del pieces[k]
    pieces[touched[0]:touched[0]] = list(getattr(joined,'geoms',(joined,)))
    return MultiPolygon(pieces)


def _ln22_north_shelter(f, depth):
    """Corner shelter on the north return. The local frame is the long west wall."""
    # Low masonry steps below a short railing. Extend the bases below the
    # paving where the terrain falls away from the corner of the building.
    dark = '242a2c'
    rise = -.191
    for a,z in [(-1.87,.208),(-1.61,.322),(-1.35,.438)]:
        f.box((a+.61)*.5,depth+1.576,rise,.61-a,3.087,z-rise,'867e76',5,31)
        rise = z
    low, high = -1.48, .702
    def level(u):
        return 2.261+.081*(u-low)
    for v in (depth+.109,depth+3.043):
        for a in (-1.277,.513):
            f.box(a,v,.417,.083,.083,level(a)-.477,dark,19,15)
        f.tube((low,v,level(low)-.092),(high,v,level(high)-.092),.045,dark,19,5)
    # Slim pickets on the stair parapet, inset from the roof posts.
    for v in (depth+.185,depth+2.953):
        f.box(-.257,v,1.189,1.566,.051,.055,dark,19,31)
        for k in range(8):
            f.box(-1.023+k*.191,v,.428,.032,.032,.766,dark,19,15)
    f.box(-1.027,depth+1.566,1.186,.054,2.797,.06,dark,19,31)
    for k in range(1,16):
        f.box(-1.027,depth+.186+k*.173,.427,.031,.033,.764,dark,19,15)

    # A shallow fall to the north edge and folded metal ribs on the roof.
    front, back = depth+3.191, depth+.012
    top = [(u,v,level(u)) for u,v in [
        (low,back), (high,back), (high,front), (low,front)]]
    under = [(u,v,z-.069) for u,v,z in top]
    f.face(top,'687680',7)
    f.face(under[::-1],'364044',19)
    for j in range(4):
        i = (j+1)%4
        f.face([under[j],under[i],top[i],top[j]],dark,19)
    for j in range(13):
        v = back+(front-back)*(j+.5)/13
        za,zb = level(low),level(high)
        f.face([(low,v-.031,za),(high,v-.031,zb),
                (high,v,zb+.028),(low,v,za+.028)],'899397',7)
        f.face([(low,v,za+.028),(high,v,zb+.028),
                (high,v+.031,zb),(low,v+.031,za)],'566268',7)


def lane_building(b):
    if b['id'] not in _ln22_specs:
        return None
    return _ln22_occupied(b) if b['id']==_ln22_home else _ln22_frame(b)


def _ln22_face(f,b,k):
    a, end = b['outline'][k], b['outline'][(k+1)%4]
    f.frame(*a, atan2(end[1]-a[1], end[0]-a[0]))
    return math.dist(a,end)


def _ln22_cut(f,start,width,z,high,holes,color,kind):
    """Opaque façade fields around openings with real jambs."""
    cursor = start
    for u,v,w,h in sorted(holes):
        lo = u-w*.5
        assert lo > cursor-.001 and v >= z-.001 and v+h <= high+.001
        if lo-cursor>.001:
            f.panel((cursor+lo)*.5,0,z,lo-cursor,high-z,color,kind)
        if v-z>.001:
            f.panel(u,0,z,w,v-z,color,kind)
        if high-v-h>.001:
            f.panel(u,0,v+h,w,high-v-h,color,kind)
        cursor=u+w*.5
    stop = start+width
    assert cursor <= stop+.001
    if stop-cursor>.001:
        f.panel((cursor+stop)*.5,0,z,stop-cursor,high-z,color,kind)


def _ln22_jamb(f,u,v,w,h,depth,color,sill=True,head=True):
    lo,hi,top=u-.5*w,u+.5*w,v+h
    f.face([(lo,0,v),(lo,depth,v),(lo,depth,top),(lo,0,top)],color,5,
           [(0,v),(depth,v),(depth,top),(0,top)])
    f.face([(hi,depth,v),(hi,0,v),(hi,0,top),(hi,depth,top)],color,5,
           [(depth,v),(0,v),(0,top),(depth,top)])
    if head:
        f.face([(lo,0,top),(lo,depth,top),(hi,depth,top),(hi,0,top)],color,5)
    if sill:
        f.face([(lo,0,v),(hi,0,v),(hi,depth,v),(lo,depth,v)],color,5)


def _ln22_window(f,rng,u,v,w,h):
    _ln22_jamb(f,u,v,w,h,.174,'977b64' if v<6.11 else 'b1a484')
    f.panel(u,.174,v,w,h,'52493d',19)
    # Crop the backing pane to keep the local graphite outer frame.
    a,b=u-w*.5+.068,u+w*.5-.068
    v1,v2=v+.064,v+h-.076
    f.face([(a,.151,v1),(b,.151,v1),(b,.151,v2),(a,.151,v2)],
           'ffffff',12,atlas(rng.randrange(32),8,8,.062))
    f.box(u,.113,v+.045,.053,.078,h-.097,'4d4035',19,11)
    f.box(u,.013,v-.051,w+.12,.396,.068,'8e8072',19,27)
    f.box(u,-.018,v+h,w+.21,.082,.084,'b39678' if v<6.11 else 'd2bf92',5,27)


def _ln22_loggia(f,rng,x,w,first,top,pitch,cols):
    """Glazed loggia stack with exposed returns, slab ends and divided lights."""
    front=-1.463
    edge,cap=('343a40','54616a') if first else ('59493e','726458')
    for j in range(first,9):
        z=.492+j*pitch
        # Red and cream masonry remains visible behind the return glazing.
        f.box(x,front*.49,z-.11,w+.064,-front+.066,.156,'83756a',5,59)
        f.panel(x,front+.078,z+.034,w,pitch-.104,'403b37',19)
        span=w/cols
        for i in range(cols):
            u=x+(i+.5-cols*.5)*span
            # The wide court stacks have eight lights, with two adjacent
            # pairs sharing a backing. Keep the other windows deterministic.
            if cols!=8 or i not in (1,6):
                shade=rng.choice(('687379','778183','6a7477','5a6268','777c78','716e6a'))
                if rng.random()<.16:shade='a19a8d'
            f.panel(u,front,z+.058,span-.036,.878,'5b666c' if (j+i)%3 else '697377',14)
            f.panel(u,front,z+.995,span-.036,pitch-1.124,shade,14)
        for side in (-1,1):
            a=x+side*(w*.5-.028)
            for i in range(2):
                back=-.036-.713*i
                for v,h in ((z+.06,.874),(z+.992,pitch-1.117)):
                    panel=[(a,back-.674,v),(a,back,v),(a,back,v+h),(a,back-.674,v+h)]
                    f.face(panel if side>0 else panel[::-1],shade,14)
            f.box(a,front*.5,z+.931,.087,-front,.067,edge,19,27)
        for v in (z-.065,z+.93):
            f.box(x,front-.033,v,w+.028,.115,.084,edge,19,49)
    lower=.382+first*pitch
    for i in range(cols+1):
        u=x+(i/cols-.5)*w
        f.box(u,front-.044,lower,.077,.123,top-lower,edge,19,27)
    for side in (-1,1):
        u=x+side*(w*.5-.021)
        for y in (-.082,-.756):
            f.box(u,y,lower,.096,.077,top-lower,edge,19,27)
    f.box(x,front*.5,top-.134,w+.165,-front+.164,.183,cap,19)
    f.box(x,front-.036,top-.184,w+.163,.154,.092,edge,19,27)


def _ln22_entry(f,x):
    f.box(x,-.756,-.201,3.174,1.849,.384,'968476',5,27)
    f.box(x,-.91,-.203,2.466,2.25,.306,'a28f7c',5,27)
    f.panel(x,-.047,.174,2.39,2.693,'393932',19)
    for sign in (-1,1):
        a=x+sign*.55
        f.panel(a,-.09,.264,1.004,2.154,'4d5c60',14)
        f.panel(a,-.092,2.495,1.004,.266,'727b78',14)
        f.box(x+sign*.119,-.163,1.024,.046,.108,.487,'9e9381',19,27)
        f.box(x+sign*1.436,-1.177,.167,.319,.329,3.275,'9f523f',6,15)
    f.box(x-1.309,-.088,1.323,.218,.147,.312,'474244',19,27)
    f.box(x,-.847,2.897,3.405,1.975,.184,'635444',19)
    f.box(x,-.627,3.074,3.13,1.263,.365,'a25b49',6,27)
    f.box(x,-.872,2.827,.608,.306,.074,'d9c899',16,63)


def _ln22_equipment(f,L,D,H):
    # Central roof boiler room and the two sets of low service shafts.
    x=L*.5
    f.box(x,3.91,H-.058,5.993,5.341,2.938,'cbb888',6,31)
    f.box(x,3.91,H+2.874,6.219,5.572,.121,'746d62',19,31)
    f.box(x,3.91,H+2.992,5.913,5.237,.044,'5a5551',5,31)
    for side in (-1,1):
        f.box(x+side*2.973,4.34,H+2.869,.127,4.082,.421,'a98a69',5,27)
    f.panel(x-.484,1.224,H+.153,.946,1.947,'635950',19)
    for off in (.41,1.19,1.97):
        f.panel(x+off,1.218,H+1.309,.588,.708,'514b40',19)
        for j in range(4):
            f.box(x+off,1.181,H+1.365+.172*j,.62,.094,.042,'897865',19,27)
    for j in (-1,1):
        xc=x+j*10.011
        for col,t in enumerate((-1.294,1.287)):
            for i,v in enumerate((6.763,10.78)):
                w=1.124 if i else 1.468
                u=xc+t
                h=1.657+.251*((col+i)%2)
                f.box(u,v,H-.029,w,2.332,h,'bca480',6,31)
                f.box(u,v,H+h-.042,w+.178,2.486,.088,'877969',19,31)
                f.box(u,v,H+h+.06,w-.23,1.978,.043,'534b43',19,31)
            f.box(xc+t,8.838,H+1.467,.644,2.726,.602,'ada79d',19,63)
        f.box(xc,11.32,H+1.578,2.396,.573,.508,'aca790',19,63)
        f.box(xc,7.611,H-.012,1.221,1.144,1.178,'bcac91',5,31)
    for i in range(3):
        u=x+(i-1)*1.063
        f.tube((u,5.23,H+2.971),(u,5.23,H+3.814),.172,'97958d',19,8)
        f.box(u,5.23,H+3.796,.475,.478,.092,'686864',19,31)


def _ln22_occupied(b):
    f=Form()
    rng=random.Random(226225)
    pitch=3.031
    roof=.492+pitch*9+.289
    for k in range(4):
        L=_ln22_face(f,b,k)
        x=L*.5
        f.panel(x,0,.026,L,.376,'67463d',6)
        f.box(x,-.028,.322,L,.151,.1,'a4876d',5,27)
        bands=[(0,L)] if k else [(0,x-2.179),(x-.393,L)]
        for a,d in bands:
            f.box((a+d)*.5,-.026,.402+pitch*2,d-a,.166,.186,'dfd4bd',5,27)
        f.box(x,-.035,3.309,L,.122,.092,'96523e',6,27)
        if k==0:
            bays=[(x+sign*(8.278+i*3.161),1.59) for sign in (-1,1) for i in range(3)]
        elif k==2:
            bays=[(x+sign*(3.771+i*3.198),1.612) for sign in (-1,1) for i in range(2)]
        else:
            bays=[(x+(2.969 if k==1 else -2.969),1.306)]
        for j in range(9):
            z=.402+j*pitch
            color=rng.choice(('b26653','ae604f')) if j<2 else rng.choice(('ddc9a0','dcca9f','e0cba3'))
            holes=[]
            if not (k in (1,3) and j<2):
                windows=bays
                if k==2 and j==0:
                    windows=bays+[(x+side*(x-3.979),1.438) for side in (-1,1)]
                for u,w in windows:
                    q=u,z+.846,w,1.554
                    holes.append(q)
                    _ln22_window(f,rng,*q)
            if k==0 and j>0:
                u=x-1.286
                h=pitch-.36 if j==8 else pitch
                hole=(u,z,1.786,h)
                holes.append(hole)
                _ln22_jamb(f,*hole,.173,'8c806e',j==1,j==8)
                f.panel(u,.173,z,1.786,h,'483a32',19)
                for side in (-1,1):
                    for v,a,shade in ((.068,.863,'555e63'),(1.001,h-1.064,'788288')):
                        f.panel(u+side*.423,.125,z+v,.777,a,shade,14)
                for v in (.007,.914):
                    f.box(u,.054,z+v,1.769,.109,.093,'56493e',19,59)
            _ln22_cut(f,0,L,z,z+pitch,holes,color,6)
        f.panel(x,0,.402+pitch*9,L,.435,'ddc79d',6)
        f.box(x,.116,roof-.042,L,.31,.712,'d6bf95',6,15)
        f.box(x,.118,roof+.656,L+.108,.424,.088,'796e64',19,31)
        if k==0:
            for sign in (-1,1):
                _ln22_loggia(f,rng,x+sign*4.425,3.142,0,roof-.318,pitch,3)
            # The stair strip sits immediately to the right of the northern stack.
            u=x-1.286
            for dx in (-.853,0,.853):
                f.box(u+dx,.068,3.419,.071,.144,8*pitch-.367,'554536',19,27)
            f.panel(x+.285,-.073,.214,1.016,2.154,'725948',19)
            f.box(x+.684,-.143,1.01,.049,.103,.262,'c5b88f',19,27)
        elif k==2:
            _ln22_entry(f,x)
            _ln22_loggia(f,rng,x,3.143,1,roof-.318,pitch,3)
            for sign in (-1,1):
                u=x+sign*(x-3.979)
                _ln22_loggia(f,rng,u,6.133,1,roof-.318,pitch,8)
                for off in (-1.533,1.533):
                    f.box(u+off,-.798,-.216,.357,1.174,3.666,'aa5c4a',6,27)
        else:
            u=x+(-1 if k==1 else 1)*1.246
            f.tube((u,-.123,.373),(u,-.123,roof+.465),.123,'837969',19,7)
            for j in range(5):
                f.box(u,-.106,.749+j*5.975,.314,.217,.082,'675a4c',19,27)
            if k==1:
                f.box(x+1.656,-1.107,-.146,4.678,2.371,3.385,'dbc58f',6,27)
                f.box(x+1.656,-1.135,3.217,4.887,2.513,.171,'756c5e',19,31)
                f.panel(x+1.463,-2.303,.153,1.328,2.005,'70675a',19)
                f.panel(x+3.214,-2.305,1.684,.911,.781,'515861',14)
    _ln22_face(f,b,0)
    _ln22_north_shelter(f,math.dist(*b['outline'][1:3]))
    f.frame()
    f.roof(b['outline'],roof,'686562')
    _ln22_equipment(f,_ln22_face(f,b,0),math.dist(*b['outline'][1:3]),roof)
    return f


def _ln22_masonry(f,rng,a,b,z,h,windows):
    """Infills on the unfinished Atlas façade. Openings have no frames."""
    shade=rng.choice(('e2dfd9','dcdad3','dedcd6','d9d8d2'))
    holes=[]
    for u,w,step in windows:
        sill=.787 if not step else .213
        v=z+sill
        h0=1.604 if not step else 2.246
        holes.append((u,v,w,h0))
        # The back of a bare opening sits in shade behind the reveal.
        _ln22_jamb(f,u,v,w,h0,.318,'aaa79f')
        f.panel(u,.318,v,w,h0,rng.choice(('292725','343230','393632')),0)
        f.panel(u,-.026,v+h0,w+.371,.126,'c3bfb4',5)
    # Reuse the masonry shader at roughly 600 x 250 mm per block.
    first=len(f.uv)
    _ln22_cut(f,a,b-a,z,z+h,holes,shade,6)
    f.uv[first:]=[(u/(3.86*.6),(v-z)/(12.2*.25)) for u,v in f.uv[first:]]
    # Thin strips of mortar and interrupted joints on the visible edge.
    for x in (a,b-.098):
        f.panel(x+.049,-.014,z,.098,h,'bfbbb4',5)
    if windows:
        f.panel((a+b)*.5,-.016,z+h-.081,b-a,.082,'b7b5ae',5)


def _ln22_gap(f,x0,x1,z,h):
    """Deep unglazed loggia. A doorway interrupts the return wall."""
    u=(x0+x1)*.5
    width=x1-x0
    for side in (-1,1):
        f.box(u+side*(width*.5-.081),.825,z,.162,1.684,h,'908c82',5,11)
    f.panel(u,1.651,z,width,h,'69655e',5)
    f.panel(u-.297,1.603,z,1.111,2.266,'302e2c',0)
    f.panel(u+.827,1.613,z+.89,.802,1.352,'3d3a35',0)
    f.panel(u,-.063,z+h-.105,width,.115,'89857d',5)


def _ln22_frame(b):
    """Nine poured levels, with infill only on the lower seven in November."""
    f=Form()
    rng=random.Random(201126)
    pitch=3.018
    deck=.346
    slab=.218
    length=_ln22_face(f,b,0)
    depth=math.dist(*b['outline'][1:3])
    roof=deck+9*pitch
    f.box(length*.5,depth*.5,-.032,length+.11,depth+.112,deck+.032,'8c887f',5,31)
    # Main slab edges and unfinished concrete skeleton. Limit point noise on
    # the skyline to the short raw vent stacks seen above the north end.
    for j in range(9):
        z=deck+j*pitch
        h=pitch-slab
        f.box(length*.5,depth*.5,z+h,length+.12,depth+.128,slab,
              rng.choice(('99958c','9d998f','989387')),5)
        if j<7:
            continue
        for x in (.143,4.382,7.862,11.358,14.624,19.271,22.281,
                  26.061,31.373,34.972,37.852,41.532,44.51,length-.147):
            for y in (.171,depth-.167):
                f.box(x,y,z,.294,.397,h,'aaa69c',5,15)
        # Interior shear walls, open bays and stair cores can be seen at
        # oblique angles through both storeys. Leave the outside air visible.
        for x in (11.292,22.338,34.85,44.489):
            f.box(x,depth*.5,z,.275,depth-1.06,h,'736e67',5,15)
        for y in (2.546,depth-2.587):
            f.box(6.014,y,z,10.627,.159,h,'605d59',5,15)
            f.box(28.646,y,z,12.247,.183,h,'595650',5,15)
            f.box(46.739,y,z,4.361,.166,h,'6a6560',5,15)
        for x,w in ((17.162,4.411),(39.739,3.679)):
            f.box(x,depth*.5,z,w,depth-.315,h,'aba799',5,15)
            f.box(x-1.241,depth*.5,z,.297,depth+.048,h,'96928a',5,15)
    for k in range(4):
        L=_ln22_face(f,b,k)
        for j in range(9):
            z=deck+j*pitch
            h=pitch-slab
            if k==0:
                # Street elevation. Three openings, two loggias flanking
                # the first core, four openings, second pair, one opening.
                if j>=7:
                    continue
                _ln22_masonry(f,rng,0,11.36,z,h,[(u,1.442,False) for u in (2.59,5.98,9.39)])
                _ln22_masonry(f,rng,14.62,19.27,z,h,[(15.906,1.065,True)])
                _ln22_masonry(f,rng,22.28,34.97,z,h,[(u,1.376,False) for u in (24.57,27.45,30,32.69)])
                _ln22_masonry(f,rng,37.85,41.53,z,h,[(39.234,1.142,True)])
                _ln22_masonry(f,rng,44.51,L,z,h,[(47.28,1.356,False)])
                for a,d in ((11.36,14.62),(19.27,22.28),(34.97,37.85),(41.53,44.51)):
                    _ln22_gap(f,a,d,z,h)
                for u,w in ((.486,.964),(17.989,2.449),(40.701,1.618)):
                    f.panel(u,-.04,z,w,h,rng.choice(('aaa8a2','9e9d97','aaa59c')),5)
            elif k==2:
                if j>=7:
                    continue
                # Back of the site is unobserved. Repeat the exposed structural
                # bays and white blocks, omitting speculative finished fittings.
                _ln22_masonry(f,rng,0,L-44.51,z,h,[(2.57,1.487,False)])
                _ln22_masonry(f,rng,L-41.53,L-37.85,z,h,[(L-39.773,1.452,False)])
                _ln22_masonry(f,rng,L-34.97,L-22.28,z,h,[(L-u,1.482,False) for u in (23.754,26.893,30.238,33.376)])
                _ln22_masonry(f,rng,L-19.27,L-14.62,z,h,[(L-16.948,1.426,False)])
                _ln22_masonry(f,rng,L-11.36,L,z,h,[(L-u,1.421,False) for u in (1.913,5.733,9.246)])
                for a,d in ((11.36,14.62),(19.27,22.28),(34.97,37.85),(41.53,44.51)):
                    _ln22_gap(f,L-d,L-a,z,h)
            elif k==3:
                # North gable seen at the left of the pickup-centre view.
                # Full-height cast bands alternate with blocks. Two slots
                # remain open at the top before further infill.
                if j<7:
                    _ln22_masonry(f,rng,0,L,z,h,[(2.48,1.362,False),(5.193,1.338,False)])
                    runs=((6.418,7.447),(8.485,10.749),(12.694,L))
                    for a,d in runs:
                        f.panel((a+d)*.5,-.032,z,d-a,h,rng.choice(('a4a299','a9a8a1','9b9992')),5)
                        f.panel(a+.053,-.047,z,.104,h,'878581',5)
                        for dz in (.453,2.294):
                            f.panel(d-.34,-.05,z+dz,.096,.099,'787774',5)
                else:
                    for a,d in ((.073,.384),(3.783,4.218),(6.422,7.403),(8.496,10.739),(12.723,L-.063)):
                        f.box((a+d)*.5,.158,z,d-a,.366,h,'a3a198',5,15)
                    f.panel(L*.5,1.741,z,L,h,'514f4b',5)
            else:
                if j<7:
                    _ln22_masonry(f,rng,0,L,z,h,[(8.841,1.159,True)])
                    f.panel(3.86,-.039,z,1.941,h,'a09c93',5)
                else:
                    for x,w in ((2.973,2.167),(7.213,1.176),(11.074,1.783)):
                        f.box(x,.143,z,w,.349,h,'a5a296',5,15)
                    f.panel(L*.5,1.764,z,L,h,'5c5956',5)
    _ln22_face(f,b,0)
    for x,width in ((3.462,6.868),(17.219,6.437),(25.026,4.667),(39.34,6.548)):
        f.box(x,.279,roof-.03,width,.558,.347,'aba89d',5,31)
    for x,y,w,d,h in ((.893,5.243,.797,.697,.944),(.884,8.087,.915,.773,1.035),
                      (12.521,6.144,.927,.745,.813),(34.872,10.132,.757,.886,.772)):
        f.box(x,y,roof-.017,w,d,h,'b69379',6,31)
        f.box(x,y,roof+h-.012,w-.244,d-.215,.026,'5f524b',5,16)
    return f
