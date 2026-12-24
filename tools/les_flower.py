"""Frunze 45А, by the Leskova stop. Executed after model.py by bake.py.
The origin is outline vertex 3. X runs right along the front elevation,
Y runs into the shop and Z is above the paving except in flower_building.
Photographs and survey limits are listed in les_flower_references.md.
"""
import math as lf_math

lf_white='ebece6'
lf_trim='929299'


def lf_panels(f,a,b,low,high,cols,rows,y=0):
    """Clear-jointed aluminium cassettes. Keep their seams continuous at the jambs."""
    tones=('d9dddf','d5d9db','dadee0','d6dcdd','d8ddde')
    xs=[a]+[v for v in cols if a+.026<v<b-.026]+[b]
    zs=[low]+[v for v in rows if low+.026<v<high-.026]+[high]
    f.panel((a+b)*.5,y-.002,low,b-a,high-low,'626973',19)
    for i,(u,v) in enumerate(zip(xs,xs[1:])):
        for j,(z,t) in enumerate(zip(zs,zs[1:])):
            f.panel((u+v)*.5,y-.014,z+.008,v-u-.015,t-z-.016,
                    tones[(i*3+j*7+j*i)%len(tones)],13)


def lf_skirting(f,a,b):
    m=(a+b)*.5
    f.panel(m,0,-1.241,b-a,1.537,'817972',5)
    f.box(m,-.006,.238,b-a,.083,.096,'c7c8c3',19,27)


def lf_cap(f,a,b,h,y=0):
    m=(a+b)*.5
    f.box(m,y+.067,h-.127,b-a,.171,.124,'bfc3c4',13,27)
    f.box(m,y+.065,h-.018,b-a+.011,.224,.042,'888b8a',19)
    f.panel(m,y-.023,h-1.018,b-a,.115,'666968',19)
    for j in range(3):
        f.box(m,y-.086,h-.614+.132*j,b-a+.051,.154,.078,
              ('737677','929597','6e7378')[j],19,59)


def lf_letter(f,letter,x,z,w,h,serif):
    """Original channel-letter strokes, dimensioned in a local unit square."""
    strokes={
        'К':(((.12,.05),(.12,.95)),((.89,.96),(.43,.55),(.12,.49)),((.4,.54),(.57,.47),(.87,.05))),
        'А':(((.075,.06),(.45,.94),(.56,.94),(.91,.06)),((.216,.35),(.775,.35))),
        'М':(((.09,.035),(.09,.943),(.16,.943),(.505,.275),(.825,.943),(.91,.943),(.91,.035)),),
        'Е':(((.9,.91),(.12,.91),(.12,.09),(.91,.09)),((.12,.51),(.775,.51))),
        'Л':(((.03,.134),(.107,.073),(.202,.12),(.308,.273),(.39,.92),(.873,.92),(.873,.044)),),
        'И':(((.114,.953),(.114,.087),(.884,.922),(.884,.047)),),
        'Я':(((.863,.053),(.863,.93),(.358,.93),(.158,.866),(.092,.705),(.16,.553),(.375,.481),(.863,.481)),
             ((.485,.481),(.317,.412),(.083,.055))),
        'Ц':(((.139,.975),(.139,.125),(.827,.125),(.827,.975)),((.805,.125),(.915,.125),(.915,-.095))),
        'В':(((.137,.085),(.137,.911),(.606,.911),(.8,.868),(.862,.725),(.81,.583),(.65,.506),
              (.843,.437),(.901,.278),(.824,.131),(.641,.085),(.137,.085)),((.158,.506),(.657,.506))),
        'Т':(((.025,.908),(.97,.908)),((.5,.914),(.5,.019))),
        'Ы':(((.123,.979),(.123,.095),(.401,.095),(.563,.14),(.627,.32),(.562,.46),(.4,.54),(.128,.54)),((.907,.978),(.907,.025)))
    }
    paths=list(strokes[letter])
    if serif:
        feet={
            'К':(.124,.867),'А':(.123,.84),'М':(.084,.893),'Е':(.153,),
            'Л':(.868,),'И':(.109,.877),'Я':(.106,.855)}[letter]
        heads={
            'К':(.124,.824),'А':(.503,),'М':(.114,.869),'Е':(.167,),
            'Л':(.36,.866),'И':(.119,.882),'Я':(.797,)}[letter]
        for v in feet:paths.append(((v-.162,.058),(v+.162,.058)))
        for v in heads:paths.append(((v-.159,.939),(v+.159,.939)))
        if letter=='Е':
            paths.extend((((.868,.94),(.911,.787)),((.779,.592),(.779,.424)),((.872,.061),(.92,.224))))
    # Each stroke is a single bevelled strip, with returns to the fascia.
    for i,path in enumerate(paths):
        pts=[(x+(u-.5)*w,z+v*h) for u,v in path]
        ns=[]
        for (a,b),(c,d) in zip(pts,pts[1:]):
            length=lf_math.hypot(c-a,d-b)
            ns.append(((b-d)/length,(c-a)/length))
        pairs=[]
        radius=h*(.092 if not serif else (.099 if i<len(strokes[letter]) else .073))
        for j,(u,v) in enumerate(pts):
            l,m=ns[max(j-1,0)]
            n,p=ns[min(len(ns)-1,j)]
            fac=1/max(.55,1+l*n+m*p)
            pairs.append((u,v,(l+n)*fac,(m+p)*fac))
        y=-.202-.0034*i
        def P(k,sign,depth=0,taper=1):
            u,v,a,b=pairs[k]
            return u+sign*radius*taper*a,y+depth,v+sign*radius*taper*b
        front='bc413b' if serif else 'e32425'
        edge='852b2b' if serif else 'aa171e'
        for j in range(1,len(pts)):
            f.face([P(j-1,1),P(j-1,-1),P(j,-1),P(j,1)],front,13)
            for s in (-1,1):
                f.face([P(j-1,s),P(j,s),P(j,s,.101),P(j-1,s,.101)][::s],edge,19)
            if serif:
                f.face([P(j-1,1,-.008,.488),P(j-1,-1,-.008,.488),
                        P(j,-1,-.008,.488),P(j,1,-.008,.488)],'ffddbc',13)
        for j,s in ((0,-1),(-1,1)):
            f.face([P(j,1),P(j,-1),P(j,-1,.101),P(j,1,.101)][::s],edge,19)


def lf_title(f,L,H):
    # Three parallel bands turn the corners. Lettering sits on a warm grey blade.
    for x in (.456,L-.456):
        for j in range(3):
            f.box(x,-.089,H-.615+.132*j,.933,.156,.078,'797f86',19,59)
    f.box(L*.5,-.049,H-.951,L-1.596,.125,.923,'dbdbd4',13)
    f.box(L*.5,-.056,H-.968,L-1.547,.145,.039,'8e8b83',19,59)
    for j,c in enumerate('КАМЕЛИЯ'):
        lf_letter(f,c,L*.5+(j-3)*.757,H-.837,.557,.757,True)
    for centre in (2.028,L-2.028):
        for j,c in enumerate('ЦВЕТЫ'):
            lf_letter(f,c,centre+.452*(j-2),H-.696,.378 if c!='Ы' else .436,.451,False)


def lf_steps(f):
    """Three risers, side ramp with masonry curb, silver guard and a single black bin."""
    for j in range(3):
        back=.281
        front=-1.252+j*.279
        left=11.246
        right=13.258-.276*j
        f.box((left+right)*.5,(front+back)*.5,-.133 if not j else .135*j-.008,
              right-left,back-front,.268 if not j else .143,'968f82',5,27)
        f.box((left+right)*.5,front,.135*(j+1)-.029,right-left+.005,.027,.026,'c5bcad',19,19)
        if j<2:
            f.panel(12.078,front-.012,.135*j+.008,.012,.102,'665f55')
    # The low wall is visible across the stair in both entrance views.
    # The ramp runs between it and the building. Its lower end is clear.
    x0,x1,x2=6.635,10.84,11.246
    f.face([(x0,-1.052,.006),(x1,-1.052,.405),(x1,-.037,.405),(x0,-.037,.006)],'aaa69b',5)
    f.face([(x0,-.037,.006),(x1,-.037,.405),(x1,-.037,-.034),(x0,-.037,-.034)],'958c7e',5)
    f.box((x1+x2)*.5,-.533,-.08,x2-x1,.996,.485,'a49f94',5,27)
    f.box((x0+x2)*.5,-1.128,-.107,x2-x0,.237,.619,'968776',6,27)
    for j in range(5):
        z=.068+j*.093
        f.panel((x0+x2)*.5,-1.253,z,x2-x0,.009,'786f62')
        for i in range(19):
            u=x0+.108+(j%2)*.121+i*.241
            if u<x2-.021:
                f.panel(u,-1.253,z+.009,.009,.084,'81776b')
    f.box((x0+x2)*.5,-1.125,.5,x2-x0+.044,.286,.068,'bdbeba',5)
    f.box(11.103,-1.029,.081,.283,.439,.436,'928572',6,27)
    f.box(11.103,-1.032,.503,.295,.469,.073,'bdbeba',5)
    for j in range(4):
        u=x0+.073+j*1.406
        f.box(u,-1.106,.564,.034,.039,.586,'a1a7a5',19,27)
        f.box(u,-1.106,.565,.08,.089,.038,'8d9295',19,27)
    for z in (.764,.943,1.133):
        f.box(8.877,-1.106,z,4.423,.037,.035,'acb3b4',19)
        f.box(10.884,-.991,z,.037,.231,.035,'acb3b4',19)
    f.box(10.884,-.876,.391,.035,.035,.781,'959c9e',19)
    # Tapered street bin with a separate mouth, curved rain hood and pedestal.
    x,y=10.626,-1.454
    f.tube((x+.096,y,-.062),(x+.096,y,.39),.043,'292925',19,6)
    f.tube((x+.178,y,.138),(x+.178,y,1.146),.027,'2b2f2d',19,6)
    f.tube((x,y,.244),(x,y,.713),.124,'292d2b',19,10,.174)
    f.tube((x,y,.694),(x,y,.754),.185,'3b3d3c',19,10,caps=True)
    f.tube((x,y,.753),(x,y,.759),.157,'191c1b',0,10,caps=True)
    for j in (0,1):
        f.tube((x,y,.372+j*.184),(x,y,.395+j*.184),.147+j*.019,'373c3a',19,10)
    for j in range(6):
        def hood(k,v):
            return x-.233+.077*k,y+v,.919+.107*lf_math.sin(k*lf_math.pi/6)
        f.face([hood(j,-.122),hood(j+1,-.122),hood(j+1,.143),hood(j,.143)],'393b3b',19)
        f.face([hood(j,-.122),(x-.233+.077*j,y-.122,.889),
                (x-.156+.077*j,y-.122,.889),hood(j+1,-.122)],'2a2d2c',19)
    f.tube((x+.178,y,1.131),(x-.031,y,1.155),.031,'232525',19,6,caps=True)
    f.tube((x-.025,y,1.154),(x+.018,y,.996),.021,'323533',19,6)


def lf_display(f):
    """Display stock held inside the mullion plane, with reflection at the back."""
    # The shelf and square pale stand are visible in both summer photographs.
    f.panel(8.254,.991,1.028,6.653,2.505,'283b3e',14)
    for j in range(7):
        f.box(5.717+j*.801,.72,2.985,.05,.41,.026,'a4ada7',16,49)
    f.box(8.256,.613,1.015,6.665,.774,.062,'827765',19,19)
    f.box(8.256,.613,3.497,6.665,.774,.058,'6b766f',19)
    for x in (5.758,7.412,9.067,10.722):
        for i in (-1,0,1):
            f.box(x+i*.113,.614,3.468,.054,.394,.029,'c6cfc8',16)
    for x in (4.94,11.57):
        f.box(x,.588,1.041,.042,.792,2.456,'525a54',19)
    f.box(7.458,.784,1.1,1.573,.368,1.818,'42453c',19,27)
    for j in range(5):
        f.box(7.472,.645,1.153+j*.447,1.604,.371,.041,'9a998b',19)
    for x in (9.878,10.559):
        f.box(x,.542,1.076,.066,.333,.579,'d7ccb1',13)
    f.box(10.215,.542,1.628,.842,.394,.078,'e2d5b7',13)
    def bouquet(x,y,z,h,r,pink):
        # Polygonal pots, foliage and small flower heads can be seen down
        # the side of the recess. All geometry sits within the display.
        f.tube((x,y,z),(x,y,z+h*.42),r*.47,'c9c5ac' if pink else 'ad9272',13,6,r*.64,True)
        for i in range(5):
            a=i*2.4+.52*x
            u=x+lf_math.cos(a)*r*.63
            v=y+lf_math.sin(a)*r*.61
            t=z+h*(.83+.105*lf_math.sin(a*4))
            f.face([(x-r*.12,y,z+.41*h),(u,v,t),(x+r*.092,y,z+.41*h)],
                   '698458' if i%2 else '495f3c')
            f.face([(x,y,z+.372*h),(u-r*.356,v-.063,t-h*.271),
                    (u+r*.385,v,t-h*.156)],'608352')
            tone=(('be7083','e799a9','d58f96') if pink else ('d6bf95','ead5b6','ece7ce'))[i%3]
            for l in (-1,1):
                X=u+l*.057
                f.face([(u,v,t-h*.168),(X,v-.034,t-h*.135),
                        (X+l*.073,v-.041,t+h*.045)],
                       '85a161' if i%2 else '71874c')
            # A short, open corolla with a lighter folded upper edge.
            f.tube((u,v,t-.13*h),(u+.019,v,t+.048*h),r*.187,tone,0,5,r*.439)
            for j in range(4):
                b=a+j*1.571
                q=.482*r*lf_math.cos(b)
                w=.482*r*lf_math.sin(b)
                alt=('edb3ae','d0919a','e399a3','c86e89') if pink else ('f5debf','d7ceab','f0cf91','e8d4a1')
                f.face([(u,v,t-h*.105),(u+q-w*.69,v+w+q*.69,t+.049*h),
                        (u+q*.88,v+w*.88,t+.143*h),(u+q+w*.69,v+w-q*.69,t+.038*h)],alt[j])
            f.face([(u-r*.339,v-.03,t),(u+r*.354,v-.036,t),(u+.019,v-.024,t+.116*h)],
                   'f3b8bc' if pink else 'efdcb7')
    for i,(x,h,r) in enumerate(((5.334,.925,.221),(5.756,.72,.191),(6.175,.65,.177),
                              (8.562,.62,.17),(9.02,.895,.214),(9.49,.71,.152),
                              (10.248,.443,.174),(10.97,.923,.213),(11.341,.695,.133))):
        bouquet(x,.597,1.075,h,r,i in (2,4,7,8))
    for j in range(4):
        for i in range(5):
            u=6.866+i*.307
            h=.19+.052*((j*2+i)%4)
            f.tube((u,.533,1.196+j*.447),(u,.533,1.196+j*.447+h),.077,
                   ('62745a','969b7d','91935e','c07d7a','b1afaa')[(2*i+j)%5],13,5,.097,True)
    bouquet(10.201,.542,1.707,.619,.185,True)
    # Set several larger arrangements behind the lower pots.
    for u,h,r,t in ((5.713,1.137,.199,False),(6.382,.923,.154,False),
                    (8.868,1.142,.203,True),(9.197,1.093,.183,True),
                    (11.158,1.021,.161,False)):
        bouquet(u,.781,1.074,h,r,t)
    for j in range(3):
        for i in range(4):
            x=7.021+i*.303
            h=.119+.036*((i+2*j)%4)
            z=1.193+j*.447
            f.tube((x,.447,z),(x-.027,.447,z+h),.064,
                   ('a98276','c7b795','769179','dcd3bf')[(i+j)%4],13,5,.083)
            for side in (-1,1):
                f.face([(x-.039,.447,z+h-.056),(x+.038,.447,z+h-.044),
                        (x+.107*side,.424,z+h+.094)],'748c5c')


def lf_front(f,L,H):
    lf_skirting(f,0,L)
    rows=(.448,.947,1.996,3.036,4.092,4.664)
    cols=tuple(i*.925+1.025 for i in range(14))
    left,right=4.697,12.793
    lf_panels(f,0,left,.312,H,cols,rows)
    lf_panels(f,right,L,.312,H,cols,rows)
    lf_panels(f,left,right,3.966,H,cols,rows)
    # Deep silver reveals, rolled head shutter and a narrow projecting drip.
    for x in (left+.046,right-.046):
        f.box(x,.139,.313,.099,.341,3.684,'a5a4a2',19)
        for z in (1.942,3.086):
            f.box(x,-.032,z,.098,.021,.019,'626469',19,27)
    f.box(8.743,.113,3.903,8.119,.396,.131,'a7a6a3',19)
    f.box(8.744,.118,3.812,7.919,.303,.097,'5a544d',19)
    f.box(8.747,.184,3.551,7.92,.205,.278,'c7c4b7',13)
    lf_panels(f,4.796,11.532,.307,1.028,cols,(.448,),.203)
    f.box(8.143,.17,1.007,6.688,.267,.066,'e1e0d7',19)
    # Front glass is in four bays. The outermost fifth bay contains the door.
    lf_display(f)
    for i in range(5):
        x=4.942+i*1.655
        f.box(x,.197,1.026,.097,.182,2.541,lf_white,13)
        f.box(x,.133,1.047,.054,.087,2.487,'d9dbd6',19,27)
    for z,h in ((1.034,.067),(2.881,.069),(3.493,.093)):
        f.box(8.246,.199,z,6.736,.173,h,'dbded7',13)
    for j in range(4):
        u=5.769+j*1.655
        f.panel(u,.262,2.948,1.565,.544,('435052','34474c','415253','435764')[j],14)
        for i in (0,1):
            f.panel(u,.104,3.493+.038*i,1.576,.027,'a5a9a4',19)
    # Double diagonal braces inside the left glazed panel.
    for x in (5.721,6.487):
        f.tube((x,.315,1.075),(x-.722,.315,2.904),.008,'a4aa9d',19,4)
    f.box(4.84,.12,.302,.107,.187,3.402,lf_trim,19,27)
    # Aluminium leaf. The small inset notice contains no contact details.
    door=12.093
    f.box(door,.336,.29,1.134,.154,3.272,'3a403d',19,27)
    f.panel(door,.249,.991,.874,1.197,'203532',14)
    f.panel(door,.245,2.376,.918,.663,'2a393a',14)
    f.box(door,.204,.429,.883,.082,.578,'cdd1ce',13)
    for s in (-1,1):
        x=door+s*.489
        f.box(x,.198,.404,.104,.137,3.067,'d5d8d3',13)
        f.box(x,.115,.404,.052,.081,1.857,'ced1cb',19,27)
    for z,h in ((.394,.068),(.976,.076),(2.177,.079),(2.286,.091),(2.961,.062)):
        f.box(door,.174,z,1.015,.138,h,'d4d8d5',13)
    f.panel(door,.229,1.391,.493,.634,'414d45',19)
    for i in range(5):
        f.panel(door,.222,1.498+.078*i,.309-.043*(i%2),.014,'78796a',19)
    for z in (.622,1.749,2.063):
        f.box(door+.482,.079,z,.055,.057,.093,'919694',19)
    f.tube((11.769,-.034,1.122),(11.769,-.034,1.54),.026,'e0e2dd',19,7)
    for u,v in ((1.122,1.084),(1.54,1.578)):
        f.tube((11.769,-.034,u),(11.663,.145,v),.026,'e0e2dd',19,6)
    f.box(door,.146,2.991,1.07,.111,.644,'d6d7ce',19)
    for j in range(12):
        f.panel(door,.087,3.01+.0475*j,1.061,.011,'9da19b',19)
    f.box(12.65,.115,.308,.109,.164,3.292,'9b9e9c',19)
    # A service switch and the visible loop between the reveal and lintel.
    f.box(12.92,-.054,1.568,.078,.077,.126,lf_white,13)
    f.box(4.567,-.039,3.827,.083,.101,.154,'c5bb90',19)
    for a,b in [((4.56,3.853),(4.597,3.683)),((4.597,3.683),(4.788,3.673)),
                ((12.658,3.666),(12.948,3.676)),((12.948,3.676),(13.13,3.795)),
                ((13.13,3.795),(13.21,5.427))]:
        f.tube((a[0],-.065,a[1]),(b[0],-.065,b[1]),.012,'767470',19,5)
    lf_title(f,L,H)
    lf_steps(f)


def lf_flank(f,L,H):
    """Parking side. Four narrower reflective lights below the pressed header."""
    lf_skirting(f,0,L)
    rows=(.448,.945,1.994,3.04,4.104,H-.97)
    cols=tuple(.395+i*1.113 for i in range(10))
    x=2.824
    w=4.289
    a,b=x-w*.5,x+w*.5
    lf_panels(f,0,a,.308,H,cols,rows)
    lf_panels(f,b,L,.308,H,cols,rows)
    lf_panels(f,a,b,.308,.979,cols,rows)
    lf_panels(f,a,b,3.481,H,cols,rows)
    f.box(x,.128,.957,w,.282,.114,'d6d5d1',19)
    f.box(x,.132,3.427,w,.304,.143,'a8aca9',19)
    f.box(x,.223,1.007,w,.099,2.421,'494941',19,27)
    for j in range(4):
        u=x+w*((j+.5)/4-.5)
        f.panel(u,.16,1.044,w*.25-.055,1.879,
                ('656454','67644f','6c6854','665e4d')[j],14)
        f.panel(u,.16,2.945,w*.25-.055,.481,'625e51',14)
        for i in range(4):
            f.panel(u+.198*(i-1.5),.148,1.039,.013,1.86,'766f58',19)
    for j in range(5):
        f.box(a+.25*w*j,.079,1.014,.067,.238,2.463,'b0b0a4',19)
    f.box(x,.071,2.88,w,.168,.063,'aeada5',19)
    lf_cap(f,0,L,H)


def lf_rear(f,L,H):
    """Upper ribbon on the lane-facing wall, with the service entry on its return."""
    lf_skirting(f,0,L)
    rows=(.454,1.003,2.007,3.068,4.114)
    cols=tuple(1.097*j for j in range(1,15))
    a,b=.487,min(9.31,L-.26)
    lf_panels(f,0,a,.31,H,cols,rows)
    lf_panels(f,b,L,.31,H,cols,rows)
    lf_panels(f,a,b,.31,3.387,cols,rows)
    lf_panels(f,a,b,4.12,H,cols,rows)
    f.box((a+b)*.5,.112,3.387,b-a,.202,.75,'8d918d',19,27)
    for j in range(8):
        u=a+(j+.5)*(b-a)/8
        f.panel(u,-.015,3.438,(b-a)/8-.073,.648,'3e4542' if j%3 else '454947',14)
    f.box((a+b)*.5,-.015,3.368,b-a+.135,.153,.051,'aeb1ac',19)
    lf_cap(f,0,L,H)


def lf_service(f,L,H):
    lf_skirting(f,0,L)
    lf_panels(f,0,L,.31,H,[j*.99 for j in range(1,8)],(.451,1.002,1.982,3.01,4.047))
    lf_cap(f,0,L,H)
    x=L*.406
    f.box(x,-.048,.122,1.292,.104,2.236,'767978',19,27)
    f.panel(x,-.106,.164,1.149,2.113,'9f9f95',19)
    f.box(x+.381,-.144,1.061,.137,.089,.044,'514f46',19)
    f.box(x,-.586,2.387,1.953,1.263,.087,'6b7071',19)
    for s in (-1,1):
        f.tube((x+s*.809,-.045,1.884),(x+s*.809,-.995,2.385),.027,'62666b',19,5)
    f.box(x,-.322,-.17,1.537,.669,.308,'958979',5,27)


def lf_plant(f):
    """Roof curbs and vent heads interpreted from the May aerial."""
    z=4.832
    x,y=1.089,7.281
    for s in (-1,1):
        f.box(x,y+s*.36,z-.003,1.571,.153,.112,'6b645c',19,27)
    f.box(x,y,z+.106,1.31,.793,.946,'a39b88',19,31)
    f.box(x,y,z+1.033,1.401,.883,.068,'8b8c82',19,31)
    f.panel(x,y-.411,z+.181,1.177,.769,'4a443c',19)
    for i in range(8):
        f.box(x,y-.449,z+.23+.089*i,1.189,.103,.029,'76726b',19,27)
    f.box(-.329,12.171,z-.003,2.243,1.005,.195,'a8a495',19,31)
    f.box(-.329,12.171,z+.173,2.351,1.07,.094,'cdc6b3',19,31)
    for i in (0,1):
        u=2.145+i*.689
        f.tube((u,7.762,z),(u,7.762,z+.571),.091,'5a5a50',19,7)
        f.tube((u,7.762,z+.552),(u,7.762,z+.643),.164,'878679',19,7,.071,True)


def flower_building(b):
    """The one-storey Kameliya at Frunze 45А. All other designers pass through."""
    if b['id']!=95867642:return None
    p=b['outline']
    f=Form()
    h=5.642
    low=5.208
    grade=.128
    a,c=p[3:5]
    theta=lf_math.atan2(c[1]-a[1],c[0]-a[0])
    ux,uy=lf_math.cos(theta),lf_math.sin(theta)
    def local(t):
        x,y=t[0]-a[0],t[1]-a[1]
        return x*ux+y*uy,y*ux-x*uy
    def view(u,v):
        X=a[0]+ux*u[0]-uy*u[1]
        Y=a[1]+uy*u[0]+ux*u[1]
        f.frame(X,Y,theta+lf_math.atan2(v[1]-u[1],v[0]-u[0]),grade)
        return lf_math.dist(u,v)
    points=[local(t) for t in p]
    L=view(points[3],points[4])
    lf_front(f,L,h)
    # The mapped outline remains the base. A shallow exposed paved strip
    # follows the inset on the parking side behind the taller front corner.
    ledge=(L+.003,2.856)
    inset=(L-1.229,2.856)
    back=(L-1.213,points[5][1])
    f.frame(*a,theta,grade)
    f.roof(points,.009,'a8a196')
    f.roof([*points[:5],ledge,inset,back],4.832,'8f8881')
    lf_plant(f)
    for k,(start,end,top) in enumerate((
        (points[4],ledge,h),(ledge,inset,h),(inset,back,low),
        (back,points[0],low),(points[0],points[1],low),
        (points[1],points[2],low),(points[2],points[3],h))):
        size=view(start,end)
        if k==2:
            lf_flank(f,size,top)
        elif k==3:
            lf_rear(f,size,top)
        elif k==4:
            lf_service(f,size,top)
        else:
            lf_skirting(f,0,size)
            lf_panels(f,0,size,.309,top,[j*1.069 for j in range(1,9)],
                      (.448,.946,1.994,3.046,4.109,top-.964))
            lf_cap(f,0,size,top)
            if k==6:
                # Thin pale downpipe visible in the winter three-quarter view.
                f.tube((size-1.098,-.085,.876),(size-1.098,-.085,3.496),.059,'bcbdbb',19,6)
                for z in (.943,3.397):
                    f.box(size-1.099,-.081,z,.153,.117,.069,'aaa9a2',19)
        # Inner parapet return from the coping down to the continuous roof.
        f.panel(size*.5,.007,4.822,size,top-4.822,'aaa59c',19,reverse=True)
    L=view(points[3],points[4])
    f.panel(L*.5,.007,4.822,L,h-4.822,'aaa59c',19,reverse=True)
    f.frame()
    return f
