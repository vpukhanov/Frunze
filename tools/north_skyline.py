"""Leskova skyline and Volga Park. Executed in the model.py namespace.
The street photographs and estimated details are recorded in north_references.md.
Meshes stay light enough for long views across the district from the jetpack.
"""

ns_shell='dedcd2'
ns_mist='c2c3bf'
ns_lime='b3c536'
ns_leaf='95b421'
ns_coral='df452d'
ns_amber='eab62e'
ns_tangerine='e38341'
ns_slate='535b61'
ns_frame='31383b'
ns_zinc='949593'
ns_apron='73777a'

# Building type, primary elevation (outline edge), window columns, roof cores,
# vertical colour fields on that elevation, and the two short return colours.
ns_volga={
    837349633:('slab',1,22,3,[(10,ns_lime),(22,'d7d5cb')],ns_mist,ns_shell),
    837349634:('tower',2,9,1,[(9,'ded8cb')],ns_amber,ns_amber),
    837349635:('slab',0,30,3,[(10,ns_coral),(21,'c85336'),(30,'e49353')],ns_shell,ns_shell),
    920041903:('tower',1,9,1,[(9,'dcdcd4')],ns_leaf,ns_leaf),
    923991749:('slab',0,33,3,[(11,ns_shell),(22,'e44026'),(33,'d9d8ce')],ns_shell,ns_mist),
    923991750:('slab',1,30,3,[(10,'d1d1ca'),(20,'dad9d0'),(30,'b3b6b5')],ns_mist,ns_shell),
    1068438538:('slab',3,30,3,[(8,ns_shell),(23,'e8bd24'),(30,'e1decf')],ns_shell,ns_shell)
}

def ns_edges(f,b):
    p=b['outline']
    for k,(a,c) in enumerate(zip(p,p[1:]+p[:1])):
        f.frame(*a,atan2(c[1]-a[1],c[0]-a[0]))
        yield k,math.dist(a,c)

def ns_glass(f,r,x,z,w,h,d=.146,framed=False):
    """Atlas crop retains the internal mullion and omits the pale outer seal."""
    if framed:
        f.panel(x,-d+.074,z-.064,w+.141,h+.128,ns_frame,19)
    k=r.randrange(32,64) if w>2.15 else r.randrange(32)
    uv=atlas(k,8,8,.053)
    a=x-w*.5
    b=x+w*.5
    f.face([(a,-d,z),(b,-d,z),(b,-d,z+h),(a,-d,z+h)],'ffffff',12,uv)

def ns_door(f,x,w,portal):
    f.panel(x,-.059,.088,w,3.073,'383f40',14)
    span=(w-.17)/3
    for j in range(3):
        f.panel(x+(j-1)*span,-.137,.25,span-.084,2.528,'526065' if j!=1 else '444f4d',14)
    if portal:
        for s in [-1,1]:
            f.box(x+s*(w*.5+.113),-.409,.012,.273,.84,3.186,ns_apron,5,27)
        f.box(x,-.485,3.14,w+.847,1.11,.32,'abab9f',5)
        f.box(x,-.505,3.452,w+.893,1.172,.076,ns_slate,19)
    f.box(x,-.864,.044,w+.76,1.783,.126,'acaba0',5,31)

def ns_plant(f,x,D,H,tower=False):
    """A low rectangular lift enclosure and lighter metal ductwork."""
    y=D*.5
    w=6.11 if tower else 5.06
    f.box(x,y,H,w,3.88,.92,'7b7a72',5,31)
    f.box(x,y,H+.894,w+.28,4.11,.162,'aaa99f',19,31)
    f.box(x,y,H+1.043,w-.198,3.613,.046,'696b6b',5,31)
    for s in [-1,1]:
        u=x+s*(w*.5+1.15)
        f.box(u,y,H,1.37,1.83,.701,ns_mist,19,31)
        f.box(u,y,H+.698,1.117,1.55,.08,'474b4a',19,31)
        f.box(x+s*(w*.5+1.452),y+2.33,H,2.992,.331,.357,'cecfc9',19,31)
    for u in [x-w*.27,x+w*.25]:
        f.box(u,y+.91,H+1.046,.566,.571,.502,'999b92',19,31)
    if tower:
        for j in [-1,1]:
            f.box(x+j*8.332,y,H,.377,8.621,.385,'c6c7c2',19,31)
            f.box(x+j*6.941,y+4.17,H,3.068,.298,.38,ns_mist,19,31)

def ns_park(f,r,b):
    ident=b['id']
    shape,front,cols,cores,bands,side1,side2=ns_volga[ident]
    tower=shape=='tower'
    t=2.937
    grade=3.688
    H=grade+16*t+.921
    p=b['outline']
    D=math.dist(p[(front+1)%4],p[(front+2)%4])
    f.roof(p,H,'595e60')
    for k,L in ns_edges(f,b):
        rel=(k-front)%4
        flank=rel%2
        if flank:
            n=5 if tower else (5 if D>=16 else 4)
            if ident==920041903 and k==0:n=6
            zones=[(n,side1 if rel==1 else side2)]
        else:
            n=cols
            zones=bands
            if ident==837349633 and rel==2:zones=[(8,'d6d4cc'),(17,ns_lime),(22,'c3c2b9')]
            if ident==837349635 and rel==2:zones=[(9,ns_shell),(16,'d9884e'),(30,'d04f38')]
        w=L/n
        # Faces toward the playable polygon get physical screens and frame reveals.
        near_face=f.s*.63+f.c*.78>.1
        if k==front:
            for j in range(cores):
                ns_plant(f,(j+.5)*L/cores,D,H,tower)
            if not tower:
                f.box(L*.5,D*.503,H,L-6,.27,.188,'b7b8b2',19,31)
        f.panel(.5*L,0,-1.27,L,grade+1.276,ns_apron if not tower else '979b9b',5)
        f.box(.5*L,.086,H-.032+.004*(k%2),L+.071,.227,.209,'636768',19,31)
        f.box(.5*L,-.029,grade-.069,L,.112,.081,'858682',19,27)
        start=0
        for end,paint in zones:
            x=(start+end)*.5*w
            if rel==2:x=L-x
            f.panel(x,0,grade-.002,(end-start)*w,H-grade+.005,paint,5)
            start=end
        doors=[]
        if not flank:
            for j in range(cores):
                ix=int((j+.5)*n/cores)
                doors.append(ix)
                ns_door(f,(ix+.5)*w,min(w*1.398,4.681),rel==2 or ident in (837349633,1068438538))
        for j in range(n):
            x=(j+.5)*w
            index=n-j-1 if rel==2 else j
            wall=next(col for end,col in zones if index<end)
            bay=tower and not flank and j in [0,4,8]
            slot=tower and flank and j==2 and n==5
            broad=(not flank and not tower and j%5 in (0,3))
            slender=(not tower and not flank and j%5==2)
            width=2.861 if bay else (2.373 if broad else (1.026 if slender else 1.638))
            if j not in doors:
                ns_glass(f,r,x,.492 if j%3 else .19,min(1.658,width),2.448 if j%3 else 2.751,.164,near_face)
            if bay:
                f.box(x,-.403,grade,3.07,.844,H-grade,'d0cfc9',5,59)
                for s in [-1,1]:
                    a=x+s*1.543
                    f.face([(a,-.847,grade+.122),(a,-.067,grade+.122),(a,-.067,H-.448),(a,-.847,H-.448)],'535d61',14)
                f.box(x,-.403,H-.014,3.166,.91,.078,ns_slate,19,31)
            if slot:f.panel(x,-.067,grade+.581,w*.709,H-grade-1.52,'544e38',5)
            for level in range(16):
                z=grade+t*level
                if slot:
                    f.box(x,-.241,z+.056,w*.741,.617,.861,wall,5,27)
                    f.box(x,-.243,z+.903,w*.763,.672,.082,'b9b6a8',19,31)
                    continue
                if bay:
                    ns_glass(f,r,x,z+.771,width,1.819,.986,True)
                    continue
                bright=(r.random()<.146 and (j+2*k)%3==1)
                if bright:
                    c=r.choice([ns_mist,ns_shell,ns_lime]) if wall in (ns_coral,'e44026') else r.choice([ns_coral,ns_tangerine,ns_lime,'2591bf',ns_amber])
                    f.panel(x,-.065,z-.26,width,1.135,c,19)
                ns_glass(f,r,x,z+.746,width,1.766,.219,near_face and (tower or (not flank and not slender)))
                rack=(j%3==1 if not tower else (j in [1,3,5,7] if not flank else j in [0,n-1]))
                if rack:
                    c=wall
                    if tower and r.random()<.321:
                        c=r.choice([ns_coral,'3c9360','e09d33','c5c5be'])
                    elif r.random()<.129:c='dbe0da'
                    u=x+(.736 if (j+k)%2 else -.736)
                    if near_face:f.box(u,-.279,z+.12,1.187,.57,.661,c,19,27)
                    else:f.panel(u,-.242,z+.117,1.187,.672,c,19)
    return f


ns_sand='d2b982'
ns_cloud='d8d3c6'
ns_peach='d18273'
ns_oxide='bb6d61'
ns_stone='bfbeb7'
ns_crown='53606b'

def ns_bay(f,r,x,w,n,t,palette,d=1.14,first=0,facet=False,hood=False):
    """Solid apron bands with windows on the front and narrow side returns."""
    a=x-w*.5
    b=x+w*.5
    if facet:
        cut=min(.6,w*.15)
        knots=[(a,-d+cut),(a+cut,-d),(b-cut,-d),(b,-d+cut)]
    else:knots=[(a,-d),(b,-d)]
    loop=[(a,.01)]+knots+[(b,.01)]
    z=.616+first*t
    stop=.616+n*t
    for u,v in zip(loop,loop[1:]):
        f.face([(*u,z),(*v,z),(*v,stop),(*u,stop)],palette[0],6)
    f.face([(*p,z) for p in reversed(loop)],'736b64',5)
    f.face([(*p,stop) for p in loop],ns_crown,19)
    if not first:f.box(x,-d*.251,-.476,w,d*.564,1.11,'776b60',5,27)
    for j in range(first,n):
        z=.616+j*t
        for i,(u,v) in enumerate(zip(knots,knots[1:])):
            x1,y1=u
            x2,y2=v
            if palette[j%len(palette)]!=palette[0]:
                f.face([(x1,y1-.056,z+.023),(x2,y2-.056,z+.023),(x2,y2-.056,z+.933),(x1,y1-.056,z+.933)],palette[j%len(palette)],6)
            q=[(x1,y1-.094,z+.966),(x2,y2-.094,z+.966),(x2,y2-.094,z+t-.194),(x1,y1-.094,z+t-.194)]
            if not facet or i==1:f.face(q,'ffffff',12,atlas(r.randrange(32,64),8))
            else:f.face(q,'62717b',14)
    if hood:f.box(x,-d*.48,stop-.026,w+.13,d+.26,.872,ns_crown,19,31)

def ns_small_lift(f,x,H,c,depth=0):
    y=2.16-depth
    f.box(x,y,H-.073,4.113,4.105,2.297,c,6,31)
    f.box(x,y,H+2.211,4.424,4.352,.153,'676965',19,31)
    f.panel(x,y-2.111,H+.931,1.371,.591,ns_slate,7)
    for s in [-1,1]:
        f.box(x+s*3.576,y+1.967,H,1.179,.94,.754,'a1a19a',19,31)

def ns_brick(f,r,b):
    """The Sokol buildings around Leskova 28 and stepped Frunze 41."""
    ident=b['id']
    long=ident==94511645
    twin=ident==94687311
    salmon=ident in (94687313,94687310)
    stepped=ident==94687310
    n=12 if salmon else 10
    t=2.926 if salmon else 2.974
    H=n*t+(1.79 if salmon else 1.741)
    c=ns_stone if salmon else ns_cloud
    accent=ns_peach if salmon else ns_sand
    f.roof(b['outline'],H,'59595a')
    for k,L in ns_edges(f,b):
        f.panel(L*.5,0,-.658,L,H+.673,c,6)
        f.panel(L*.5,-.013,-1.087,L,1.744,'777477' if salmon else '889591',5)
        f.panel(L*.5,-.027,.657,L,t*(3 if salmon else 2),accent,6)
        f.panel(L*.5,-.018,H-1.275,L,.673,accent,6)
        f.box(L*.5,.044,H-.083+.002*(k%2),L+.052,.269,.208,ns_zinc,19,31)
        if L<3.45:continue
        if long or twin:
            if (long and k in (0,2)) or (twin and k==5):
                groups=4 if long else 2
                span=L/groups
                for j in range(groups):
                    x=(j+.5)*span
                    stair=long and k==2
                    if stair:
                        f.box(x,-.208,.26,4.526,.43,H+.218,ns_sand,6,27)
                        ns_small_lift(f,x,H,ns_cloud)
                        f.box(x,-.659,.14,1.997,.51,2.297,'485051',19,27)
                        f.box(x,-1.041,2.417,2.997,1.556,.163,ns_crown,19,31)
                        for q in range(1,n):
                            f.panel(x,-.521,.882+q*t,1.512,1.216,'ffffff',12,r.randrange(32))
                    for s in [-1,1]:
                        bx=x+s*span*.274
                        ns_bay(f,r,bx,span*.17,n,t,[ns_cloud,ns_sand,ns_cloud],1.305,facet=not stair)
                    for u in ([-.424,-.123,.123,.424] if stair else [-.424,-.123,0,.123,.424]):
                        X=x+span*u
                        for q in range(n):
                            f.panel(X,-.12,1.512+q*t,1.716 if u else 1.384,1.477,'ffffff',12,r.randrange(32))
            elif twin and k in (1,9):
                x=L*.5
                ns_small_lift(f,x,H,ns_cloud)
                for q in range(1,n):
                    for s in [-1,1]:
                        f.panel(x+s*1.313,-.11,.977+q*t,.97,1.172,'ffffff',12,r.randrange(32))
                for s in [-1,1]:
                    f.box(x+s*1.414,-.17,.125,1.659,.369,2.162,'555e66',19,27)
                f.face([(x-.51,-2.144,2.514),(x+2.81,-2.144,2.514),(x+2.81,.01,3.395),(x-.51,.01,3.395)],'3273b7',19)
                for a in [x-.394,x+2.716]:f.box(a,-2.032,-.156,.083,.086,2.78,'948f7d',19)
            elif twin and k in (3,7,11):
                for j in range(2 if k==11 else 1):
                    count=2 if k==11 else 1
                    x=(j+.5)*L/count
                    ns_bay(f,r,x+1.343,3.729,n,t,[ns_cloud,ns_sand],1.24,facet=True)
                    for q in range(n):f.panel(x-1.96,-.112,1.498+q*t,1.431,1.421,'ffffff',12,r.randrange(32))
            else:
                f.panel(L*.5,-.064,H-6.304,L,4.981,accent,6)
            continue
        if stepped:
            if k in (1,25,31):
                # Open landing galleries and a high rose masonry stair tower.
                x=L*.5
                f.panel(x,-.081,.647,L,H-.709,ns_peach,6)
                f.panel(x-2.262,-.106,.664,2.231,H-.664,'533d3c',5)
                for q in range(n):
                    z=.664+t*q
                    f.box(x-2.25,-.176,z,2.339,.241,.347,ns_oxide,6,27)
                    f.panel(x-2.25,-.286,z+.976,2.271,.085,'a08d77')
                    if q:
                        f.panel(x+.871,-.172,z+.691,1.499,.505,'ffffff',12,r.randrange(32))
                f.box(x,2.471,H-.293,L,5.192,4.411,ns_peach,6,31)
                f.box(x,2.471,H+3.952,L+.306,5.443,.644,ns_crown,19,31)
                f.box(x+.826,2.472,H+4.558,3.473,3.449,1.004,ns_oxide,6,31)
                f.panel(x+.833,-.278,H+1.904,1.662,1.126,'ffffff',12,r.randrange(32))
                f.box(x,-.484,.461,2.884,.789,2.073,'604e43',7,27)
                f.box(x,-.824,2.534,6.923,1.861,.52,ns_crown,7)
            elif k in (7,13,19):
                ns_bay(f,r,L*.5,4.966,n,t,[ns_cloud,ns_peach],.911,facet=True,hood=True)
            elif k in (3,5,9,11,15,17,21,23,27,29,33,35):
                x=L*.5
                ns_bay(f,r,x,3.917,n,t,[ns_oxide,ns_peach],1.09,facet=True,hood=True)
                for s in [-1,1]:
                    for q in range(n):
                        f.panel(x+s*L*.308,-.112,1.431+q*t,1.371,1.435,'ffffff',12,r.randrange(32))
            elif k in (22,4):
                for q in range(n):
                    f.panel(L*.5,-.127,1.517+q*t,1.231,1.36,'ffffff',12,r.randrange(32))
            continue
        # Leskova 28 корпус 3 has a broad brick balcony across a stepped return.
        if k in (0,6):
            for u in [.297,.705]:
                ns_bay(f,r,L*u,L*.377,n,t,[ns_cloud,ns_peach],1.124,first=1,facet=True)
                f.panel(L*u,-.104,1.477,1.58,1.392,'ffffff',12,r.randrange(32))
            if k==0:ns_small_lift(f,L*.5,H,ns_peach)
        elif k in (2,4,8,10):
            ns_bay(f,r,L*.619,L*.428,n,t,[ns_peach,ns_oxide],1.216,facet=True,hood=True)
            for q in range(n):
                f.panel(L*.195,-.116,1.449+q*t,1.645,1.452,'ffffff',12,r.randrange(32))
        else:
            for q in range(n):
                for u in [.275,.725]:f.panel(L*u,-.112,1.431+q*t,1.467,1.46,'ffffff',12,r.randrange(32))
    return f

def north_building(b):
    """Return one low-detail skyline mesh, or defer to the next building type."""
    if b['id'] in ns_volga:
        return ns_park(Form(),random.Random(b['id']),b)
    if b['id'] in (94511645,94687311,94687313,94687310):
        return ns_brick(Form(),random.Random(b['id']),b)
    return None
