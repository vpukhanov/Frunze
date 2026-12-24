"""Leskova 23A, Wildberries. See schools_evidence.md.

Both Blender passes use this entrance, external stair and shell. The base
also supplies the pedestrian footprints. Coordinates in the entrance frame
start at the north corner. +X follows edge 3, +Y enters the building.
"""
from math import atan2, cos, dist, pi, sin
from pathlib import Path

KEY=432077750
DECK=7.29
PAD=.174
LANDING=3.374
N=16
FOOT=-2.369
GOING=.269
HEAD=FOOT+N*GOING
RAIL1,RAIL2=6.777,7.864
WEST,EAST=2.682,4.945
LINER='cbb783'
BROWN='71463d'
IRON='4a4542'
PLASTER='e1dac7'
GRAY='8a8479'
CAP='64605b'


def _frame(s,b,k=3):
    a,c=b['outline'][k],b['outline'][(k+1)%4]
    s.frame(*a,atan2(c[1]-a[1],c[0]-a[0]))
    return dist(a,c)


def _steps():
    for j in range(N):
        yield FOOT+j*GOING,PAD+(j+1)*(LANDING-PAD)/N


def _side_leaf():
    # Outward-folded second leaf, as seen from the lane.
    return [(4.577,-.896),(5.455,-1.139),(5.479,-1.054),(4.601,-.811)]


def contacts(builder,b):
    """All horizontal obstructions, in the same frame as the visible mesh.

    The low slab and first two steps are walkable. Leave the threshold
    clear up to the closed inner doors. The open exterior leaves remain
    physical. Only the upper landing has a canopy above the staircase.
    """
    _frame(builder,b)
    def rect(a,c,l,r,cap):
        builder.rect(.5*(a+c),c-a,l,r,round(cap,3))
    rect(1.459,8.012,-3.236,-.04,PAD+.018)
    rect(1.874,5.565,-1.752,.013,.357)
    rect(1.894,5.644,-1.321,.016,.521)
    rect(WEST,3.263,-.951,.019,2.993)
    rect(4.531,EAST,-.875,.02,2.993)
    rect(3.187,4.598,-.429,.012,3.058)
    builder.footprint(_side_leaf(),2.686)
    rect(1.331,1.45,-3.12,-.31,.998)
    for x in (4.914,5.657):
        builder.footprint([(x+.232*cos(j*pi/5),-3.936+.232*sin(j*pi/5)) for j in range(10)],.229)
    for front,z in _steps():
        rect(RAIL1,RAIL2,front,front+GOING,z+.014)
    # Short strips follow the sloping guard rails. Each spans two
    # treads to survive the map's 0.05 m² minimum footprint filter.
    for x in (RAIL1,RAIL2):
        for i,(front,z) in enumerate(_steps()):
            if i%2:rect(x-.055,x+.055,front-GOING,front+GOING,z+1.074)
    rect(5.969,6.791,HEAD-.038,HEAD+.039,LANDING+1.138)
    rect(5.96,7.926,HEAD,3.623,LANDING+.011)
    rect(5.915,7.891,3.569,9.776,3.356)
    # Uphill side of the landing, screen and side doors.
    rect(7.795,7.942,HEAD+.009,3.621,LANDING+.979)
    rect(5.995,7.939,3.411,3.583,4.928)
    rect(7.877,8.566,8.193,9.513,.249)
    rect(5.971,6.135,2.125,3.456,5.511)


def _cut(s,width,H,holes,skin):
    """Render plaster around real rectangular cutouts. Preserve metric UV."""
    edges=sorted({.26,H,*[e for a,c,b,t in holes for e in (b,t)]})
    for z,top in zip(edges,edges[1:]):
        spans=sorted([(a,c) for a,c,b,t in holes if b<=z and top<=t]+[(width,width)])
        start=0.
        for a,c in spans:
            assert a>=start-.0001 and c<=width+.001
            if a-start>.002:
                n=1+int((a-start)/1.95)
                w=(a-start)/n
                for j in range(n):
                    x=start+(j+.5)*w
                    s.panel(x,0,z,w,top-z,PLASTER,skin)
            start=c


def _window(s,d,x,z,w,h,tile,detail):
    """Recess the dark frames and glazing inside the rendered wall."""
    a,c=x-w*.5,x+w*.5
    t=z+h
    v=.171
    if detail:s.openings.append((s.pos(a,0,z),(s.c,s.s),w,h))
    s.panel(x,v,z,w,h,'ffffff',12,tile)
    for u,side in ((a,1),(c,-1)):
        q=[(u,0,z),(u,v,z),(u,v,t),(u,0,t)]
        s.face(q[::side],'73695e',5,[(0,z),(v,z),(v,t),(0,t)][::side])
    s.face([(a,0,t),(a,v,t),(c,v,t),(c,0,t)],'6e645b',5)
    s.face([(a,-.064,z-.023),(c,-.064,z-.023),(c,v,z),(a,v,z)],'6b6054',19)
    m=33 if detail else 19
    for u in (a,c):
        d.box(u,.07,z-.021,.059,.168,h+.058,'403830',m,27)
    for q in (z-.026,t-.025):
        d.box(x,.051,q,w+.083,.197,.064,'403730',m,59)
    d.box(x+w*(.08 if tile%2==0 else -.073),.115,z,.066,.091,h,'413931',m,11)
    d.box(x,-.055,z-.058,w+.134,.031,.042,'5e5246',19,27)
    return (a,c,z,t)


def _type(s,text,x,y,z,w,h,c,edge,depth,gradient=False):
    """Small independent Manrope signs, with no reference-photo textures."""
    import bpy
    path=Path(__file__).resolve().parents[2]/'Unity/Frunze/Assets/Frunze/Fonts/ManropeBold.ttf'
    font=bpy.data.fonts.load(str(path),check_existing=True)
    data=bpy.data.curves.new('Leskova 23A lettering','FONT')
    data.font=font
    data.resolution_u=2
    data.extrude=.05 if depth else 0.
    data.body=text
    ob=bpy.data.objects.new('Leskova 23A sign outline',data)
    bpy.context.scene.collection.objects.link(ob)
    try:
        bpy.context.view_layer.update()
        mesh=ob.to_mesh()
        u,v,t=[min(a.co[i] for a in mesh.vertices) for i in range(3)]
        W,H,D=ob.dimensions
        pts=[(x+w*((p.co[0]-u)/W-.5),y+depth*(1-(p.co[2]-t)/D) if depth else y,
              z+h*(p.co[1]-v)/H) for p in mesh.vertices]
        for face in mesh.polygons:
            if face.normal.z<-.995 or face.area<1e-8:continue
            q=[pts[i] for i in face.vertices]
            tone=c
            if gradient:
                stop=max(0.,min(1.,.5+(sum(a[0] for a in q)/len(q)-x)/w))
                tone=tuple(round(i+(j-i)*stop) for i,j in zip((225,38,112),(145,123,182)))
            s.face(q,tone if face.normal.z>.995 else edge,19)
    finally:
        ob.to_mesh_clear()
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(data)


def _crown(s,d,L,H,skin):
    """Single semicircular front crest with a rolled sheet edge."""
    m=L*.5
    R=.742
    for i in range(20):
        a=pi*i/20
        c=pi*(i+1)/20
        u,v=m+R*cos(a),H+R*sin(a)
        x,z=m+R*cos(c),H+R*sin(c)
        s.face([(m,0,H),(u,0,v),(x,0,z)],PLASTER,skin,[(m,H),(u,v),(x,z)])
        s.face([(m,.21,H),(x,.21,z),(u,.21,v)],'978e7d',5,[(m,H),(x,z),(u,v)])
        s.face([(u,-.042,v),(u,.246,v),(x,.246,z),(x,-.042,z)],CAP,19)
        s.face([(u,-.042,v-.044),(u,-.042,v),(x,-.042,z),(x,-.042,z-.044)],'5b5c57',19)
    for u in (m-R,m+R):
        d.box(u,-.012,5.87,.017,.029,H-5.876,'aca591',5,27)
    for a,c in ((-.026,m-R),(m+R,L+.026)):
        s.box(.5*(a+c),.107,H-.041,c-a,.307,.062,CAP,19,31)


def _shell(s,d,b,deck,detail):
    skin=36 if detail else 5
    H=deck+.185
    for k in range(4):
        L=_frame(s,b,k)
        _frame(d,b,k)
        holes=[]
        s.panel(L*.5,-.009,-1.15,L,1.421,'8a806f',5)
        s.box(L*.5,-.024,.245,L,.064,.046,'958575',5,27)
        if k==3:
            for x,t in ((1.707,6),(4.253,23)):
                holes.append(_window(s,d,x,4.389,1.421,1.145,t,detail))
            _crown(s,d,L,H,skin)
            # Roller shutter to the left of the narrow projecting vestibule.
            s.box(1.675,-.088,1.121,1.652,.182,1.557,'302d2c',19,31)
            for j in range(23):
                d.box(1.675,-.179,1.18+j*.061,1.578,.039,.041,'494541',19,49)
            s.box(1.675,-.126,2.646,1.735,.31,.189,'393333',19,59)
            for u in (.866,2.478):
                d.box(u,-.19,1.131,.049,.066,1.548,'292525',19,11)
            for u in (5.199,5.431):
                d.box(u,-.063,4.479,.18,.13,.121,'45433f',19,59)
                d.panel(u,-.134,4.505,.119,.079,'938b82',5)
            d.box(5.694,-.114,2.784,.248,.212,.159,'443e38',19)
            d.panel(5.694,-.223,2.815,.197,.084,'c7c4ab',16)
            d.tube((4.822,-.062,2.772),(5.696,-.086,2.802),.015,IRON,19,6)
            # A horizontal seam just below the upper window sills.
            d.panel(L*.5,-.012,4.186,L-.073,.032,'b5ad9d',5)
            for j in range(9):
                d.panel(1.841+j*.313,-.014,4.158-.029*(j%4),.023,.037+.029*(j%4),'bcb6a5',5)
        else:
            s.box(.5*L,.102,H-.042,L+.024,.304,.065,CAP,19,31)
            if k==0:
                holes.append(_window(s,d,1.48,4.298,1.164,1.109,8,detail))
                s.panel(2.847,-.022,LANDING,1.18,2.022,'433e38',19)
                s.box(2.847,-.071,LANDING+.055,1.029,.126,1.902,'605a4f',19,59)
                d.box(2.498,-.172,LANDING+.739,.045,.083,.288,'b0ab91',19,27)
            elif k==2:
                # The approach from Lebedevskaya shows a nearly blank side.
                holes.append(_window(s,d,L*.622,4.264,.858,1.024,11,detail))
            else:
                s.box(L*.722,-.046,.151,1.205,.106,2.233,'72665a',19,27)
                d.box(L*.722,-.118,.176,1.09,.06,2.151,'8c8376',19,27)
                d.box(L*.722-.398,-.19,1.024,.043,.128,.207,IRON,19,27)
        _cut(s,L,H,holes,skin)
        s.panel(L*.5,.192,deck-.017,L,H-deck+.031,'8f8a81',5,reverse=True)


def _front(s,d,detail):
    """Corrugated light-coloured draught lobby, outer steel leaves and sign."""
    frame=33 if detail else 19
    sheet=7  # Vertical folds. Layer 38 is for horizontal rolling shutters.
    x=(WEST+EAST)*.5
    slab=.515
    # Build up from the paved parcel-centre apron.
    s.box(4.7355,-1.623,-.176,6.553,3.225,.35,'998e7d',5,31)
    s.box(3.7195,-.858,.156,3.691,1.788,.181,'968a7a',5,31)
    s.box(3.769,-.641,.326,3.75,1.36,.189,'8e8170',5,31)
    for z,w,u,y in ((.337,3.709,3.72,-1.758),(.515,3.767,3.771,-1.327)):
        d.box(u,y,z-.049,w,.051,.049,'b2a892',5,27)
    for j in range(9):
        d.panel(2.1+j*.375,-1.763,.185,.011,.098,'746554',19)
    # The threshold can be approached between the two open leaves.
    for a,c in ((WEST,3.229),(4.552,EAST)):
        s.box(.5*(a+c),-.417,slab,c-a,.859,2.336,LINER,sheet,27)
    s.box(x,-.437,2.656,EAST-WEST,.873,.228,'c7b17d',sheet,59)
    for a,b in ((WEST+.033,EAST-.034),(3.191,4.568)):
        for z in (a,b):
            d.box(z,-.87,.521,.041,.069,2.162,'806652',19,27)
    # Frame and individually glazed door lights down the shallow recess.
    s.panel(3.89,-.313,.52,1.36,2.194,'373633',19)
    a,c=3.887,1.307
    s.box(a,-.365,.561,c,.112,2.063,'d5cebb',frame,27)
    for j in (-1,1):
        u=a+.304*j
        s.panel(u,-.428,1.452,.483,1.033,'424d51',14)
        d.box(u,-.43,.669,.472,.023,.686,'b8b5a5',frame,27)
        d.box(u,-.447,.688,.438,.026,.642,'ded8c8',frame,27)
        d.box(u,-.457,1.376,.594,.086,.057,'e8e3d5',frame,59)
    d.box(a,-.451,.588,.016,.074,1.965,'766d61',19,11)
    d.box(a+.098,-.528,1.263,.036,.152,.277,'3f403c',19)
    d.box(a+.101,-.591,1.269,.047,.044,.276,'383834',19)
    d.box(a+.09,-.439,2.552,.224,.077,.062,'55524b',19,27)
    for u,c,z,w,h in ((4.184,'2a566a',1.613,.181,.174),(4.175,'ece3ca',1.485,.25,.093),
                       (3.605,'2a5971',2.255,.137,.131)):
        d.panel(u,-.447,z,w,h,c,19)
    # One steel leaf folds against the left jamb, the other fans out.
    s.box(2.956,-.885,.549,.573,.074,2.104,'493631',19,59)
    for u in (2.702,3.222):
        d.box(u,-.934,.562,.036,.03,2.071,'392f2a',19,11)
    leaf=_side_leaf()
    for p,q in zip(leaf,leaf[1:]+leaf[:1]):
        s.face([(*p,.546),(*q,.546),(*q,2.644),(*p,2.644)],'453632',19,
               [(0,.546),(dist(p,q),.546),(dist(p,q),2.644),(0,2.644)])
    s.face([(*p,2.644) for p in leaf],'46362e',19)
    for h in (.769,1.684,2.415):
        d.box(4.548,-.907,h,.064,.066,.119,'735f50',19)
    d.box(5.284,-1.121,1.33,.048,.077,.217,'242322',19)
    d.face([(4.898,-.996,1.835),(5.055,-1.039,1.835),(5.055,-1.039,2.004),(4.898,-.996,2.004)],
           'c6bfad',5)
    # Sheet-metal peak over the entrance and the front rail for the letters.
    half=1.392
    for i in (-1,1):
        a=x+i*half
        corners=[(x,-1.225,3.049),(a,-1.225,2.876),(a,.064,2.876),(x,.064,3.049)]
        s.face(corners[::i],'765449',19)
        s.face([(p,q,r-.058) for p,q,r in corners][::-i],'56453d',19)
        s.face([(x,-1.225,2.99),(a,-1.225,2.817),(a,-1.225,2.886),(x,-1.225,3.059)][::i],
               '62443a',19)
        s.face([(x,-.884,2.863),(a,-.884,2.863),(x,-.884,3.018)][::i],LINER,5)
        d.box(a,-.551,2.812,.046,1.358,.082,'705345',19)
        d.tube((x+i*1.137,-.782,2.49),(x+i*1.258,-1.186,2.845),.029,'6e564c',19,7)
    s.box(x,-1.254,2.928,2.531,.113,.141,'2e2932',19)
    d.box(x,-1.271,3.085,2.468,.069,.044,'47363c',19)
    _type(s,'WILDBERRIES',x,-1.362,2.887,2.52,.326,'d54c97','4a3147',.109,True)
    # Suspended pink WB plaque on the small left-hand leaf.
    d.box(2.959,-.953,1.653,.432,.081,.486,'cdc8b8',19,27)
    d.box(2.959,-1.005,1.721,.408,.049,.37,'a33878',19,27)
    d.tube((2.945,-1.01,2.137),(3.073,-1.162,2.941),.009,IRON,19,5)
    _type(d,'WB',2.961,-1.044,1.811,.356,.167,'e9ded6','797572',.008)
    # Readable burgundy house plate. The smaller notices have no legible copy.
    s.box(5.606,-.044,3.012,.631,.084,.299,'711e26',19,27)
    for h in (3.026,3.277):d.box(5.606,-.089,h,.597,.014,.015,'d9caaa',19,27)
    for u in (5.315,5.89):d.box(u,-.092,3.035,.012,.014,.249,'d9caaa',19,27)
    _type(d,'ЛЕСКОВА',5.604,-.099,3.165,.505,.083,'f3e7ce','88524a',0)
    _type(d,'23А',5.604,-.099,3.058,.227,.083,'f3e7ce','88524a',0)


def _stairs(s,d,detail):
    """Open sixteen-rise steel flight. The top landing turns left."""
    paint=37 if detail else 19
    sheet=7
    center=.5*(RAIL1+RAIL2)
    # Raised apron already extends to the bottom of the flight.
    for u,z in _steps():
        s.box(center,u+GOING*.5,z-.073,1.068,GOING-.019,.073,'614d45',19)
        d.box(center,u+.005,z-.063,1.067,.029,.055,'88695a',paint,59)
    rise=(LANDING-PAD)/(HEAD-FOOT)
    for x in (RAIL1,RAIL2):
        # Form a rectangular inclined stringer under each tread.
        a=FOOT-.049
        c=HEAD+.015
        low=PAD-.015
        top=LANDING-.014
        for side in (-1,1):
            i=x+.042*side
            s.face([(i,a,low),(i,c,top),(i,c,top+.164),(i,a,low+.164)][::side],BROWN,paint,
                   [(0,0),(5.38,0),(5.38,.164),(0,.164)][::side])
        s.face([(x-.042,a,low+.164),(x+.042,a,low+.164),(x+.042,c,top+.164),(x-.042,c,top+.164)],'826257',paint)
        s.face([(x+.042,a,low),(x-.042,a,low),(x-.042,c,top),(x+.042,c,top)],'443731',19)
        for y in (FOOT+.033,FOOT+1.133,FOOT+2.195,FOOT+3.229,HEAD):
            z=PAD+rise*(y-FOOT)
            s.box(x,y,z,.041,.047,1.104,BROWN,paint,31)
        for j,h in enumerate((.473,.789,1.098)):
            r=.024 if j==2 else .015
            d.tube((x,FOOT,PAD+h),(x,HEAD,LANDING+h),r,'995e51',paint,6,caps=True)
        d.box(x,FOOT+.029,PAD-.034,.115,.126,.104,'714f43',19)
    # A corrugated, pale-yellow side enclosure continues behind the flight.
    # Avoid closing the clear width of the platform between the two doors.
    s.box(6.91,6.692,-.21,1.943,6.18,3.44,'c9b98a',sheet,31)
    for x in (6.011,7.846):
        s.box(x,6.7,.01,.097,6.238,3.331,'856552',19,27)
        for j in range(13):
            d.box(x+.069,3.668+j*.49,.261,.052,.043,2.827,'ac9b78',19,11)
    s.box(6.919,6.673,3.214,2.091,6.356,.125,'785d45',19,31)
    s.box(6.932,2.786,LANDING-.138,1.976,1.74,.138,'72574e',19)
    s.box(6.943,3.484,LANDING,1.894,.145,1.554,'c7b88c',sheet,27)
    for u in (HEAD+.062,3.524):
        s.box(7.842,u,-.163,.097,.092,5.811,'654439',paint,31)
        s.box(7.842,u,-.182,.186,.178,.341,GRAY,5,27)
        s.box(6.021,u,LANDING,.076,.081,2.291,BROWN,paint,27)
    for j in range(4):
        d.box(7.868,HEAD+.244+j*.338,LANDING,.045,.045,1.084,BROWN,paint,27)
    for h in (.421,.808,1.073):
        d.box(7.867,2.748,LANDING+h,.049,1.637,.044,BROWN,paint,27)
        d.box(6.359,HEAD+.016,LANDING+h,.763,.047,.046,BROWN,paint,27)
    # Lightweight roof with exposed bracing above the upstairs entrance.
    s.box(6.936,2.767,5.641,2.204,2.111,.083,'67473f',19)
    for x in (6.059,7.833):
        s.box(x,2.758,5.551,.079,2.115,.129,BROWN,paint,59)
    for y in (1.814,2.749,3.616):
        d.box(6.963,y,5.493,1.989,.069,.093,'84554a',paint,59)
        for side in (-1,1):
            d.tube((6.957+side*.835,y,5.484),(6.953,y,5.641),.022,BROWN,paint,6)
    # Side door to the lower enclosure and the concrete step at the far end.
    d.box(7.943,8.836,.284,.09,1.064,2.116,'756956',19,31)
    for y in (8.334,9.34):
        d.box(8.003,y,.283,.062,.045,2.118,'594a40',19,31)
    for z in (.294,2.335):
        d.box(8.003,8.836,z,.062,.997,.047,'594a40',19,31)
    d.box(8.044,9.171,1.194,.069,.059,.236,'554d44',19)
    d.box(8.195,8.853,-.172,.766,1.326,.419,'948c7e',5,31)



def _forecourt(s,d):
    """Two rounded concrete blocks, small steel planter rail and paving."""
    for x in (4.914,5.657):
        for i in range(4):
            v=pi*i/8
            w=pi*(i+1)/8
            def point(t,a):
                return x+.232*cos(t)*cos(a),-3.936+.232*cos(t)*sin(a),-.034+.232*sin(t)
            for j in range(12):
                a=pi*j/6
                b=pi*(j+1)/6
                corners=[point(v,a),point(v,b),point(w,b)]
                if i!=3:corners.append(point(w,a))
                s.face(corners,'c6bca6',5)
        s.tube((x,-3.936,-.094),(x,-3.936,-.034),.232,'968672',5,12)
    for z in (.345,.594,.949):
        s.box(1.388,-1.717,z,.039,2.814,.038,'935e50',19)
    for y in (-3.082,-1.73,-.351):
        s.box(1.389,y,-.159,.066,.065,1.146,'905d4d',19)
    for j in range(6):
        y=-2.846+j*.451
        for i in range(6):
            def point(t):
                return 1.39,y+.216*cos(t),.389+.142*sin(t)
            d.tube(point(pi*i/6),point(pi*(i+1)/6),.012,'635347',19,5)
        for sign in (-1,1):
            d.tube((1.389,y,.352),(1.389,y+sign*.149,.021),.013,'574b41',19,5)


def build(s,d,b,deck=DECK,detail=False):
    if not detail:
        s.frame()
        s.roof(b['outline'],deck,'666661')
    _shell(s,d,b,deck,detail)
    _frame(s,b)
    _frame(d,b)
    _front(s,d,detail)
    _stairs(s,d,detail)
    _forecourt(s,d)
