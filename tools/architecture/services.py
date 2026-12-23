"""Two small service structures above the Dunayka. Dimensions in metres.

Use the March 2026 yard photographs for the working face and the 2025
panoramas for the street return. Keep these two elevations independent.
See services_evidence.md for visibility, dates and interpretation.
"""
from math import atan2, cos, dist, pi, sin
from random import Random

import shops
from details import FRAME, TAR, CAST, GALVANISED, ENAMEL, span, square_frame, louvre

TYRE, PUMP = 95867607, 95867625
IDS = {TYRE, PUMP}
RUST, IRON, CHROME, RUBBER = '704d3e', '454645', 'babbb6', '28292a'


def cable(f, a, b, drop, r=.011, color='282927', n=6):
    prev=a
    for i in range(1,n+1):
        t=i/n
        x,y,z=[u+(v-u)*t for u,v in zip(a,b)]
        pt=(x,y,z-4*drop*t*(1-t))
        f.tube(prev,pt,r,color,0,5)
        prev=pt


def tyre(f,x,y,z,r=.321,w=.213,laying=False):
    # Shoulder bevel, two circumferential channels and a hollow bead.
    # Section winding is clockwise in the axial/radial cross-section.
    n=18
    section=[(-.50,.545),(-.50,.81),(-.43,.943),(-.34,1),(-.13,1),(-.09,.965),
             (-.055,1),(.15,1),(.192,.962),(.228,1),(.356,1),(.431,.934),(.50,.787),(.50,.545)]
    def axle(i,k):
        a,b=section[k]
        u=r*b*cos(i*2*pi/n)
        v=r*b*sin(i*2*pi/n)
        return (x+u,y+v,z+a*w) if laying else (x+a*w,y+u,z+v)
    for j in range(len(section)):
        color=RUBBER if j in (0,1,11,12) else ('181817' if j in (4,5,7,8,13) else '313232')
        k=(j+1)%len(section)
        for i in range(n):
            f.face([axle(i,j),axle(i+1,j),axle(i+1,k),axle(i,k)],color)


def storage(s,d,rng):
    # Angle iron, open at the back. The door and its landing are to the right.
    x0,x1=-.658,.696
    y0,y1=-1.079,-.321
    for i,x in enumerate((x0,x1)):
        for j,y in enumerate((y0,y1)):
            s.box(x,y,.062,.042,.024,2.197,RUST,FRAME)
            s.box(x+(-1)**i*.013,y+(-1)**j*.023,.062,.016,.044,2.19,'654537',FRAME)
            d.box(x,y,.066,.123,.138,.049,IRON,19)
        d.tube((x,y0,.179),(x,y1,1.522),.013,'725347',FRAME,5)
    for z in (.149,.843,1.538,2.227):
        for y in (y0,y1):
            s.box(.019,y,z,1.391,.036,.046,'745242',FRAME)
            for x in (x0,x1):
                d.tube((x,y-.027,z+.023),(x,y-.035,z+.023),.012,'a89f84',19,6,caps=True)
        for x in (x0,x1):
            s.box(x,-.70,z,.044,.762,.046,'6a493a',FRAME)
        for i in range(4):
            d.box(.018,-.442-i*.17,z+.006,1.256,.128,.029,rng.choice(('776857','877662','705e4d')),shops.WOOD)
    for level,count in enumerate((4,5,4)):
        for i in range(count):
            x=-.478+.235*i+(level==2)*.17
            r=.297+rng.uniform(-.013,.018)
            tyre(s,x,-.70+rng.uniform(-.033,.026),.193+level*.695+r,r,.212)
    for j in range(3):
        tyre(s,-1.16+rng.uniform(-.02,.018),-.785+.014*j,.121+j*.209,.336,.211,True)


def painted(f,text,x,y,z,w,h,color,depth=.007,slope=0,lean=0,tag=ENAMEL):
    """Tessellate the front of the painted glyphs only, in the current frame."""
    temp=type(f)()
    shops.letters(temp,text,x,y,z,w,h,color,depth=depth,lean=lean)
    for indices,finish in zip(temp.faces,temp.tags):
        if finish==shops.LIGHT:
            f.face([(a,b+slope*(t-z),t) for a,b,t in (temp.verts[i] for i in indices)],color,tag)


def fascia(s,d,L,face):
    # Each elevation has a 749 mm tall folded cap. Mitre both eave ends.
    def skin(x,y,z,w,h,tone,k,shift=.367):
        yy=y+shift*h
        s.face([(x,y,z),(x+w,y,z),(x+w,yy,z+h),(x,yy,z+h)],tone,k,
               [(x,z),(x+w,z),(x+w,z+h),(x,z+h)])
    s.face([(-.274,-.274,2.97),(L+.274,-.274,2.97),(L,0,3.719),(0,0,3.719)],
           '913e38',7,[(-.274,0),(L+.274,0),(L,.795),(0,.795)])
    s.face([(0,.025,2.97),(L,.025,2.97),(L+.274,-.274,2.97),(-.274,-.274,2.97)],'664841',19)
    s.box(L/2,-.269,2.951,L+.553,.038,.049,'702e2b',FRAME)
    s.box(L/2,.012,3.694,L+.071,.078,.06,'823a34',FRAME)
    for i in range(round(L/.151)):
        u=(i+.5)*L/round(L/.151)
        if face==0 and u>4.02:continue
        if face==1 and L*.067<u<L*.933:continue
        d.tube((u,-.275,2.993),(u,-.016,3.698),.012,'85403c',FRAME,5)
    if face==0:
        skin(4.026,-.291,2.995,L-4.037,.703,'ec670d',ENAMEL)
        x=(L+4.025)/2
        for du,dz in ((.028,-.037),(-.013,.021)):
            painted(s,'ШИНОМОНТАЖ',x+du,-.263+.367*dz+.004*(du<0),3.104+dz,7.23,.467,'352e36',slope=.367)
        painted(s,'ШИНОМОНТАЖ',x,-.274,3.104,7.226,.467,'fff8ed',slope=.367)
        for i in range(17):
            u=4.076+i*(L-4.139)/16
            for z in (3.031,3.665):
                y=-.292+.367*(z-2.995)
                d.tube((u,y+.01,z),(u,y-.008,z),.011,'98421b',19,7,caps=True)
    if face==1:
        for i,word in enumerate(('ШИНЫ','Шинко','ДИСКИ')):
            w=L*(.263 if i==1 else .287)
            x=L*(.222+i*.278)
            skin(x-w*.5,-.259,3.052,w,.619,'756373' if i==1 else 'a7bcc2',ENAMEL)
            painted(s,word,x,-.229,3.177,w*.839,.355 if i==1 else .307,
                    'ebdecc' if i==1 else '926565',slope=.367,lean=.149 if i==1 else .012)
            for u in (x-w*.5,x+w*.5):
                d.tube((u,-.264,3.053),(u,-.039,3.679),.016,'793d36',FRAME,6)


def led_panel(s,d):
    # Original 5 x 7 dot lettering. The image catches the display mid-scroll.
    columns={'Л':[4,10,10,17,17,17,17],'Е':[31,16,16,30,16,16,31],
             'Г':[31,16,16,16,16,16,16],'К':[17,18,20,24,20,18,17],
             'О':[14,17,17,17,17,17,14],'В':[30,17,17,30,17,17,30],
             'Й':[10,4,17,19,21,25,17],'Ш':[21,21,21,21,21,21,31],
             'И':[17,17,19,21,25,17,17],'Н':[17,17,17,31,17,17,17],
             'М':[17,27,21,21,17,17,17],'Т':[31,4,4,4,4,4,4],
             'А':[14,17,17,31,17,17,17],'Ж':[21,21,21,14,21,21,21]}
    s.box(6.127,-.092,2.451,2.906,.142,.42,'422727',FRAME)
    s.panel(6.127,-.166,2.482,2.848,.359,'241c1e',0)
    square_frame(s,6.127,-.17,2.451,2.906,.42,.03,.026,IRON)
    for k,letter in enumerate('ЛЕГКОВОЙ ШИНОМОНТАЖ'):
        for i,mask in enumerate(columns.get(letter,())):
            for j in range(5):
                if mask&(16>>j):
                    d.panel(4.771+(k*6+j)*.024,-.17,2.763-.038*i,.017,.024,'cc3623',shops.LIGHT)
    for i in range(3):
        u=4.699+i*1.431
        d.box(u,-.077,2.407,.046,.151,.052,'756961',19)
        d.box(u,-.079,2.872,.047,.142,.084,'856b5d',19)
    for u in (3.31,7.91):
        s.box(u,-.26,2.687,.253,.093,.193,'292d2c',FRAME)
        d.box(u,-.132,2.77,.046,.236,.045,IRON,FRAME)
        d.panel(u,-.312,2.719,.208,.13,'dde1da',shops.LIGHT)
        d.panel(u,-.314,2.755,.14,.062,'e5d8ac',16)
    cable(d,(3.31,-.22,2.79),(4.702,-.119,2.862),.163)
    cable(d,(7.92,-.215,2.783),(9.575,-.035,2.944),.253)
    cable(d,(7.92,-.215,2.783),(7.52,-.116,2.829),.081)

def grated_threshold(s,d,x):
    """Expanded steel over a shallow ramp. Crop each diagonal at the same edge."""
    a,b=x-.942,x+.942
    h=lambda y:.187+.087*y
    def p(u,v):return (u,v,h(v))
    s.face([p(a,-1.31),p(b,-1.31),p(b,.02),p(a,.02)],'454547',19)
    for u in (a,x,b):
        s.tube(p(u,-1.315),p(u,.03),.032,'6d655f',FRAME,5)
    for y in (-1.31,-.698,-.025):
        d.box(x,y,h(y)-.014,1.901,.048,.032,'72685f',19)
    for sign in (-1,1):
        for i in range(32):
            offset=.109*i
            v0=max(0,offset-1.884)
            v1=min(1.31,offset)
            if v1<v0+.021:continue
            def end(v):
                y=v-1.31
                return x+sign*(offset-v-.942),y,h(y)+.006
            u,v,z=end(v0)
            w,r,t=end(v1)
            d.face([(u-.011,v,z),(u+.011,v,z),(w+.011,r,t),(w-.011,r,t)],'928d80',19)
    s.box(x,-.026,.056,1.916,.143,.148,'9e9889',CAST)
    s.box(x,-1.299,.015,1.9,.063,.061,'64594d',19)


def balancer(s,d,x,y):
    """Blue bench, hood, control panel, old steel wheel and service hose."""
    blue,light='28517c','49769e'
    s.box(x,y,.21,.638,.761,.823,blue,ENAMEL)
    d.box(x,y,.187,.691,.823,.119,IRON,19)
    s.box(x,y,1.018,.686,.821,.095,'252929',FRAME)
    d.box(x-.181,y+.343,1.059,.093,.115,.501,IRON,19)
    s.box(x-.14,y+.323,1.436,.428,.147,.239,blue,ENAMEL)
    d.panel(x-.14,y+.246,1.469,.372,.173,'202721')
    for i in range(5):
        d.panel(x-.256+i*.058,y+.24,1.497,.023,.021,'ef9a4b',16)
    s.tube((x+.299,y,.812),(x+.907,y,.812),.043,'a4a59d',19,9,caps=True)
    tyre(d,x+.537,y,.812,.324,.231)
    d.tube((x+.418,y,.812),(x+.68,y,.812),.167,'8e908d',19,12,caps=True)
    d.tube((x+.65,y,.812),(x+.747,y,.812),.094,IRON,19,10,caps=True)
    for i in range(6):
        y0=y+.102*cos(i*pi/3)
        z=.812+.102*sin(i*pi/3)
        d.tube((x+.678,y0,z),(x+.685,y0,z),.026,'232627',0,7,caps=True)
    for t in (.516,.576,.636,.696,.756,.816):
        d.box(x-.166,y-.383,t,.122,.012,.019,light,19)
    cable(d,(x+.245,y-.377,.851),(x-.342,y-.488,.719),.55,.02)


def bay(s,d):
    x=6.095
    # Cut a true opening with an interior beyond the reveals. Interior corners
    # are concealed behind the jambs. Keep it possible to look well off axis.
    shops.recess(s,x,.18,1.8,2.242,0,.234,'d2cbc0',FRAME)
    shops.indoor(s,x,.228,.179,4.418,2.651,5.414,'999891','92948b','968e80','c0beb8')
    s.panel(x-1.551,.228,.182,1.309,2.652,'807f71',shops.ROOM,reverse=True)
    s.panel(x+1.551,.228,.182,1.309,2.652,'807f71',shops.ROOM,reverse=True)
    s.panel(x,.228,2.421,1.81,.414,'918f84',shops.ROOM,reverse=True)
    for j in range(12):
        d.box(x,.326+.451*j,.178,4.415,.009,.004,'67685e',FRAME,16)
    for j in range(9):
        d.box(x-1.804+.451*j,2.935,.178,.008,5.392,.004,'66675e',FRAME,16)
    for z in (.291,1.012,1.754):
        s.box(7.293,5.293,z,1.804,.544,.048,'6b685a',FRAME)
    for u in (6.406,8.183):
        s.box(u,5.295,.18,.037,.052,2.141,IRON,FRAME)
    for j in range(3):
        tyre(d,6.845,5.314,.438+j*.718,.304,.209,True)
        tyre(d,7.682,5.315,.44+j*.718,.309,.203,True)
    balancer(s,d,5.397,3.142)
    s.box(7.496,2.221,.209,.644,.819,.751,'284d76',ENAMEL)
    s.box(7.516,2.495,.925,.151,.168,1.135,'21446a',ENAMEL)
    s.box(7.526,2.19,1.939,.136,.746,.129,'2e4c77',ENAMEL)
    d.tube((7.525,1.931,1.597),(7.525,1.931,1.978),.041,CHROME,19,8)
    s.tube((7.496,2.115,.917),(7.496,2.115,1.019),.337,'999d97',19,14,caps=True)
    for i in range(4):
        d.box(7.496+.267*cos(i*pi/2),2.111+.267*sin(i*pi/2),1.003,.078,.08,.117,IRON,19)
    for u,v in ((5.261,1.923),(6.746,4.081)):
        d.box(u,v,2.751,1.334,.223,.063,'9e9c8e',19)
        d.box(u,v,2.731,1.209,.152,.038,'eff1de',shops.LIGHT)
    s.box(6.456,1.868,.233,.261,.698,.106,'9d3527',ENAMEL)
    d.tube((6.456,2.119,.29),(6.571,2.783,1.052),.021,'a34132',FRAME,6)
    d.tube((6.414,2.783,1.052),(6.724,2.783,1.052),.026,RUBBER,0,6)
    for u in (6.336,6.577):
        for v in (1.594,2.144):
            d.tube((u-.027,v,.263),(u+.027,v,.263),.081,RUBBER,0,8,caps=True)
    cable(d,(5.592,5.493,2.149),(6.989,5.475,1.98),.704,.026,'9b402c')
    cable(d,(5.31,5.472,2.172),(5.827,5.394,1.81),1.39,.016,'333735')
    for u in (5.188,7.002):
        s.box(u,-.023,.13,.106,.128,2.285,'d4cebc',FRAME)
        d.box(u,-.087,.181,.021,.029,2.223,'807d74',19)
    s.box(x,-.029,2.385,1.919,.137,.072,'b9b2a3',FRAME)
    # Wall notice and small fittings along the jamb.
    d.box(4.754,-.049,1.361,.279,.029,.372,'eae9df',FRAME)
    d.tube((4.754,-.065,1.605),(4.754,-.072,1.605),.081,'339793',ENAMEL,16,caps=True)
    for i in range(3):d.box(4.751,-.069,1.42+.034*i,.116+.036*i,.008,.007,'687979',FRAME)
    for i in range(3):
        u=4.141+.123*i
        d.tube((u,-.054,1.251),(u,-.158,1.187),.011,IRON,19,6)
        d.tube((u,-.158,1.187),(u,-.169,1.232),.011,IRON,19,6)
    grated_threshold(s,d,x)


def leaf(s,d):
    # This frame is aligned with the hinge, positive X pointing into the yard.
    s.box(.601,0,.203,1.215,.073,2.169,'555958',FRAME)
    square_frame(s,.604,-.039,.203,1.202,2.161,.045,.037,'404344')
    square_frame(d,.604,.041,.203,1.202,2.161,.046,.037,'565550')
    for i in range(1,9):
        z=.223+i*.234
        d.box(.6,-.049,z,1.148,.025,.033,'62645e',FRAME)
        d.box(.6,.043,z,1.141,.017,.025,'797974',19)
    s.tube((.036,-.067,.307),(1.157,-.067,.867),.028,IRON,19,5)
    for z in (.311,1.196,2.034):
        d.tube((0,.026,z),(0,.026,z+.172),.03,'403629',19,8,caps=True)
    for sign in (-1,1):
        d.box(1.146,sign*.066,1.133,.126,.051,.052,'aa8459',19)
        d.box(1.068,sign*.071,1.171,.044,.05,.105,'a88b57',19)
    for i,j in enumerate((.264,.179,.202)):
        d.box(.64,.041,1.741+i*.051,j,.012,.014,'a4a297',FRAME)
    d.box(.566,.05,.303,.452,.023,.036,'805f46',FRAME)

def workshop(s,d,b):
    g=s.storefront=type(s)()
    rng=Random(3307)
    for k in range(4):
        L=shops.frame(s,d,g,b,(k+2)%4)
        window={1:(L*.821,1.117,1.394,1.523),3:(L*.772,1.353,1.224,1.148)}.get(k)
        holes=[]
        if k==0:holes=[(.839,1.855,.155,2.145),(5.195,6.995,.18,2.422)]
        if window:
            x,z,w,h=window
            holes=[(x-w*.5,x+w*.5,z,z+h)]
            shops.recess(s,x,z,w,h,0,.199,'8a8c85')
            shops.glazed(s,d,g,x,.119,z,w,h,2,(h*.696,),'bebeb0',shops.FROST,.051)
            s.panel(x,.254,z-.02,w+.165,h+.1,'3b474f',shops.ROOM)
            square_frame(s,x,-.028,z-.039,w+.077,h+.078,.037,.091,'cac7b8')
            s.box(x,-.083,z-.069,w+.149,.209,.062,'999d94',19)
            for j in range(13):
                u=x+(j-6)*w/13
                d.box(u,-.163,z,.013,.018,h,'b9b9aa',FRAME)
            for v in (.048,h*.429,h-.047):
                d.box(x,-.168,z+v,w+.036,.032,.023,'c5c3b4',FRAME)
            for u in (x-w*.48,x+w*.48):
                for v in (.05,h-.06):d.box(u,-.085,z+v,.036,.166,.032,IRON,19)
        s.box(L/2,.083,-.183,L,.179,.326,'827f75',5)
        shops.wall(s,L,3.116,'c3c5c2',GALVANISED,holes,.141)
        n=round(L/.119)
        for i in range(n):
            x=L*(i+.5)/n
            z0=.144
            for a,b2,low,top in [*holes,(0,L,2.969,2.97)]:
                if x<a-.013 or x>b2+.013:continue
                if low-z0>.047:
                    for dx,y,tone in ((-.022,-.012,'abaea9'),(.011,-.022,'c6c9c5')):
                        d.box(x+dx,y,z0,.023,.021,low-z0,tone,19,11)
                z0=top
            if i%4==1:
                for v in (.281,1.213,2.892):
                    if not any(a<x<b2 and u<v<z for a,b2,u,z in holes):
                        d.tube((x,-.025,v),(x,-.039,v),.011,'655c50',19,6,caps=True)
        s.box(.012,-.013,.139,.074,.091,2.843,'9ca198',FRAME)
        fascia(s,d,L,k)
        if k==0:
            led_panel(s,d)
            shops.recess(s,1.347,.155,1.016,1.99,0,.091,'848682')
            s.box(1.347,.065,.143,1.017,.051,2.007,'a7aaa5',FRAME)
            square_frame(s,1.347,.011,.136,1.058,2.044,.045,.126,'7f837f')
            for v in (.415,1.816):
                d.tube((.888,-.052,v),(.888,-.052,v+.115),.021,'6f6a59',19,7,caps=True)
            d.box(1.677,-.008,1.046,.047,.121,.124,'585445',FRAME)
            d.box(1.616,-.08,1.091,.157,.028,.025,'4c504e',FRAME)
            s.box(1.347,-.074,.064,1.093,.252,.105,'837f71',5)
            # Worn boards support the approach. Lower the far ends to the graded apron.
            for i in range(24):
                u=.849+i*.174
                h=.049+min(1,u*.2)*.063+rng.uniform(-.008,.008)
                s.box(u,-.702,h,.159,1.165+rng.uniform(-.046,.03),.049,
                      rng.choice(('897f69','95866e','a09376','7e705e')),shops.WOOD)
                for y in (-.189,-1.212):
                    d.box(u,y,h+.048,.013,.014,.003,'544737',19)
            for y in (-.192,-1.219):
                d.box(2.841,y,-.081,4.227,.085,.189,'514635',shops.WOOD)
            storage(s,d,rng)
            bay(s,d)
        if k==1:
            for y in (-.16,-.964):d.box(6.502,y,-.041,2.741,.089,.116,'544839',shops.WOOD)
            for i in range(18):
                d.box(5.163+i*.157,-.563,.061+rng.random()*.011,.143,1.083,.061,rng.choice(('948065','a69877','8b775c')),shops.WOOD)
        if k==2:
            louvre(s,d,3.538,-.083,2.162,.679,.317)
            for u in (1.329,L-1.405):
                shops.pipe(s,d,u,2.978,-.126,'989d96',.059)
    L=shops.frame(s,d,g,b,2)
    a,b2=b['outline'][2:4]
    H=dist(b2,b['outline'][0])
    s.box(L/2,H/2,3.544,L,H,.112,'a0a49e',GALVANISED,48)
    for i in range(19):
        s.box(.316+i*(L-.632)/18,H/2,3.639,.024,H-.059,.049,'7d827e',FRAME)
    for y in (.062,H-.069):
        s.box(L/2,y,3.616,L,.114,.099,'7f817c',19)
    shops.exhaust(s,d,7.58,4.798,3.649,.647,.132)
    # The open leaf is a separate obstacle with the same azimuth as this frame.
    pos=s.pos(7.017,-.046,0)
    angle=atan2(b2[1]-a[1],b2[0]-a[0])-1.388
    for f in (s,d):f.frame(*pos[:2],angle)
    leaf(s,d)
    # The rack feet contact the low strip of the terrain west of the door.
    for u in (-.659,.697):
        for v in (-1.077,-.323):
            x,y=a
            s.frame(x,y,angle+1.388)
            s.box(u,v,-.085,.109,.122,.155,'655b50',CAST)

def pump(s,d):
    """Panelised concrete below a shallow bituminous cone. Service fittings inferred."""
    cx,cy,orientation=393.675,-187.58,2.781
    rng=Random(PUMP)
    def local(theta):
        a=orientation+theta
        for f in (s,d):f.frame(cx,cy,a)
    local(0)
    radius=4.425
    n=64
    def at(t,r,z):return (r*sin(t),-r*cos(t),z)
    def course(i,r,z,h,c,k,end=None):
        if end is None:end=r
        a=i*2*pi/n
        b=(i+1)*2*pi/n
        u,v=a*r,b*r
        s.face([at(a,r,z),at(b,r,z),at(b,end,z+h),at(a,end,z+h)],c,k,
               [(u,z),(v,z),(v,z+h),(u,z+h)])
    for i in range(n):
        exposed=1<i<n-2
        if exposed:
            course(i,4.47,-.276,.441,'666961',5)
            course(i,4.47,.165,.338,'979587',CAST,4.456)
            course(i,4.456,.503,.046,'c2bcaa',CAST,4.426)
            course(i,radius,.549,.489,'aaa797',5)
            course(i,radius,1.038,1.412,shops.tint('c6c2ae',.978+.025*sin(i*.62)),5)
        course(i,radius,2.45,1.182,'c6c1ad',5)
    for j in range(16):
        local((j+.5)*pi/8)
        for dx in (-.833,.833):
            d.box(dx,-4.336,.534,.026,.02,3.061,'797966',5)
        v=rng.uniform(.12,.97)
        x=rng.uniform(-.25,.25)
        # Narrow mineral staining underneath the projecting edge.
        d.face([(x-.008,-4.426,3.63-v),(x+.042,-4.426,3.63),(x-.038,-4.426,3.63)],'aaa897',5)
        if j in (0,15):continue
        s.box(0,-4.408,.496,.069,.071,3.161,'b5b09e',CAST)
        d.box(.047,-4.431,.527,.021,.015,3.082,'716f62',5)
        for h in (.704,3.291):
            d.tube((0,-4.442,h),(0,-4.456,h),.025,'797267',19,7,caps=True)
    local(0)
    # Keep the same roof contact surface as the original survey packet.
    s.tube((0,0,3.60),(0,0,3.79),4.548,'a4a292',CAST,64,caps=True)
    s.tube((0,0,3.73),(0,0,3.825),4.58,'736e5f',19,64)
    s.tube((0,0,3.79),(0,0,3.874),4.61,'404341',19,64,caps=True)
    s.tube((0,0,3.86),(0,0,4.28),4.60,'54524e',TAR,64,.43)
    s.tube((0,0,4.251),(0,0,4.28),.438,'575654',TAR,32,caps=True)
    for j in range(32):
        a=j*pi/16
        u,v=at(a,4.588,3.862),at(a,.733,4.252)
        d.tube(u,v,.011,'444441',19,5)
        d.tube(at(a,4.618,3.773),at(a,4.618,3.871),.018,'78796e',19,5)
    # Inspection cover, boxed flashing, raised ribs and two hinge returns.
    s.box(.31,-.933,4.059,1.05,1.23,.25,'413f38',19)
    s.box(.31,-.933,4.309,1.102,1.28,.069,'757469',19)
    for j in range(5):d.box(-.117+j*.218,-.923,4.374,.043,1.17,.022,'8a897b',19)
    for u in (-.035,.65):
        d.tube((u-.079,-.295,4.343),(u+.078,-.295,4.343),.038,'644d3e',19,8,caps=True)
    for i in (-1,1):
        x=i*1.68
        def vent(z):return x,.92,z
        s.tube(vent(3.934),vent(4.189),.389,'343631',TAR,18,.281)
        s.tube(vent(4.181),vent(4.771),.181,'7a7e75',GALVANISED,18)
        s.tube(vent(4.688),vent(4.843),.162,'3b3f3c',19,18)
        s.tube(vent(4.81),vent(4.958),.311,'86877d',19,20,.029,True)
        for j in range(7):
            a=j*2*pi/7
            d.tube((x+.176*sin(a),.92+.176*cos(a),4.737),(x+.226*sin(a),.92+.226*cos(a),4.853),.018,IRON,19,6)
        for z in (4.201,4.628,4.728):d.tube(vent(z),vent(z+.031),.193,'9c9787',19,18)
    # Entrance flat in the cylindrical plan, with dark returns into the cutout.
    s.box(0,-4.354,-.061,1.78,.169,2.548,'918e7f',CAST)
    s.box(0,-4.448,.159,1.541,.123,2.284,'252e29',FRAME)
    square_frame(s,0,-4.488,.153,1.59,2.328,.062,.098,'43524f')
    for i in (-1,1):
        x=i*.363
        s.box(x,-4.509,.186,.719,.079,2.205,'4c6664',ENAMEL)
        for z,h in ((.276,.787),(1.191,1.104)):
            square_frame(d,x,-4.558,z,.625,h,.024,.021,'405958')
        shops.handle(d,i*.094,-4.534,1.04,.242)
        for z in (.407,1.23,2.108):
            d.tube((i*.71,-4.566,z),(i*.71,-4.566,z+.153),.02,'6a6b5c',19,8,caps=True)
    d.box(.041,-4.566,1.156,.05,.076,.031,'978f6a',19)
    s.box(0,-4.602,2.503,1.926,.857,.072,'6f746d',GALVANISED)
    s.box(0,-5.022,2.468,1.961,.05,.106,'535954',FRAME)
    for i in (-1,1):
        s.tube((i*.821,-4.253,2.051),(i*.821,-4.88,2.492),.029,'474d48',19,5)
        d.box(i*.836,-4.521,2.481,.043,.798,.036,'5f604f',19)
    s.box(0,-4.754,-.117,1.872,.829,.273,'999688',5)
    s.box(0,-4.584,.13,1.509,.193,.058,'787665',19)
    d.box(0,-4.459,2.813,.293,.124,.173,'595c54',FRAME)
    d.box(0,-4.543,2.85,.231,.063,.101,'bdb69f',shops.LIGHT)
    # Recessed louvre and maintenance ladder on the less exposed return.
    local(.926)
    louvre(s,d,0,-4.425,2.71,.695,.391)
    local(-.676)
    for sign in (-1,1):
        x=sign*.226
        s.tube((x,-4.701,.632),(x,-4.701,4.419),.022,'76776d',19,7)
        d.tube((x,-4.701,4.418),(x,-4.239,4.432),.022,'70736c',19,7)
        d.tube((x,-4.239,4.432),(x,-4.229,3.861),.022,'76776d',19,7)
        for z in (.799,1.868,3.433):
            d.tube((x,-4.423,z),(x,-4.71,z),.022,'725842',19,7)
            d.box(x,-4.423,z-.085,.091,.036,.17,'696355',FRAME)
    for i in range(12):
        z=.689+i*.285
        s.tube((-.234,-4.704,z),(.234,-4.704,z),.019,'767465',19,7)


def retrofit(b,p,uv,col,norm,offsets,starts,tri,base,kit):
    s=kit['Form']()
    d=kit['Form']()
    if b['id']==TYRE:workshop(s,d,b)
    elif b['id']==PUMP:pump(s,d)
    else:raise KeyError(b['id'])
    return s,d
