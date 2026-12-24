"""Painted frame, net, slide and two-seat swing. No reference imagery is embedded.

Dimensions are estimates constrained by the original footprints, accessible
gaps and adjacent ground materials. Near fittings are additive, never a
second copy of the distant silhouette.
"""
from math import sin, cos, atan2, pi, sqrt, hypot
from random import Random
from mathutils import Vector

ZINC='a5a9a5'
DARK='3d4549'
IRON='535c61'
WOOD='a77b53'
PALE='e4cb94'
GOLD='e3a343'
NAVY='305b73'
RED='ad5240'
GREEN='497f72'
BLUE='4f8993'
CREAM='e8d7b0'
rubber='3c4241'

def paint(i):
    return (RED,NAVY,GOLD,BLUE) if i==0 else ('407974','8e4b3b','ddb14e','7295a0')

def slide_line():
    # Rolled sheet, shallow landing lip and smooth runout from the sloping bed.
    def point(x,z,a):return (-x,z,a)
    yield point(.855,1.264,.254)
    yield point(1.066,1.264,.256)
    for j in range(1,5):
        a=.541*j/4
        yield point(1.066+.497*sin(a),1.264-.497*(1-cos(a)),.25-.048*j/4)
    start=1.066+.497*sin(.541)
    z=1.264-.497*(1-cos(.541))
    end=2.638
    e=z-(end-start)*sin(.541)/cos(.541)
    yield point(end,e,.18)
    for j in range(1,6):
        a=.541*(1-j/5)
        yield point(end+(sin(.541)-sin(a))*.791,e-(cos(a)-cos(.541))*.791,.18-.045*j/5)
    yield point(3.41,e-(1-cos(.541))*.791,.1)
    yield point(3.53,e-(1-cos(.541))*.791-.035,.036)

def slide(f,i):
    paint1,paint2,yellow,blue=paint(i)
    pts=list(slide_line())
    tops={-1:[],1:[]}
    for j,((x,z,h),(b,t,g)) in enumerate(zip(pts,pts[1:])):
        # Open stainless channel with a folded underside and raised cheeks.
        # Softly shaded throat, bright worn centre and darker folded edges.
        strips=[(-.358,'667076'),(-.326,'a3a9ad'),(-.244,'b1b6b4'),(-.181,'c1c5c1'),
                (-.033,'d1d1ca'),(.085,'c6c8c4'),(.236,'babfbd'),(.318,'a3a7ab'),(.358,'767d7e')]
        for (u,c),(v,d) in zip(strips,strips[1:]):
            f.gradient([(x,u,z),(x,v,z),(b,v,t),(b,u,t)],[c,d,d,c],13,
                       [(u,x),(v,x),(v,b),(u,b)])
        f.face([(x,-.374,z-.038),(b,-.374,t-.038),(b,.374,t-.038),(x,.374,z-.038)],IRON,7)
        for s in [-1,1]:
            inner=s*.350
            outer=s*.396
            p=[(x,outer,z-.07),(b,outer,t-.07),(b,outer,t+g),(x,outer,z+h)]
            if s<0:p=p[::-1]
            other=[(q[0],inner,q[2])for q in p]
            f.face(p,yellow,19)
            f.face(other[::-1],'d5953d',19)
            f.face([(x,inner,z-.07),(b,inner,t-.07),(b,outer,t-.07),(x,outer,z-.07)],paint1,7)
            f.face([(x,inner,z+h),(b,inner,t+g),(b,outer,t+g),(x,outer,z+h)],'f0bd61',19)
            tops[s].append((x,.373*s,z+h))
            if j==len(pts)-2:
                tops[s].append((b,.373*s,t+g))
                f.face([(b,inner,t+g),(b,outer,t+g),(b,outer,t-.07),(b,inner,t-.07)],paint1,7)
    for s in [-1,1]:
        f.rail(tops[s],.023,paint1,13,7)
        for x,z in [(-2.754,.279),(-1.193,1.154)]:
            f.tube((x,s*.29,-.216),(x,s*.29,z),.034,paint2,7,7)
        f.tube((-2.765,s*.29,.246),(-1.18,s*.29,1.121),.029,IRON,7,6)
        f.rail([(-.852,s*.43,1.3),(-.867,s*.43,1.827),(-.916,s*.43,1.933),
                (-1.015,s*.43,1.952),(-1.126,s*.43,1.87),(-1.322,s*.43,1.337)],.0235,paint2,13,7)
    f.tube((-3.529,-.367,pts[-1][1]-.021),(-3.529,.367,pts[-1][1]-.021),.024,'9fa5a1',13,8)
    for x,z in [(-1.191,1.154),(-2.756,.279)]:
        f.tube((x,-.393,z),(x,.393,z),.032,paint2,7,7)

def port(f,i):
    # Real opening through a 32 mm plywood panel. Two rolled rings catch the sunlight.
    paint1,paint2,yellow,blue=paint(i)
    cx=0
    z=1.819
    a=.76
    b=.464
    r=.287
    N=24
    vals=[j*pi*2/N for j in range(N)]
    for x in (-a,a):
        for y in (-b,b):vals.append(atan2(y,x)%(2*pi))
    vals=sorted(vals)
    def P(angle,front,circle):
        x,y=cos(angle),sin(angle)
        d=r if circle else min(a/max(.0001,abs(x)),b/max(.0001,abs(y)))
        return cx+d*x,(-.941 if front else -.907),z+d*y
    for j,t in enumerate(vals):
        u=vals[j-1]
        f.face([P(u,1,1),P(u,1,0),P(t,1,0),P(t,1,1)],paint1,19)
        f.face([P(u,0,1),P(t,0,1),P(t,0,0),P(u,0,0)],paint1,19)
        f.face([P(u,0,1),P(u,1,1),P(t,1,1),P(t,0,1)],darken(paint1,.57),7)
    f.rail([(cx+(r+.02)*cos(k*2*pi/N),-.947,z+(r+.02)*sin(k*2*pi/N))for k in range(N+1)],.038,yellow,13,7)
    for k in range(8):
        t=2*pi*k/8
        f.tube((cx+.312*cos(t),-.982,z+.312*sin(t)),(cx+.312*cos(t),-.992,z+.312*sin(t)),.019,paint2,13,6,caps=True)
    f.batten(0,-.921,z+b,1.55,.077,.053,paint2)
    f.batten(0,-.921,z-b,1.55,.061,.043,paint2)
    for x in [-.734,.734]:
        f.box(x,-.916,1.33,.07,.081,.953,paint2,19)
        f.tube((x,-.925,2.12),(x,-.925,2.63),.027,paint2,13)
        for j in range(2):
            f.tube((x,-.938,1.475+j*.658),(x,-.967,1.475+j*.658),.037,yellow,13,8,caps=True)

def darken(c,t):
    return tuple(min(255,int(v*t)) for v in bytes.fromhex(c))

def covered_roof(f,i):
    top,c2,cap,blue=paint(i)
    shade=darken(top,.72)
    for s in [-1,1]:
        f.batten(0,s*.97,2.664,2.151,.115,.128,WOOD)
        f.box(s*.98,0,2.586,.116,2.17,.094,WOOD,19)
    q=1.206
    if i==0:
        # Hipped roof with a raised steel ridge, individual standing seams and drip edges.
        for j in range(4):
            a=pi*j/2
            def P(x,y,z):return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z
            p=P(-q,-q,2.711);v=P(q,-q,2.711);apex=P(0,0,3.45)
            f.skin([p,v,apex],[(x,y,z-.056)for x,y,z in (p,v,apex)],top,7,shade)
            f.tube(p,apex,.039,cap,13,7)
            f.tube(p,v,.032,shade,7,7)
            for x in [-.805,-.402,0,.402,.805]:
                m=.932-abs(x)*.788
                f.tube(P(x,-q,2.715),P(x,-q*(1-m),2.715+m*.738),.011,shade,7,5)
        f.tube((0,0,3.42),(0,0,3.554),.095,c2,7,10,.073,True)
        f.tube((0,0,3.537),(0,0,3.638),.091,cap,13,10,.014,True)
    else:
        for s in [-1,1]:
            p=[(-q,0,3.284),(q,0,3.284),(q,s*q,2.729),(-q,s*q,2.729)]
            if s<0:p=p[::-1]
            f.skin(p,[(x,y,z-.055)for x,y,z in p],top,7,shade)
            for x in [-1.18,-.785,-.392,0,.392,.785,1.18]:
                f.tube((x,0,3.291),(x,s*q,2.735),.014,shade,7,5)
            f.tube((-q,s*q,2.729),(q,s*q,2.729),.037,cap,7,6)
            f.tube((s*q,-q,2.729),(s*q,0,3.291),.038,c2,7,7)
            f.tube((s*q,q,2.729),(s*q,0,3.291),.038,c2,7,7)
            f.tube((s*.985,-.93,2.659),(s*.985,0,3.132),.05,WOOD,19,6)
            f.tube((s*.985,.93,2.659),(s*.985,0,3.132),.05,WOOD,19,6)
        f.tube((-q,0,3.301),(q,0,3.301),.051,c2,7,8,caps=True)

def tower(f,i):
    top,c2,yellow,blue=paint(i)
    for x in [-.938,.938]:
        for y in [-.927,.927]:
            f.box(x,y,-.22,.106,.108,2.921,'bc9061',19)
            f.box(x,y,-.23,.129,.13,.557,c2,7)
            f.box(x,y,.31,.139,.138,.039,top,13)
            f.box(x,y,2.326,.125,.124,.317,c2,19)
            f.box(x,y,1.055,.128,.132,.259,c2,7)
    for s in [-1,1]:
        f.box(.943*s,0,1.074,.119,2.009,.146,c2,7)
        f.batten(0,.947*s,1.153,2.008,.108,.156,c2,k=7)
        f.batten(0,.851*s,1.294,1.79,.071,.087,top)
        for x in [-.94,.94]:
            f.tube((x,.872*s,2.278),(x,.39*s,2.278),.026,c2,13,7)
            f.tube((x,.872*s,1.397),(x,.39*s,1.397),.026,c2,13,7)
            for j in range(4):
                y=(.416+j*.123)*s
                f.tube((x,y,1.296),(x,y,2.286),.016,yellow if j%2 else top,13,6)
        f.tube((-.942,s*.922,2.252),(.942,s*.922,2.252),.03,c2,13,7)
    for j in range(13):
        f.batten(0,-.884+.147*j,1.232,1.84,.14,.057,'987447' if j%2 else 'b08754',bevel=.005)
    # A knotted climbing net, bounded by steel crossbars.
    f.tube((-.928,.922,.237),(.928,.922,.237),.034,c2,13,8)
    for j in range(7):
        x=(j-3)*.24
        f.tube((x,.923,.238),(x,.923,1.089),.014,'906843',19,6)
        f.tube((x,.922,1.259),(x,.922,2.253),.018,yellow if j%2 else top,13,6)
    for j in range(3):
        z=.442+j*.217
        f.tube((-.93,.919,z),(.93,.919,z),.014,'9d7651',19,6)
    # Seven anti-slip treads and bent guard rails.
    for s in [-1,1]:
        y=.423*s
        f.strap((2.049,y,-.061),(.914,y,1.148),.145,.057,c2,19)
        f.rail([(1.961,y,-.21),(1.961,y,.875),(1.927,y,.976),
                (1.866,y,1.064),(.991,y,1.982),(.927,y,2.02),(.862,y,1.98),(.862,y,1.286)],
               .027,top,13,7)
        for j in range(3):
            x=1.232+.222*j
            f.tube((x,y,1.13-(x-.95)*1.09),(x,y,1.992-(x-.95)*1.05),.0155,c2,7,6)
    for j in range(1,7):
        f.box(.927+j*.162,0,1.21-j*.175,.204,.811,.052,yellow if j%2 else 'c68438',19)
    slide(f,i)
    port(f,i)
    covered_roof(f,i)

def tower_details(f,i):
    top,c2,yellow,blue=paint(i)
    for s in [-1,1]:
        for t in [-1,1]:
            x=.938*s;y=.927*t
            for z in [.106,.259,1.152,2.477]:
                f.bolt((x+.067*s,y,z),(s,0,0))
                f.bolt((x,y+.069*t,z),(0,t,0))
            f.strap((x,y,2.152),(x-.416*s,y,2.632),.062,.047,c2,7)
        for j in range(1,7):
            f.bolt((.927+j*.162,.449*s,1.179-j*.175),(0,s,0))
        for x,z in [(-1.19,1.265),(-1.57,1.078),(-2.158,.742),(-2.776,.38),(-3.205,.302)]:
            f.bolt((x,s*.398,z),(0,s,0),.013)
        for j in range(13):
            f.tube((.827*s,-.884+.147*j,1.26),(.827*s,-.884+.147*j,1.265),.011,'62635e',7,6,caps=True)
    for j in range(1,7):
        for x in [-.06,-.034,.051]:
            f.box(.927+j*.162+x,0,1.262-j*.175,.009,.691,.004,'766146',9)
    for j in range(7):
        for k in range(3):
            x=(j-3)*.24;z=.442+k*.217
            f.tube((x,.888,z),(x,.952,z),.033,top,7,7,caps=True)
    for s in [-1,1]:
        for j in range(2):
            for x in [-.599,.599]:
                f.bolt((x,-.942,1.487+j*.672),(0,-1,0),.013,PALE)
    # A few small rubbed patches on exposed boards, including the outer cheek.
    rng=Random(831)
    for j in range(38):
        x=rng.uniform(-.66,.64);z=rng.uniform(1.392,2.208)
        if hypot(x,z-1.819)<.37:continue
        f.face([(x,-.942,z),(x+rng.uniform(.01,.07),-.942,z+.003),(x+.013,-.942,z+.006)],'c18c53',19)

def chain(f,p,q):
    # Readable continuous diagonal at distance. Chain texture comes from
    # alternating pale and dark half-links added by the short range mesh.
    f.tube(p,q,.0098,'686b68',7,6)

def chain_links(f,p,q):
    p,q=Vector(p),Vector(q)
    h=(q-p).normalized()
    x=h.cross(Vector((0,1,0))).normalized()
    y=x.cross(h).normalized()
    count=round((q-p).length/.057)
    length=(q-p).length/count
    for j in range(count):
        centre=p+(q-p)*((j+.5)/count)
        side=x if j%2 else y
        # 12 triangles per chain link. Alternate the plane and highlights.
        contour=[centre+length*.62*h*cos(i*pi/3)+.016*side*sin(i*pi/3) for i in range(6)]
        for i in range(6):
            a=contour[i-1]
            b=contour[i]
            f.face([a,b,centre+(b-centre)*.69,centre+(a-centre)*.69],
                   'bebfb6' if i in (0,2,5) else '62686a',7)

def hanger(seat,s):
    return (seat+.413*s,0,2.49),(seat+.319*s,0,.793 if seat<0 else .746)

def swings(f):
    for s in [-1,1]:
        x=s*1.992
        for end in [-1,1]:
            y=.938*end
            f.tube((x,y*1.095,-.23),(x,0,2.594),.061,RED,7,10,.055)
            f.tube((x,y*1.09,-.22),(x,y*.912,.248),.073,NAVY,7,9,.069)
            f.tube((x,y*.913,.246),(x,y*.892,.3),.073,GOLD,13,10)
            f.tube((x,y*.383,1.615),(x,y*.353,1.706),.068,GOLD,13,9)
            f.tube((x,y*.228,2.045),(x,y*.016,2.572),.067,NAVY,7,10)
            f.tube((x,y*.211,2.024),(x-s*.399,.001,2.564),.033,NAVY,7,7)
        f.tube((x,-.363,1.647),(x,.363,1.647),.036,NAVY,7,8)
        tri=[(x+s*.065,-.163,2.262),(x+s*.065,.163,2.262),(x+s*.065,0,2.603)]
        f.skin(tri,[(x+s*.037,a,b) for _,a,b in tri],GOLD,7)
    f.tube((-2.18,0,2.6),(2.18,0,2.6),.081,NAVY,7,12,caps=True)
    for s in [-1,1]:
        f.tube((s*2.164,0,2.6),(s*2.218,0,2.6),.087,GOLD,13,10,.072,True)
        f.tube((s*.081,0,2.6),(s*.011,0,2.6),.087,'3e5e70',7,10,caps=True)
    for seat in [-.953,.953]:
        for s in [-1,1]:
            p,q=hanger(seat,s)
            x=p[0]
            f.tube((x-.064,0,2.6),(x+.064,0,2.6),.096,'737979',7,10,caps=True)
            f.box(x,0,2.44,.075,.092,.111,IRON,7)
            f.tube((x,-.064,2.473),(x,.064,2.473),.03,ZINC,7,7,caps=True)
            chain(f,p,q)
            for sign in [-1,1]:
                chain(f,q,(q[0],.145*sign,.473))
        f.batten(seat,0,.457,.664,.354,.074,rubber,bevel=.022,k=9)
        f.batten(seat,0,.485,.592,.299,.039,'bb7e34' if seat<0 else '427284',bevel=.011)
        for s in [-1,1]:
            x=seat+.319*s
            f.strap((x,-.157,.437),(x,.157,.437),.041,.057,'807e73',7)
        if seat<0:
            # Timber-backed toddler swing and steel front restraint.
            for s in [-1,1]:
                f.tube((seat+.289*s,.142,.455),(seat+.289*s,.171,.86),.018,NAVY,13,7,caps=True)
            for i in range(2):f.batten(seat,.168,.652+.119*i,.573,.049,.101,GOLD)
            f.rail([(seat-.292,.142,.802),(seat-.308,-.126,.719),
                    (seat-.264,-.164,.699),(seat+.264,-.164,.699),
                    (seat+.308,-.126,.719),(seat+.292,.142,.802)],.019,NAVY,13,8)
            for s in [-1,1]:
                f.tube((seat+.292*s,-.16,.479),(seat+.292*s,-.146,.709),.016,NAVY,13,7)
            f.strap((seat,-.165,.7),(seat,-.165,.48),.083,.018,DARK,9,(1,0,0))

def swing_details(f):
    for s in [-1,1]:
        x=s*1.992
        for end in [-1,1]:
            f.bolt((x+.067*s,end*.088,2.335),(s,0,0),.02)
            f.bolt((x+.062*s,end*.34,1.655),(s,0,0),.019)
            f.bolt((x+.069*s,end*.865,.285),(s,0,0),.015)
        f.bolt((x+.222*s,0,2.601),(s,0,0),.021)
    for seat in [-.953,.953]:
        for s in [-1,1]:
            p,q=hanger(seat,s)
            chain_links(f,p,q)
            f.tube((p[0],0,2.41),(p[0],0,2.478),.023,IRON,7,8)
            for sign in [-1,1]:
                f.bolt((p[0],.062*sign,2.472),(0,sign,0),.017)
                f.bolt((seat+.319*s,.147*sign,.486),(0,0,1),.011)
                chain_links(f,q,(q[0],.145*sign,.473))
                f.rail([(q[0]+cos(j*pi/5)*.023,q[1]+.004*sign,q[2]+sin(j*pi/5)*.038)
                        for j in range(11)],.006,ZINC,7,4)
            if seat<0:
                for i in range(2):f.bolt((seat+.246*s,.142,.652+.119*i),(0,-1,0),.011)
        for j in range(9):
            f.box(seat,-.121+j*.03,.505,.55,.002,.0015,'705027' if seat<0 else '314e56',9)
