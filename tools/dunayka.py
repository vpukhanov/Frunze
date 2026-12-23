"""Blender assets around the Dunayka crossing and Yaroslavskaya Street.

Loaded by bake.py along with model.py. Coordinates are metres. See
dunayka_references.md for the source of each feature and inferred details.
"""

def river_bridge():
    a,b=world['bridge']
    length=math.dist(a,b)
    f=Form()
    red='875543'
    green='577574'
    dark='38484a'
    # One uninterrupted metal deck. Plate seams and joint cover strips sit
    # above the structural channels, bearing pads and concrete abutments.
    f.box(0,0,-.055,length,2.817,.107,'434948',19)
    for j in range(12):
        x=length*((j+.5)/12-.5)
        f.box(x,0,.05,length/12-.005,2.727,.012,['85837b','797e7b','7f817b'][j%3],19,31)
        for s in (-1,1):
            f.box(x,s*1.275,.062,length/12-.012,.076,.003,'b79f77',19)
    for s in (-1,1):
        y=1.342*s
        # Rolled I-beam. Oxidation is concentrated at girder ends and bolts.
        for z in (-.398,-.097):f.box(0,y*.79,z,length+.18,.199,.035,dark,19)
        f.box(0,y*.79,-.383,length+.18,.040,.32,'565951',19)
        f.box(0,y,.002,length+.24,.087,.171,green,19)
        f.box(0,y,.168,length+.2,.095,.017,'869189',19)
        for j in range(9):
            x=length*(j/8-.5)
            f.box(x,y,-.162,.071,.078,1.281,green,19)
            f.box(x,y,.084,.119,.115,.157,dark,19)
            f.box(x,y*.79,-.371,.025,.24,.296,red,19)
            for z in (.122,.194,1.021):
                f.tube((x,y-.065,z),(x,y+.065,z),.019,'969286',19,6,caps=True)
            if j==8:continue
            # Slender square infill bars grouped into welded sections.
            for k in range(1,8):
                u=x+length*k/64.
                f.box(u,y,.252,.019,.024,.666,'556d6b' if (j+k)%7 else '826452',19,15)
        for z in (.241,.917,1.089):
            f.tube((-length*.5-.21,y,z),(length*.5+.21,y,z),.034 if z>1 else .023,
                   '86978f' if z>1 else green,19,9,caps=True)
        for end in (-1,1):
            x=end*(length*.5+.21)
            f.tube((x,y,1.089),(x,y,.93),.033,'82948e',19,8,caps=True)
            f.box(end*(length*.5-.36),s*1.36,-1.078,.76,.295,1.08,'8d8a7d',5)
    for i in range(5):
        x=length*(i/4-.5)
        f.box(x,0,-.275,.091,2.385,.219,dark,19)
    for end in (-1,1):
        x=end*(length*.5-.395)
        f.box(x,0,-1.53,.71,3.31,1.107,'85837a',5)
        f.box(x,0,-.585,.826,3.38,.146,'a49e8d',5)
        f.box(end*(length*.5+.053),0,-.037,.172,2.768,.106,'97958c',19)
        for s in (-1,1):
            f.box(x,s*1.057,-.444,.39,.358,.056,'4e504c',19)
    # The shared placement mask raises the prototype .068 m above ground.
    # Fit longitudinal pitch to the surveyed abutment grades in all clients.
    pitch=(elevation(*b)-elevation(*a))/length
    f.verts=[(x,y,z+pitch*x) for x,y,z in f.verts]
    return f

def river_culvert():
    f=Form()
    for s in (-1,1):
        f.box(s*2.99,0,-1.79,2.25,.604,2.371,'85867d',5)
        f.box(s*3.641,1.111,-1.71,.49,1.748,2.01,'96978b',5)
        f.box(s*3.641,1.111,.294,.552,1.787,.093,'b9b29f',5)
    f.box(0,0,.057,8.18,.643,.514,'919285',5)
    f.box(0,0,.56,8.26,.718,.158,'b4ad9b',5)
    f.box(0,.298,-1.21,3.77,.095,1.3,'1a2220')
    for k in range(-7,8):
        f.tube((k*.236,.385,-.948),(k*.236,.382,.107),.019,'6c5344',19,5)
    return f

def park_fence():
    f=Form()
    # Fixed pitch mesh, shared between all panels. The vertical members
    # extend below sloping ground to avoid floating posts.
    f.box(-1.523,0,-.263,.087,.088,2.869,'6a4131',19)
    f.box(-1.523,0,2.577,.103,.103,.05,'835744',19)
    for h in (.157,1.337,2.479):
        f.box(0,0,h,3.078,.055,.049,'764737',19)
    for j in range(1,20):
        x=j*3.05/20-1.525
        f.face([(x-.007,.005,.17),(x+.007,.005,.17),(x+.007,.005,2.48),(x-.007,.005,2.48)],'574d42',19)
    for j in range(1,13):
        f.box(0,0,.151+j*.18,3.05,.012,.012,'534e42',19,3)
    return f

def river_pump(b):
    # Keep the surveyed (slightly irregular) foundation. Light curved
    # concrete, a dark membrane roof, metal vents and drip edge.
    f=Form()
    x,y=393.675,-187.58
    f.frame(x,y,-.564)
    f.tube((0,0,-.25),(0,0,.421),4.462,'807f77',5,36,caps=True)
    f.tube((0,0,.4),(0,0,3.65),4.425,'d6d2bf',5,48,caps=True)
    f.tube((0,0,3.60),(0,0,3.79),4.548,'a4a292',5,48,caps=True)
    f.tube((0,0,3.79),(0,0,3.874),4.61,'404341',19,48,caps=True)
    f.tube((0,0,3.86),(0,0,4.28),4.6,'4f4e4a',5,48,.43,True)
    f.box(.31,-.933,4.1,1.05,1.23,.213,'373d3b',19)
    f.box(.31,-.933,4.309,1.102,1.28,.069,'74736a',19)
    for i in (-1,1):
        f.tube((i*1.68,.92,3.93),(i*1.68,.92,4.83),.181,'636662',7,12)
        f.tube((i*1.68,.92,4.81),(i*1.68,.92,4.94),.298,'91958e',19,12,.036,True)
    for j in range(16):
        t=j*pi/8
        f.frame(x+4.406*sin(t),y-4.406*cos(t),t)
        f.box(0,0,.388,.059,.055,3.263,'b7b6a6',5)
    angle=2.781
    f.frame(x,y,angle)
    f.box(0,-4.394,.081,1.58,.214,2.328,'716e61',5)
    for i in (-1,1):
        f.box(i*.348,-4.522,.169,.686,.036,2.167,'486362',19)
        f.box(i*.102,-4.572,1.15,.039,.044,.147,'aeb1a4',19)
    f.box(0,-4.539,2.442,1.849,.818,.084,'74776e',19)
    f.box(0,-4.731,-.096,1.869,.792,.244,'a6a295',5)
    return f

# Simple stroke lettering, drawn in local metres on the faded fascia.
def dn_header(f,length):
    strokes={
      'Ш':['00 01','00 60 61','30 31'],
      'И':['00 01','00 61 60'],
      'Н':['00 01','60 61','05 65'],
      'Ы':['01 00 30 45 35 05','60 61'],
      'К':['00 01','61 05 60'],
      'О':['00 01 61 60 00'],
      'Д':['00 15 21 51 60 00','00 09','60 69'],
      'С':['61 01 00 60']
    }
    def letter(text,x,width,base,h,c):
        advance=width/len(text)
        for i,glyph in enumerate(text):
            for line in strokes[glyph]:
                def point(pair):
                    a=int(pair[0])/6.
                    v={'0':0.,'1':1.,'5':.5,'9':-.19}[pair[1]]
                    return (x-width*.5+(i+.15+.7*a)*advance,-.209+v*h*.367,base+v*h)
                pts=list(map(point,line.split()))
                for p,q in zip(pts,pts[1:]):
                    f.tube(p,q,.0155 if h<.33 else .019,c,0,5)
    red='89403e'
    for sign in (-1,0,1):
        size=length*.264 if not sign else length*.293
        x=length*(.5+sign*.278)
        c='615664' if not sign else 'a3b8c1'
        f.face([(x-size/2,-.242,3.052),(x+size/2,-.242,3.052),(x+size/2,-.016,3.67),(x-size/2,-.016,3.67)],c,19)
        for z,t in [(3.04,-.258),(3.681,-.02)]:
            f.box(x,t,z,size+.012,.027,.023,red,19)
        text=['ШИНЫ','ШИНКО','ДИСКИ'][sign+1]
        letter(text,x,size*.79,3.175,.341 if not sign else .302,'e8ded6' if not sign else '8b8385')

def dn_tire(f,x,y,z,r,shade):
    # Treads have raised shoulders, a hollow bore and a recessed inner wall.
    n=16
    profile=[(.54,0),(.85,.004),(.996,.032),(1.,.153),(.92,.194),(.65,.206),(.54,.193)]
    def point(k,j):
        a=2*pi*k/n
        v,h=profile[j]
        return (x+r*v*cos(a),y+r*v*sin(a),z+h)
    for k in range(n):
        for j in range(len(profile)):
            h=(j+1)%len(profile)
            tint='181c1c' if j==6 else col(shade,1.11 if j==3 else 1)
            f.face([point(k,j),point(k+1,j),point(k+1,h),point(k,h)],tint)

def dn_workshop(b):
    p=b['outline']
    a,b0=p[2],p[3]
    angle=atan2(b0[1]-a[1],b0[0]-a[0])
    length=math.dist(a,b0)
    depth=math.dist(b0,p[0])
    r=random.Random(607)
    f=Form()
    f.frame(*a,angle)
    f.box(length*.5,depth/2,.01,length,depth,.173,'87837a',5)
    # The working entrance is on the long wall facing the parking yard.
    for j in range(4):
        u=p[(j+2)%4];v=p[(j+3)%4]
        f.frame(*u,atan2(v[1]-u[1],v[0]-u[0]))
        L=math.dist(u,v)
        for lo,hi in ([(0,5.43),(7.15,L)] if j==0 else [(0,L)]):
            f.box((lo+hi)/2,.042,.127,hi-lo,.087,2.963,'c9cac6',7)
            N=round((hi-lo)/.126)
            for i in range(N):
                x=lo+(i+.45)*(hi-lo)/N
                f.box(x,-.009,.134,.035,.025,2.878,r.choice(['c8cac4','bcbdbb','c1c2bf']),19,27)
        # Low maroon mansard edge protecting the shallow metal roof.
        f.face([(-.224,-.274,2.971),(L+.224,-.274,2.971),(L+.003,.013,3.719),(-.003,.013,3.719)],'823f3f',7)
        f.box(L/2,-.264,2.901,L+.525,.065,.088,'743533',19)
        f.box(L/2,.047,3.692,L+.077,.147,.083,'9c5448',19)
        for i in range(int(L/.113)+1):
            if j<2 and L*.065<i*.113<L*.935:continue
            f.tube((i*.113,-.276,2.987),(i*.113,.01,3.71),.014,'944a4b',19,5)
        if j<2:dn_header(f,L)
        if j==1:
            # Barred window, two lights, pale surround on the street side.
            x=L*.823
            f.box(x,-.048,1.231,1.411,.087,1.558,'e1ded3',19)
            for k in (-1,1):
                f.box(x+k*.328,-.104,1.303,.606,.036,1.414,'454c4d',14)
                for t in (-1,1):
                    f.tube((x+.323*k-.293*t,-.177,1.327),(x+.323*k+.293*t,-.177,2.679),.011,'c7c4b5',19,5)
            f.box(x,-.129,1.187,1.566,.24,.065,'b4b6b2',19)
            for i in range(-6,7):
                f.box(x+i*.104,-.163,1.293,.013,.023,1.438,'cbc7bc',19)
            for h in (1.31,1.902,2.694):f.box(x,-.159,h,1.36,.031,.026,'c7c5b8',19)
            # Duckboards to the path beside the parking apron.
            for i in range(24):
                f.box(5.78+i*.165,-.622,.082+r.uniform(0,.015),.149,1.105,.069,r.choice(['897a60','a39178','83735e']),8)
        if j==2:
            f.box(2.67,-.43,2.45,3.83,1.13,.114,'863f3a',7)
            for x in (1.,4.32):f.tube((x,-.865,.06),(x,-.865,2.47),.044,steel,19,6)
    f.frame(*a,angle)
    f.box(length*.5,depth/2,3.063,length-.01,depth-.01,.593,'bfc1ba',7)
    for j in range(19):
        f.box(.37+j*(length-.74)/18,depth/2,3.643,.029,depth-.127,.059,'a3a7a4',19)
    f.box(6.29,.041,2.396,1.76,.092,.684,'8c918c',7)
    f.box(6.29,-.386,2.482,2.74,.968,.121,'91413b',19)
    f.box(6.29,-.872,2.419,2.76,.034,.118,'6e302f',19)
    f.box(6.29,2.324,.161,2.624,.108,2.798,'252723',5)
    for x in (5.402,7.177):
        f.box(x,1.171,.17,.097,2.384,2.331,'494945',5)
        f.box(x,-.049,.151,.088,.123,2.31,'6e7679',19)
    f.box(7.169,-.637,.173,.083,1.17,2.227,'777d80',7)
    f.box(6.29,-.37,.037,1.84,.75,.141,'95917f',5)
    f.box(1.34,-.057,.129,1.014,.068,2.109,'6e746c',19)
    f.box(1.34,-.093,.164,.903,.039,2.03,'a5a5a0',7)
    f.box(1.652,-.148,1.122,.128,.048,.034,coal,19)
    for x in (2.8,8.11):f.box(x,-.136,2.791,.241,.229,.117,'e2dcbf',16)
    for x,y,n in [(1.41,-1.337,5),(2.31,-1.44,6),(3.13,-1.44,5),(4.03,-1.29,7),(3.88,-2.069,3),(2.784,-2.085,4)]:
        for j in range(n):
            dn_tire(f,x+r.uniform(-.037,.037),y+r.uniform(-.036,.036),.106+.204*j,
                    r.uniform(.33,.384),r.choice(['323533','2d302e','363937']))
    # Open steel storage rack and a few metal rims.
    for x in (7.95,10.04):
        for y in (-1.213,-.485):f.box(x,y,.077,.044,.044,1.966,'53443a',19)
    for h in (.21,.778,1.326,2.025):f.box(8.995,-.85,h,2.14,.78,.042,'68584b',19)
    for k in range(4):
        x=8.27+.46*k
        f.tube((x,-.739,.488),(x,-1.112,.488),.231,'888d87',19,16,caps=True)
        f.tube((x,-1.14,.488),(x,-1.105,.488),.165,'423c36',19,14,caps=True)
    return f

def dn_corner(b):
    # Two-storey plaster houses and a taller background block beyond the
    # junction. Each retains its own OSM dimensions, palette and window grid.
    p=b['outline']
    way=b['id']
    stone,skirt,roof,tier,windows={
        88435896:('c7c7bb','8c8a7a','777d7b',3.34,11),
        88435908:('ada88d','868372','737770',3.21,11),
        88435976:('bd8f5f','8e8579','655d50',3.17,4),
        88435969:('dacb9e','ada28d','747775',3.28,10),
        88435915:('bdad89','89887f','74706b',2.91,32)
    }[way]
    f=Form()
    r=random.Random(way)
    levels=b['levels']
    height=.74+levels*tier
    pale=way==88435896
    lengths=[math.dist(p[j],p[(j+1)%4]) for j in range(4)]
    for j,L in enumerate(lengths):
        a,c=p[j],p[(j+1)%4]
        f.frame(*a,atan2(c[1]-a[1],c[0]-a[0]))
        f.box(L*.5,.112,-.06,L,.241,height+.07,stone,5)
        f.box(L*.5,.082,-.184,L+.043,.256,.883,skirt,5)
        for x in (.24,L-.24):
            f.box(x,-.077,.521,.331,.133,height-.72,col(stone,1.024),5)
        for z,d,h,color in [(height-.186,.368,.17,'875a3c' if pale else '827766'),
                           (height-.052,.488,.117,'73523f' if pale else '99917b'),
                           (height+.025,.627,.102,roof)]:
            f.box(L*.5,-.006,z,L+d,d,h,color,19)
        f.box(L*.5,-.051,tier+.681,L+.06,.116,.092,col(stone,.88),5)
        if pale:
            # Surface pipe carried around both sides of the corner.
            f.tube((0,-.17,3.34),(L,-.17,3.34),.039,'ad8434',19,8)
        f.tube((.168,-.18,.326),(.168,-.18,height+.008),.079,'888b80',19,8)
        f.tube((.168,-.18,.326),(.168,-.42,.169),.079,'747973',19,8)
        major=L>18 or (L>13.5 and way==88435976)
        count=windows if major else (4 if L>13 else 3)
        step=(L-1.95)/count
        for col0 in range(count):
            x=.975+(col0+.5)*step
            for level in range(levels):
                base=.74+level*tier
                z=base+(.62 if pale else .67)
                is_door=major and j%3==0 and col0 in [count//4,3*count//4] and not level
                if is_door:
                    f.box(x,-.063,.12,1.36,.142,2.505,'736c61',5)
                    f.box(x,-.148,.183,1.121,.043,2.281,'455652',19)
                    f.box(x,-.601,2.649,1.88,1.38,.13,'88847a',19)
                    f.box(x,-.544,.024,1.771,1.1,.152,skirt,5)
                    continue
                width=1.41 if pale else 1.327
                h=1.783 if pale else (1.551 if levels>=5 else 1.693)
                f.box(x,-.057,z-.074,width+.157,.118,h+.161,'e1d6bc' if pale else col(stone,1.121),5)
                f.box(x,-.107,z-.02,width+.031,.082,h+.052,'4c4941')
                f.panel(x,-.151,z,width,h,white,12,r.randrange(32))
                f.box(x,-.161,z,.044,.047,h,'d9d1bf',19)
                f.box(x,-.143,z-.093,width+.249,.266,.069,'d5cfc1',19)
                if pale and level==1:
                    f.box(x,-.149,z+h+.066,width+.411,.214,.097,'e5d7b9',5)
                    f.face([(x-.9,-.188,z+h+.16),(x+.9,-.188,z+h+.16),(x,-.188,z+h+.42)],'e1d4ba',5)
                if not level and (pale or r.random()<.32):
                    for u in range(-3,4):f.box(x+u*.189,-.201,z,.018,.023,h,'584f44',19,15)
                    f.box(x,-.199,z+.618,width,.031,.031,'554e43',19)
            if pale or col0%2==0:
                f.box(x,-.08,.191,.557,.093,.267,'514e43')
        if j==2 and way in (88435896,88435976,88435908):
            f.box(L-.751,-.153,3.514,.908,.092,.313,'29496b',13)
            for t in (-1,1):f.box(L-.751+t*.193,-.212,3.627,.278,.024,.064,'cbcbbc',0)
    # Hipped zinc roof, raised seams, chimney caps and rainheads.
    j=lengths.index(max(lengths))
    a,c=p[j],p[(j+1)%4]
    theta=atan2(c[1]-a[1],c[0]-a[0])
    f.frame(*a,theta)
    w,d=lengths[j],lengths[(j+1)%4]
    h=height+.11
    rise=1.39 if levels==2 else .85
    u=min(w*.41,d*.429)
    A=(-.31,-.31,h);B=(w+.31,-.31,h);C=(w+.31,d+.31,h);D=(-.31,d+.31,h)
    E=(u,d/2,h+rise);F=(w-u,d/2,h+rise)
    for pts in [(A,B,F,E),(B,C,F),(C,D,E,F),(D,A,E)]:
        f.face(pts,roof,7)
    for a,c in [(A,E),(D,E),(C,F),(B,F),(E,F)]:
        f.tube(a,c,.056,'94968e',19,6)
    for k in range(1,round(w/.78)):
        x=.78*k
        t=min(1.,x/u,(w-x)/u)
        for side in (-1,1):
            f.tube((x,d/2+side*(d/2+.31),h+.017),
                   (x,d/2+side*(d/2+.31)*(1-t),h+rise*t+.017),.014,'91948a',19,4)
    for k in range(max(1,round(w/12))):
        x=(k+.51)*w/max(1,round(w/12))
        f.box(x,d*.53,h,.682,.77,rise+.534,'977c64',6)
        f.box(x,d*.53,h+rise+.53,.783,.862,.098,'807a72',5)
    return f

def dunayka_building(b):
    key=b['id']
    if key==95867607:return dn_workshop(b)
    if key==95867625:return river_pump(b)
    if key in [88435896,88435908,88435976,88435969,88435915]:return dn_corner(b)
    return None

def river_plants(start):
    """Low willows, emergent sedge, occasional reed heads and broken stone.
    Local 40-section clusters bound the draw distance. Contact heights use
    the exact same toe, lip and water profile as the ground mesh generator.
    """
    f=Form()
    rows=world['river']
    heights=world['stage']
    rand=random.Random(143+start)
    u=rand.uniform
    ox,oy=rows[start][1]
    anchor=elevation(ox,oy)+.01028
    bx,by,theta=world['props']['Dunayka footbridge'][0][:3]
    def stone(x,y,z):
        a=u(0,2*pi)
        w=u(.119,.415)
        v=u(.57,1.29)*w
        h=u(.31,.86)*w
        f.frame(x-ox,y-oy,a,z-anchor)
        base=[];cap=[]
        for j in range(6):
            t=pi*j/3
            d=u(.85,1.18)
            base.append((d*w*cos(t),d*v*sin(t),-h*.6))
            cap.append((d*.68*w*cos(t)+.04,d*.67*v*sin(t),h*u(.33,.81)))
        c=rand.choice(['716c5a','77766d','615e53','827b6c','43443a'])
        for j in range(6):
            f.face([base[j-1],base[j],cap[j],cap[j-1]],col(c,u(.74,1.06)),5)
            f.face([cap[j-1],cap[j],(0,0,h)],col(c,1.17),5)
    def rush(x,y,z,h):
        f.frame(x-ox,y-oy,u(0,2*pi),z-anchor)
        for j in range(15):
            a=j*2.4+u(-.4,.4)
            radius=u(.01,.27)
            dx,dy=cos(a),sin(a)
            w=u(.017,.040)
            def p(d,v,k):
                return (dx*(radius+d)-w*k*dy,dy*(radius+d)+w*k*dx,v)
            reach=u(.12,.43)
            top=h*u(.71,1.11)
            c=col(rand.choice(['778234','8a9440','6a742a','8b8536','6b8040']),u(.77,1.17))
            f.face([p(0,-.21,-1),p(0,-.21,1),p(reach*.41,top*.69,.51),p(reach*.41,top*.69,-.51)],col(c,.75),17,[(0,0),(1,0),(1,.68),(0,.68)])
            f.face([p(reach*.41,top*.69,-.51),p(reach*.41,top*.69,.51),p(reach,top,0)],c,17,[(0,.68),(1,.68),(.5,1)])
            if j==0 and top>.76:
                f.tube((0,0,-.14),(.035,-.04,top*1.12),.008,'797437',0,4)
                f.tube((.035,-.04,top*1.12),(.049,-.052,top*1.12+.172),.017,'5e4225',0,6,.012,True)
    def sprout(x,y,z,h):
        f.frame(x-ox,y-oy,u(0,2*pi),z-anchor)
        for j in range(10):
            a=j*2.4
            top=Vector((cos(a)*h*u(.21,.64),sin(a)*h*u(.21,.64),u(.32,.96)*h))
            base=Vector((0.,0.,-.21))
            f.tube(base,top,.016,'63543d',8,4,.004)
            span=Vector((-sin(a),cos(a),u(-.5,.5)))*.53*h
            lower=top*.29
            upper=top*1.3
            f.face([lower-span,lower+span,upper+span*.69,upper-span*.69],
                   col(rand.choice(['c9dfa7','e1dc98','c0cc83']),u(.73,1.16)),10,atlas((j+1)%3,2,2,.007))
    for i in range(start,min(len(rows)-1,start+40)):
        for j,k in ((0,1),(3,2)):
            high=Vector((*rows[i][j],elevation(*rows[i][j])+.072))
            toe=Vector((*rows[i][k],heights[i]-.034))
            # Keep the ramp and abutments clear.
            if abs(-(toe.x-bx)*sin(theta)+(toe.y-by)*cos(theta))<1.98:continue
            if rand.random()<.31:stone(*high.lerp(toe,u(.67,.995)))
            if sin(i*.62+2*j)+u(-1.,1.)>-.47:
                for n in range(rand.randint(1,3)):
                    t=u(.72,.99)
                    x,y,z=high.lerp(toe,t)
                    rush(x+u(-.24,.24),y+u(-.25,.25),z-.096,u(.31,.88))
            if rand.random()<.47:
                pt=high.lerp(toe,u(.115,.43))
                sprout(pt.x,pt.y,pt.z-.12,u(.83,2.21))
            if rand.random()<.76:
                pt=high.lerp(toe,.066)
                rush(*pt,u(.21,.65))
    return f
