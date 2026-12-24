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
    """Three loaded decks, open above the top row. Loose casings below."""
    x0,x1=-1.188,.244
    y0,y1=-1.774,-.968
    for i,x in enumerate((x0,x1)):
        for j,y in enumerate((y0,y1)):
            s.box(x,y,-.053,.042,.024,1.871,RUST,FRAME)
            s.box(x+(-1)**i*.013,y+(-1)**j*.023,-.042,.016,.044,1.85,'654537',FRAME)
            s.box(x,y,-.157,.107,.11,.152,'665b4e',CAST)
            d.box(x,y,-.014,.113,.123,.043,IRON,19)
        d.tube((x,y0,.082),(x,y1,1.502),.013,'725347',FRAME,5)
    for level,z in enumerate((.368,1.051,1.729)):
        for y in (y0,y1):
            s.box(-.472,y,z,1.466,.036,.049,'735044',FRAME)
            for x in (x0,x1):
                d.tube((x,y-.027,z+.023),(x,y-.035,z+.023),.012,'a89f84',19,6,caps=True)
        for x in (x0,x1):d.box(x,-1.371,z,.044,.808,.048,'6a493a',FRAME)
        for i in range(4):
            d.box(-.472,-1.069-i*.199,z+.012,1.377,.169,.034,
                  rng.choice(('776857','877662','705e4d')),shops.WOOD)
        for i in range((5,6,4)[level]):
            x=-1.028+i*.22+(.064,0,.182)[level]
            r=.302+rng.uniform(-.012,.017)
            tyre(s,x,-1.401+rng.uniform(-.041,.032),z+.045+r,r,.21)
    for x in (-.824,-.123):
        for j in range(2):
            tyre(s,x+rng.uniform(-.01,.01),-1.403+rng.uniform(-.03,.01),.101+j*.168,.322,.171,True)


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
    # The front cap is stamped red roofing sheet with two visible lap lines.
    if face==0:
        for z in (3.186,3.433):
            skin(-.102,-.292+.366*(z-2.97),z,4.121,.013,'643032',FRAME)
    for i in range(round(L/.151)):
        u=(i+.5)*L/round(L/.151)
        if face==0 and u>4.02:continue
        if face==1 and L*.067<u<L*.933:continue
        d.tube((u,-.275,2.993),(u,-.016,3.698),.012,'85403c',FRAME,5)
    if face==0:
        skin(4.026,-.291,2.995,L-4.037,.703,'ed7518',shops.CASSETTE)
        x=(L+4.025)/2
        for du,dz in ((.028,-.037),(-.013,.021)):
            painted(s,'ШИНОМОНТАЖ',x+du,-.263+.367*dz+.004*(du<0),3.104+dz,7.23,.467,'352e36',slope=.367,tag=shops.CASSETTE)
        painted(s,'ШИНОМОНТАЖ',x,-.274,3.104,7.226,.467,'fff8ed',slope=.367,tag=shops.CASSETTE)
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
    columns={'Р':[30,17,17,30,16,16,16],'У':[17,17,17,15,1,1,14],
             'З':[14,17,1,6,1,17,14],
             'Г':[31,16,16,16,16,16,16],'К':[17,18,20,24,20,18,17],
             'О':[14,17,17,17,17,17,14],'В':[30,17,17,30,17,17,30],
             'Й':[10,4,17,19,21,25,17],'Ш':[21,21,21,21,21,21,31],
             'И':[17,17,19,21,25,17,17],'Н':[17,17,17,31,17,17,17],
             'М':[17,27,21,21,17,17,17],'Т':[31,4,4,4,4,4,4],
             'А':[14,17,17,31,17,17,17],'Ж':[21,21,21,14,21,21,21]}
    s.box(6.127,-.092,2.451,2.906,.142,.42,'422727',FRAME)
    s.panel(6.127,-.166,2.482,2.848,.359,'241c1e',0)
    square_frame(s,6.127,-.17,2.451,2.906,.42,.03,.026,IRON)
    for k,letter in enumerate('ГРУЗОВОЙ ШИНОМОНТАЖ'):
        for i,mask in enumerate(columns.get(letter,())):
            for j in range(5):
                if mask&(16>>j):
                    d.panel(4.778+(k*6+j)*.024,-.177,2.736-.032*i,.017,.019,'b82c22',shops.LIGHT)
    for i in range(3):
        u=4.699+i*1.431
        d.box(u,-.077,2.407,.046,.151,.052,'756961',19)
        d.box(u,-.079,2.872,.047,.142,.084,'856b5d',19)
    for j in range(28):
        for z in (2.511,2.817):
            d.panel(4.779+j*.099,-.177,z,.062,.009,'98352b',shops.LIGHT)
    for u in (3.31,7.91):
        s.box(u,-.26,2.687,.253,.093,.193,'292d2c',FRAME)
        d.box(u,-.132,2.77,.046,.236,.045,IRON,FRAME)
        d.panel(u,-.312,2.719,.208,.13,'dde1da',shops.LIGHT)
        d.panel(u,-.314,2.755,.14,.062,'e5d8ac',16)
    cable(d,(3.31,-.22,2.79),(4.702,-.119,2.862),.163)
    cable(d,(7.92,-.215,2.783),(9.575,-.035,2.944),.253)
    cable(d,(7.92,-.215,2.783),(7.52,-.116,2.829),.081)

def grated_threshold(s,d):
    """Narrow diamond-mesh trolley ramp serving the open left half of the bay."""
    x,w,run=5.669,.858,1.097
    a,b=x-w/2,x+w/2
    h=lambda y:.189+.093*y
    def p(u,v):return (u,v,h(v))
    s.face([p(a,-run),p(b,-run),p(b,.02),p(a,.02)],'474440',19)
    for u in (a,b):
        s.tube(p(u,-run),p(u,.02),.021,'6d655f',FRAME,6)
        s.box(u,-run*.5,.003,.027,run,.026,'474744',19)
        side=[(u,-run,.012),(u,.014,.012),p(u,.014),p(u,-run)]
        s.face(side if u==b else side[::-1],'534b44',19)
    for y in (-run,-run*.52,-.025):
        d.box(x,y,h(y)-.021,w+.027,.046,.032,'736857',19)
    for sign in (-1,1):
        for i in range(26):
            offset=.082*i
            v0=max(0,offset-w)
            v1=min(run,offset)
            if v1<v0+.021:continue
            def end(v):
                y=v-run
                return x+sign*(offset-v-w*.5),y,h(y)+.007
            u,v,z=end(v0)
            q,r,t=end(v1)
            d.face([(u-.005,v,z),(u+.005,v,z),(q+.005,r,t),(q-.005,r,t)],'8e887c',19)
    s.box(x,-run,-.025,w+.057,.063,.114,'605348',19)
    s.box(6.095,.011,-.061,1.903,.146,.251,'928477',CAST)
    s.box(6.247,-.052,-.052,.207,.218,.213,'8f6244',CAST)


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


def equipment(s,d):
    """January workshop details. Relative arrangement is a sightline estimate."""
    # Cream square tiles with exposed grey side strips, faded conduit and
    # a panel radiator on the light rear wall.
    for i in range(8):
        for j in range(14):
            x=4.316+i*.36
            y=.433+j*.36
            tint=1-.018*((i*31+j*13)%5)-(.07 if j<3 else 0)
            d.box(x,y,.18,.354,.354,.006,shops.tint('b2a58c',tint),shops.FLOOR,16)
    for a,b in (((4.123,5.595,.295),(6.937,5.595,.295)),
                ((5.465,5.591,.299),(5.465,5.591,2.651)),
                ((5.465,5.591,2.651),(8.19,5.591,2.651))):
        d.tube(a,b,.022,'c5beb1',19,6)
    s.box(4.683,5.543,.413,1.179,.126,.647,'bdb8ae',FRAME)
    for j in range(11):d.box(4.175+j*.1,5.468,.428,.084,.052,.609,'ccc6b9',19)
    d.box(5.463,5.536,1.196,.093,.081,.281,'cac6bc',19)
    for j in range(3):d.tube((5.463,5.483,1.242+j*.089),(5.463,5.478,1.242+j*.089),.026,'433f3c',19,8,caps=True)
    d.box(5.993,5.523,1.585,.503,.235,.036,'8d7d65',shops.WOOD)
    for j,c in enumerate(('45413e','dfd3b5','a08d63')):
        d.box(5.852+j*.138,5.5,1.612,.096,.109,.083+j*.028,c,FRAME)
    # Tyre changer with a horizontal tyre, screw column and low pedals.
    x,y=6.726,3.942
    blue='295585'
    s.box(x,y,.191,.716,.807,.648,blue,ENAMEL)
    s.box(x,y,.828,.719,.844,.064,'34373c',FRAME)
    s.tube((x,y,.884),(x,y,1.019),.298,'9e978d',19,14,caps=True)
    tyre(d,x,y,1.108,.343,.209,True)
    s.box(x+.061,y+.349,.846,.141,.158,1.127,'204775',ENAMEL)
    d.box(x+.062,y+.285,1.819,.171,.309,.158,'3a3b3c',19)
    d.tube((x+.063,y+.21,1.913),(x+.063,y+.21,2.333),.041,'27282a',19,7)
    for j in range(9):
        d.tube((x+.063,y+.21,2.008+j*.032),(x+.063,y+.21,2.022+j*.032),.052,'444445',19,7)
    d.box(x+.061,y+.192,1.514,.109,.119,.53,'6c706e',19)
    d.box(x-.011,y+.179,1.245,.194,.146,.064,'8e8a7c',19)
    d.box(x,y-.418,.263,.65,.061,.439,'363939',FRAME)
    for j in range(3):
        d.box(x-.166+j*.163,y-.51,.212,.091,.229,.063,'53504c',19)
    # A small jack just inside the opening, as seen from the yard.
    x=5.981
    s.box(x,1.364,.231,.259,.654,.094,'805851',ENAMEL)
    d.tube((x,1.57,.265),(x-.068,2.04,1.021),.017,'74685a',FRAME,6)
    d.tube((x-.195,2.04,1.021),(x+.113,2.04,1.021),.023,RUBBER,0,6)
    for u in (x-.125,x+.125):
        for v in (1.146,1.614):
            d.tube((u-.026,v,.258),(u+.026,v,.258),.072,RUBBER,0,8,caps=True)
    for u,v in ((5.261,1.923),(6.746,4.081)):
        d.box(u,v,2.751,1.334,.223,.063,'9e9c8e',19)
        d.box(u,v,2.731,1.209,.152,.038,'ece6dc',shops.LIGHT)
    cable(d,(5.466,5.48,1.244),(4.316,5.42,1.371),1.01,.013,'303132')
    cable(d,(6.077,5.48,1.593),(5.816,5.391,.277),.29,.018,'3b3a37')
    for j in range(18):
        a=j*pi/9;b=a+pi/9
        d.tube((4.933+.508*cos(a),4.331+.207*sin(a),.205),
               (4.933+.508*cos(b),4.331+.207*sin(b),.205),.016,'393938',FRAME,5)


def gable_fittings(s,d,face,L):
    """Keep the observed returns distinct. The June view is from the west."""
    if face==1:
        # Dark vent above the street window's left jamb in the spring panorama.
        louvre(s,d,5.071,-.052,2.075,.594,.506)
        # A short, uneven dark scrawl on the front half of the sheet.
        # Irregular faded strokes suggest the size and position of the
        # illegible mark, without assigning it any text.
        strokes=[[(2.206,1.412),(2.435,1.248),(2.329,1.156),(2.209,1.253),
                  (2.34,1.352),(2.606,1.103),(2.579,1.381),(2.461,1.231),
                  (2.817,1.096),(2.677,1.419),(2.908,1.197)],
                 [(2.703,1.084),(2.987,1.271),(3.115,1.219),(2.906,1.17),
                  (3.211,1.061),(3.152,1.303),(3.403,1.171),(3.523,1.208)],
                 [(2.16,1.332),(2.873,1.113),(3.514,1.099)],
                 [(3.243,1.043),(3.313,.922),(3.378,1.171)]]
        for i,stroke in enumerate(strokes):
            for (u,v),(x,z) in zip(stroke,stroke[1:]):
                t=.017/dist((u,v),(x,z))
                a,q=(z-v)*t,(u-x)*t
                y=-.034-i*.001
                d.face([(u+a,y,v+q),(x+a,y,z+q),(x-a,y,z-q),(u-a,y,v-q)],
                       ('737677','707172','85888a','757778')[i],19)
    if face==3:
        # The small dark rear opening is close to the top edge. Its
        # distance from this corner is less certain than the barred window.
        louvre(s,d,L*.277,-.055,2.282,.544,.402)
        for j in range(4):
            d.panel(L*.793-.113+j*.065,-.041,.764+.086*(j%2),.029,.24,'797b75',19)


def notice(d):
    """Round mark and the high-contrast hours strip visible in March."""
    x=4.884
    d.box(x,-.051,1.386,.348,.036,.525,'8ab6b4',FRAME)
    d.panel(x,-.071,1.471,.306,.416,'e8e6dc',FRAME)
    for i in range(3):
        d.box(x,-.078,1.803+.022*i,.137+.041*i,.01,.012,'424849',FRAME)
    for radius,y,colour in ((.094,-.086,'344b51'),(.074,-.091,'4d999b'),(.036,-.096,'337881')):
        d.tube((x,y+.006,1.644),(x,y,1.644),radius,colour,FRAME,24,caps=True)
    for j in range(12):
        a=j*pi/6
        d.tube((x+.043*sin(a),-.098,1.644+.043*cos(a)),
               (x+.066*sin(a),-.098,1.644+.066*cos(a)),.0036,'a2c6bc',FRAME,5)
    painted(d,'8:00 - 19:00',x,-.076,1.402,.283,.044,'e7e6d9',tag=FRAME)


def bay(s,d):
    x=6.095
    # Cut a true opening with an interior beyond the reveals. Interior corners
    # are concealed behind the jambs. Keep it possible to look well off axis.
    shops.recess(s,x,.18,1.8,2.242,0,.234,'d2cbc0',FRAME)
    shops.indoor(s,x,.228,.179,4.418,2.651,5.414,'a4a6a5','8f9396','726e65','bcb9af')
    s.panel(x-1.551,.228,.182,1.309,2.652,'807f71',shops.ROOM,reverse=True)
    s.panel(x+1.551,.228,.182,1.309,2.652,'807f71',shops.ROOM,reverse=True)
    s.panel(x,.228,2.421,1.81,.414,'918f84',shops.ROOM,reverse=True)
    equipment(s,d)
    for z in (.291,1.012,1.754):
        s.box(7.293,5.293,z,1.804,.544,.048,'6b685a',FRAME)
    for u in (6.406,8.183):
        s.box(u,5.295,.18,.037,.052,2.141,IRON,FRAME)
    for j in range(3):
        tyre(d,6.845,5.314,.438+j*.718,.304,.209,True)
        tyre(d,7.682,5.315,.44+j*.718,.309,.203,True)
    balancer(s,d,4.803,2.716)
    for u in (5.188,7.002):
        s.box(u,-.023,.13,.106,.128,2.285,'d4cebc',FRAME)
        d.box(u,-.087,.181,.021,.029,2.223,'807d74',19)
    s.box(x,-.029,2.385,1.919,.137,.072,'b9b2a3',FRAME)
    # Wall notice and small fittings along the jamb.
    notice(d)
    for u in (3.274,4.121):
        d.tube((u,-.054,1.473),(u,-.141,1.418),.011,IRON,19,6)
        d.tube((u,-.141,1.418),(u,-.157,1.468),.011,IRON,19,6)
    grated_threshold(s,d)


def leaf(s,d):
    # Local +X goes from the right jamb towards the middle of the room.
    # The exposed metal face is +Y, the yard is on this side.
    s.box(.491,0,.179,.988,.067,2.193,'423f39',FRAME)
    square_frame(s,.49,.044,.182,.986,2.179,.036,.034,'554b3e')
    square_frame(d,.49,-.041,.194,.979,2.16,.039,.041,'544a40')
    rng=Random(691)
    for z,h in ((.223,.704),(.951,.664),(1.645,.681)):
        s.panel(.49,.037,z,.918,h,'383a38',19,reverse=True)
        for j in range(43):
            x=.059+rng.random()*.855
            width=rng.uniform(.004,.019)
            height=h*rng.uniform(.035,.24)
            start=z+rng.uniform(.006,h-height-.004)
            c=rng.choice(('40413c','484640','3b3c39','343936','45433e'))
            d.face([(x-width,.042,start),(x,.042,start+height),
                    (x+width,.042,start+height*.64),(x,.042,start-height*.08)],c,FRAME)
    for z in (.913,1.608):
        s.box(.49,.054,z,.94,.043,.037,'51483d',FRAME)
        d.box(.49,.073,z+.027,.932,.016,.009,'907562',19)
        d.box(.49,-.052,z,.956,.035,.041,'685441',FRAME)
    s.tube((.037,.067,.911),(.95,.067,.239),.026,'5b5147',19,6)
    for x in (.043,.953):
        for j in range(19):
            z=.218+rng.random()*2.04
            width=rng.uniform(.004,.012)
            d.panel(x,.064,z,width,.021+rng.random()*.086,
                    rng.choice(('835a3c','815d45','604333')),FRAME,reverse=True)
    for z in (.307,1.176,2.036):
        d.tube((.011,.032,z),(.011,.032,z+.171),.03,'674832',19,8,caps=True)
    d.box(.086,.078,1.157,.177,.046,.051,'93775d',19)
    d.box(.105,.099,1.179,.085,.043,.068,'a7886e',19)
    # Chalk lettering follows the hand-painted notices. A tiny stroke set
    # keeps this legible at the doorway without an extra font or texture.
    glyphs={'Н':('00 06','03 43','40 46'),'Е':('46 06 00 40','03 33'),
            'К':('00 06','46 03 40'),'У':('06 23','46 00'),
            'Р':('00 06 46 43 03',),'И':('06 00 46 40',),
            'Т':('06 46','26 20'),'Ь':('06 00 40 43 03',),
            'С':('46 06 00 40',),'Ч':('06 03 43','46 40')}
    def stroke(a,b,thickness=.0037):
        u,v=a;t,h=b
        r=thickness/((t-u)**2+(h-v)**2)**.5
        dx,dz=(h-v)*r,(u-t)*r
        d.face([(u-dx,.05,v-dz),(t-dx,.05,h-dz),(t+dx,.05,h+dz),(u+dx,.05,v+dz)],
               rng.choice(('9c9684','8c8b7f','ada493')),FRAME)
    for text,z,step in (('НЕ КУРИТЬ',2.123,.097),('СТУЧИТЕ',1.718,.116)):
        for i,ch in enumerate(text):
            xx=.89-step*i
            zz=z+rng.uniform(-.011,.009)
            for line in glyphs.get(ch,()):
                nodes=[(xx-int(a)*step*.174,zz+int(v)*.021) for a,v in line.split()]
                for a,b in zip(nodes,nodes[1:]):stroke(a,b)
    for j in range(14):
        u=j*pi/7;v=(j+1)*pi/7
        stroke((.49+.083*cos(u),1.986+.083*sin(u)),(.49+.083*cos(v),1.986+.083*sin(v)))
    stroke((.601,1.901),(.383,2.064))
    stroke((.614,1.987),(.379,1.987))


def forecourt(s,d,b,grid):
    """Fit the worn approach to the survey's triangular relief.
    The car spaces are separate asphalt surfaces with live wheel heights.
    Stop each slab at the left bay and keep both sets of wheels clear.
    """
    for f in (s,d):span(f,b,2)
    n,step,offset,mm=grid['n'],grid['step'],grid['offset'],grid['mm']
    def grade(x,y):
        X,Y,_=s.pos(x,y,0)
        a=(X+offset)/step
        q=(Y+offset)/step
        i,j=int(a),int(q)
        u,v=a-i,q-j
        p=i+j*n
        # Same SW to NE diagonal as the exported terrain.
        z=mm[p]*(1-max(u,v))+mm[p+n+1]*min(u,v)
        z+=mm[p+1]*(u-v) if u>v else mm[p+n]*(v-u)
        return z*.001-b['base']
    def split(verts,dist):
        out=[]
        p=verts[-1]
        a=dist(*p)
        if abs(a)<1e-8:a=0.
        for q in verts:
            t=dist(*q)
            if abs(t)<1e-8:t=0.
            if (a<0)!=(t<0):
                w=a/(a-t)
                if .000001<w<.999999:
                    out.append((p[0]+w*(q[0]-p[0]),p[1]+w*(q[1]-p[1])))
            if t>=0:out.append(q)
            p,a=q,t
        return out
    # Clip against each vertical grid plane, horizontal grid plane and
    # diagonal that crosses the six panels. The slab then stays flush to
    # within its designed 20-31 mm lip at every interior point.
    def planes():
        corners=[s.pos(x,y,0) for x in (2.,10.15) for y in (-6.89,-1.80)]
        for u,v in ((1,0),(0,1),(1,-1)):
            samples=[u*x+v*y for x,y,_ in corners]
            lo,hi=min(samples),max(samples)
            for cell in range(int(lo//step)+1,int(hi//step)+1):
                z=step*cell-u*s.x-v*s.y
                yield lambda x,y,a=u*s.c+v*s.s,q=v*s.c-u*s.s,c=z:a*x+q*y-c
    cuts=list(planes())
    def partition(poly):
        parts=[poly]
        for plane in cuts:
            chunks=[]
            for part in parts:
                values=[plane(*pt) for pt in part]
                if min(values)<-1e-5 and max(values)>1e-5:
                    for piece in (split(part,plane),split(part,lambda x,y:-plane(x,y))):
                        if len(piece)>2:chunks.append(piece)
                else:chunks.append(part)
            parts=chunks
        # Each grid vertex lies on three cutting planes. Snapping it
        # above avoids losing a sliver on the third cut.
        def twice_area(loop):
            return sum(x*y2-x2*y for (x,y),(x2,y2) in zip(loop,loop[1:]+loop[:1]))
        assert abs(sum(twice_area(t) for t in parts)-twice_area(poly))<.00001
        return parts
    def car_edge(x,y):
        return x+.313*y-3.696
    def lifting_socket(x,y,h):
        # Cast pocket, chipped edges and a short rusting lifting eye.
        for w,t,col,rise in ((.102,.069,'807669',.002),(.078,.048,'39362e',.004)):
            ring=[(x+w*cos(k*pi/5),y+t*sin(k*pi/5)) for k in range(10)]
            d.face([(u,v,grade(u,v)+h+rise) for u,v in ring],col,5)
        u,v=x-.058,x+.058
        a=(u,y,grade(u,y)+h+.005)
        q=(v,y,grade(v,y)+h+.005)
        m=(x,y,grade(x,y)+h+.024)
        d.tube(a,m,.009,'644c3d',19,5)
        d.tube(m,q,.009,'6f5340',19,5)
    rng=Random(33079)
    for j in range(3):
        y0=-3.492-j*1.631
        y1=y0+1.604
        for k,(x0,x1) in enumerate(((2.419,6.087),(6.116,9.788))):
            lip=(.097,.092,.095,.099,.094,.091)[j*2+k]
            tone=('b1a794','b4ad9d','a59c8b','ada28f','b5aa98','aaa291')[j*2+k]
            c,e,g,t=(rng.uniform(.018,.106) for _ in range(4))
            poly=[(x0+c,y0),(x1-e,y0),(x1,y0+e*.83),(x1,y1-g),
                  (x1-g*.91,y1),(x0+t,y1),(x0,y1-t*.81),(x0,y0+c)]
            sections=[poly]
            if k==0:
                # Follow the asphalt bay corner in front of the estate.
                sections=[]
                if j==0:sections.append(split(poly,lambda x,y:y+2.481))
                sections.append(split(split(poly,lambda x,y:-y-2.481),car_edge))
            for poly in sections:
                for part in partition(poly):
                    s.face([(u,v,grade(u,v)+lip) for u,v in part],tone,5)
                # Short exposed vertical edges. Split where the slope changes.
                for a,q in zip(poly,poly[1:]+poly[:1]):
                    if (abs(a[1]+2.481)<.001 and abs(q[1]+2.481)<.001
                            and min(car_edge(*a),car_edge(*q))>-.00001):
                        continue
                    spans=[0.,1.]
                    for plane in cuts:
                        A,Q=plane(*a),plane(*q)
                        if min(A,Q)<-.00001 and max(A,Q)>.00001:
                            spans.append(A/(A-Q))
                    spans.sort()
                    for r,z in zip(spans,spans[1:]):
                        if z-r<.0001:continue
                        u,v=[(a[0]+(q[0]-a[0])*f,a[1]+(q[1]-a[1])*f) for f in (r,z)]
                        low,high=grade(*u)+lip,grade(*v)+lip
                        s.face([(*u,low-.045),(*v,high-.045),(*v,high),(*u,low)],'696051',5)
            for x in (x0+.259,x1-.292):
                for y in (y0+.244,y1-.251):
                    if k==0 and y< -2.331 and car_edge(x,y)<.137:continue
                    lifting_socket(x,y,lip)
            for i in range(7):
                x=rng.uniform(x0+.23,x1-.23)
                y=rng.uniform(y0+.22,y1-.22)
                if k==0 and car_edge(x,y)<.164:continue
                a,t=rng.uniform(.036,.137),rng.uniform(.028,.102)
                ink=rng.choice(('948977','8d806e','978c7b','a89f8f'))
                points=[(x-a,y-t*.47),(x+a*.24,y-t),(x+a,y),
                        (x+a*.75,y+t*.72),(x-a*.23,y+t),(x-a*.87,y+t*.69)]
                d.face([(u,v,grade(u,v)+lip+.0017) for u,v in points],ink,5)
    # Small remnants of paving in the grass to the left. All lie outside
    # the timber approach, the wheel tracks and the rack.
    for j in range(53):
        x=rng.uniform(-.675,1.525)
        y=rng.uniform(-5.21,-2.18)
        w=rng.uniform(.066,.315)
        h=rng.uniform(.061,.263)
        if x+w*.54>1.563+.138*(y+5.21):continue
        tone=rng.choice(('90877b','a69a83','968b79','766c5e','b3a992'))
        # Chipped fragments with varied angles on the eroded patch.
        angle=rng.uniform(-1.,1.)
        co,si=cos(angle),sin(angle)
        chipped=[(-.46,-.39),(.15,-.51),(.47,-.22),(.43,.36),
                 (-.33,.51),(-.52,.38)]
        rim=[(x+u*w*co-v*h*si,y+u*w*si+v*h*co) for u,v in chipped]
        level=rng.uniform(.086,.125)
        top=[(u,v,grade(u,v)+level) for u,v in rim]
        d.face(top,tone,5)
        for a,q in zip(top,top[1:]+top[:1]):
            d.face([(*a[:2],a[2]-.068),(*q[:2],q[2]-.068),q,a],'72695c',5)
    # Short summer verge growth gathered against the wall and door gaps.
    for x0,x1,y0,y1,count in ((7.06,7.75,-.33,-.063,19),(8.74,11.57,-.238,-.055,35),
                               (-.82,.536,-.721,-.083,18),(-1.83,1.307,-3.72,-2.26,61)):
        for j in range(count):
            x=rng.uniform(x0,x1)
            y=rng.uniform(y0,y1)
            z=grade(x,y)+.064
            h=rng.uniform(.09,.277)
            for i in range(5):
                u=rng.uniform(-.116,.116)
                v=rng.uniform(-.095,.095)
                ink=rng.choice(('566031','626333','6d7039','60723a','737540','85844a'))
                pts=[(x-.013,y-.004,z),(x+.013,y+.004,z),(x+u,y+v,z+h*rng.uniform(.53,1.136))]
                d.face(pts,ink)
                d.face(pts[::-1],ink)


def workshop(s,d,b,grid):
    g=s.storefront=type(s)()
    rng=Random(3307)
    for k in range(4):
        L=shops.frame(s,d,g,b,(k+2)%4)
        window={1:(L*.787,.99,1.498,1.536),3:(L*.766,1.78,.807,.68)}.get(k)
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
            bars=13 if k==1 else 7
            for j in range(bars):
                u=x+(j-bars//2)*w/bars
                d.box(u,-.163,z,.013,.018,h,'b9b9aa',FRAME)
            for v in (.048,h*.429,h-.047):
                d.box(x,-.168,z+v,w+.036,.032,.023,'c5c3b4',FRAME)
            for u in (x-w*.48,x+w*.48):
                for v in (.05,h-.06):d.box(u,-.085,z+v,.036,.166,.032,IRON,19)
        s.box(L/2,.083,-.183,L,.179,.326,'827f75',5)
        shops.wall(s,L,3.116,'c2c6c5',7,holes,.141)
        n=round(L/.119)
        for i in range(n):
            x=L*(i+.5)/n
            z0=.144
            for a,b2,low,top in [*holes,(0,L,2.969,2.97)]:
                if x<a-.013 or x>b2+.013:continue
                if low-z0>.047:
                    for dx,y,tone in ((-.022,-.009,'b2b6b6'),(.011,-.016,'c7cbca')):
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
            # Uneven duckboards meet the approach at the left of the ramp.
            for i in range(24):
                u=.849+i*.174
                h=.099+min(1,u*.2)*.022+rng.uniform(-.008,.008)
                s.box(u,-.932,h,.158,1.761+rng.uniform(-.074,.049),.043,
                      rng.choice(('7c7468','8c806e','918775','72695a')),shops.WOOD)
                for y in (-.189,-1.712):
                    d.box(u,y,h+.041,.013,.014,.005,'544737',19)
            for y in (-.192,-1.709):
                d.box(2.841,y,-.14,4.227,.085,.269,'514635',shops.WOOD)
            storage(s,d,rng)
            bay(s,d)
        if k in (1,3):gable_fittings(s,d,k,L)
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
    forecourt(s,d,b,grid)
    # The right jamb is nearest. The free edge recedes into the bay.
    # The non-enterable footprint already contains the whole steel leaf.
    pos=s.pos(6.922,.047,0)
    angle=atan2(b2[1]-a[1],b2[0]-a[0])+2.506
    for f in (s,d):f.frame(*pos[:2],angle)
    leaf(s,d)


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
            # Seal the small crescents between the twelve surveyed curb
            # chords and the round shell with a sloped concrete haunch.
            course(i,4.779,.119,.075,'838277',5,4.419)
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
    s.box(0,-4.448,.215,1.541,.123,2.228,'252e29',FRAME)
    square_frame(s,0,-4.488,.209,1.59,2.272,.062,.098,'43524f')
    for i in (-1,1):
        x=i*.363
        s.box(x,-4.509,.242,.719,.079,2.149,'4c6664',ENAMEL)
        for z,h in ((.332,.731),(1.191,1.104)):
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
    # The path rises across the landing. Clear its 128 mm surfacing
    # and edging, including the high outer corner.
    s.box(0,-4.754,-.117,1.872,.829,.329,'999688',5)
    s.box(0,-4.584,.186,1.509,.193,.058,'787665',19)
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
    if b['id']==TYRE:workshop(s,d,b,kit['world']['relief'])
    elif b['id']==PUMP:pump(s,d)
    else:raise KeyError(b['id'])
    return s,d
