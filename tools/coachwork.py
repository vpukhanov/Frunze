"""Blender near-distance models for the driveable Frunze fleet.

Metres, X forward, Y towards the driver, Z up. The general street kit is
still used at medium and long distances. Run this from Blender's Python.
Wheel UVs carry a signed longitudinal and lateral hub, in local metres.
"""
import argparse
import gzip
import io
from math import cos, exp, pi, sin, sqrt
from pathlib import Path
import runpy
import struct
import sys

import bpy
from mathutils import Vector
import numpy as np

ROOT=Path(__file__).resolve().parent.parent
kit=runpy.run_path(str(ROOT/'tools/model.py'))
PAINT, TRIM, ALLOY, TYRE, RIM, ROTOR, BRAKE, REVERSE, DRL, PLATE, LENS, WINDOW, MIRROR, TAIL, WHEEL = range(72,87)
STEER, GAUGE, CONSOLE = 88,89,92
WHITE, SEAL, DARK, ICE, BRIGHT='ffffff','1c1e20','2a2c31','b5bdc3','e0e0dc'
# Half-length, half-width, crown, axle, tyre, waist, sill. Axle dimensions
# match VehicleSpec. The last four values define the canopy's corner stations.
MODELS={
 'Liftback': (2.331,.906,1.459,1.371,.317,.910,.158,-1.846,1.173,-.853,.343),
 'Estate': (2.343,.907,1.493,1.388,.331,.931,.169,-2.057,1.191,-1.689,.342),
 'SUV': (2.283,.941,1.707,1.348,.361,1.054,.208,-2.045,1.194,-1.589,.385),
 'City': (1.981,.838,1.522,1.228,.304,.876,.149,-1.734,1.084,-1.142,.167),
 'Compact': (2.022,.866,1.514,1.223,.310,.862,.159,-1.795,1.112,-1.315,.245),
 'Courier': (2.368,.915,2.088,1.45,.350,1.061,.194,-2.258,1.321,-2.15,.465),
 'Wagon': (2.28,.866,1.49,1.39,.33,.887,.16,-2.016,1.127,-1.729,.37),
 'Saloon': (2.326,.915,1.435,1.375,.32,.862,.153,-1.65,1.108,-1.03,.29),
 'Crossover': (2.235,.915,1.698,1.34,.36,1.018,.205,-1.991,1.203,-1.477,.378),
}


def mix(a,b,q):return a+(b-a)*q
def point(a,b,q):return tuple(mix(u,v,q) for u,v in zip(a,b))
def series(n):return [i/n for i in range(n+1)]
def pairs(a):return zip(a,a[1:])


class Part(kit['Form']):
    def __init__(self):
        super().__init__()
        self.smooth=[]
        self.group=0
        self.blend=0

    def finish(self):
        self.group=0

    def soften(self):
        self.blend+=1
        self.group=self.blend

    def face(self,v,c,m=0,uv=None):
        super().face(v,c,m,uv)
        self.smooth.extend([self.group]*len(v))

    def line(self,pts,r,c,k=TRIM,n=5):
        for a,b in pairs(pts):
            if sum((u-v)**2 for u,v in zip(a,b))>1.e-9:self.tube(a,b,r,c,k,n)

    def lathe(self,fn,a,b,c,k,reverse=False):
        # Sample the same seam positions on adjoining surfaces.
        for u,v in pairs(a):
            for y,z in pairs(b):
                q=[fn(u,y),fn(v,y),fn(v,z),fn(u,z)]
                if reverse:q.reverse()
                self.face(q,c,k)

    def round(self,x,y,z,rx,ry,rz,c,k=0,N=12,M=8,power=1,lean=0):
        def signed(t):
            return (1 if t>0 else -1)*abs(t)**power
        def v(j,i):
            phi=(j/M-.5)*pi
            q=i/N*2*pi
            h=signed(sin(phi))
            return (x+rx*signed(cos(q)*cos(phi))+h*lean,
                    y+ry*signed(sin(q)*cos(phi)),z+rz*h)
        self.soften()
        for j in range(M):
            for i in range(N):
                p=[v(j,i),v(j,i+1),v(j+1,i+1),v(j+1,i)]
                if j==0:p.pop(0)
                if j==M-1:p.pop(2)
                self.face(p,c,k)
        self.finish()


def wheel(f,x,y,r,width,side,pattern):
    # Tyre with recessed tread channels, rim shoulder and a separate rotor.
    # Local hub lies on z=r. Positive a points towards the outside wall.
    first=len(f.verts)
    n=32
    def v(a,b,theta):
        return (x+r*b*cos(theta),y+side*width*a,r+r*b*sin(theta))
    def rings(c,k,shape):
        for (d0,r0),(d1,r1) in pairs(shape):
            for i in range(n):
                t=2*pi*i/n
                u=2*pi*(i+1)/n
                pts=[v(d0,r0,t),v(d1,r1,t),v(d1,r1,u),v(d0,r0,u)]
                f.face(pts[::side],c,k)
    f.soften()
    rings('252627',TYRE,[(-.489,.625),(-.51,.825),(-.48,.932),(-.391,.994),(-.321,1),
                           (.319,1),(.392,.991),(.478,.942),(.505,.851),(.477,.694),(.438,.634)])
    f.finish()
    rings('303032',TYRE,[(.495,.859),(.513,.851),(.511,.827),(.498,.817)])
    rings('171819',TYRE,[(.488,.793),(.51,.77),(.485,.751)])
    rings('bdc1c5',RIM,[(.433,.673),(.484,.651),(.477,.611),(.413,.596)])
    rings('42474b',ROTOR,[(.414,.596),(-.19,.595),(-.189,.015)])
    rings('706e65',ROTOR,[(-.102,.005),(-.101,.509),(-.163,.521)])
    rings('353736',ROTOR,[(.061,.035),(.054,.26),(-.129,.252)])
    rings('96999c',RIM,[(.46,.006),(.449,.186),(.29,.195)])
    rings('313335',ROTOR,[(.468,.003),(.468,.106)])
    count=(5,7,6,8,5)[pattern%5]
    spokes=2 if pattern%3!=1 else 1
    for i in range(count):
        a=2*pi*i/count
        for j in range(spokes):
            s=(-1,1)[j] if spokes==2 else 0
            p=a+s*.081
            q=a+s*.19+.096
            u=.039 if spokes==2 else .083
            facets=[(.411,.155,p-.144),(.431,.155,p+.144),
                    (.398,.474,q+u),(.449,.622,q+u*.96),(.447,.626,q-u),(.381,.474,q-u)]
            pts=[v(*args) for args in facets]
            f.face([pts[0],pts[1],pts[2],pts[5]],'b1b6bb',RIM)
            f.face([pts[5],pts[2],pts[3],pts[4]],'d2d4d5',RIM)
            for k in (0,1):
                a0,b0=(0,5) if k==0 else (1,2)
                f.face([pts[a0],pts[b0],v(.201,*facets[b0][1:]),v(.206,*facets[a0][1:])],'5c6065',RIM)
    for j in range(5):
        t=.6+j*2*pi/5
        f.tube(v(.439,.142,t),v(.463,.142,t),r*.024,'434649',ROTOR,6,caps=True)
    f.uv[first:]=[(x,y)]*(len(f.verts)-first)


def model(kind):
    f,g=Part(),Part()
    L,W,H,A,R,B,S,rear,front,back,crown=MODELS[kind]
    suv=kind in ('Crossover','SUV')
    long=kind in ('SUV','Estate','Crossover','Wagon','Courier')
    van=kind=='Courier'
    city=kind in ('Compact','City')
    idx=list(MODELS).index(kind)
    bright=ICE if not city and not van else '414549'
    ring=R+.063
    def width(x):
        t=x/L
        # Round both bumper ends without losing the flatter door centres.
        bend=max(0,(abs(x)-(L-.327))/.327)
        return W-.02*t*t-.018*exp(-3*t*t)-.221*(1-sqrt(max(0,1-bend*bend)))
    def belt(x):
        t=x/L
        return B-.061*t-.133*max(t,0)**5-.049*max(-t,0)**6+.018*exp(-28*(t-.56)**2)
    def sill(x):
        d=abs(abs(x)-A)
        return R+.011+sqrt(max(0,ring*ring-d*d)) if d<=ring+.0001 else S
    def column(x,side):
        base=min(sill(x),belt(x)-.091)
        z=belt(x)
        y=width(x)
        return [(x,side*(y+dy),mix(base,z,h)) for dy,h in
                ((-.072,0),(-.027,.048),(-.012,.117),(-.02,.172),(-.02,.237),
                 (-.012,.37),(-.003,.615),(.004,.788),(.008,.835),
                 (.004,.867),(-.003,.926),(-.012,.975),(-.033,1))]
    stations=[-L,-L+.005,-L+.022,-L+.046,-L+.088,-L+.139,-L+.227,-L+.304,-L+.331,
              L,L-.005,L-.022,L-.046,L-.088,L-.139,L-.227,L-.304,L-.331,
              -.995,-.924,-.616,-.511,-.221,-.177,-.142,.127,.29,.493,.714,.808,
              rear,front,back,crown]
    for s in (-1,1):
        stations.extend([s*A+(ring+.026)*k for k in (-1,1)])
        stations.extend([s*A+ring*cos(pi*j/20) for j in range(21)])
    xs=[]
    for x in sorted(set(stations)):
        if not xs or x-xs[-1]>.0004:xs.append(x)
    def shoulder(x,side):return column(x,side)[-1]
    def plate_z(x):
        return (.051 if x<0 else .074)*(.76+.24*cos((x/L)*pi*.68))
    def deck(x,v):
        q=abs(v)
        h=plate_z(x)*(1-q**2.8)
        if x>0:h+=.019*exp(-((q-.717)/.089)**2)*sin(pi*(x-front)/(L-front))
        return (x,v*(width(x)-.033),belt(x)+h)
    across=[-1,-.975,-.918,-.837,-.769,-.727,-.687,-.55,-.33,0,.33,.55,.687,.727,.769,.837,.918,.975,1]
    for end,limit in ((1,front),(-1,rear)):
        cut=[x for x in xs if x*end>=limit*end-.0001]
        f.soften()
        f.lathe(deck,cut,across,WHITE,PAINT)
        f.finish()
        for side in (-1,1):
            f.line([deck(x,side*(.895-.12*abs(x-limit))) for x in cut],.005,'33383a')
        f.line([deck(cut[-3] if end==1 else cut[2],v) for v in across],.006,'27292b')
    f.box(0,0,S,.93*L*2,1.302,.095,'202224')
    f.box(-.065,0,.388,2.524,1.351,.119,'272a2b')
    for side in (-1,1):
        f.soften()
        for x0,x1 in pairs(xs):
            a,b=column(x0,side),column(x1,side)
            for j in range(12):
                k,t=PAINT,WHITE
                if j==0 or (suv or van) and j<3:k,t=TRIM,DARK
                if j==3 and not suv:t='d6d6d6'
                if j==7:t='f5f5f5'
                f.face([a[j],b[j],b[j+1],a[j+1]][::-side],t,k)
        f.finish()
        for x in (-A,A):
            wheel(f,x,side*(W-.119),R,.215 if suv else .203,side,idx)
            # Liner and a rolled painted lip around the wheel arch.
            for i in range(20):
                a,b=i*pi/20,(i+1)*pi/20
                def arch(t,r,y):return (x+r*cos(t),side*y,R+.011+r*sin(t))
                inside=ring-.017
                shade='363a3a' if suv else 'e2e3e3'
                f.face([arch(a,inside,W-.3),arch(a,inside,W-.053),
                        arch(b,inside,W-.053),arch(b,inside,W-.3)],'1a1c1e')
                f.face([arch(a,inside,W-.061),arch(a,ring+.008,W-.022),
                        arch(b,ring+.008,W-.022),arch(b,inside,W-.061)],shade,TRIM if suv else PAINT)
                f.face([arch(a,ring+.008,W-.023),arch(a,ring+.033,W-.02),
                        arch(b,ring+.033,W-.02),arch(b,ring+.008,W-.023)],shade,TRIM if suv else PAINT)
        # The division between the two doors follows the B pillar.
        for x in ((-.271,.866) if van else (-1.189 if not city else -.981,-.18,.882 if not city else .766)):
            a=column(x,side)
            rail=[(point[0]-.052*((point[2]-B)**2),point[1]+side*.005,point[2]) for point in a]
            f.line(rail,.0057,'242629')
        for x in ((-.086,) if van else (-.924,-.046)):
            _,y,z=column(x,side)[8]
            f.round(x,y+side*.003,z-.043,.122,.016,.041,'555858',TRIM,10,4)
            f.round(x,y+side*.022,z-.029,.101,.022,.018,'d6d6d1',PAINT,10,4,.48)
            f.box(x-.054,y+side*.046,z-.032,.013,.006,.009,'545659',TRIM)
        if suv or van:
            f.box(0,side*(W-.045),S+.025,1.874,.064,.058,'42464a',TRIM)
            f.box(0,side*(W-.007),S+.068,1.837,.013,.017,'a7adaf',ALLOY)
    canopy(f,g,kind,width,belt,deck)
    fascia(f,kind,width,belt)
    cabin(f,kind)
    return f,g

def canopy(f,g,kind,width,belt,deck):
    L,W,H,A,R,B,S,rear,front,back,crown=MODELS[kind]
    van=kind=='Courier'
    wagon=kind in ('Estate','Wagon','SUV','Crossover')
    dark=kind in ('SUV','Estate','Liftback','City')
    strip='b2b7bc' if dark else '444649'
    roofw=W-(.127 if van else .211 if kind=='City' else .196)
    def cap(u,v):
        q=1-v*v
        return (mix(back,crown,u),v*(roofw+.012*sin(u*pi)),H-.107+.058*q+.049*sin(pi*u))
    def shade(a,b,t):
        x=mix(a[0],b[0],t)
        return (x,mix(a[1],b[1],t),mix(a[2],b[2],t)+.051*sin(t*pi))
    def sidewall(x,t,s):
        u=(x-rear)/(front-rear)
        top=cap(u,s)
        a=shade(deck(x,s),top,t)
        return (a[0],a[1]+s*.024*sin(t*pi),a[2])
    def screen(u,v,t):
        base=deck(front if u else rear,v)
        pt=shade(base,cap(u,v),t)
        return (pt[0]+(.061 if u else -.061)*(1-v*v)*sin(t*pi),
                pt[1]+v*.024*sin(t*pi),pt[2])
    fractions=[0,.046,.113,.213,.382,.53,.694,.829,.941,.982,1]
    across=[-1,-.978,-.93,-.842,-.718,-.605,-.449,-.296,-.147,0,.147,.296,.449,.605,.718,.842,.93,.978,1]
    # The windscreen and backlight bow out at their centres. Surfaces meet
    # at the A/C pillars, and the seals are real metric profiles.
    for end in (0,1):
        f.soften()
        g.soften()
        for t,l in pairs(fractions):
            for u,v in pairs(across):
                pts=[screen(end,u,t),screen(end,v,t),screen(end,v,l),screen(end,u,l)]
                if not end:pts.reverse()
                outer=max(abs(u),abs(v))
                if outer>.98 or l>.982 or van and not end:
                    f.face(pts,WHITE,PAINT)
                elif outer>.93 or t<.046 or l>.941:f.face(pts,SEAL,TRIM)
                else:g.face(pts,'7e9399' if end else '4e6169',WINDOW)
        f.finish()
        g.finish()
        for t in (0,.943):
            f.line([screen(end,v,t) for v in across],.006,SEAL)
        if end:
            for u in (-.43,.423):
                pivot=screen(1,u,.061)
                tip=screen(1,u-.227,.118)
                f.line([pivot,tip],.012,'37393b')
                f.line([screen(1,u+dx,.117+dx*.049) for dx in (-.393,-.182,.068,.275)],.013,'292c2f')
        elif not van:
            for i in range(6):
                f.line([screen(0,v,.239+i*.095) for v in across[3:-3]],.0016,'665749',0,3)
    f.soften()
    f.lathe(cap,series(14),across,WHITE,PAINT)
    f.finish()
    for sign in (-1,1):
        # B pillar flares towards its foot. Utility models use a solid rear skin.
        anchors=[rear,rear+.075,rear+.156,rear+.241,-1.002,-.938,-.828,-.623,-.41,-.234,-.116,
                 .018,.149,.311,.522,.695,.864,front-.107,front-.036,front]
        anchors=sorted(set(anchors))
        f.soften()
        g.soften()
        for x,y in pairs(anchors):
            center=.5*(x+y)
            for t,l in pairs(fractions):
                pts=[sidewall(x,t,sign),sidewall(y,t,sign),sidewall(y,l,sign),sidewall(x,l,sign)][::-sign]
                blocked=van and center<-.234 or center<rear+.156 or center>front-.036
                if blocked or l>.982:
                    f.face(pts,WHITE,PAINT)
                elif center<rear+.241 or center>front-.107 or -.234<center<-.116 or (
                     wagon and -1.002<center<-.938) or l>.941 or t<.046:
                    f.face(pts,'202327',TRIM)
                else:
                    g.face(pts,'344950' if (center<-.18 and dark) else '6b7d80',WINDOW)
        f.finish()
        g.finish()
        f.line([sidewall(x,.017,sign) for x in anchors],.014,strip,ALLOY)
        f.line([sidewall(x,.958,sign) for x in anchors],.011,SEAL)
        for x in (-.172,front-.048):
            f.line([sidewall(x,t,sign) for t in fractions],.006,'3b3e40')
        f.line([cap(u,sign*.927) for u in series(14)],.008,'383d42')
        if wagon:
            def rail(u):
                x,y,z=cap(u,sign*.811)
                return x,y,z+.064
            f.line([rail(u) for u in series(11)],.024,'696f72',ALLOY,7)
            for q in (.012,.48,.989):
                f.tube(cap(q,sign*.811),rail(q),.028,'313433',TRIM,6)
        # Mirror stalk, tapered housing and a separate reflection face.
        x=.804 if not van else .931
        y=sign*(W+.121)
        z=belt(x)+.094
        f.tube((x+.053,sign*(W-.077),z-.067),(x-.031,y,z),.032,'2f3338',TRIM,8)
        f.round(x-.048,y,z+.024,.083,.13,.062,WHITE,PAINT,14,7,.766)
        f.round(x-.098,y,z+.021,.059,.119,.059,'23262b',TRIM,14,7,.66)
        first=len(f.verts)
        f.round(x-.148,y,z+.022,.012,.11,.049,'95a2ab',MIRROR,14,6,.616)
        f.uv[first:]=[(.5-(b-y)/.22,.5+(c-z-.022)/.098) for a,b,c in f.verts[first:]]
        f.line([(x+.022,y+.015*sign,z+.013),(x+.001,y+.091*sign,z+.017),
                (x-.042,y+.127*sign,z+.023)],.007,'bab99e',LENS)
    # Shark fin aerial, brake strip and tailgate overhang.
    x,y,z=cap(.183,0)
    f.round(x,0,z+.02,.076,.023,.042,'393c40',TRIM,9,5,.85,lean=-.026)
    if wagon or kind in ('City','Compact','Courier'):
        x,y,z=cap(0,0)
        f.round(x-.036,0,z-.01,.103,roofw,.038,WHITE,PAINT,20,6,.531)
        f.box(x-.138,0,z-.033,.015,.608,.029,'a51b18',BRAKE)
    else:
        f.line([screen(0,v,.879) for v in (-.341,-.19,0,.19,.341)],.015,'ab1b18',BRAKE)


def cabin(f,kind):
    L,W,H,A,R,B,S,rear,front,back,crown=MODELS[kind]
    van=kind=='Courier'
    # Dark belt lining, seat backs with contrast bolsters and floating headrests.
    f.box(.5*(rear+front),0,B-.386,front-rear,2*W-.116,.344,'222528',0)
    for sign in (-1,1):
        for row in range(1 if van else 2):
            x=.025-row*(.897 if L>2.15 else .796)
            y=sign*W*.476
            high=H-.231-(.055 if row else 0)
            mid=B-.134
            hue=('343637','3a4042','4d4440','33393b')[list(MODELS).index(kind)%4]
            f.round(x,y,mid,.101,.267,.342,hue,0,10,6,.473,lean=-.075)
            for side in (-1,1):
                f.round(x+.069,y+.219*side,mid,.072,.069,.308,'292a2a',0,8,5,.67,lean=-.061)
                f.tube((x-.051,y+.074*side,mid+.166),(x-.16,y+.074*side,high),.012,ICE,ALLOY,6)
            f.round(x-.145,y,high-.036,.079,.152,.126,hue,0,10,7,.551,lean=-.011)
        f.tube((-.155,sign*(W-.257),H-.172),(-.107,sign*(W-.197),B-.037),.018,'16181a',0,5)
    # Curved cowl over a recessed twin-dial binnacle. The rim has its own
    # pivot in the UV layer so it can turn independently of the steering column.
    x=.649 if van else .566
    z=B-.051
    cluster=x+.204
    shell='34373b' if kind not in ('Estate','Crossover','Wagon') else '3a3939'
    f.round(.5*(front+cluster),0,B-.084,.5*(front-cluster)+.041,W-.058,.111,shell,0,22,7,.485)
    f.box(cluster+.056,0,B-.223,.16,2*W-.149,.189,'25272b',0)
    for s in (-1,1):
        f.box(.289,(W-.07)*s,B-.202,1.157,.063,.218,'35363b',0)
        f.round(.244,(W-.079)*s,B-.015,.567,.05,.048,shell,0,12,5,.5)
        f.line([(.032,(W-.135)*s,B-.048),(.622,(W-.135)*s,B-.042)],.005,'95969a',TRIM)
    f.round(cluster+.08,.394,B+.019,.13,.222,.109,'28292d',0,16,7,.538,lean=.03)
    f.round(cluster-.04,.394,B+.017,.051,.19,.088,'11151a',0,16,7,.421,lean=.022)
    def display(center,span,w,h,tag):
        xx,yy,zz=center
        f.face([(xx+span*dy,yy-w*dx,zz+h*dy) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]],
               '272932',tag,[(0,0),(1,0),(1,1),(0,1)])
    display((cluster-.098,.394,B+.029),.018,.165,.068,GAUGE)
    f.tube((x+.002,.394,z),(cluster+.018,.394,z-.052),.044,'21252a',TRIM,12,r2=.059)
    for s in (-1,1):
        f.line([(x+.068,.394,z-.019),(x+.076,.394+s*.107,z+.022),
                (x+.05,.394+s*.203,z+.025)],.009,'262c30',TRIM)
        f.tube((x+.05,.394+s*.182,z+.025),(x+.044,.394+s*.247,z+.022),.018,'33363d',TRIM,7,caps=True)
    # Vents, brushed accent strip, floating centre display and rotary dials.
    f.box(cluster-.021,-.294,B-.081,.025,.924,.018,'949799',TRIM)
    for vent in (-W+.215,-.079,.079,W-.183):
        f.box(cluster-.025,vent,B-.068,.024,.138,.084,'14161b',0)
        for j in range(4):f.box(cluster-.041,vent,B-.058+j*.018,.015,.128,.006,'45474b',0)
        f.box(cluster-.052,vent,B-.032,.012,.026,.009,'84878a',TRIM)
    f.round(cluster+.042,0,B+.071,.041,.152,.092,'202125',TRIM,12,6,.285,lean=.018)
    display((cluster-.003,0,B+.071),.015,.134,.072,CONSOLE)
    for s in (-1,1):
        for j,(radius,hue) in enumerate(((.038,'151617'),(.034,'94989b'),(.03,'292b2a'))):
            a=cluster-.018-.008*j
            f.tube((a,s*.095,B-.144),(a-.008,s*.095,B-.144),radius,hue,TRIM,16,caps=True)
    f.box(cluster-.024,0,B-.172,.011,.095,.042,'141719',TRIM)
    f.box(cluster-.032,0,B-.155,.012,.017,.01,'bd3d2d',TRIM)
    first=len(f.verts)
    def steering(t,r=.187,h=0):
        return (x+.271*r*sin(t)+.963*h,.394+r*cos(t),z+.963*r*sin(t)-.271*h)
    # Ring, raised grips and stitch line. Sweep continuous sections to avoid
    # mitre gaps in silhouette when viewed from the driver's seat.
    def ring(u,v):
        t=2*pi*u
        width=.0185+.004*abs(cos(t))**8
        return steering(t,.187+width*cos(2*pi*v),width*sin(2*pi*v))
    f.soften()
    f.lathe(ring,series(40),series(9),'424246',STEER)
    f.finish()
    f.line([steering(u*2*pi,.174,-.0135) for u in series(40)],.0014,'8f8881',STEER,4)
    for t in (0,pi,1.5*pi):
        f.tube(steering(t,.04),steering(t,.183),.041,'363637',STEER,8,r2=.024)
        f.tube(steering(t,.078,-.032),steering(t,.154,-.022),.009,'a6aaad',STEER,6,r2=.004)
    for s in (-1,1):
        f.box(x-.041,.394+.105*s,z-.022,.014,.06,.058,'17181b',STEER)
        for j in range(3):
            f.box(x-.05,.394+.105*s,z-.003+j*.012,.004,.017,.003,'aeb1b7',STEER)
    f.round(x-.008,.394,z,.044,.09,.058,'454546',STEER,16,8,.622,lean=.017)
    f.round(x-.055,.394,z+.015,.005,.026,.012,'b3b7ba',STEER,12,5,.893)
    f.round(x-.059,.394,z+.016,.003,.021,.008,'454546',STEER,12,5,.893)
    f.uv[first:]=[(x,z)]*(len(f.verts)-first)
    mirror=max(.462,crown+.163) if not van else crown+.236
    y=.073
    high=B+min(.488,H-B-.142)
    f.tube((crown-.029,y,H-.029),(mirror+.008,y,high+.036),.012,'222326',0,7)
    f.round(mirror+.013,y,high+.038,.026,.025,.024,'26282c',TRIM,9,5,.72)
    f.round(mirror,y,high,.019,.125,.045,'26282c',TRIM,12,6,.424)
    first=len(f.verts)
    f.round(mirror-.018,y,high,.006,.116,.038,'8b989c',MIRROR,12,6,.425)
    f.uv[first:]=[(.5-(b-y)/.232,.5+(c-high)/.076) for a,b,c in f.verts[first:]]
    if van:f.box(-.539,0,B-.031,.057,1.472,H-B-.097,'5d615d',0)

def fascia(f,kind,width,belt):
    """Wrap the light clusters across the front corners and bevel the intakes."""
    L,W,H,A,R,B,S,*_=MODELS[kind]
    van=kind=='Courier'
    short=kind in ('City','Compact')
    truck=van or kind in ('SUV','Crossover')
    idx=list(MODELS).index(kind)
    for end in (1,-1):
        front=end==1
        w=width(L*end)
        height=belt(L*end)
        top=height-S
        def nose(y,z,relief=0):
            # x position on end skin and rounded corner at this y.
            x=L
            if abs(y)>w-.002:
                bend=min(.999,max(0,(abs(y)-w)/.218))
                x-=.327*(1-sqrt(max(0,1-bend*bend)))
            u=(z-S)/top
            return (end*(x+relief+.027*(1-(y/w)**2)*sin(pi*min(1,u))),y,z)
        # Meet column() at both ends. At the shoulder turn inwards to the deck.
        rows=[(0,-.072),(.048,-.027),(.117,-.012),(.172,-.02),(.237,-.02),
              (.37,-.012),(.615,-.003),(.788,.004),(.835,.008),
              (.867,.004),(.926,-.003),(.975,-.012),(1,-.033)]
        across=[-1,-.975,-.918,-.837,-.769,-.727,-.687,-.55,-.33,0,.33,.55,.687,.727,.769,.837,.918,.975,1]
        def panel(a,b):
            h,q=a
            y=(w+q)*b
            return nose(y,S+top*h)
        f.soften()
        for j,(a,b) in enumerate(pairs(rows)):
            q=TRIM if j<(3 if truck else 1) else PAINT
            for side,opposite in pairs(across):
                f.face([panel(a,side),panel(a,opposite),panel(b,opposite),panel(b,side)][::end],
                       '303438' if q==TRIM else WHITE,q)
        for u,v in pairs(across):
            def lip(q):
                return end*L,q*(w-.033),height+(.074 if front else .051)*(.76+.24*cos(.68*pi))*(1-abs(q)**2.8)
            rim=[panel(rows[-1],u),panel(rows[-1],v)]
            if v<1:rim.append(lip(v))
            if u>-1:rim.append(lip(u))
            f.face(rim[::end],WHITE,PAINT)
        f.finish()
        def trim(pts,r=.009,color='24272c',mode=TRIM,depth=.023):
            f.line([nose(y,z,depth) for y,z in pts],r,color,mode)
        def insert(points,color,tag=TRIM,depth=.026):
            cy,cz=np.mean(points,axis=0)
            for (u,v),(x,y) in pairs([*points,points[0]]):
                f.face([nose(cy,cz,depth),nose(u,v,depth),nose(x,y,depth)],color,tag)
        # Two depth levels and a dark rubber lip around the number plate.
        h=S+top*(.412 if front else .522)
        f.frame(0,0,end*pi*.5)
        f.box(0,-L-.046,h-.066,.547,.028,.132,'242629',TRIM)
        f.box(0,-L-.064,h-.058,.529,.009,.116,'979593',ALLOY)
        f.face([(-.26,-L-.071,h-.056),(.26,-L-.071,h-.056),(.26,-L-.071,h+.056),(-.26,-L-.071,h+.056)],WHITE,PLATE,
               [(0,0),(1,0),(1,1),(0,1)])
        for x in (-.249,.249):f.tube((x,-L-.072,h),(x,-L-.076,h),.006,'4a4c4f',TRIM,6,caps=True)
        f.frame()
        if front:
            # Radiator surround with a recessed lattice and shaped lower lip.
            bottom=h+(.094 if kind in ('City','Compact','Crossover') else .018)
            upper=height-(.041 if not short else .019)
            outer=min(.427,w*.632)+.019*(idx%3)
            face=[(-outer,upper),(-outer+.032,upper-.081),(-outer+.102,bottom+.006),
                  (outer-.102,bottom+.006),(outer-.032,upper-.081),(outer,upper)]
            insert(face,'1b1f23')
            trim([*face,face[0]],.013,ICE if idx%3 else '484e51',ALLOY,.043)
            slots=(3,2,3,2,2,4,3,4,2)[idx]
            for j in range(slots):
                z=mix(bottom+.026,upper-.019,j/(slots-1))
                a=outer-.098+.059*j/(slots-1)
                trim([(-a,z),(-a*.54,z-.009),(0,z-.017),(a*.54,z-.009),(a,z)],
                     .007,('6c757a' if idx%3 else '9fa9ad'),ALLOY,.038)
            for j in (range(-7,8) if idx in (0,2,5,7) else range(-6,7,3)):
                y=j*.042
                trim([(y,bottom+.026),(y,upper-.006)],.006,'424548',TRIM,.031)
            q=S+.058
            z=h-.045
            lower=[(-.527,q),(-.458,z),(.458,z),(.527,q)]
            insert(lower,'202427',depth=.023)
            trim([*lower,lower[0]],.009,'37393a',TRIM,.035)
            for j in range(3):
                a=.492-.016*j
                trim([(-a,q+.021+j*.031),(a,q+.021+j*.031)],.006,'54595b',TRIM,.032)
            for s in (-1,1):
                insert([(s*.527,S+.066),(s*.693,S+.072),(s*.74,h+.006),(s*.59,h-.041)],'2c3033')
                f.round(*nose(s*.632,S+.138,.052),.024,.064,.039,'c2c2ba',LENS,10,5,.72)
            badge=upper-(.089 if truck else .056)
        else:
            trim([(-.641,h+.105),(-.386,h+.102),(0,h+.089),(.386,h+.102),(.641,h+.105)],
                 .008,ICE if not short else '42474b',ALLOY,.033)
            trim([(-.68,S+.138),(-.524,S+.104),(0,S+.076),(.524,S+.104),(.68,S+.138)],
                 .032,'22262a',TRIM,.024)
            trim([(-.548,height-.018),(-.486,h-.104),(-.426,h-.156),(.426,h-.156),
                  (.486,h-.104),(.548,height-.018)],.005,'333436',TRIM,.016)
            f.tube((-L+.12,-.469,S+.065),(-L-.027,-.469,S+.065),.047,'818588',ALLOY,16,caps=True)
            f.tube((-L-.027,-.469,S+.065),(-L-.032,-.469,S+.065),.036,'18191c',TRIM,16,caps=True)
            for sign in (-1,1):
                trim([(sign*.53,S+.188),(sign*.721,S+.2)],.017,'98251c',TAIL,.02)
            badge=h+.162
        # An original unbranded metal medallion.
        f.round(*nose(0,badge,.058),.022,.054,.049,'c5c8c7',ALLOY,14,6,.76)
        f.round(*nose(0,badge,.071),.015,.039,.034,'263139',LENS,12,6,.77)
        trim([(-.024,badge-.009),(0,badge+.021),(.022,badge-.009)],.006,ICE,ALLOY,.088)
        for side in (-1,1):
            # Sheet lens, smoked gasket, projector and luminous strip, plus
            # a separate return running aft along the fender.
            inner=(outer+.013) if front else .351
            lamp=height-(.146 if front else .2)
            # Split the lens where the corner turns. A flat triangle fan here
            # would disappear inside the curved bumper when viewed side-on.
            svelte=kind in ('Estate','Liftback','Crossover')
            tall=kind in ('Courier','Wagon')
            low=.07 if svelte else .029
            thick=.091 if svelte else .14 if tall else .116
            def enclosure(t,q,depth=0):
                y=inner+(w+.212-inner)*t
                high=.036*t+.043*t**5
                z=lamp+low+high+q*thick*(.68+.32*sin(t*pi))-(.028 if outer_coup else .0)*t**3
                x1,y1,z1=nose(side*y,z,.026+depth)
                return x1,y1+side*.011*t**4,z1
            outer_coup=not tall
            ticks=[0,.064,.138,.28,.433,.54,.658,.765,.839,.911,.966,1]
            for left,right in pairs(ticks):
                pp0=enclosure(left,0)
                pp1=enclosure(right,0)
                pp2=enclosure(right,1)
                pp3=enclosure(left,1)
                f.face([pp0,pp1,pp2,pp3],'4d575e' if front else '951a16',LENS if front else TAIL)
                for q in (0,1):
                    a0,a1=enclosure(left,q),enclosure(right,q)
                    f.face([a0,a1,enclosure(right,q,-.064),enclosure(left,q,-.064)],SEAL,TRIM)
            for y in (0,1):
                f.line([enclosure(t,y) for t in ticks],.009,'25292d' if front else '651710',TRIM)
                f.line([enclosure(y,.02),enclosure(y,.98)],.008,'25292d',TRIM)
            if front:
                for i in range(1 if kind in ('City','Compact') else 2):
                    z=.486 if not svelte else .493
                    u=.312+i*.29
                    f.round(*enclosure(u,z,.01),.019,.057,.436*thick,'acb5bb',ALLOY,12,5)
                    f.round(*enclosure(u,z,.021),.014,.039,.338*thick,'393f47',LENS,12,5)
                    f.round(*enclosure(u,z,.033),.009,.021,.198*thick,'b9bbbc',LENS,10,5)
                f.line([enclosure(t,.81 if svelte else .128,.034) for t in ticks[1:-2]],
                       .007,'e4ebea',DRL,6)
                f.line([enclosure(t,.459,.018) for t in ticks[-4:]],.013,'c78136',LENS)
            else:
                f.line([enclosure(t,.796,.019) for t in ticks],.014,'9c1513',BRAKE)
                f.line([enclosure(t,.207,.018) for t in ticks[2:]],.009,'9e1614',BRAKE)
                f.line([enclosure(t,.49,.018) for t in ticks[:5]],.013,'d8d0c3',REVERSE)
                for t in ticks[5:9]:
                    f.line([enclosure(t,.276,.013),enclosure(t,.725,.013)],.009,'b12921',TAIL)
            # Side return and the wrapped end of the raised gasket.
            def wing(t,h):
                p=enclosure(1,h)
                x=end*mix(abs(p[0]),L-(.492 if not front else .411),t)
                y=side*(width(x)+.019)
                return x,mix(p[1],y,min(1,t*5)),mix(p[2],belt(x)-.093+(h-.5)*.029,t)
            for j in range(6):
                a,b=j/6,(j+1)/6
                f.face([wing(a,0),wing(a,1),wing(b,1),wing(b,0)],
                       '828c91' if front else '9d2019',LENS if front else TAIL)
            for h2 in (0,1):f.line([wing(i/6,h2) for i in range(7)],.007,'424749' if front else '611716',TRIM)


def normals(f):
    # Preserve hard edges at shut lines, tyres and stamped details. Contiguous
    # sections of a panel share radiance even though each loop has its own UV.
    vec=np.asarray(f.verts,dtype=float)
    sizes=np.asarray([len(p) for p in f.faces])
    start=sizes.cumsum()-sizes
    end=start+sizes-1
    v=np.cross(vec[start+1]-vec[start],vec[end]-vec[start])
    mag=np.linalg.norm(v,axis=1)
    if np.any(mag<1e-10):
        for i in np.where(mag<1e-10)[0][:3]:
            print(f.tags[i],vec[start[i]:end[i]+1],flush=True)
        raise ValueError(f'{int(sum(mag<1e-10))} collapsed faces')
    n=np.repeat(v/mag[:,None],sizes,axis=0)
    groups=np.asarray(f.smooth)
    mask=groups>0
    if mask.any():
        packed=np.column_stack([groups[mask],np.round(vec[mask]*100000).astype('i')])
        _,ids=np.unique(packed,return_inverse=True,axis=0)
        means=np.zeros((int(max(ids))+1,3))
        np.add.at(means,ids,n[mask])
        n[mask]=means[ids]/np.maximum(1.e-6,np.linalg.norm(means[ids],axis=1)[:,None])
    assert np.isfinite(n).all() and np.min(np.linalg.norm(n,axis=1))>.95
    return n


BUS_LAYERS = {
    13:'Bus enamel',14:'Bus glazing',16:'Bus lighting',87:'Bus wheel alloy',
    91:'Bus steering',95:'Destination',96:'Next stop',97:'Line number',
    98:'Accessibility',99:'Seat fabric',101:'Side lettering',
    102:'Fleet on glass',103:'Fleet on enamel',104:'CNG label',
}

def materials():
    palette={}
    for k in (0,*range(72,87),STEER,GAUGE,CONSOLE,*BUS_LAYERS):
        name=BUS_LAYERS[k] if k in BUS_LAYERS else {STEER:'Steering',GAUGE:'Dials',CONSOLE:'Radio'}[k] if k>=STEER else 'Solid' if not k else ('Pearl paint','Window seals','Aluminium','Tyre','Wheel alloy','Brake rotor',
            'Stop lamp','Reversing light','Running lamp','Number plate','Lens','Glass','Mirror','Tail lens','Wheel')[k-72]
        m=bpy.data.materials.new(name)
        m['layer']=k
        if m.node_tree is None:m.use_nodes=True
        tree=m.node_tree
        shader=tree.nodes.get('Principled BSDF')
        a=tree.nodes.new('ShaderNodeVertexColor')
        a.layer_name='Finish'
        a.location=(-426,60)
        tree.links.new(a.outputs[0],shader.inputs['Base Color'])
        shader.inputs['Roughness'].default_value=.2 if k in (PAINT,ALLOY,RIM,MIRROR,WINDOW) else .55
        if k in (WINDOW,14):
            shader.inputs['Transmission Weight'].default_value=.89
            shader.inputs['IOR'].default_value=1.24
            shader.inputs['Roughness'].default_value=.057
        if k in (PAINT,13):
            shader.inputs['Metallic'].default_value=.18
            shader.inputs['Coat Weight'].default_value=.4
        if k in (ALLOY,RIM,MIRROR,87):shader.inputs['Metallic'].default_value=.76
        if k in (95,96,97,98,101,102,103,104):
            image=bpy.data.images.get('Line49.png')
            if not image:
                image=bpy.data.images.load(str(ROOT/'Unity/Frunze/Assets/Frunze/Rendering/Resources/Frunze/Line49.png'))
                image.pack()
                image.filepath='//../Unity/Frunze/Assets/Frunze/Rendering/Resources/Frunze/Line49.png'
            node=tree.nodes.new('ShaderNodeTexImage')
            node.image=image
            node.location=(-481,-112)
            tree.links.new(node.outputs['Color'],shader.inputs['Base Color'])
            if k==101:
                tree.links.new(node.outputs['Alpha'],shader.inputs['Alpha'])
            if k in (95,96,97):
                tree.links.new(node.outputs['Color'],shader.inputs['Emission Color'])
                shader.inputs['Emission Strength'].default_value=.72
        palette[k]=m
    Part.object.__globals__['palette']=palette
    return palette


def add(group,label,key,form,stream):
    obj=form.object(label,group,key)
    me=obj.data
    shading=normals(form)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype='bool'))
    me.normals_split_custom_set(shading)
    me.update()
    if stream is not None:
        # Preserve Blender's own triangulation of the body shell. Replace
        # flat face normals with the authored per-loop panel normals.
        buf=io.BytesIO()
        kit['export'](obj,buf)
        raw=buf.getbuffer()
        n=len(shading)
        offset=12+len(key.encode())+n*24
        raw[offset:offset+3*n]=np.rint(shading*127).astype('i1').tobytes()
        stream.write(raw)
    return obj


def build_bus(scene,stream):
    group=bpy.data.collections.new('Garage · Line 49')
    scene.collection.children.link(group)
    coach=runpy.run_path(str(ROOT/'tools/city_bus.py'))
    parts=coach['near_shell'](Part)
    origin=Vector((0,-7.5,0))
    for key,form in parts.items():
        body=add(group,key,key,form,stream)
        locations={'Bus door':[(x+s*.345,-1.261,0)
                  for x in (coach['ENTRY'],coach['EXIT']) for s in (-1,1)],
                  'Bus axle':[(-3.19,0,.487),(3.16,0,.487)]}
        poses=locations.get('Bus door' if key=='Bus door windows' else key,[(0,0,0)])
        body.location=origin+Vector(poses[0])
        body['role']='Vehicle library prototype'
        for pos in poses[1:]:
            copy=bpy.data.objects.new(key+' · instance',body.data)
            group.objects.link(copy)
            copy.location=origin+Vector(pos)
        print(key,len(body.data.loop_triangles),flush=True)
    return group


def build(out,scene,rows):
    sh=io.BytesIO()
    materials()
    for i,kind in enumerate(rows):
        group=bpy.data.collections.new('Garage · '+kind)
        scene.collection.children.link(group)
        f,g=model(kind)
        body=add(group,kind+' · Body','Drive '+kind,f,sh)
        glass=add(group,kind+' · Glazing','Glass '+kind,g,sh)
        for ob in (body,glass):
            ob.location=(6.*(i%3-1),3.78*(i//3-1),0)
        print(kind,len(body.data.loop_triangles),len(glass.data.loop_triangles),flush=True)
    build_bus(scene,sh)
    if out:
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(gzip.compress(sh.getvalue(),compresslevel=6,mtime=0))
        print(len(rows)+1,'models in',out,out.stat().st_size)
    return scene


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=ROOT/'assets/coachwork.bin.gz')
    parser.add_argument('--library',type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError("Use Blender in background mode with --factory-startup")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='Frunze · Driving'
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='METERS'
    build(args.out,scene,MODELS)
    if args.library:
        if args.library.exists():raise FileExistsError(args.library)
        # Open directly in Blender using an uncluttered workshop view.
        scene.render.engine='BLENDER_WORKBENCH'
        scene.display.shading.color_type='VERTEX'
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type!='VIEW_3D':continue
                view=area.spaces.active
                view.shading.type='SOLID'
                view.shading.color_type='VERTEX'
                view.shading.show_cavity=True
                view.shading.cavity_type='BOTH'
                view.shading.show_object_outline=False
                view.overlay.show_extras=False
                view.overlay.show_floor=False
                view.region_3d.view_location=(0,-2.2,1.25)
                view.region_3d.view_distance=20.5
                view.region_3d.view_rotation=Vector((-.46,.8,-.78)).to_track_quat('-Z','Y')
                view.lens=45
        bpy.ops.wm.save_as_mainfile(filepath=str(args.library.resolve()),compress=True)
        print('Saved',args.library)


if __name__=='__main__':main()
