"""Blender emitter for clipped grade triangles, pavers, edging and railings."""
from math import sin, cos, pi, atan2, hypot
from mathutils import Vector
from random import Random
import zlib

def tint(c,t):
    if isinstance(c,str):c=bytes.fromhex(c)
    return tuple(max(0,min(255,round(v*t)))for v in c)

def patch(f,o,rng):
    for pts in o['tri']:
        c=o['c']
        k=o['mat']
        style=o['style']
        colors=[]
        for x,y,z in pts:
            v=.964+.023*sin(x*1.131+y*.09)+.019*cos(y*.843+x*.229)
            if style=='floor':v*=.958+.069*sin(x*7.91)*cos(y*3.577)
            elif style=='sand':v*=.962+.073*sin(x*.648-y*.313)
            elif style=='soil':v=.909+.113*cos(x*4.362)*sin(2.33*y)
            colors.append(tint(c,v))
        f.gradient(pts,colors,k,[(x,y)for x,y,z in pts])

def spot(f,o,rng):
    mid=Vector(o['mid'])
    ring=[Vector(z)for z in o['ring']]
    style=o['style']
    # Multiplicative albedo. 128 means the actual lit receiver is unchanged.
    # Preserve the surface texture at every distance and break the outer edge.
    center=['413a36','77695a','61513a','756554','5c5855'][style]
    strength=[.99,.84,1.,.93,.66][style]
    roughness=[.166,.874,.77,.88,.19][style]
    for j,p in enumerate(ring):
        f.face([mid,ring[j-1],p],center,9,[(strength,roughness),(0,roughness),(0,roughness)])

def stone(f,p,r,c,rng):
    a=rng.uniform(-pi,pi)
    x,y,z=p
    q=[(x+r*cos(a+j*pi*.5),y+r*.67*sin(a+j*pi*.5),z)for j in range(4)]
    f.face(q,c,9)

def edging(f,o):
    v=o['pts']
    for j,(a,b) in enumerate(zip(v,v[1:])):
        x,y,z=a
        dx,dy,h=Vector(b)-Vector(a)
        d=hypot(dx,dy)
        if d<.025:continue
        f.frame(x,y,atan2(dy,dx),z)
        if o['style']==0:
            # Soft return at the edge of the impact pad.
            f.strap((.002,0,-.008),(d-.002,0,h-.008),.021,.05,'494541',9)
        elif o['style']==1:
            f.strap((.005,0,-.023),(d-.005,0,h-.023),.062,.079,
                    ['a69782','a6947d','a29682','978975'][j%4],5)
        else:
            f.strap((.004,0,-.027),(d-.004,0,h-.027),.085,.094,
                    ['a9a293','b0a898','b2aa9e','aaa79b'][j%4],5)
    f.frame()

def rail(f,o):
    v=o['pts'];low=o['style']=='garden';infill=o['style']=='infill'
    height=.463 if low else .638
    body='425f55' if low else '437f86'
    cap='59786b' if low else 'c69c52'
    for j,(x,y,z)in enumerate(v):
        if not infill:
            f.tube((x,y,z-.112),(x,y,z+height+.061),.026,body,7,7,caps=True)
            f.tube((x,y,z+.001),(x,y,z+.069),.041,'686455',7,7,.035,True)
            f.tube((x,y,z+height+.034),(x,y,z+height+.084),.036,cap,13,8,.025,True)
        if j==0:continue
        a,b,c=v[j-1]
        dx=x-a;dy=y-b
        d=hypot(dx,dy)
        f.frame(a,b,atan2(dy,dx),c)
        def p(u,h):return (u*d,0,(z-c)*u+h)
        bottom=.155 if low else .142
        if not infill:
            for h in [height,bottom]:
                f.tube(p(0,h),p(1,h),.0165 if low else .022,body,7,6)
        if low:
            f.tube(p(0,bottom),p(.5,height),.0105,body,7,5)
            f.tube(p(.5,height),p(1,bottom),.0105,body,7,5)
            f.tube(p(.5,bottom),p(.5,height),.0105,body,7,5)
        elif infill:
            # Registered panels, rectangular bottom rail and rounded loop infill.
            for i in range(4):
                t=.125+i*.25
                pts=[p(t-.088,bottom)]
                for k in range(7):
                    a=pi*k/6
                    pts.append(p(t-.088*cos(a),height-.173+.139*sin(a)))
                pts.append(p(t+.088,bottom))
                f.rail(pts,.013,cap if i in [0,3] else body,7,4)
        f.frame()

def chunk(f,data):
    rng=Random(zlib.crc32(data['key'].encode('utf8')))
    for o in data['ops']:
        k=o['kind']
        if k=='patch':patch(f,o,rng)
        elif k=='spot':spot(f,o,rng)
        elif k=='wear':
            for tri in o['tri']:
                f.face([p[:3] for p in tri],o['c'],9,[(p[3],o['breakup'])for p in tri])
        elif k=='edging':edging(f,o)
        elif k=='rail':rail(f,o)
        elif k=='stand':
            x,y,z=o['p']
            f.batten(x,y,z-.117,.1+1.18,1.017,.234,'8c887e',0,.015,5)
            for i in (-1,1):
                for j in (-1,1):
                    f.tube((x+i*.448,y+j*.321,z-.003),(x+i*.448,y+j*.321,z+.001),.085,'55524b',5,10,caps=True)
        elif k=='foot':
            x,y,z=o['p']
            f.frame(x,y,o['t'],z)
            f.batten(0,0,-.087,.189,.163,.174,'8e897e',0,.011,5)
            f.batten(0,0,.0045,.139,.109,.01,'504e46',0,.002,7)
            for s in (-1,1):
                f.bolt((.051*s,0,.009),(0,0,1),.0075)
            f.frame()
        elif k=='flange':
            x,y,z=o['p']
            f.tube((x,y,z-.042),(x,y,z+.017),.139,'3b464a',7,10,.136,True)
            for j in range(3):
                a=pi*2*j/3
                f.bolt((x+.101*cos(a),y+.101*sin(a),z+.017),(0,0,1),.011)
        elif k=='grit':
            for p in o['pts']:
                stone(f,p,o['size']*rng.uniform(.31,1.16),rng.choice(['79614f','b69c77','60513e','d9bf9b']),rng)
        else:raise KeyError(k)
