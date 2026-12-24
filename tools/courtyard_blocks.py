"""Courtyards northeast of Frunze. Buildings are keyed to the bundled OSM
outline order. See courtyard_references.md for photographs and assumptions.
Coordinates inside each façade have X along the edge and negative Y outward.
This module is evaluated by bake.py in the context of model.py.
"""
import math as ct_math
import random as ct_random

ct_white='ffffff'
ct_cream='e2dcc8'
ct_ochre='d8b576'
ct_iron='494a48'
ct_zinc='858584'
ct_milk='dddcd4'
ct_rust='975e46'

class ct_CollisionBuilder:
    """Collect plan-view projections from the façade definitions without Blender."""
    def __init__(self,ident):
        self.roof_id='b'+str(ident)
        self.loops=[]
        self.frame()

    def frame(self,x=0,y=0,a=0,z=0):
        self.x=x
        self.y=y
        self.c=ct_math.cos(a)
        self.s=ct_math.sin(a)

    def footprint(self,points,cap):
        loop=[(self.x+x*self.c-y*self.s,self.y+x*self.s+y*self.c) for x,y in points]
        self.loops.append((loop,cap))

    def rect(self,x,w,front,back,cap):
        a=x-.5*w
        b=x+.5*w
        self.footprint([(a,front),(b,front),(b,back),(a,back)],cap)

    def box(self,x,y,z,w,d,h,*args):
        # Project opaque, ground-level walls and vestibules, omitting thin
        # decorative elements, elevated loggias, awnings and parapets.
        front=y-.5*d
        if front>-.245 or w<.35 or d<.225 or h<.43 or z>1.06:return
        self.rect(x,w,front,min(y+.5*d,.055),self.roof_id if z+h>7 else round(z+h,3))

    def panel(self,*args,**kwargs):pass
    face=panel
    roof=panel
    tube=panel

def courtyard_colliders(b):
    """Yield CCW local map loops with relative heights or the shared roof key."""
    make=ct_designs.get(b['id'])
    if make is None:return
    builder=ct_CollisionBuilder(b['id'])
    make(builder,ct_random.Random(b['id']),b)
    yield from builder.loops

def ct_edges(f,b):
    p=b['outline']
    for k,(a,d) in enumerate(zip(p,p[1:]+p[:1])):
        f.frame(*a,ct_math.atan2(d[1]-a[1],d[0]-a[0]))
        yield k,ct_math.dist(a,d)

def ct_shell(f,b,H,brick,base='817a71',material=6,skirt=.58,top=0,lower=None):
    f.frame()
    f.roof(b['outline'],H,'605e5b')
    for k,L in ct_edges(f,b):
        c=brick.get(k,brick[-1]) if isinstance(brick,dict) else brick
        f.panel(L/2,0,-.85,L,H+.85,c,material)
        if lower:
            f.panel(L/2,-.008,0,L,lower[0],lower[1],material)
        f.panel(L/2,-.018,-1.8,L,1.8+skirt,base,5)
        f.box(L/2,-.005,skirt-.04,L,.09,.054,'928d80',0,19)
        if top:
            f.panel(L/2,-.015,H-top,L,top,ct_ochre,6)
        # Low coping remains legible from the jetpack and holds the roof edge.
        f.box(L/2,.065,H-.1,L,.19,.32,c,material,31)
        f.box(L/2,.066,H+.215+.003*(k%2),L+.025,.27,.051,'787b7a',19,31)

def ct_window(f,r,x,z,w=1.4,h=1.52,depth=0,kind=None,trim=True,sill=True):
    """Inset frame with shadow reveal and a slightly projecting rain sill."""
    if kind is None:kind=(32 if w>1.77 else 0)+r.randrange(32)
    f.panel(x,-depth-.046,z-.042,w+.116,h+.112,'64605a',5)
    f.panel(x,-depth-.061,z,w,h,ct_white,12,kind)
    if trim:
        for side in [-1,1]:
            # The jamb slopes inward toward the reveal.
            a=x+side*(w*.5+.005)
            y=-depth-.064
            f.face([(a,y,z),(a+side*.063,y-.055,z-.025),(a+side*.063,y-.055,z+h+.045),(a,y,z+h)],'bcb9ae')
    if sill:f.box(x,-depth-.087,z-.071,w+.187,.209,.063,'c1c1b8',19,59)

def ct_ac(f,x,z,depth=0):
    f.box(x,-depth-.196,z,.78,.397,.48,'d4d1c6',0,59)
    f.panel(x-.089,-depth-.401,z+.029,.429,.417,'646761',7)
    for i in range(5):f.panel(x-.089,-depth-.408,z+.084+i*.073,.438,.016,'a8aaa3')
    for s in (-1,1):f.box(x+s*.256,-depth-.195,z-.064,.049,.4,.062,'7d807c')
    f.tube((x+.36,-depth-.324,z+.13),(x+.626,-depth-.041,z+.44),.024,'e1e0d5',0,5)

def ct_wall_face(f,a,b,z,h,c,m=6,k=None,offset=0):
    x,y=a;X,Y=b
    d=ct_math.hypot(x-X,y-Y)
    if d<.001:return
    dx,dy=offset*(Y-y)/d,offset*(x-X)/d
    if isinstance(k,tuple):
        cell,half=k
        uvl=atlas(cell,8)
        u0,v0=uvl[0];u1,v1=uvl[2];u=.5*(u0+u1)
        if half:u0=u
        else:u1=u
        uv=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    elif k is not None:uv=atlas(k,8)
    else:uv=[(0,z),(d,z),(d,z+h),(0,z+h)]
    f.face([(x+dx,y+dy,z),(X+dx,Y+dy,z),(X+dx,Y+dy,z+h),(x+dx,y+dy,z+h)],c,m,uv)

def ct_bay(f,r,x,w,n,t,palette,depth=1.26,style='straight',first=0,base=.63,
           hood=None,glass_sides=False,openings=(),metal=False,split=False):
    """Build a loggia stack. Faceted bays use 45° returns, arc bays use six panes."""
    a=x-w*.5; b=x+w*.5
    if style=='arc':
        knots=[(x+w*.5*ct_math.sin(j*.147)/ct_math.sin(.441),-depth+4.45*(1-ct_math.cos(j*.147))) for j in range(-3,4)]
    elif style=='facet':
        cut=min(.72,.45*depth,w*.175)
        knots=[(a,-depth+cut),(a+cut,-depth),(b-cut,-depth),(b,-depth+cut)]
    elif style=='double' or w>=5.6:knots=[(a,-depth),(x,-depth),(b,-depth)]
    else:knots=[(a,-depth),(b,-depth)]
    outline=[(a,.015)]+knots+[(b,.015)]
    z0=base+t*first
    if isinstance(f,ct_CollisionBuilder):
        if first==0:f.footprint(outline,f.roof_id)
        return
    mat=19 if metal else 6
    # Continuous sides help shade adjacent apartment windows.
    if not glass_sides:
        for u,v in [(outline[0],outline[1]),(outline[-2],outline[-1])]:
            ct_wall_face(f,u,v,z0-.15,t*(n-first)+.19,palette[0],mat)
    f.face([(*p,z0-.15) for p in reversed(outline)],'8f8b80',5)
    if first==0:
        for u,v in zip(outline,outline[1:]):
            ct_wall_face(f,u,v,-.52,z0+.39,'796e64',5)
    for level in range(first,n):
        z=base+t*level
        c=palette[level%len(palette)]
        h=1 if style!='arc' else .992
        open_=level in openings
        if open_:
            f.face([(*p,z) for p in outline],'938d81',5)
            ct_window(f,r,x,z+.14,max(1,w*.6),2.38,0,trim=False,sill=False)
        bank=outline if glass_sides else knots
        for j,(u,v) in enumerate(zip(bank,bank[1:])):
            ct_wall_face(f,u,v,z-.13,h+.13,c,mat)
            ct_wall_face(f,u,v,z-.152,.069,'a8a69d',19,offset=.016)
            ct_wall_face(f,u,v,z+h-.037,.063,'dddcd1',0,offset=.018)
            run=ct_math.dist(u,v)
            if open_:
                ct_wall_face(f,u,v,z+h+.092,.046,'635d58',19)
                for ax,ay in [u,v]:f.panel(ax,ay,z+h,.036,.126,ct_iron)
                continue
            if style=='arc':
                if j%2==0:arc_picture=r.randrange(32,64)
                ct_wall_face(f,u,v,z+h+.018,t-h-.167,ct_white,12,(arc_picture,j%2))
            elif run<1.24:
                ct_wall_face(f,u,v,z+h+.016,t-h-.166,r.choice(['5f6b73','464f57','65707b','505960']),14)
                ct_wall_face(f,u,v,z+t-.219,.071,'d6d5cb',0,offset=.016)
            else:
                ct_wall_face(f,u,v,z+h+.018,t-h-.167,ct_white,12,r.randrange(32 if run>=2.24 else 0,64 if run>=2.24 else 32))
            # Corner seals and a common central post for wide glazed bays.
            for px,py in [u]+([v] if j==len(bank)-2 else []):
                f.panel(px,py-.018,z+h-.01,.062,t-h-.09,'d9d6ce')
            if split and run>2.98:
                f.panel((u[0]+v[0])*.5,(u[1]+v[1])*.5-.023,z+h,.07,t-h-.12,'d4d2c9')
    top=base+n*t
    c=hood or '87847c'
    cap=[(px,(py-.082 if py<0 else py)) for px,py in outline]
    for u,v in zip(cap,cap[1:]):
        ct_wall_face(f,u,v,top-.16,.126,c,19)
    f.face([(*p,top-.035) for p in cap],c,7)
    if hood:
        r0=(x,.03,top+.52)
        for u,v in zip(cap,cap[1:]):f.face([(*u,top-.03),(*v,top-.03),r0],hood,19)

def ct_roof(f,x,H,w=4.12,d=3.8,c='c7bba5',rise=2.66,depth=0):
    """Lift overrun, louvres, cap, flue and adjacent ventilator housings."""
    y=d*.5+.26-depth
    f.box(x,y,H-.07,w,d,rise,c,6,31)
    f.box(x,y,H+rise-.073,w+.20,d+.23,.13,'77766e',19,31)
    f.panel(x,y-d*.5-.043,H+.53,min(1.48,w*.62),.65,'373a3a',7)
    for j in range(5):f.panel(x,y-d*.5-.061,H+.61+j*.119,min(1.5,w*.64),.055,'798080')
    f.tube((x-w*.28,y+.13,H+rise),(x-w*.28,y+.13,H+rise+.62),.132,ct_zinc,19,8,caps=True)
    f.tube((x-w*.28,y+.13,H+rise+.62),(x-w*.28,y+.13,H+rise+.73),.225,ct_zinc,19,8,caps=True)
    for j in [-1,1]:
        f.box(x+j*w*.86,y+2.25,H,1.11,.84,.59,'aeaca3',5,31)
        f.box(x+j*w*.86,y+2.25,H+.56,1.29,1,.076,'767571',19,31)

def ct_entry(f,x,num,depth=0,arch=False,ozon=False):
    """Street-level vestibule with doorbell, handrails and a numbered hood."""
    y=-depth
    if isinstance(f,ct_CollisionBuilder):
        if f.roof_id in ('b95867655','b109972592'):
            # Collision heights are above bare grade. Under the No. 21
            # flight that surface is 39–48 mm below the building datum.
            lift=(.048,.044,.039) if f.roof_id=='b109972592' else (0,0,0)
            for j in range(3):
                a=y-1.607+j*.2895+.333
                f.rect(x,2.56-.076*j,a,a+.296 if j<2 else y+.04,.195+.15*j+lift[j])
            for side in (-1,1):
                f.rect(x+side*1.14,.085,y-1.55,y-.299,1.274)
        else:
            f.rect(x,2.56,y-1.607,y+.04,.495)
        f.rect(x,1.62,y-.254,y+.04,2.74)
        return
    for j in range(3):f.box(x,y-.782+j*.146,.025+j*.15,2.56-j*.076,1.65-j*.287,.17,'9b9a94',5,31)
    f.box(x,y-.126,.49,1.62,.255,2.25,'514c45',19,27)
    f.panel(x,y-.265,.514,1.46,2.102,'504941' if arch else '475354',19)
    f.box(x+.33,y-.287,.51,.027,.041,2.12,'282c2f')
    f.box(x+.12,y-.345,1.352,.052,.083,.431,'bcb9ac',19)
    f.box(x-.909,y-.118,1.43,.16,.137,.291,'3d3b36')
    f.panel(x-.909,y-.19,1.618,.128,.068,'cecbc1')
    f.box(x,y-.18,2.716,.57,.23,.086,'f0dcb0',16)
    for v in (-1,1):
        X=x+v*1.14
        f.tube((X,y-.37,.32),(X,y-.37,1.34),.026,ct_iron,19,5)
        f.tube((X,y-1.51,.18),(X,y-1.51,1.08),.026,ct_iron,19,5)
        f.tube((X,y-.31,1.37),(X,y-1.57,1.059),.037,ct_iron,19,5)
    if arch:
        for j in range(9):
            def p(a,d):return (x+1.63*ct_math.sin(a),y-d,2.58+.686*ct_math.cos(a))
            a=(j/9-.5)*ct_math.pi;b=((j+1)/9-.5)*ct_math.pi
            f.face([p(a,.012),p(a,1.83),p(b,1.83),p(b,.012)],'716653',14)
            f.tube(p(a,1.84),p(b,1.84),.037,ct_iron,19,5)
            f.tube(p(a,1.84),p(a,.02),.025,ct_iron,19,5)
        for s in (-1,1):
            f.tube((x+1.6*s,y-.127,1.71),(x+1.6*s,y-1.63,2.578),.037,ct_iron,19,5)
    else:
        f.box(x,y-.78,2.85,2.92,1.81,.152,'aaa9a2',5)
        f.box(x,y-.78,2.99,3,1.864,.085,'534d44',19)
        for s in (-1,1):f.tube((x+1.28*s,y-.069,2.17),(x+1.28*s,y-1.56,2.847),.035,ct_iron,19,5)
    f.panel(x+1.024,y-.182,2.24,.384,.319,ct_white,11,(24+num if num<4 else 90+(num-4)%2))
    if ozon:
        f.box(x,y-.263,3.224,2.51,.52,.75,'08519a',0)
        f.panel(x,y-.531,3.255,2.44,.698,ct_white,11,29)

def ct_drain(f,x,H,d=.12):
    f.tube((x,-d,.49),(x,-d,H+.084),.068,'7e827c',19,7)
    f.tube((x,-d,.492),(x,-d-.31,.25),.071,'7e827c',19,7)
    for j in range(1,int(H),4):f.tube((x,-d,j),(x,-d,j+.054),.084,'454a45',0,7)


def ct_sign(f,x,key,z=2.58,d=.09,w=1.64):
    f.box(x,-d,z,w+.055,.057,.454,'90918c',19,31)
    f.panel(x,-d-.035,z+.012,w,.429,ct_white,11,key)

def ct_shaft(f,r,x,w,H,n,t,num,brick,cream,arch=False,depth=.62):
    """Paired landing lights are half a storey below the apartment windows."""
    f.box(x,-depth*.5,-.5,w,depth,H+.63,cream,6,27)
    f.box(x,-depth*.5,H-.28,w,depth+.06,2.82,cream,6,31)
    f.panel(x,-depth-.058,H+.85,w,1.72,brick,6)
    f.box(x,-depth*.51,H+2.56,w+.08,depth+.145,.087,'7f8080',19,31)
    f.box(x,-depth*.5,-.62,w,depth+.06,1.23,'826d61',5,27)
    for j in range(1,n):
        z=.61+j*t+.41
        for s in [-1,1]:
            X=x+s*w*.24
            f.panel(X,-depth-.012,z-.18,1.566,1.38,brick,6)
            ct_window(f,r,X,z,.882,.912,depth,trim=j<=2)
    ct_roof(f,x,H,w-.017,4.66,cream,2.615,.255)
    ct_entry(f,x,num,depth+.012,arch)
    f.box(x,-depth-.13,H-.12,w+.14,.291,.113,ct_zinc,19)

def ct_pickup(f):
    # The two collection points share a corner and a pair of perpendicular signs.
    if isinstance(f,ct_CollisionBuilder):
        # Five distinct risers below the paired pickup signs. The pavement
        # here is 12–22 mm above the building datum. Set the tread fronts
        # back by the foot support radius, keeping their physical pitch.
        for j in range(5):
            y=-3.185+.3*j+.333
            f.rect(1.17,2.23,y,y+.304 if j<4 else .01,.165+.159*j)
        f.rect(1.52,1.105,-.254,.018,f.roof_id)
        # The left edge is open. The right rail rises to the landing.
        for n in range(4):
            y=-3.153+n*.768
            f.rect(2.246,.085,y,y+.777,min(1.787,1.313+.397*n))
        return
    for j in range(5):
        f.box(1.17,-1.59+j*.149,.018+j*.159,2.23,3.19-j*.302,.163,'a39992',5,31)
    f.box(1.17,-.105,.81,1.46,.26,2.24,'534132',19,27)
    f.panel(1.17,-.245,.899,1.252,2.06,'4e4340',19)
    f.box(1.75,-.307,1.55,.046,.091,.42,'b49267')
    f.box(1.54,-1.346,3.112,3.09,2.714,.68,'1564a3')
    f.panel(1.54,-2.712,3.124,3.04,.649,ct_white,11,89)
    f.face([(-.017,.012,3.112),(-.017,-2.699,3.112),(-.017,-2.699,3.78),(-.017,.012,3.78)],ct_white,11,atlas(88,4,24))
    for x in [.171,2.277]:
        f.box(x,-1.578,.528,.051,.049,2.624,'35322d')
        f.tube((x,-.33,1.79),(x,-1.65,1.791),.034,ct_iron,0,6)
        f.tube((x,-1.65,1.791),(x,-3.054,1.08),.034,ct_iron,0,6)
        for j in range(8):
            h=1.76-max(0,j-4)*.176
            f.box(x,-.4-j*.362,h-1,.027,.029,1.04,ct_iron,0,15)

def ct_frunze49(f,r,b):
    n=10;t=2.965;H=n*t+2.48
    whitebrick='ded9cc'; honey='dbbe8b'
    ct_shell(f,b,H,whitebrick,'934734',6,skirt=.54,top=.53)
    for k,L in ct_edges(f,b):
        if k in (6,7):
            # Each courtyard wing has two lift towers and paired bevelled bays.
            for j in range(2):
                span=L*.5
                def at(k0):
                    p=(j+k0)*span
                    return p if k==6 else L-p
                m=at(.457)
                ct_shaft(f,r,m,span*.233,H,n,t,j+(2 if k==7 else 0),honey,whitebrick,True,.774)
                for u in [.116,.787]:
                    x=at(u)
                    ct_bay(f,r,x,span*.188,n,t,[honey,honey,whitebrick,honey,whitebrick],depth=1.51,style='facet',hood='d5bf8a',split=True)
                for u in [.268,.637,.932]:
                    x=at(u)
                    f.panel(x,-.014,.75,span*.112,H-2.41,honey,6)
                    for level in range(n):
                        z=1.384+t*level
                        ct_window(f,r,x,z,1.225,1.49,trim=level<4)
                        if level and r.random()<.12:ct_ac(f,x+.124,z-.61)
                f.panel(m,-.8,H-1.98,span*.23,1.71,whitebrick,6)
            ct_drain(f,.28,H)
            if k==6:ct_sign(f,L-1.24,80,3.146)
        elif k in (4,9):
            # A street-facing band spanning three lower floors and two additional
            # pairs of square apartment windows flank the projecting bay.
            f.panel(L*.5,-.009,.69,L,t*3+.27,honey,6)
            for j in range(2):
                span=L*.5
                def at(p):return span*(j+p)
                for u in [.065,.216,.928]:
                    x=at(u)
                    for level in range(n):
                        if not level and ((k==9 and j==0 and u==.065) or (k==4 and j==1 and u==.216)):continue
                        z=1.433+t*level
                        ct_window(f,r,x,z,1.473 if u in (.065,.928) else 2.013,1.435,trim=level<3)
                        if level>0 and r.random()<.076:ct_ac(f,x+.4,z-.58)
                    if not (k==9 and j==0 and u==.065):f.panel(x,-.036,.191,.85,.29,'33332e',7)
                for u in [.397,.728]:
                    ct_bay(f,r,at(u),span*.191,n,t,[honey]*3+[whitebrick,honey],1.44,'facet',first=1 if k==9 and not j else 0,hood='d5ba7d',split=True)
                for level in range(n):
                    z=.63+level*t
                    ct_window(f,r,at(.557),z+.743,1.49,1.49,trim=level<3)
                f.box(at(.489),-.112,2.891 if k==4 else 3.79,span,.079,.086,'b19b5c',19,27)
            if k==9:ct_pickup(f)
            else:ct_entry(f,L*.603,3)
        elif k in [5,8]:
            f.panel(L*.5,-.016,.61,L,t*3.2,honey,6)
            f.panel(L*.5,-.02,H-3.42,L,2.818,honey,6)
            ct_drain(f,.23,H)
            ct_sign(f,L-1.468,80)
        else:
            f.panel(L/2,-.009,.71,L,t*3+.16,honey,6)
            if k in (1,3):ct_bay(f,r,L*.5,min(L-1.07,4.41),n,t,[honey,whitebrick],1.28,'facet',hood='d6bc80')
            elif L>4:
                for j in range(n):
                    for u in [.25,.75]:ct_window(f,r,L*u,1.643+t*j,1.08,1.132,trim=j<3)
    return f

def ct_crown(f,x,y,z,w,h,d,tone,rounded=True):
    """Thin parapet with a folded metal edge over the masonry."""
    for i in range(20):
        a=-1+i*.1;b=-1+(i+1)*.1
        left=x+a*w*.5;right=x+b*w*.5
        def profile(t):
            return z+h*(1-t*t if rounded else min(1,1.5-1.19*abs(t)**2))
        u,v=profile(a),profile(b)
        f.face([(left,y,z-.03),(right,y,z-.03),(right,y,v),(left,y,u)],tone,6,
               [(left,z-.03),(right,z-.03),(right,v),(left,u)])
        f.face([(right,y+d,z-.03),(left,y+d,z-.03),(left,y+d,u),(right,y+d,v)],tone,6,
               [(right,z-.03),(left,z-.03),(left,u),(right,v)])
        f.face([(left,y-.08,u),(right,y-.08,v),(right,y+d+.06,v),(left,y+d+.06,u)],'777777',19)
        f.face([(left,y-.08,u-.086),(right,y-.08,v-.086),(right,y-.08,v),(left,y-.08,u)],'696b68',19)
    if not rounded:
        for side in [-1,1]:
            f.box(x+side*(w*.5-.03),y+d*.5,z-.03,.06,d,h*.31,tone,6)

def ct_ilyinskaya_south(f,r,L,H,n,t,cream):
    # Right bank on Yaroslavskaya, 2010 / 2023 / 2025. The two raised
    # centres do not coincide with the midpoints of the OSM rectangle.
    for centre in [.299,.768]:
        x=centre*L
        for side in [-1,1]:
            X=x+side*4.47
            ct_bay(f,r,X,3.873,n,t,['cecac0','d6d3cc','c7c4b8'],.528,'straight',first=1,split=True)
            f.box(X,-.254,.265+n*t,3.912,.613,H-.247-n*t,'995b5b',6,31)
            f.box(X,-.219,H-.098,3.984,.709,.144,'765f59',19,31)
            ct_window(f,r,X,1.442,1.87,1.475)
            f.panel(X,-.042,.24,.915,.29,'45413f')
        f.box(x,-.115,.678,4.97,.292,H-.632,'d9d6c8',6,27)
        for level in range(n):
            for side in [-1,1]:
                ct_window(f,r,x+side*1.392,1.416+t*level,1.45,1.47,.266,trim=level<3)
        ct_crown(f,x,-.63,H,13.64,2.225,1.026,'d1cec3')
        # The pale central housing has an open band of piers below a thin cover.
        f.box(x,1.382,H+1.684,5.334,3.843,1.451,'d1c299',6,31)
        f.box(x,1.43,H+3.11,5.045,3.53,.564,'665f56',13,31)
        for j in range(9):
            f.box(x+(j-4)*.64,-.494,H+3.08,.173,.32,.603,'ded7b8',6)
        f.box(x,1.38,H+3.625,6.365,4.515,.143,'716d69',19)
        f.box(x,1.38,H+3.763,5.893,4.192,.1,'928c81',19,31)
        for side in [-1,1]:
            f.tube((x+side*2.496,1.06,H+3.78),(x+side*2.496,1.06,H+4.75),.04,'817f7c',19,6)
    for u in [.049,.112,.494,.554,.946]:
        x=u*L
        for level in range(n):
            ct_window(f,r,x,1.42+t*level,1.479,1.465,trim=level<3)
            if level and r.random()<.061:ct_ac(f,x+.311,.796+t*level)
        f.panel(x,-.026,.266,.82,.254,'4a443e',7)
    for u in [.019,.523,.987]:ct_drain(f,L*u,H)
    return f

def ct_pair(f,r,b):
    # Two parallel two-entrance brick slabs. Separate levels, bay sizes and materials.
    fr=b['id']==95867646
    n=10;t=2.91 if fr else 2.97;H=n*t+(2.14 if fr else 1.83)
    cream='d6d4c8' if fr else 'd8d6cc'
    accent='aa7557' if fr else 'ac735e'
    if not fr:H=32.656
    ct_shell(f,b,H,cream,'665e58' if fr else '87523c',6,.7,top=.78 if fr else 0)
    for k,L in ct_edges(f,b):
        if not fr and k==0:
            ct_ilyinskaya_south(f,r,L,H,n,t,cream)
            continue
        if L<20:
            if fr:
                # Pale brick end, tall tawny panel and inset cream border.
                f.panel(L*.5,-.013,8.616,L*.878,12.48,'c7ac7d',6)
                f.panel(L*.5,-.018,9.01,L*.826,11.728,'d6cdb2',6)
                f.panel(L*.5,-.022,.73,L*.109,19.981,'bf9a62',6)
                f.panel(L*.5,-.023,21.594,L*.879,.277,'bca77f',6)
            else:
                f.panel(L*.5,-.027,H-3.252,L,.22,'c7c2ba',6)
                f.panel(L*.5,-.027,.68,L,.66,'b4a596',6)
            ct_sign(f,1.755,81 if fr else 83)
            ct_drain(f,L-.176,H)
            continue
        court=k==(1 if fr else 2)
        for j in [0,1]:
            span=L*.5
            def p(u):return (u+j)*span
            if court:
                if fr:
                    ct_entry(f,p(.5),j)
                    ct_roof(f,p(.5),H,4.293,4.75,cream)
                    f.panel(p(.5),-.014,.74,3.475,H-.89,'b9b6a1',6)
                    for level in range(1,n):
                        ct_window(f,r,p(.5),.823+level*t,1.47,1.53,.018,trim=level<4)
                else:
                    ct_shaft(f,r,p(.5),4.44,H,n,t,j,accent,cream,arch=True)
                slots=[.065,.342,.658,.935]
                bays=[.209,.791]
            else:
                slots=[.062,.331,.441,.566,.677,.94]
                bays=[.196,.809]
            for u in slots:
                x=p(u)
                if not fr and .32<u<.68:f.panel(x,-.012,.71,span*.108,H-1.57,'ceb186',6)
                for level in range(n):
                    z=1.416+t*level
                    ct_window(f,r,x,z,1.426 if u<.24 or u>.76 else 1.762,1.475,trim=level<4)
                    if level and r.random()<.09:ct_ac(f,x+.177,z-.626)
                f.panel(x,-.026,.266,.82,.254,'4a443e',7)
            for u in bays:
                x=p(u)
                f.panel(x,-.017,.693,span*.206,H-1.11,accent,6)
                ct_bay(f,r,x,span*(.181 if fr else .166),n,t,[accent,accent,cream,'b8ac94',accent] if fr else [cream,cream,'d2ac78',cream],1.47,'straight' if fr else 'facet',first=1,hood='a49477' if not fr else None,split=True)
                ct_window(f,r,x,1.433,1.825,1.523,depth=.019)
            ct_drain(f,p(.011),H)
    return f

def ct_frunze51c(f,r,b):
    n=10;t=2.93;H=n*t+1.97
    red='b8664c';red_dark='a3533f'; cream='d5cdba'; grey='bfb7ad'
    ct_shell(f,b,H,cream,'5f5048',6,.91)
    for k,L in ct_edges(f,b):
        if k in [24,28,32,20,17]:
            # Long ochre-red flanks and grey loggias either side of stair glazing.
            groups=2 if L>16 else 1
            for s in range(groups):
                x=.711 if not s else L-.711
                f.box(x,-.062,.72,1.421,.19,H-.04,red,6,27)
                x=4.053 if not s else L-4.053
                f.panel(x,-.011,.887,5.31,H-.03,red,6)
                ct_bay(f,r,x,5.277,n,t,[cream,grey,'a29991',cream,'b1aca1',cream],.387,'straight',first=0,openings=[r.randrange(2,9)] if r.random()>.54 else (),metal=False,split=True)
                f.box(x,-.124,H-1.73,5.32,.388,2.32,red,6,31)
                f.box(x,-.151,H+.533,5.4,.45,.16,'665554',19,31)
            if groups==2:
                for level in range(n):
                    z=1.61+level*t
                    for side in (-1,1):ct_window(f,r,L*.5+side*1.436,z,1.249,1.258,trim=level<3)
                if k==28:
                    for side in [-1,1]:
                        f.box(L*.5+side*2.32,-.055,H-.23,.31,.19,1.06,red,6)
                if k==17:
                    # East bank panorama. A round red medallion marks the
                    # centre above the paired loggias at the south end.
                    m=L*.5
                    f.box(m,-.164,H-1.719,6.243,.484,2.39,cream,6,27)
                    ct_crown(f,m,-.406,H+.648,6.243,2.15,.486,cream,False)
                    for radius,depth,tone in [(.851,.476,'9a7e60'),(.765,.526,'6d5140'),(.677,.601,'b46943')]:
                        f.tube((m,-.41,H-.084),(m,-depth,H-.084),radius,tone,6,24,caps=True)
                ct_drain(f,L*.5,H)
        elif k in (0,4,8):
            # Recessed entrances on the landscaped court, one per section.
            for s in (-1,1):
                x=L*.5+s*5.876
                f.box(x,-.134,.76,5.741,.3,H-.63,red,6,27)
                f.box(x-s*2.149,-.087,1.079,.957,.276,H-.74,red_dark,6,31)
                ct_bay(f,r,x,4.91,n,t,[cream,'c0b39f','bba791','c9c7bb'],1.36,'double',first=1,glass_sides=True)
                ct_window(f,r,x,1.535,1.83,1.487,depth=.285)
            for level in range(n):
                for u in [.389,.611]:
                    x=L*u
                    ct_window(f,r,x,1.538+level*t,1.483,1.49,trim=level<3)
                    if level and r.random()<.083:ct_ac(f,x+.169,.883+level*t)
                if level:ct_window(f,r,L*.5,.872+level*t,1.177,1.45)
            ct_entry(f,L*.5,k//4)
            ct_roof(f,L*.5,H,3.38,3.97,cream,1.86)
            ct_drain(f,.195,H)
        elif k in [2,6,10,14,18,22,26,30]:
            for level in range(n):
                for u in [.27,.73]:
                    ct_window(f,r,L*u,1.528+level*t,1.417,1.479,trim=level<3)
            if k==14:
                ct_roof(f,L*.5,H,3.78,4.47,cream,1.86)
                ct_entry(f,L*.5,3)
        elif k==35:
            # Light-stained, blank north gable with a rectangular brickwork panel.
            f.panel(L*.5,-.016,9.19,L*.679,13.19,'b9aa93',6)
            f.panel(L*.5,-.024,9.86,L*.592,11.844,'c8c1af',6)
            ct_sign(f,1.49,82)
        elif k in [12,34,36]:
            if L>2.4:
                for j in range(n):ct_window(f,r,L*.5,1.53+j*t,1.14,1.46,trim=j<3)
        elif k==11:
            ct_sign(f,L*.5,82)
            ct_drain(f,.279,H)
        else:f.panel(L*.5,-.016,.92,L,H-.85,grey if k not in (23,25,27,29,31,33) else red_dark,6)
    return f


def ct_ilyinskaya19(f,r,b):
    # Finished ochre brick and matching parapets in the street reference, with
    # the outside corner expressed by an offset vertical stack of glazing.
    n=10;t=2.94;H=32.32;c='d6ab57';light='dbb56a'
    ct_shell(f,b,H,c,'86473a',6,.72)
    runs={
      # normalized position and width in metres
      0: ([(.376,1.51)], []), 1: ([(.46,1.36)],[]),
      2: ([],[(.5,3.33)]),
      3: ([(.11,1.514),(.393,1.44),(.546,1.46),(.929,1.51)],[(.251,3.31),(.746,6.04)]),
      5: ([(.5,1.421)],[]),
      6: ([(.16,1.42),(.38,1.48)],[(.7,5.54)]),
      8: ([(.57,1.526),(.811,1.42)],[(.249,5.52)]),
      10: ([],[(.526,3.595)]),11:([(.738,1.59)],[]),
      12: ([(.345,1.285),(.478,1.513),(.926,1.32)],[(.167,3.148),(.707,5.58)]),
      13: ([(.443,1.38)],[]),
      14: ([(.228,1.41),(.404,1.12),(.819,1.57),(.949,1.45)],[(.081,3.23),(.617,5.845)]),
      15: ([],[]),
      17: ([(.172,1.43),(.26,1.92),(.571,1.426),(.866,1.461)],[(.067,3.303),(.408,6.265),(.69,3.235),(.788,3.041),(.942,2.965)])
    }
    for k,L in ct_edges(f,b):
        if k not in runs:continue
        slots,bays=runs[k]
        for z in (1.13,12.32,H-1.64):
            f.panel(L/2,-.016,z,L,.081,'b99050',6)
        for u,w in slots:
            x=L*u
            for j in range(n):
                if j==0 and ((k==3 and .3<u<.6) or (k==8 and u>.56)):continue
                z=1.351+j*t
                ct_window(f,r,x,z,w,1.542,trim=j<3,sill=j<6)
                if j and r.random()<.076:ct_ac(f,x+.111,z-.543)
            f.panel(x,-.03,.237,.759,.353,'574e43',7)
        for u,w in bays:
            ct_bay(f,r,L*u,w,n,t,[c,light,c,c],1.205 if k in (3,6,8,17) else 1.082,
                   'double' if w>4.5 else 'straight',glass_sides=k in (2,8,10,14,17),split=True)
        if k in [3,8]:
            X=L*(.47 if k==3 else .711)
            f.box(X,-.611,.069,3.36,1.25,3.12,light,6,27)
            ct_entry(f,X,0 if k==3 else 1,1.241)
            ct_roof(f,X,H,3.216,4.705,light,1.877)
        if k in [17,3,8,14,12]:
            ct_drain(f,.18,H)
        if k==15:ct_sign(f,L-1.816,84,2.69,w=1.59)
        if k in (0,11,15):
            for z in [H+.39,H+.722]:f.box(L*.5,.224,z,L,.043,.037,ct_iron)
            for q in range(int(L/2)+1):
                f.box(q*2,.224,H,.037,.037,.751,ct_iron)
    return f

def ct_home_entry(f,x,num,depth=0,wing=False):
    """The eight stepped threshold positions are shared with layout.py."""
    if isinstance(f,ct_CollisionBuilder):
        # Keep all contacts inside the surveyed 2.56 m landing. Resolve
        # its actual three nosings rather than one 495 mm obstruction.
        y=-depth
        for j in range(3):
            a=y-1.607+.2895*j
            f.rect(x,2.56-.076*j,a,a+.292 if j<2 else y+.04,.195+.15*j)
        for side in (-1,1):
            f.rect(x+side*1.14,.084,y-1.574,y-.309,1.394)
        f.rect(x,1.62,y-.254,y+.04,2.74)
        return
    if not wing:
        ct_entry(f,x,num,depth)
        return
    # Keep the exact stair and door dimensions. Here the landing sits
    # under a broad concrete slab, without the standard awning braces.
    door=Form()
    ct_entry(door,x,num)
    tone=('876551','a26647','965534','885d49','8c553a','af542c')[num]
    for face,colour,mat in zip(door.faces,door.colors,door.tags):
        points=[door.verts[i] for i in face]
        code=bytes(colour).hex()
        if code=='475354':colour=tone
        if code==ct_iron and min(p[2] for p in points)>2:continue
        if min(p[2] for p in points)>2.84:continue
        f.face(points,colour,mat,[door.uv[i] for i in face])
    # Projecting slab and deep precast brow, with pale piers at the wall.
    left=x-4.208
    right=x+1.693
    c=(left+right)*.5
    span=right-left
    f.box(c,-.777,3.092,span,1.744,.247,'c5c3ba',5)
    f.box(c,-1.643,3.151,span+.054,.147,.264,'9a9991',5,59)
    f.box(c,-.838,3.41,span+.096,1.824,.068,'807f79',19,31)
    for u in (left+.17,right-.138):
        f.box(u,-.113,-.231,.311,.249,3.347,'d7d4c7',5,27)
        f.box(u,-.137,-.227,.319,.258,.648,'706761',5,27)
        # Triangular precast haunches bear against the slab.
        sides=[]
        for side in (-1,1):
            q=u+side*.155
            pts=[(q,-.226,2.608),(q,-.226,3.099),(q,-1.051,3.099)]
            sides.append(pts)
            f.face(pts[::side],'b9b7b0',5,[(y,z) for _,y,z in pts[::side]])
        a,e=sides
        f.face([a[0],e[0],e[2],a[2]],'968f83',5,[(0,0),(.31,0),(.31,.96),(0,.96)])
    f.box(x,-.034,2.711,1.597,.091,.314,'e5dfd3',5,59)
    f.box(x,-.168,2.997,.695,.339,.066,'86857c',19,59)


def ct_leskova21_lift(f,k,x,H,cream):
    # Three pale metal caps are visible against the darker membrane. The
    # first sits across the slab from the door, near the court-side wall.
    y,w,d,rise={
        3:(10.533,6.47,6.56,2.155),
        11:(4.891,6.13,6.293,2.155),
        15:(4.832,5.647,5.771,2.297),
    }[k]
    ct_roof(f,x,H,w,d,cream,rise,d*.5+.26-y)
    z=H+rise+.029
    a=w*.5+.118
    e=d*.5+.124
    centre=(x,y,z+.584)
    rim=[(x-a,y-e,z),(x+a,y-e,z),(x+a,y+e,z),(x-a,y+e,z)]
    for j,colour in enumerate(('a1a7a5','adb3af','949b98','a7ada8')):
        p=rim[j]; q=rim[(j+1)%4]
        f.face([p,q,centre],colour,19,[(p[0],p[1]),(q[0],q[1]),(x,y)])
        f.tube(p,centre,.039,'737874',19,5)

def ct_leskova21(f,r,b):
    # The street end, courtyard returns and exposed stair wells differ.
    n=17;t=2.954;H=n*t+2.496
    honey='dbb460';oxide='bc785e';cream='ded4bf'
    ct_shell(f,b,H,honey,'a5513f',6,.709,lower=(3.723,oxide))
    for k,L in ct_edges(f,b):
        if k in (0,7,10,11,18,3,5,6):
            if k==0:
                windows=[];bays=[(.495,8.746)]
            elif k==7:
                # Beside the November 2026 pickup centre, one wide opening
                # precedes the continuous cream frame of the first bay.
                windows=[.071,.378,.472,.749,.934]
                # The 2025 view down Ilyinsky Lane shows a second pale
                # strip and paired glazing beyond the curved projections.
                # Interpolate the obscured lower panels in the wall plane.
                for left,end,lights in ((.136*L,.261*L-3.08,1),
                                        (.512*L,.641*L-3.2905,1),
                                        (.779*L,.896*L,2)):
                    x=(end+left)*.5
                    width=(end-left)/lights
                    f.panel(x,-.032,.609,end-left,H-1.632,'e0ddd0',6)
                    for j in range(n):
                        z=.63+j*t
                        for side in range(lights):
                            ct_window(f,r,left+(side+.5)*width,z+1.01,width-.186,1.741,
                                      trim=False,sill=False)
                        f.panel(x,-.045,z+.953,end-left,.038,'afa99d',19)
                ct_ac(f,L*.071+.315,6.611)
                bays=[(.261,6.16),(.641,6.581)]
            elif k==10:
                windows=[.115,.882];bays=[(.5,5.34)]
            elif k==11:
                # The gate photograph separates the wide open stack from
                # the bank of narrow white sashes at the inside corner.
                windows=[.092,.213,.686]
                bays=[(.446,6.731)]
                x=.872*L
                ct_bay(f,r,x,3.751,n,t,['e2ded3','dad6ca','e7e4d9'],.357,'straight',
                       first=1,glass_sides=True)
                ct_window(f,r,x,1.473,2.965,1.528)
                f.box(x,-.161,H-1.812,3.75,.353,1.864,cream,6,27)
                for j in range(1,n):
                    z=.63+j*t+1.02
                    for a in (-1,0,1):f.panel(x+a*.907,-.383,z,.047,t-1.144,'e0ded4')
            elif k==18:
                windows=[.09,.214,.568,.719];bays=[(.381,4.572),(.875,4.182)]
            elif k==3:
                windows=[.099,.427,.577,.9];bays=[(.255,3.96),(.744,4.11)]
            elif k==6:
                windows=[.153,.839];bays=[(.49,5.86)]
            else:
                windows=[.206,.766];bays=[]
            for j,(u,w) in enumerate(bays):
                x=u*L
                if k in [0,3,6,7,10]:
                    panels=([honey]+['b3b1a9','b9b7b0','b6b5af','b9b7b3','a6a69e']*4
                            if k==0 else [cream,'d7d2c6','d4cabb',cream,'c9c4b7'])
                    ct_bay(f,r,x,w,n,t,panels,1.685,'arc',first=0)
                else:
                    ct_bay(f,r,x,w,n,t,[cream,'e4d7bb','e1d2b9',cream],1.23,'arc',
                           first=1,glass_sides=True,openings=(2,3,5,6,9,10,13,14,16))
                    ct_window(f,r,L*.375 if k==11 else x,1.48,1.84)
                f.box(x,-.41,H-1.79,w,.819,1.87,cream if k in (11,18) else honey,6,27)
            for u in windows:
                x=L*u
                if k==3 and .3<u<.5:
                    f.panel(x,-.017,3.727,2.822,H-4.735,cream,6)
                for j in range(n):
                    if k==3 and not j and .32<u<.65:continue
                    z=1.43+j*t
                    width=2.112 if k==7 and (u<.1 or u>.92) else (1.49 if j%5 or k!=7 else 1.417)
                    ct_window(f,r,x,z,width,1.46,trim=j<4,sill=j<5)
                    if j and r.random()<.075 and not (k==7 and u<.1 and j<7):ct_ac(f,x+.118,z-.582)
                f.panel(x,-.026,.286,.831,.272,'37372d',7)
            if k in (3,7,11,18):
                ct_drain(f,.236,H)
                for z in [3.665,H-1.43]:f.box(L/2,-.063,z,L,.167,.147,cream,5,27)
            if k in [3,11]:
                X=L*(.508 if k==3 else .568)
                f.box(X,-.38,.036,3.2,.791,3.15,oxide,6,27)
                ct_home_entry(f,X,0 if k==3 else 1,.78)
                ct_leskova21_lift(f,k,X,H,cream)
                ct_sign(f,X,17,3.19,.914)
        elif k in (13,15,16):
            if k in (13,15):
                if k==15:ct_leskova21_lift(f,k,L*.5,H,cream)
                for j in range(n):
                    ct_window(f,r,L*.5,1.352+j*t,1.37,1.49,trim=j<4,sill=j<5)
                    for side in [-1,1]:
                        ct_window(f,r,L*.5+side*2.19,1.37+j*t,1.132,1.4,trim=j<3,sill=j<3)
            else:ct_bay(f,r,L*.5,4.5,n,t,[cream,'d9d5c8'],1.2,'straight',first=1)
        elif k==2:
            # Bare yellow brick return, visible beyond the glazed end.
            f.box(L*.5,-.019,3.701,L,.048,.043,'d4ac65',6,27)
        elif L>2.88:
            if k!=1:f.panel(L*.5,-.013,3.725,L,H-3.914,cream,6)
            for j in range(n):
                ct_window(f,r,L*.5,1.49+j*t,1.282,1.444,trim=j<3,sill=j<4)
    return f

def ct_lane_roof(f,L,D,H):
    """21, Ilyinsky Lane. Standing-seam hip and six banks of brick flues."""
    if isinstance(f,ct_CollisionBuilder):return
    z=H+.318
    ridge=H+4.214
    a=(-.442,-.442,z)
    b=(L+.442,-.442,z)
    d=(L+.442,D+.442,z)
    e=(-.442,D+.442,z)
    u=(L*.5-3.39,D*.5,ridge)
    v=(L*.5+3.39,D*.5,ridge)
    for face,col in [([a,b,v,u],'746967'),([b,d,v],'756964'),([d,e,u,v],'695e5d'),([e,a,u],'7d726d')]:
        f.face(face,col,19)
    for start,end in [(a,u),(b,v),(e,u),(d,v),(u,v)]:
        f.tube(start,end,.068,'897871',19,6)
    # Long folded sheets terminate exactly at the hip or ridge.
    for j in range(1,23):
        x=L*j/23
        reach=min(1,(min(x,L-x)+.442)/(L*.5-2.948))
        for s in [-1,1]:
            y=D*.5+s*(D*.5+.442)
            f.tube((x,y,z),(x,y-s*(D*.5+.442)*reach,z+reach*(ridge-z)),.014,'8b807b',19,4)
    # The two end stacks are narrow in end view. The four others are
    # broadside in that view, and stand either side of the two gables.
    for s in (-1,1):
        x=L*.5+s*2.936
        for a,b,w,d,h in ((x-1.113,1.924,.734,2.047,4.593),(x,D-2.361,.734,2.047,4.593),
                           (L*.5+s*(L*.5-1.09),D*.5,1.774,.718,4.822)):
            f.box(a,b,H+.229,w,d,h-.229,'8d493e',6,31)
            f.box(a,b,H+h-.055,w+.095,d+.095,.126,'7b473f',6,31)
            for m in (-1,0,1):
                X=a+m*w*.29 if w>d else a
                Y=b+m*d*.29 if d>w else b
                f.tube((X,Y,H+h+.05),(X,Y,H+h+.355),.122,'827568',19,7,caps=True)
                f.tube((X,Y,H+h+.351),(X,Y,H+h+.368),.096,'38312e',0,7,caps=True)


def ct_lane_loggia(f,r,x,side,half,leaves,H):
    """Floor-to-ceiling bronze grids, with two lights around the outside corner."""
    step=2.987
    width=6.731-half
    pitch=width/leaves
    x+=side*(half+width*.5)
    if isinstance(f,ct_CollisionBuilder):
        f.rect(x,width,-1.137,.018,f.roof_id)
        return
    f.box(x,-.535,-.718,width,1.129,1.469,'625247',6,27)
    f.box(x,-.55,.677,width+.039,1.172,.091,'827265',19,27)
    f.box(x,-.55,.768,width,1.131,H-.77,'3f3735',19,27)
    edge=x+side*width*.5
    for j in range(leaves+1):
        f.box(x+pitch*(j-leaves*.5),-1.117,.704,.066,.117,H-.582,'4a3935',19,27)
    for i in (0,1):
        f.box(edge,-.047-.532*i,.699,.102,.061,H-.553,'473b38',19,27)
    upper=('55626b','585863','6c706d','637585','635f62','776f69','525864')
    for j in range(7):
        z=.748+step*j
        for dz,h in ((-.034,.099),(.942,.064)):
            f.box(x,-1.124,z+dz,width+.039,.084,h,'4e3b35',19,27)
            f.box(edge,-.569,z+dz,.082,1.141,h,'514039',19,27)
        sky=r.choice(upper)
        for i in range(leaves):
            u=x+pitch*(i-(leaves-1)*.5)
            pale=(leaves==5 and (side,j,i) in ((-1,2,4),(-1,4,0),(-1,4,1),(-1,4,2),(1,1,2),(1,3,0),(1,5,4)))
            c='a1a5a0' if pale else sky if r.random()<.43 else r.choice(upper)
            f.panel(u,-1.137,z+.048,pitch-.048,.924,r.choice(('514c50','4a5056','48494f','605957')),14)
            f.panel(u,-1.137,z+.978,pitch-.048,1.982,c,14)
        for i in (0,1):
            a=(edge+side*.016,-.042-.536*i)
            v=(a[0],a[1]-.528)
            start,end=(a,v) if side<0 else (v,a)
            ct_wall_face(f,start,end,z+.048,.924,'504e4e',14)
            ct_wall_face(f,start,end,z+.978,1.982,sky,14)
    f.box(x,-.553,21.627,width+.042,1.205,.132,'53413a',19,27)
    f.box(x,-.55,21.74,width,1.131,H-21.529,'876959',6,27)


def ct_lane_gable(f,x,half,H,color,front,D):
    """Close the projecting upper stair and the broader, paired rear bay."""
    z=H+.318
    rise=1.767 if front else 1.981
    y=-1.329
    over=half+.138
    A=z+rise
    f.face([(x-half,y,z),(x+half,y,z),(x,y,A-.064)],color,6,
           [(0,z),(2*half,z),(half,A-.064)])
    for s in (-1,1):
        # The valley runs up to the point where the small ridge meets the hip.
        q=x+s*over
        p=(x,-1.722,A)
        e=(q,-1.722,z)
        R=(x,-.442+(D*.5+.442)*rise/3.896,A)
        roof=[p,e,(q,-.442,z),R]
        f.face(roof if s>0 else roof[::-1],'776b63',19)
        # Sloped edge fascia and a soffit close the underside in porch views.
        f.face([e,p,(x,-1.722,A-.171),(q,-1.722,z-.171)][::s],'dbd1c1',19)
        f.face([(q,-1.722,z-.171),(x,-1.722,A-.171),(x,y,A-.171),(q,y,z-.171)][::s],
               '978878',19)
        for j in range(1,1+int(over/.61)):
            u=j*.61/over
            X=x+s*u*over
            h=z+rise*(1-u)
            f.tube((X,-1.714,h),(X,-.442+(D*.5+.442)*rise*(1-u)/3.896,h),.014,'8b807b',19,4)
        f.tube(e,p,.043,'e1d5c7',19,5)
        f.tube((q,-.442,z+.024),R,.047,'887a72',19,5)
    f.tube(p,R,.057,'796d67',19,6)


def ct_lane_cornice(f,L,H,half):
    # Return the rail at the corners. On projecting bays it steps out to
    # the advanced cornice, leaving the central gable clear of railings.
    if isinstance(f,ct_CollisionBuilder):return
    mid=L*.5
    def rail(x1,x2,y):
        n=max(1,round((x2-x1)/1.57))
        for u in (H+.641,H+1.089):
            f.box((x1+x2)*.5,y,u,x2-x1,.033,.034,'4f4843',19)
        for j in range(n+1):
            f.box(x1+(x2-x1)*j/n,y,H+.285,.035,.035,.828,'514b47',19)
    if not half:
        f.box(mid,-.212,H+.091,L,.461,.224,'c8bca5',5)
        rail(-.298,L+.298,-.295)
        return
    for s in (-1,1):
        def run(a,v,y):
            x=mid+s*(a+v)*.5
            f.box(x,(.013+y)*.5,H+.091,v-a,.013-y,.224,'d5c9b2',5)
            f.box(x,y*.5,H+.311,v-a,-y,.028,'796c60',19)
        run(6.947,mid+.442,-.442)
        run(half+.069,6.947,-1.582)
        rail(*sorted((mid+s*(mid+.298),mid+s*6.787)),-.295)
        rail(*sorted((mid+s*6.787,mid+s*(half+.334))),-1.359)
        for u in (H+.641,H+1.089):
            f.box(mid+s*6.787,-.827,u,.034,1.066,.034,'4f4843',19)


def ct_ilyinsky21(f,r,b):
    """Seven visible storeys, one entrance on edge 1. The west face is different."""
    t=2.987
    H=7*t+1.283
    D=ct_math.dist(b['outline'][0],b['outline'][1])
    beige='d2af76'
    brown='82604b'
    f.frame()
    f.roof(b['outline'],H,'605e5b')
    for k,L in ct_edges(f,b):
        mid=L*.5
        front=k==1
        half=2.227 if front else 3.596 if k==3 else 0.
        f.panel(mid,0,-1.15,L,H+1.458,beige,6)
        f.panel(mid,-.013,-1.25,L,2.034,'615648',5)
        f.box(mid,-.017,.753,L,.084,.084,'918679',19,27)
        ct_lane_cornice(f,L,H,half)
        for z in (.869,1.335,1.801,2.267,2.733,3.199,3.665):
            runs=[(0,L)]
            if half:
                runs=[(0,mid-6.696),(mid+6.696,L)]
                if z<2.88 and z+.249>1.39:
                    runs=[(0,mid-9.042),(mid-7.478,mid-6.696),(mid+6.696,mid+7.478),(mid+9.042,L)]
            for a,v in runs:f.box((a+v)*.5,-.006,z,v-a,.043,.249,'83644f',6,11)
        f.box(mid,-.009,H-.818,L,.044,.152,'82624e',6,11)
        if not half:
            ct_drain(f,L-.21,H)
            continue
        for side in (-1,1):
            ct_lane_loggia(f,r,mid,side,half,5 if front else 3,H)
            for j in range(7):
                ct_window(f,r,mid+side*8.26,1.48+t*j,1.446,1.392,trim=False,sill=False)
        if front:
            ct_lane_roof(f,L,D,H)
            # A narrow buff stair panel with taller glazing just below the gable.
            if isinstance(f,ct_CollisionBuilder):
                f.rect(mid,2*half,-1.329,0,f.roof_id)
                ct_entry(f,mid,0,1.329)
                continue
            f.box(mid,-.6645,-.87,2*half,1.329,4.125,brown,6,27)
            for side in (-1,1):
                f.box(mid+side*(half+.987)*.5,-.6645,3.255,half-.987,1.329,H-2.937,brown,6,27)
            f.box(mid,-.601,3.255,1.974,1.202,H-2.937,beige,6,27)
            for j in range(6):
                ct_window(f,r,mid,3.584+t*j,1.548,2.647 if j==5 else 1.274,1.202,trim=False,sill=False)
            ct_window(f,r,mid,21.696,1.483,.743,1.202,trim=False,sill=False)
            ct_entry(f,mid,0,1.329)
            # Re-seat the existing plate on the brick, clear of the glazed return.
            f.box(mid+1.633,-1.353,1.703,1.04,.052,.282,'90918c',19,31)
            f.panel(mid+1.633,-1.383,1.714,1.016,.26,ct_white,11,85)
            for side in (-1,1):
                roof=[(mid,-3.31,3.519),(mid+side*1.723,-3.31,3.016),
                      (mid+side*1.723,-1.294,3.016),(mid,-1.294,3.519)]
                f.face(roof[::side],'59524a',19)
                f.tube(roof[0],roof[1],.058,'ded6c5',19,6)
            f.face([(mid-1.692,-3.277,3.014),(mid-1.692,-2.993,3.014),
                    (mid+1.692,-2.993,3.014),(mid+1.692,-3.277,3.014)],'70635a',19)
            f.face([(mid-1.699,-3.274,3.014),(mid+1.699,-3.274,3.014),
                    (mid,-3.274,3.501)],'70533f',6,[(0,0),(3.398,0),(1.699,.487)])
        else:
            # Two real stacks of paired windows and two small attic openings.
            # The former duplicate porch and its six landing lights are absent.
            f.box(mid,-.6645,-.921,half*2,1.329,H+1.239,'916c51',6,27)
            for side in (-1,1):
                u=mid+side*1.632
                for j in range(7):
                    ct_window(f,r,u,1.48+t*j,1.217,1.392,1.329,trim=False,sill=False)
                ct_window(f,r,u,21.616,.614,.674,1.329,trim=False,sill=False)
            f.panel(mid,-1.343,-1.147,half*2,1.93,'615648',5)
            for z in (.866,1.332,1.798,2.264,2.73,3.196,3.662):
                runs=[(-half,half)] if not 1.23<z<2.9 else [(-half,-2.308),(-.956,.956),(2.308,half)]
                for a,v in runs:f.panel(mid+(a+v)*.5,-1.351,z,v-a,.209,'ceb186',6)
        ct_lane_gable(f,mid,half,H,brown if front else '916c51',front,D)
    return f


def ct_p44(f,r,b):
    """Leskova 23 has a short and a long stepped wing with recessed paired bays."""
    t=2.91;n=12;H=.67+t*n+1.914
    milk='d8d7cd';ochre='bfaa77';base='65594c'
    f.roof(b['outline'],H,'696764')
    half=len(b['outline'])//2-2
    count=2 if b['id']==95867575 else 0
    for k,L in ct_edges(f,b):
        gable=k in (0,half)
        avenue=0<k<half
        width=L/max(1,round(L/3.06))
        # Scale panel UVs to the actual end-to-end length of the run.
        f.face([(0,0,-.19),(L,0,-.19),(L,0,H),(0,0,H)],milk,23,
            [(0,-.29),(3.07*L/width,-.29),(3.07*L/width,H-.1),(0,H-.1)])
        f.box(L*.5,-.032,-1.108,L,.097,2.205,base,5,27)
        f.panel(L*.5,-.021,H-1.982,L,1.983,'c7c4b5' if gable else ochre,5)
        f.box(L*.5,.042,H-.062,L+.044,.22,.258,'777568',19,31)
        if gable:
            for s in (.108,L-.108):f.box(s,-.061,1.082,.162,.11,H-1.42,'c4c1b6',5,27)
            if k==half:ct_sign(f,L-1.71,16)
            continue
        if L<2.45:continue
        if avenue and L<7.219:
            # The re-entrant joints are spanned by two independent enclosed loggias.
            for s in [.25,.75]:
                ct_bay(f,r,L*s,L*.495,n,t,[milk,'c0b7a5','d9d6cb','c9c7ba','e0dad1'],1.69,'straight',first=1,base=.666,
                    openings=(r.randrange(4,10),),metal=True)
                ct_window(f,r,L*s,1.561,1.759)
            continue
        if avenue:
            # The window pitch and balcony widths follow the 3 m structural grid.
            w=L/round(L/3.12); nb=round(L/w)
            balconies=[0,nb-1] if nb>4 else []
            for j in range(nb):
                x=(j+.5)*w
                if j in balconies:
                    cols=[r.choice([milk,'d4d0c9','c8bca6','dedbd5','e0d9cc','c5c1b4','a69d8e']) for _ in range(n)]
                    ct_bay(f,r,x,w*.991,n,t,cols,1.076,'straight',first=1,base=.67,glass_sides=True,openings=(r.randrange(3,9),) if r.random()<.54 else (),metal=True)
                    ct_window(f,r,x,1.474,1.53,trim=False)
                    continue
                central=abs(j-nb//2)==0
                for level in range(n):
                    z=.67+t*level
                    if central:f.panel(x,-.018,z+.044,w*.936,2.847,ochre,5)
                    ct_window(f,r,x,z+.793,1.421 if central or j%2 else 2.057,1.462,trim=level<3,sill=level<6)
                    if r.random()<.079 and level:ct_ac(f,x+.163,z+.085)
                f.panel(x,-.088,.338,.859,.353,'403e37',7)
            if k in [1,half-1]:ct_sign(f,L*.502,16,3.107)
        elif L>11.8:
            # A 2025 view along the rear drive shows flat panelled faces,
            # with stair glazing in a continuous ochre strip. The projecting
            # banks of metal-clad loggias face the opposite street.
            ct_roof(f,L*.5,H,3.775,4.822,'bab4a7',1.816,-1.233)
            ct_home_entry(f,L*.5,count,wing=True)
            if count in (0,2):
                f.box(L*.5,-1.733,3.089,1.654,.103,.339,'878581',19,27)
                ct_sign(f,L*.5,16,3.026,1.799)
            count+=1
            # The projecting upper slab is carried by pale ground-floor
            # piers. Dark base vents finish either side of the entrance.
            for sign in (-1,1):
                x=L*(.5+sign*.411)
                f.panel(x,-.109,.359,.771,.277,'45483f',7)
                f.box(L*.5+sign*(L*.5-.14),-.043,1.082,.273,.139,H-2.996,'c9c5b8',5,27)
            z0=.67+t
            f.panel(L*.509,-.017,z0,3.508,H-z0-1.925,'bfaa77',5)
            f.box(L*.5,-.083,z0-.189,L+.061,.236,.217,'c7c5be',5,59)
            for j,(u,w) in enumerate(((.088,1.528),(.279,1.687),(.509,1.325),(.708,1.362),(.906,1.754))):
                x=L*u
                for level in range(n):
                    if not level and j==2:continue
                    z=.67+level*t
                    if j==2:
                        ct_window(f,r,x,z+.773,w,1.474,trim=level<4,sill=level<6)
                    else:
                        ct_window(f,r,x,z+.779,w,1.461,trim=level<3,sill=level<5)
            for level in range(1,n):
                z=.67+t*level
                f.panel(L*.509,-.019,z+.011,3.508,.044,'a69468',19)
                f.panel(L*.509,-.018,z+.137,3.457,.326,'c9b78b',5)
        else:
            nwin=max(1,round(L/3.327))
            for j in range(nwin):
                x=(j+.5)*L/nwin
                for level in range(n):
                    z=.67+level*t
                    ct_window(f,r,x,z+.797,2.023 if nwin>1 and j%2 else 1.471,1.488,trim=level<3,sill=level<5)
                    if level and r.random()<.09:ct_ac(f,x+.127,z+.105)
    return f

def ct_lebedevskaya24(f,r,b):
    n=5;t=2.848;H=n*t+1.097
    straw='c6ab78';sand='d3bd8f'
    ct_shell(f,b,H,straw,'aa4b36',6,.715)
    door=0
    for k,L in ct_edges(f,b):
        if k in [1,3,4,6]:
            north=k in [3,4]
            groups=round(L/18.27)
            span=L/groups
            for j in range(groups):
                x=(j+.5)*span
                if north:
                    ct_entry(f,x,door)
                    ct_roof(f,x,H,2.28,2.61,'afa084',.977)
                    for level in range(1,n):
                        ct_window(f,r,x,.95+level*t,1.278,1.441)
                    for s in (-1,1):
                        bx=x+s*span*.328
                        ct_bay(f,r,bx,span*.269,n,t,[sand,'baa781','debfa1','d3c2a4'],1.182,'straight',first=1,
                               base=.71,openings=[2] if j%2 else (),glass_sides=True,metal=True)
                        ct_window(f,r,bx,1.419,1.887,1.424)
                        for level in range(n):
                            ct_window(f,r,x+s*span*.143,1.412+level*t,1.295,1.423)
                    door+=1
                else:
                    # Long banks of glass over cream precast panels. Each panel
                    # has a thin painted perimeter and two shallow reliefs.
                    for s in (-1,1):
                        bx=x+s*span*.164
                        w=span*.317
                        ct_bay(f,r,bx,w,n,t,['d8be94','e8dcc3','d1ab80','d5b789'],1.282,'double',base=.708,metal=True)
                        for level in range(n):
                            z=.71+t*level
                            for h in [.086,.839]:
                                f.panel(bx,-1.298,z+h,w-.054,.056,'985339')
                            for u in [-1,1]:
                                px=bx+u*w*.25
                                f.panel(px,-1.309,z+.342,w*.251,.259,'ac7b58')
                                f.panel(px,-1.324,z+.379,w*.231,.186,'d8c49c')
                            if level and r.random()<.078:ct_ac(f,x+s*span*.365,z+.035)
                    for s in (-1,1):
                        for level in range(n):
                            ct_window(f,r,x+s*span*.407,1.463+level*t,1.599,1.434)
                ct_drain(f,x-span*.483,H)
            if k==6:ct_sign(f,L-1.483,86,3.048)
        elif L>9:
            if k==5:ct_school_detail(f,ct_architecture('schools')['_gable24'],L)
            else:ct_sign(f,1.357,86)
            f.panel(L*.5,-.021,H-.88,L,.633,sand,6)
            ct_drain(f,.285,H)
    return f

def ct_iron_stair(f,L,h):
    """Outdoor kindergarten fire escape, one flight with steel handrails."""
    x=L-.453;y=-.823
    run=5.09
    if isinstance(f,ct_CollisionBuilder):
        for j in range(3):
            f.rect(x-run*(j+.5)/3,run/3,y-.585,y+.585,round((j+1)*h/3+.124,3))
        f.rect(x-run-.621,1.355,-1.654,-.04,h+.115)
        return
    for k in range(21):
        p=k/20
        f.box(x-p*run,y,.067+p*h,.282,1.17,.057,'3b7a8d',19)
        if k%2==0:
            for v in (-1,1):f.box(x-p*run,y+v*.571,.082+p*h,.034,.041,.926,'39718b')
    for v in (-1,1):
        for z,s in [(.05,.068),(.518,.019),(1.012,.029)]:
            f.tube((x,y+v*.571,z),(x-run,y+v*.571,z+h),s,'3b7e92',19,6)
    f.box(x-run-.621,y-.025,h,1.355,1.611,.115,'417f91',19)
    for off in (-1.18,.04):f.box(x-run+off,-1.475,.006,.073,.083,h+.967,'3c7d8c',19)

def ct_nursery(f,r,b):
    hoods=ct_architecture('schools')['_classroom_roofs']
    c='9ab9c1';ivory='dad7c9';H=7.76
    ct_shell(f,b,H,c,'75675d',5,.664)
    for k,L in ct_edges(f,b):
        if L<2:continue
        n=max(1,round(L/3.45));w=L/n
        for z in [.62,3.783,6.934,7.649]:
            f.box(L*.5,-.083,z,L,.193,.166,ivory,5,27)
        for j in range(n+1):
            f.box(w*j,-.059,.555,.227,.204,7.186,ivory,5,27)
        for j in range(n):
            x=w*(j+.5)
            for lev in range(2):
                z=1.352+lev*3.168
                if not lev and k in (0,6,12,14,20) and j==n//2:
                    ct_entry(f,x,0)
                    if k==12:ct_sign(f,x,93,2.88,1.714,2.61)
                    continue
                f.panel(x,-.042,z-.232,w-.259,2.34,ivory,5)
                ct_window(f,r,x,z,w-.57,1.893,.072,r.randrange(32,64),trim=False)
                if (j+k+lev)%4==1 or k in (7,13):
                    f.panel(x,-.147,z+.062,w-.785,1.784,'83a7b8' if k%2 else 'a7bcca')
                f.panel(x,-.172,z+1.334,w-.597,.06,ivory)
                for u in [-1,1]:f.panel(x+u*w*.128,-.166,z,.057,1.918,ivory)
            f.panel(x,-.044,7.144,w-.346,.398,'779aa8')
        if k in (6,14,20):ct_iron_stair(f,L,3.82)
        if k in (6,12,20):
            ct_drain(f,.181,H,.218)
            if k==6:ct_sign(f,2.665,87,3.294,.26,2.03)
        if k in (0,6,12,20):ct_school_detail(f,hoods,k,L,H)
    return f

def ct_utility(f,r,b):
    # Carry the same low profiles and lettering into the browser. Resolve
    # the architecture helpers in Blender, without changing the GIS import.
    if isinstance(f,ct_CollisionBuilder):return f
    import sys
    from pathlib import Path
    detail,height={95867666:('_yard',3.032),95867617:('_workshop',4.14),
                   95867592:('_transformer',4.14)}[b['id']]
    f.frame()
    f.roof(b['outline'],height,'795d52' if b['id']==95867617 else '605e5b')
    f.openings=[]
    sys.path.insert(0,str(Path(__file__).resolve().parent/'architecture'))
    try:ct_school_detail(f,ct_architecture('schools')[detail],b,height)
    finally:sys.path.pop(0)
    return f

def ct_school(f,r,b):
    # The rectangular teaching block encloses an open-air court. The west
    # gymnasium has a slightly shorter roof and joins at the inner wall.
    p=b['outline']
    start=min(range(len(p)),key=lambda k:ct_math.dist(p[k],(394.379,201.469)))
    p=p[start:]+p[:start]
    hole=b.get('holes') or [[[403.18,169.561],[403.251,192.381],[424.855,192.314],[424.783,169.494]]]
    h=hole[0]
    h=[min(h,key=lambda u:ct_math.dist(u,q)) for q in p[4:8]]
    H=11.183
    for s in range(4):
        a,c=p[4+s],p[4+(s+1)%4]
        u,v=h[s],h[(s+1)%4]
        f.face([(*a,H),(*c,H),(*v,H),(*u,H)],'5a5e5f',5)
    f.roof(p[:4],H-.76,'5f6060')
    f.face([(*p[0],H-.76),(*p[3],H-.76),(*p[3],H),(*p[0],H)],'afb2af',6)
    shell={'outline':p}
    whitebrick='c6c9c1';red='9d553d'
    for k,L in ct_edges(f,shell):
        ztop=H-.754 if k<3 else H
        front=k==4
        f.panel(L/2,0,3.55 if front else -.8,L,ztop-(3.55 if front else -.8),whitebrick,6)
        f.box(L*.5,.056,ztop-.036,L+.071,.273,.21,'7a7a73',19,31)
        if L<3:continue
        n=6 if front else max(1,round(L/6.51))
        w=(L-1.69)/n
        if front:
            f.panel(L/2,2.023,-.74,L,4.297,'a7a89d',6)
            f.box(L/2,1.015,3.489,L,2.166,.147,'b4b4ad',5)
            f.box(L/2,.755,.019,L,2.71,.439,'ac9b90',5)
            for x in [.355,L-.357]:f.box(x,1.034,-.62,.72,2.052,4.128,whitebrick,6)
            if isinstance(f,ct_CollisionBuilder):f.rect(L/2,7.821,-2.606,-.535,.499)
            for j in range(4):f.box(L/2,-1.57+.171*j,.016+.116*j,7.821,2.071-.317*j,.135,'93958e',5,31)
            f.box(L/2,1.876,.476,5.473,.394,2.91,'394343')
            for j in range(4):
                x=L*.5+(j-1.5)*1.268
                f.panel(x,1.662,.633,1.134,2.242,'394952',14)
                f.panel(x,1.622,2.974,1.136,.364,'abb3b2',14)
                f.box(x+.412,1.61,1.298,.042,.138,.523,'ccc9bc')
            ct_sign(f,L*.5+3.192,92,3.768,.114,3.314)
            for side in [-1,1]:
                f.box(L*.5+side*14.958,-.812,.021,9.66,.622,.817,'995644',6)
                f.box(L*.5+side*14.958,-.812,.823,9.769,.767,.109,'aba299',5)
            f.tube((L*.5+2.515,1.266,H-.1),(L*.5+2.515,1.266,H+3.678),.045,ct_zinc,19,7)
            for j,c in enumerate(['a64a45','395396','e4e3d9']):
                f.panel(L*.5+3.33,1.265,H+2.423+.353*j,1.632,.355,c)
        else:f.panel(L/2,-.021,-.576,L,1.335,'a08d82',5)
        if k in (0,2):continue
        for j in range(n+1):
            x=.845+w*j
            f.box(x,-.097,-.532,.745,.44,ztop+.654,red,6,31)
            f.box(x,-.098,ztop+.105,.858,.541,.112,ct_zinc,19,31)
            if front:f.panel(x,-.332,.04,.749,1.49,'ae7764',6)
        for j in range(n):
            x=.845+w*(j+.5)
            for z,ht in [(1.55,1.48),(4.74,1.426),(7.643,1.865)]:
                if front and z==1.55 and j in (2,3):continue
                if k==1 and z<4:continue
                d=2.012 if front and z==1.55 else -.182
                f.panel(x,d+.026,z-.237,w-.718,ht+.534,'989997',5)
                for s in [-1,1]:
                    X=x+s*w*.226
                    f.panel(X,d,z,w*.394,ht,ct_white,12,r.randrange(32,64))
                    f.panel(X,d-.017,z+ht*.705,w*.397,.061,'d6d7d5')
                    f.box(X,d-.019,z-.06,w*.401,.193,.062,'bdbbb3',19,59)
        if front or k in [1,6]:
            f.box(L*.782,3.21,ztop,2.243,2.351,1.492,'a3a197',5)
            f.box(L*.782,3.21,ztop+1.415,2.516,2.482,.163,'666a65',19)
    for k,L in ct_edges(f,{'outline':h[::-1]}):
        f.panel(L/2,0,-.71,L,H+.71,'beae9b',6)
        f.box(L*.5,.012,H-.098,L,.182,.259,'7a7a72',19,31)
        for j in range(6):
            x=L*(j+.5)/6
            for z in (1.447,4.74,7.763):ct_window(f,r,x,z,2.288,1.826,trim=False,sill=False)
    return f

def ct_trim_window(f,r,x,z,w,h,c,damaged=False):
    # Timber casings, carved lintel, projecting sill and old six-light sash.
    f.panel(x,-.053,z,w,h,ct_white,12,r.randrange(32))
    f.panel(x,-.063,z+h*.681,w,.046,c)
    for s in [-1,1]:
        f.box(x+s*(w*.5+.045),-.089,z-.157,.113,.123,h+.297,c,19,59)
        f.box(x+s*(w*.5+.028),-.118,z+h+.175,.077,.125,.169,c,19,59)
    f.box(x,-.093,z-.029,w+.329,.213,.072,c,19,59)
    f.box(x,-.103,z+h+.012,w+.331,.154,.119,c,19,59)
    f.face([(x-w*.76,-.174,z+h+.124),(x+w*.76,-.174,z+h+.124),(x,-.174,z+h+.242)],c)
    if damaged:
        for a in [-1,1]:
            t=h*r.uniform(.275,.424)
            f.tube((x-w*.6,-.199,z+h*.5-a*t),(x+w*.6,-.201,z+h*.5+a*t),.061,'6b6358',0,4)

def ct_cottage(f,r,b):
    """Three timber houses on Ilyinsky Lane. Their gables follow the short sides."""
    ident=b['id']
    front,H,rise,wall,trim,sheet={
        95867605:(2,3.15,1.971,'476e60','bcd2c8','737a7e'),
        95867659:(1,3.19,1.866,'555750','b9b7a1','726f69'),
        95867669:(0,2.92,1.533,'74695b','978f80','696765')
    }[ident]
    derelict=ident==95867669
    p=b['outline']
    span=ct_math.dist(p[front],p[(front+1)%4])
    run=ct_math.dist(p[front],p[(front+3)%4])
    for k,L in ct_edges(f,b):
        gable=k%2==front%2
        f.panel(L*.5,0,-.39,L,H+.414,wall,5)
        f.panel(L*.5,-.022,-.73,L,1.119,'746c60',6)
        for j in range(14):
            z=.41+j*(H-.42)/14
            f.panel(L*.5,-.016,z,L,.018,'34332d')
        for x in [.054,L-.054]:f.box(x,-.041,.358,.108,.125,H-.32,'85847a',19,27)
        if gable:
            f.face([(0,0,H),(L,0,H),(L*.5,0,H+rise)],wall,7,[(0,H),(L,H),(L*.5,H+rise)])
            f.box(L*.5,-.066,H-.02,L+.177,.206,.129,trim,0,59)
            for s in [-1,1]:
                f.tube((L*.5,-.379,H+rise),(L*.5+s*(L*.5+.346),-.379,H-rise*.692/L),.097,trim,19,4)
            if k==front:
                width=.779 if not derelict else .654
                ct_trim_window(f,r,L*.5,H+.295,.577,.694,trim,derelict)
                for u in [.228,.5,.772]:ct_trim_window(f,r,L*u,1.109,width,1.238,trim,derelict and u!=.5)
            else:
                for u in [.336,.664]:ct_trim_window(f,r,u*L,1.123,.85,1.151,trim)
        else:
            porch=k==(front-1)%4
            for j in range(3):
                if j==1 and porch:continue
                u=[.188,.402,.752][j]
                ct_trim_window(f,r,L*u,1.111,.826 if not j else .979,1.231,trim,derelict and not j)
            if porch:
                x=L*.428
                f.box(x,-.197,.018,2.626,.403,2.519,wall,7,27)
                f.box(x,-.447,.127,.955,.135,2.208,'524536',19,27)
                f.box(x+.343,-.593,.932,.078,.137,.335,'cbbf98',19)
                f.box(x,-.816,.011,1.432,.95,.174,'8d7e68',5,31)
                if isinstance(f,ct_CollisionBuilder):f.rect(x,1.432,-1.291,-.34,.185)
                for s in [-1,1]:f.box(x+s*1.283,-1.218,-.07,.117,.121,2.431,wall)
                f.face([(x-1.603,-1.498,2.311),(x+1.603,-1.498,2.311),
                        (x+1.603,.012,2.774),(x-1.603,.012,2.774)],sheet,7)
            f.box(L/2,-.328,H-.278,L+.784,.147,.141,'74726b',19)
        if k!=front:continue
        # Keep the roof in a single coordinate frame so both pitches meet.
        apex=(span*.5,H+rise+.042)
        for s in [-1,1]:
            end=(span*.5+s*(span*.5+.373),H+rise*(-.746/span)+.042)
            a,d=(apex,end) if s>0 else (end,apex)
            f.face([(a[0],-.385,a[1]),(d[0],-.385,d[1]),(d[0],run+.382,d[1]),(a[0],run+.382,a[1])],
                   sheet,7,[(0,0),(0,span*.5),(run+.767,span*.5),(run+.767,0)])
            for j in range(1,8):
                y=j*run/8
                f.tube((a[0],y,a[1]),(d[0],y,d[1]),.022,'96928a',19,5)
        f.box(span*.5,run*.5,H+rise, .174,run+.84,.113,'5e5c53',19)
        if not derelict:
            x=span*.282;y=run*.722
            f.box(x,y,H+.427,.551,.433,rise-.061,'955845',6,31)
            f.box(x,y,H+rise+.338,.627,.52,.111,'814d38',6,31)
            f.box(x,y,H+rise+.451,.372,.249,.012,'473f38')
    return f

def ct_lane25(f,r,b):
    """Reuse the measured openings, signs and service wall in both builds."""
    if isinstance(f,ct_CollisionBuilder):return f
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parent/'architecture'))
    try:
        return ct_architecture('pickup')['browser_mesh'](f,b)
    finally:
        sys.path.pop(0)


def ct_pavilion(f,r,b):
    """Frunze 53 forecourt. Enamel siding, narrow shutter boxes and low frontage."""
    ident=b['id']
    store=ident==938592047
    low=ident==938592049
    H=3.972 if store else (1.136 if low else 2.982)
    cocoa='493438' if store else ('52695c' if low else '493d38')
    ivory='e0cb96' if store else ('969e90' if low else 'e0bf70')
    rim=.934 if store else (.127 if low else .466)
    sill=.946 if store else (.115 if low else .659)
    f.roof(b['outline'],H-.007,'777574')
    for k,L in ct_edges(f,b):
        m=L*.5
        f.panel(m,0,-.62,L,H+.62,ivory,7)
        f.panel(m,-.011,-.68,L,sill+.68,cocoa,7)
        for x in [.061,L-.061]:f.box(x,-.026,-.147,.123,.08,H+.166,cocoa,19,27)
        f.box(m,-.104,H-rim,L+(.511 if not k%2 else -.098),.301,rim,cocoa,7)
        f.box(m,-.111,H-.029,L+(.578 if not k%2 else -.138),.356,.071,'7c7063',19,31)
        if low:
            for x in [m-1,m,m+1]:f.box(x,-.048,.038,.05,.083,.991,cocoa,19,27)
            continue
        if k==2:
            f.box(m,-.067,.039,1.044,.14,2.253,cocoa,7,27)
            f.box(m+.33,-.178,1.036,.135,.148,.075,'a6998b')
            if store:ct_ac(f,m+1.011,2.138)
            continue
        if k!=0:continue
        if not store:
            f.box(m,-.08,.116,.129,.16,2.424,cocoa,7,27)
            for x in [m*.51,m*1.49]:
                f.box(x,-.042,sill-.054,m-.189,.116,1.641,'d5b879',7,27)
                f.box(x,-.137,sill-.044,m-.162,.162,.072,'7e694b',19)
            continue
        f.panel(m,-.267,H-.739,3.759,.524,ct_white,11,94)
        for s in [-1,1]:
            x=m+s*1.743
            f.box(x,-.066,.954,1.46,.148,1.775,cocoa,19,27)
            f.panel(x,-.157,1.042,1.324,1.623,'534b49',14)
            for j in range(8):
                c=r.choice(['846f5f','735947','957a63','755f52','95785b'])
                f.panel(x+.151*(j-3.5),-.162,1.084,.159,1.561,c,14)
            f.box(x,-.184,.994,.083,.069,1.719,cocoa,19,27)
            f.box(x,-.132,2.617,1.627,.289,.223,'413937',19)
            for j in range(3):f.panel(x,-.211,2.493+.044*j,1.421,.042,'5b5249')
            f.box(x,-.363,.027,1.332,.664,.138,'736152',19,31)
            f.box(x,-.357,.159,1.19,.556,.019,'544434',5,31)
        f.box(m,-.119,.126,1.21,.249,2.276,cocoa,19,27)
        f.panel(m,-.251,.149,1.048,2.127,'675456',19)
        f.panel(m,-.273,1.174,.748,.977,'b33664',0)
        f.panel(m,-.284,1.264,.597,.081,'e9b6a4')
        for j in range(4):f.panel(m-.07,-.286,1.801+.052*j,.334,.015,'ebccc2')
        f.box(m+.423,-.322,.918,.049,.104,.319,'c3bba9',19)
        f.box(m,-.558,.016,1.461,.94,.142,'a07e72',5,31)
        if isinstance(f,ct_CollisionBuilder):
            f.rect(m,1.461,-1.028,-.088,.158)
            for s in [-1,1]:f.rect(m+s*1.743,1.332,-.695,-.031,.178)
        # Outer insulated door held back beside the narrow opening.
        f.box(m-1.089,-.305,.124,1.024,.107,2.222,'e9e1bf',19)
        f.box(m-1.455,-.392,1.008,.115,.099,.055,'938977',19)
        x=.609
        f.box(x,-.392,-.081,.432,.394,.669,'323f39',19)
        for v in (-1,1):f.tube((x+v*.232,-.334,.031),(x+v*.232,-.334,.736),.019,ct_iron,19,5)
        for j in range(8):
            def arc(u):return (x+.235*ct_math.cos(u),-.344,.735+.213*ct_math.sin(u))
            f.tube(arc(j*ct_math.pi/8),arc((j+1)*ct_math.pi/8),.019,ct_iron,19,5)
    return f


def ct_architecture(name):
    # tools/bake.py runs via exec from the project root. Resolve the
    # surveyed details without assuming tools is installed as a package.
    from pathlib import Path
    from runpy import run_path
    return run_path(str(Path(__file__).resolve().parent/'architecture'/(name+'.py')))

def ct_school_detail(f,draw,*args):
    # Use the same measured fittings in the browser source and Unity.
    # The browser has a smaller palette of sheet, masonry and metal layers.
    if isinstance(f,ct_CollisionBuilder):return
    first=len(f.tags)
    draw(f,f,*args)
    fallback={33:19,35:19,36:5,37:19,38:7,43:7}
    f.tags[first:]=[fallback.get(k,k) for k in f.tags[first:]]

def ct_grp68(f,r,b):
    if not isinstance(f,ct_CollisionBuilder):
        f.frame()
        f.roof(b['outline'],4.14,'666661')
        ct_school_detail(f,ct_architecture('schools')['_gas'],b,4.14)
    return f

def ct_leskova23a(f,r,b):
    model=ct_architecture('leskova23a')
    if isinstance(f,ct_CollisionBuilder):model['contacts'](f,b)
    else:model['build'](f,f,b)
    return f

ct_designs={
    109830384:ct_grp68,
    432077750:ct_leskova23a,
    95867605:ct_cottage,
    95867659:ct_cottage,
    95867669:ct_cottage,
    95867627:ct_lane25,
    938592047:ct_pavilion,
    938592048:ct_pavilion,
    938592049:ct_pavilion,
    95867655:ct_frunze49,
    95867646:ct_pair,
    95867668:ct_frunze51c,
    94511642:ct_pair,
    103101946:ct_ilyinskaya19,
    95867575:ct_p44,
    95867597:ct_p44,
    169317900:ct_leskova21,
    109972592:ct_ilyinsky21,
    95867673:ct_lebedevskaya24,
    95867595:ct_nursery,
    95867666:ct_utility,
    95867617:ct_utility,
    95867592:ct_utility,
    46769507:ct_school
}
def courtyard_building(data):
    """Return one site-specific Blender mesh, or defer to the next designer."""
    make=ct_designs.get(data['id'])
    if make is None:return None
    return make(Form(),ct_random.Random(data['id']),data)

