"""Extra geometry in local east/north/up metres. Uses the project's Form builder."""
from math import atan2, cos, sin, dist, pi

FRAME, TAR, CAST, SKIN, ENAMEL, SHUTTER = 33, 34, 35, 36, 37, 38
TERRACOTTA, TILED_PANEL, MOSAIC, GALVANISED = 40, 41, 42, 43


def span(f,b,i):
    a,b2 = b['outline'][i],b['outline'][(i+1)%len(b['outline'])]
    f.frame(*a,atan2(b2[1]-a[1], b2[0]-a[0]))
    return dist(a,b2)


def strip(f,x,y,z,w,h,d,c,m=FRAME):
    f.box(x,y,z,w,d,h,c,m,31)


def square_frame(f,x,y,z,w,h,t,d,tone,k=FRAME):
    for s in (-1,1):
        strip(f,x+s*(w-t)*.5,y,z,t,h,d,tone,k)
    for level in (z,z+h-t):
        strip(f,x,y,level,w-t*2,t,d,tone,k)


def louvre(s,d,x,y,z,w,h):
    strip(s,x,y,z,w,h,.125,'474849',19)
    square_frame(s,x,y-.097,z,w,h,.034,.126,'666965')
    count=max(3,round(h/.101))
    for i in range(count):
        u=w*.476
        a=z+.016+i*(h-.02)/count
        d.face([(x-u,y-.138,a),(x+u,y-.138,a),(x+u,y-.072,a+.055),(x-u,y-.072,a+.055)],'777872',19)
    strip(d,x,y-.115,z+.021,.034,h-.042,.126,'706e64')


def warning(f,x,y,z):
    for r,ink,off in ((.15,'29251f',0),(.127,'e7bc45',.004)):
        f.face([(x-r,y-off,z-.09),(x+r,y-off,z-.09),(x,y-off,z+.17)],ink)
    for triangle in [[(-.008,.081),(.027,.081),(-.034,-.024)],
                     [(-.034,-.024),(.038,.014),(-.008,.011)],
                     [(.038,.014),(.01,.004),(-.01,-.063)]]:
        f.face([(x+u,y-.009,z+v) for u,v in triangle],'352b1a')


def substation_number(s,x,y,z):
    # ТП 848 in a stencil, based on OSM way 95867619.
    glyphs=('111010010010010','111101101101101','111101111101111',
            '101101111001001','111101111101111')
    s.panel(x,y,z,1.14,.381,'d6d9cd',ENAMEL)
    for j,glyph in enumerate(glyphs):
        for i,v in enumerate(glyph):
            if v=='1':
                u=x+.193*(j-2)+.043*(i%3-1)+(-.038 if j<2 else .025)
                s.panel(u,y-.005,z+.066+.05*(4-i//3),.044,.051,'3d505d')


def service_door(s,d,x,w,h,power):
    # Offset steel leaves, folded stiles and overhanging lintel. Each leaf
    # has its own enamel tint, so the patina continues up to the rebate.
    z=.146
    strip(s,x,-.023,z-.021,w+.141,h+.075,.126,'464640',19)
    strip(s,x,-.022,z+h+.057,w+.48,.134,.119,'aaa597',5)
    strip(s,x,-.098,z-.071,w+.146,.091,.258,'8d897c',5)
    ink='9cb1bc' if power else '787d7f'
    square_frame(s,x,-.071,z-.018,w+.112,h+.059,.062,.1,'697478' if power else '4e5351',19)
    for a in (-1,1):
        u=x+w*a*.25
        strip(s,u,-.082,z,w*.5-.012,h,.054,ink if a==1 else ('a6b4b5' if power else '78756a'),ENAMEL)
        for level in (z+.178,z+h*.562,z+h-.19):
            strip(d,x+a*w*.498,-.138,level,.056,.122,.053,'565957',19)
        for level in (z+.09,z+h-.093):
            strip(d,u,-.113,level,w*.5-.032,.021,.018,ink,ENAMEL)
        if power:
            d.panel(u,-.116,z+1.79,.26,.137,'dddeda')
            d.panel(u,-.122,z+1.85,.171,.031,'5d737e')
    strip(s,x,-.115,z,.032,h,.039,'777e80',19)
    strip(s,x+.094,-.134,z+.956,.078,.14,.061,'575958',19)
    strip(d,x+.094,-.174,z+1.042,.164,.031,.06,'999182',19)
    if power:warning(d,x+w*.25,-.125,z+1.493)


def utility(s,d,b):
    """A pale brick substation on the street side of a second service shed.

    Retain the footprint, skirt and top of the original service volumes.
    Only the substation's west elevation is resolved in the 2023 panorama.
    """
    power=b['id']==95867619
    top=4.14
    s.frame()
    s.roof(b['outline'],top,'676865')
    s.tags[:]=[TAR]*len(s.tags)
    for i in range(len(b['outline'])):
        L=span(s,b,i)
        span(d,b,i)
        mid=L*.5
        s.panel(mid,0,-1.15,L,1.475,'847e73',5)
        s.panel(mid,0,.325,L,top-.325,'c8c2ae' if power else 'b6af9e',6)
        strip(s,mid,-.036,.291,L,.064,.097,'857f73',5)
        strip(s,mid,.039,top-.064,L+.067,.105,.239,'8c8a7e',5)
        strip(s,mid,.032,top+.036,L+.125,.055,.277,'777673',19)
        for x in (.155,L-.155):
            strip(s,x,-.015,.315,.282,top-.38,.047,'bfb9a6' if power else 'b2a791',6)
        if power and i==0:
            for x,w in ((.134,1.471),(.437,2.039),(.816,1.72)):
                service_door(s,d,L*x,w,2.43,True)
            louvre(s,d,.134*L,-.013,2.76,1.405,.623)
            substation_number(s,L*.816,-.039,3.034)
            # A few prominent surface conduits visible beside the doors.
            for line in [
                [(4.28,4.12),(4.28,2.919),(5.88,2.919),(5.88,1.147)],
                [(3.95,4.102),(3.95,3.345),(6.031,3.345),(6.031,1.56)],
                [(2.74,4.113),(2.74,.109)]]:
                for (x,z),(u,v) in zip(line,line[1:]):
                    d.tube((x,-.115,z),(u,-.115,v),.034,'393834',19,6)
            strip(s,L*.578,-.087,1.3,.36,.51,.168,'67665d',19)
            strip(d,L*.578,-.191,1.312,.371,.488,.059,'615f57',19)
        elif power and i==2:
            for x in (.179,.826):louvre(s,d,L*x,-.024,2.726,1.374,.631)
        elif not power and i==1:
            for x in (.155,.575,.825):service_door(s,d,L*x,2.52,2.83,False)
            for x in (.344,.411):louvre(s,d,L*x,-.012,2.259,1.104,.61)
        elif not power:
            if L>10:
                for t in (.097,.302,.505,.719,.905):
                    strip(s,L*t,-.052,.382,.386,3.637,.121,'aea28b',6)
                for t in (.188,.811):louvre(s,d,L*t,-.026,2.74,1.36,.672)
            if i==0:service_door(s,d,mid,1.879,2.43,False)
    return s,d


def pavilion(s,d,b):
    key=b['id']
    store=key==938592047
    low=key==938592049
    top=3.972 if store else 1.136 if low else 2.982
    rim=.934 if store else .127 if low else .466
    for i in range(4):
        L=span(s,b,i)
        span(d,b,i)
        x=L*.5
        strip(d,x,-.256,top-rim+.009,L,.045,.041,'665a52')
        for u in (.06,L-.06):
            strip(d,u,-.271,top-rim,.032,rim-.043,.036,'6a6558')
        if low:continue
        for u in (.102,.242,.758,.898):
            for z in (top-.103,top-rim+.079):
                d.tube((L*u,-.259,z),(L*u,-.28,z),.016,'afa593',19,6,caps=True)
        if i==2:
            square_frame(d,x,-.135,.039,1.086,2.266,.043,.064,'715f56')
            for z in (.323,1.987):
                strip(d,x-.518,-.168,z,.061,.151,.043,'86897c')
        if i!=0:continue
        if store:
            square_frame(d,x,-.273,top-.799,3.88,.648,.038,.043,'654749')
            for sign in (-1,1):
                u=x+sign*1.743
                square_frame(d,u,-.172,1.038,1.341,1.641,.052,.055,'765c4d')
                strip(d,u,-.185,2.513,1.362,.139,.095,'726860',SHUTTER)
                strip(d,u,-.187,1.039,1.467,.049,.222,'856f64')
            square_frame(d,x,-.26,.161,1.033,2.098,.044,.074,'614c42')
            for z in (.376,1.922):strip(d,x-1.591,-.365,z,.039,.18,.053,'746e67')
            for z in (.192,2.243):strip(d,x-1.088,-.359,z,.966,.038,.045,'b5ad9b')
        else:
            for x in (x*.51,x*1.49):
                w=L*.5-.152
                strip(s,x,-.106,.667,w,1.623,.053,'c8ac6c',SHUTTER)
                square_frame(d,x,-.143,.611,w+.043,1.722,.062,.077,'816a51')
                strip(s,x,-.098,2.279,w+.086,.224,.172,'82674c',7)
                strip(d,x,-.157,.807,.158,.047,.073,'65503c')


def association(f,centre,y,z):
    """Original narrow stroke lettering for Ильинская 30."""
    strokes={
        'Т': [[(0,1),(1,1)],[(.5,1),(.5,0)]],
        'С': [[(.9,.82),(.76,1),(.24,1),(.06,.82),(.06,.18),(.24,0),(.76,0),(.9,.18)]],
        'Ж': [[(-.08,1),(.43,.51),(-.08,0)],[(.5,1),(.5,0)],[(1.08,1),(.57,.51),(1.08,0)]],
        'К': [[(.05,1),(.05,0)],[(.91,1),(.12,.49),(.91,0)]],
        'О': [[(.92,.82),(.76,1),(.24,1),(.06,.82),(.06,.18),(.24,0),(.76,0),(.92,.18),(.92,.82)]],
        'Л': [[(.03,0),(.11,.18),(.24,1),(.9,1),(.9,0)]],
        '-': [[(.16,.43),(.84,.43)]],
        '3': [[(.1,.84),(.27,1),(.77,1),(.91,.83),(.91,.69),(.69,.51),(.32,.51)],
              [(.68,.51),(.94,.34),(.94,.16),(.78,0),(.28,0),(.07,.17)]]}
    for i,char in enumerate('ТСЖ СОКОЛ-3'):
        x=centre-.293+.826*(i-5)
        for line in strokes.get(char,[]):
            for (u,v),(a,b) in zip(line,line[1:]):
                angle=atan2((b-v)*.8,(a-u)*.56)
                t=.061*sin(angle)
                r=.061*cos(angle)
                base=(x+u*.56-r*.79,z+v*.8-t*.79)
                end=(x+a*.56+r*.79,z+b*.8+t*.79)
                f.face([(X+t*q,y,Z-r*q) for (X,Z),q in
                        ((base,1),(end,1),(end,-1),(base,-1))],'64857d',SKIN)


def ilyinskaya_caps(s,d,b):
    """Faceted burgundy attic panels above the four court loggias."""
    L=span(s,b,2)
    span(d,b,2)
    half=L*.5
    width=half*.166
    c=min(.72,1.47*.45,width*.175)
    z=30.185
    for i in range(2):
        for m in (.209,.791):
            x=(i+m)*half
            left,right=x-width*.5,x+width*.5
            points=[(left,.02),(left,-1.47+c),(left+c,-1.47),
                    (right-c,-1.47),(right,-1.47+c),(right,.02)]
            for a,b2 in zip(points,points[1:]):
                length=dist(a,b2)
                s.face([(*a,z),(*b2,z),(*b2,32.837),(*a,32.837)],'904749',TERRACOTTA,
                       [(0,0),(length,0),(length,2.652),(0,2.652)])
                for level,h,t in [(z-.03,.114,.024),(32.789,.114,.066)]:
                    du=(b2[1]-a[1])/length
                    dv=(a[0]-b2[0])/length
                    s.face([(u+du*t,v+dv*t,level+dh)
                            for (u,v),dh in ((a,0),(b2,0),(b2,h),(a,h))],'726260',19)
                    s.face([(u+du*t*q,v+dv*t*q,level+h)
                            for (u,v),q in ((a,1),(b2,1),(b2,0),(a,0))],'86817b',19)
            s.face([(*p,32.864) for p in points],'5d5d5a',19)
        # Dark shallow hood over the paired stairwell windows.
        x=(i+.5)*half
        ridge=35.815
        for sign in (-1,1):
            X=x+sign*2.41
            s.face([(X,-.82,35.291),(x,-.82,ridge),(x,4.84,ridge),(X,4.84,35.291)],'665650',7)
            for y in (-.78,4.796):
                s.face([(X,y,35.286),(x,y,35.286),(x,y,ridge-.006)],'a88e6a',6)
                d.tube((X,y-.025,35.276),(x,y-.025,ridge),.045,'6d645a',19,5)
        strip(d,x,2.009,ridge-.042,.16,.061,5.682,'807775')
    # Close the rear of each freestanding arched parapet's service housing.
    # The existing shell began 1.684 metres above its deck.
    L=span(s,b,0)
    span(d,b,0)
    for m in (.299,.768):
        x=L*m
        strip(s,x,1.382,32.633,5.334,1.707,3.843,'cdbd95',6)
        strip(s,x,3.346,32.665,5.416,.179,.173,'645e58',19)
        strip(d,x,3.374,32.834,5.452,.053,.208,'8b8271')
        for side in (-1,1):
            u=x+side*1.297
            s.panel(u,3.312,33.828,1.641,.661,'413d38',7,reverse=True)
            for j in range(6):
                strip(d,u,3.361,33.903+j*.107,1.715,.037,.127,'a2987f')
            strip(s,x+side*2.714,1.865,32.665,.187,.189,3.108,'645e58',19)
        for j in range(9):
            strip(s,x+(j-4)*.64,3.218,35.717,.179,.614,.216,'dfd5b4',6)


def courtyard(s,d,b):
    """Visible changes on the western ends of the three inner blocks."""
    if b['id']==95867646:
        # Pale gable on the left of the view from Frunze Avenue. In the
        # expanded 2023 panorama ochre returns around two pale rectangles.
        L=span(s,b,2)
        s.panel(L*.5,-.041,.728,L-.108,29.681,'d2b57c',SKIN)
        s.panel(L*.194,-.054,.728,L*.363,18.726,'c6c7c6',SKIN)
        s.panel(L*.808,-.057,6.104,L*.35,19.924,'c5c5bf',SKIN)
        for z in (21.12,24.113,27.047):
            s.panel(L*.194,-.058,z,L*.363,1.463,'c5c5be',SKIN)
        strip(s,L*.5,-.047,30.39,L,.082,.105,'877f6d')
        strip(s,L*.5,-.063,8.35,L,.046,.031,'aba38f')
        for z in (2.797,6.217,16.884,21.842):
            strip(s,L*.999,-.051,z,.136,.071,.218,'807c6d')
    elif b['id']==94511642:
        L=span(s,b,3)
        # Sketch the green skyline with simple original rectangles.
        # Do not project an image of the actual mural onto the end wall.
        x=L*.5
        s.panel(x,-.038,15.652,L-.246,13.903,'d6d4c7',SKIN)
        for u,w,h in ((-3.33,1.688,4.143),(-1.092,2.43,6.343),
                      (1.064,1.214,8.463),(2.792,1.97,5.771)):
            s.panel(x+u,-.046,18.137,w,h,'86b5a0',SKIN)
            count=int(w/.421)
            for i in range(count):
                for j in range(int(h/.646)-1):
                    s.panel(x+u+(i+.5-count*.5)*.407,-.052,18.574+j*.646,.171,.247,'ced1b8',SKIN)
        for i in range(20):
            def point(t,z):return (x+5.526*t,-.057,17.971-.643*t*t+z)
            u=i*.1-1
            s.face([point(u,0),point(u+.1,0),point(u+.1,.244),point(u,.244)],'8d928b',SKIN)
        association(s,x,-.056,16.182)
        s.panel(x,-.031,21.532,L-.121,.145,'b4b1a6',6)
        strip(s,x,-.016,5.42,L,.075,.112,'b5aea1',6)
        # The line of red attic brick is darker than the cream render.
        L=span(d,b,0)
        for t in (.299,.768):
            for sign in (-1,1):
                strip(d,t*L+sign*4.47,-.591,32.47,4.017,.074,.125,'6e5c57')
        ilyinskaya_caps(s,d,b)
    elif b['id']==95867668:
        # Metal lip around the raised brick roundel on the south elevation.
        L=span(d,b,17)
        for j in range(32):
            def q(i,r,y):return (L*.5+r*cos(pi*i/16),y,31.186+r*sin(pi*i/16))
            for r,t,y,ink in ((.761,.686,-.551,'765c4d'),(.875,.837,-.493,'c2af93')):
                d.face([q(j,r,y),q(j+1,r,y),q(j+1,t,y-.014),q(j,t,y-.014)],ink,19)


def compressor(f,w,h):
    """Separate fan grille and shadow gap, with a visible insulated return."""
    x=w*.5-(.089 if w>.77 else .118)
    z=h*.5
    f.tube((x,-.021,z),(x,-.031,z),.184,'5a615e',19,10,caps=True)
    for i in range(12):
        def q(j,r,y):return (x+r*cos(pi*j/6),y,z+r*sin(pi*j/6))
        f.face([q(i,.197,-.029),q(i+1,.197,-.029),q(i+1,.175,-.041),q(i,.175,-.041)],'b1b3a6',FRAME)
    for j in range(-3,4):
        strip(f,x,-.047,z+j*.051,.351-.047*abs(j),.009,.012,'9b9d92')
    f.tube((x,-.041,z),(x,-.054,z),.037,'9e9e94',19,7,caps=True)
    if w<.77:
        for s in (0,.059):
            f.tube((w-.042,.131,.113+s),(w+.141,.151,.094+s),.024,'cac7b6',19,5)
            f.tube((w+.141,.151,.094+s),(w+.257,.422,.293+s),.024,'cac7b6',19,5)


def triangle(f,x,y,z,r,h):
    """Three-light triangular attic grille set in a warm stone surround."""
    for j,(ink,k) in enumerate([('6b5c4b',1),('d7cfb9',.92),('2f393e',.79)]):
        f.face([(x-r*k,y-.01*j,z+.03*j),(x+r*k,y-.01*j,z+.03*j),
                (x,y-.01*j,z+.03*j+h*k)],ink)
    for j in [-1,0,1]:
        strip(f,x+r*.385*j,y-.037,z+.04,.047,h*(.83-.37*abs(j)),.052,'cac0a9')
    strip(f,x,y-.047,z+.31*h,1.12*r,.051,.069,'ada594')
    strip(f,x,y-.054,z-.073,2*r+.17,.074,.17,'908579')


def ilyinskaya19(s,d,b):
    # White, slightly projecting parapet along the yellow street elevation.
    # The north street level has a small stepped basement vent and a utility
    # line that continues behind the projecting brick balcony returns.
    for edge in (0,11,12,13,14,15,16,17):
        L=span(s,b,edge)
        strip(s,L*.5,-.036,30.784,L+.017,1.536,.063,'d3cfc3',SKIN)
        strip(s,L*.5,-.083,32.29,L+.05,.092,.072,'8d8b84',19)
    for edge in (15,17):
        L=span(s,b,edge)
        span(d,b,edge)
        strip(s,L*.5,-.046,1.105,L,.085,.163,'b89960',6)
        d.tube((0,-.174,1.172),(L,-.174,1.172),.042,'9e8c66',19,6)
        for k in range(round(L/1.85)):
            strip(d,k*1.85+.13,-.132,1.072,.043,.181,.164,'867b63')
        if edge==15:
            d.tube((L-.86,-.081,.08),(L-.86,-.081,30.9),.026,'a08a5c',19,5)
            strip(d,.645,-.037,.764,.412,.314,.046,'d7d8d0')
        else:
            x=L*.172
            square_frame(d,x,-.095,.178,.897,.484,.049,.113,'9a9179')
            for k in range(7):strip(d,x-.324+.108*k,-.084,.201,.019,.419,.041,'807d73')
    for edge,m in ((3,.47),(8,.711)):
        L=span(d,b,edge)
        roof_detail(d,L*m,2.6125,32.32,3.216,4.705)


def offices53(s,d,b,word):
    """The southern fascia sits below the first projecting loggia.
    Keep both existing accessible stairs in their mapped collision strips.
    """
    for edge in (0,2):
        length=span(s,b,edge)
        span(d,b,edge)
        pickup=edge==2
        x=length*(.217*.51 if pickup else 1.-.234-.149*.5)
        door=x-(2.47 if pickup else .68)
        front=-1.2125 if pickup else -.90
        square_frame(d,door,front-.132,.701,1.084,2.281,.041,.055,'8c8b81')
        strip(d,door,front-.136,.713,1.061,.227,.059,'676863')
        for offset in (-.526,.526):
            for z in (.98,2.51):
                strip(d,door+offset,front-.157,z,.041,.132,.056,'77797b')
        for j in range(4):
            strip(d,door,front-.873+j*.2285,.201+j*.161,1.395,.023,.078,'666461',19)
        for side in (-1,1):
            for j in range(5):
                strip(d,door+.716*side,front-.802+j*.16,.244+j*.112,.063,.043,.064,'929491')
        if not pickup:
            for j in (.625,1.875):
                square_frame(d,x+1.02*j,front-.068,1.101,1.174,1.744,.041,.052,'c8c6bd')
            continue
        start,end=x+3.56,length*.375
        w=end-start
        centre=(start+end)*.5
        # Shallow return against the flush wall. The top cap is carried
        # by the projecting band above the ground-floor passage.
        strip(s,centre,-.063,.66,w,2.609,.102,'626362',19)
        for j in range(4):
            u=start+(j+.5)*w*.25
            for row in range(2):
                strip(s,u,-.13,.693+1.268*row,w*.25-.014,1.252,.04,
                      'b8ab74' if j in (0,2) else 'c5c6c2',19)
            if j in (0,3):
                s.panel(u,-.162,1.48,.426,1.436,'515959',14)
                square_frame(d,u,-.174,1.411,.492,1.522,.039,.045,'d7d7cf')
        s.box(centre,-.86,3.232,w,1.359,.492,'b7b8b5',19)
        strip(s,centre,-.871,3.712,w+.096,.066,1.413,'7e7d78',19)
        strip(s,5.95,-1.568,3.214,12.03,.045,.051,'656762',19)
        strip(s,5.95,-1.569,3.681,12.03,.045,.062,'787a77',19)
        # Use the project's original hand-drawn glyphs for the raised sign.
        word(s,9.056,-1.564,3.311,'WILDBERRIES',.302,['73616a'])
        word(s,9.041,-1.612,3.327,'WILDBERRIES',.302,
             ['c52781','af2079','a4297f','82308a','58398d'])
        s.panel(6.76,-1.582,3.317,.341,.324,'9c2b72')
        word(d,6.777,-1.598,3.418,'WB',.128,['e1d7d9'])
        for j in range(6):
            strip(d,7.42+.571*j,-1.558,3.317,.04,.261,.071,'8c8b8a')


def corner53(s,d,b,av,word):
    """The two silhouettes seen from Yaroslavskaya and the boulevard."""
    low,high = 31.005,36.815
    offices53(s,d,b,word)
    # The top of each exposed brick elevation has a paired projecting band.
    for k in (0,2,3,4,5,7,8,9,10,11,12,13):
        top=low if k in (0,12,13) else high
        L=span(s,b,k)
        for z in (top-1.39,top-1.24,9.53):
            # Avoid passing through the service-door transoms.
            strip(s,L*.5,-.037,z,L+.047,.071,.128,'c5c1af',5)
        for t in (.205,.795):
            strip(s,L*t,-.042,top-.90,.113,.53,.105,'b6ae94',6)
    # West gable. The insulated yellow cladding reaches above the fourth
    # residential floor in the gallery, with a base flashing and a vertical seam.
    L=span(s,b,13)
    strip(s,L*.5,-.04,.866,L,13.83,.092,'d2b779',SKIN)
    strip(s,L*.5,-.057,14.688,L,.075,.197,'8c816c')
    for k in range(1,5):
        strip(s,L*.2*k,-.089,.89,.018,13.78,.014,'b59864')
    strip(s,L*.5,-.099,8.049,L,.039,.023,'b9a375')
    # Upper and intermediate insulation repairs on the stream-facing return.
    L=span(s,b,5)
    s.panel(L*.181,0,.905,L*.362,high-.905,'c6c4bb',6)
    for z,h in ((32.774,2.99),(18.37,2.9)):
        strip(s,L*.181,-.024,z,L*.365,h,.089,'dedcd4',SKIN)
        strip(s,L*.181,-.066,z+h,L*.365,.037,.113,'8f8c7b')
    # The former generic single window on edge 4 is replaced in the shell,
    # including a soffit below the stack. Edge 3 retains its single opening.
    L=span(s,b,4)
    a=av(b)
    a.f=s
    a.slab=2.905
    a.z0=.905
    a.gold='beaa78'
    a.white='c6c4bb'
    a.honey(L*.5,L,12,high,5,depth=.285)
    # Facing into the narrow yard, an oculus with two diagonal reveals and
    # small paired landing windows rather than a plain roof edge.
    L=span(s,b,12)
    triangle(s,L*.5,-.23,low-.64,1.39,1.07)
    strip(s,L*.5,-.019,low-1.625,L*.226,1.36,.085,'c9aa72',6)

    span(s,b,2)
    # Keep the existing access, front grille, door and service housing.
    # Extend behind it over the mapped stair, stopping inside the parapet.
    x=15.62
    strip(s,x,14.89,high-.02,6.13,3.72,6.41,'bda06b',6)
    strip(s,x,14.89,high+3.67,6.41,.109,6.66,'797167',19)
    strip(s,x,14.89,high+3.762,6.24,.048,6.55,'5d5956',TAR)
    strip(s,x,14.89,high+.008,6.29,.161,6.52,'615b53',19)
    strip(s,x,14.89,high+.151,6.326,.052,6.57,'85837e',19)
    # Shallow steps linking the overrun with the lower cap.
    for j in range(3):
        strip(s,x,11.123+j*.196,high+3.02+j*.205,2.15,.215,.201,'827f76',5)
    for side in (-1,1):
        strip(s,x+3.072*side,14.89,high+1.36,.062,.875,1.864,'373737',7)
        for k in range(8):
            z=high+1.406+k*.103
            u=x+3.172*side
            s.face([(u,13.925,z),(u,15.855,z),(u-.073*side,15.855,z+.064),
                    (u-.073*side,13.925,z+.064)],'a6a69b',19)
        for v in (13.925,14.89,15.855):
            strip(d,x+3.141*side,v,high+1.324,.112,.971,.05,'9d9b91')
        for z in (1.316,2.258):
            strip(s,x+3.144*side,14.89,high+z,.196,.05,1.993,'8b8580',19)
        strip(s,x+2.932*side,18.088,high,.24,3.69,.141,'ae8955',6)
    # Cover the junction with a folded cap and two open rain spouts.
    strip(s,x,18.168,high+3.59,6.19,.134,.141,'878076',19)
    for u in (x-2.48,x+2.48):
        strip(d,u,18.221,high+3.495,.246,.161,.231,'6f736f')
        for z in (.951,2.47,3.289):
            strip(d,u,18.173,high+z,.152,.041,.115,'696969')
        d.tube((u,18.266,high+3.559),(u,18.266,high+.24),.062,'8c8780',19,7)
        d.tube((u,18.266,high+.26),(u,18.412,high+.117),.062,'8c8780',19,7)
    # Temper the ochre bay returns. A few wall-mounted dishes and their
    # coax drops are visible to the left of the front building entrance.
    span(d,b,0)
    for x,z in ((.89,17.32),(3.76,13.27),(7.3,21.8),(24.51,15.04)):
        dish(d,x,z)
    # Recent white repairs around a second-floor window and shop panels.
    L=span(s,b,0)
    bay=L*.234
    for z,x in ((3.82,L-bay*.74),(12.53,L-bay*.25)):
        # Narrow repairs surround the recessed window without closing it.
        for u in (-1,1):
            strip(s,x+u*1.227,-.009,z,.83,2.84,.026,'e5e1d9',SKIN)
        strip(s,x,-.009,z,1.658,.775,.026,'e5e1d9',SKIN)
        strip(s,x,-.009,z+2.384,1.658,.457,.026,'e5e1d9',SKIN)


def dish(f,x,z):
    f.tube((x,0,z-.24),(x,-.422,z-.17),.032,'615748',19,6)
    f.tube((x,-.41,z-.21),(x,-.46,z),.021,'76746a',19,6)
    for j in range(14):
        def point(k):
            a=k*pi/7
            return x+.281*cos(a),-.517+.063*sin(a),z+.326*sin(a)
        f.face([(x,-.449,z),point(j),point(j+1)],'b5b0a2',19)
    f.tube((x,-.588,z-.29),(x,-.886,z-.147),.015,'595344',19,5)
    f.tube((x,-.889,z-.132),(x,-.825,z-.105),.038,'312b29',19,6, caps=True)
    f.tube((x,-.19,z-.235),(x+.22,-.049,z-.644),.012,'463c30',19,5)
    f.tube((x+.22,-.049,z-.644),(x+.486,-.03,z-.642),.012,'463c30',19,5)


def roof_detail(f,x,y,z,w,h):
    """Roof access flashing, service conduit, counterflashing and vent cowls."""
    for s in (-1,1):
        strip(f,x+s*(w*.5+.034),y,z+.032,.196,.105,h+.247,'443f38',TAR)
        strip(f,x,y+s*(h*.5+.055),z+.032,w+.29,.123,.176,'534e48',TAR)
        strip(f,x,y+s*(h*.5+.044),z+.147,w+.235,.038,.113,'827d72')
    # Capped vent pipe in a bolted base, attached to the side of the enclosure.
    for sign in (-1,1):
        u=x+sign*(w*.5+.44)
        v=y-.30
        strip(f,u,v,z+.018,.473,.055,.463,'574d42',TAR)
        def pipe(a,b,r,t,ink):
            f.tube((u,v,z+a),(u,v,z+b),r,ink,19,10,r2=t,caps=True)
        pipe(.069,.205,.17,.096,'787775')
        pipe(.192,.711,.096,.096,'9d9a91')
        pipe(.638,.818,.148,.148,'414546')
        for j in range(3):pipe(.688+j*.058,.706+j*.058,.155,.155,'83857f')
        pipe(.81,.911,.203,.031,'aeafa7')
        for dx in [-.198,.198]:
            for dy in [-.188,.188]:
                f.tube((u+dx,v+dy,z+.069),(u+dx,v+dy,z+.09),.019,'a19d8c',19,5,caps=True)
    for j in (0,1):
        u=x-w*.5+.429+j*.106
        path=[(u,y-h*.5-1.28,z+.112),(u,y-h*.5-.211,z+.112),(u,y-h*.5-.15,z+.191),(u,y-h*.5-.136,z+.921),(u,y-h*.5+.021,z+.981)]
        for a,b in zip(path,path[1:]):f.tube(a,b,.024,'59534a' if j else '8d8376',19,5)
        strip(f,u,y-h*.5-.95,z+.024,.082,.08,.12,'898884',5)


def entry(f,w,h,is_avenue):
    """Hinges, a rebated door profile, kick plate, lock and name strip."""
    side = -.249 if is_avenue else .33
    # Polished stair nosings. Follow the actual fronts of the existing
    # steps and keep their original rise, run and collision.
    if is_avenue:
        for j in range(4):
            t=-1.37+j*.222
            z=-.494+j*.151
            strip(f,0,t+.029,z-.017,2.263,.023,.075,'8e867a',19)
            strip(f,0,t+.101,z+.001,2.194,.007,.038,'726b60',19)
    else:
        for j in range(3):
            strip(f,0,-1.319+j*.2895,-.344+j*.15,2.453-j*.076,.033,.067,'878378',19)
    for s in (-1,1):
        strip(f,s*(w*.5-.012),-.025,.003,.048,h,.05,'302d2b')
        for level in (.227,h-.29):
            f.tube((s*(w*.5-.021),-.057,level),(s*(w*.5-.021),-.057,level+.126),.021,'8c8070',19,7,caps=True)
    strip(f,0,-.026,h-.034,w,.044,.047,'383531')
    strip(f,0,-.021,.013,w,.044,.089,'847c6c')
    for start,end in ((-w*.5+.045,side-.018),(side+.018,w*.5-.045)):
        strip(f,(start+end)*.5,-.011,.073,end-start,.18,.018,'6b6a61')
        for s in (start+.028,end-.028):
            for v in (.093,.226):
                f.tube((s,-.019,v),(s,-.026,v),.009,'b7af9e',19,6,caps=True)
        for x in (start+.052,end-.052):
            strip(f,x,-.008,.328,.017,h-.774,.017,'353632')
    x=side+(.085 if is_avenue else -.184)
    for z in (.796,1.12):
        strip(f,x,-.051,z,.053,.057,.123,'898577')
    strip(f,x,-.125,.796,.041,.373,.046,'bbb8aa')
    strip(f,x,-.022,.59,.082,.147,.039,'6d695e')
    f.tube((x,-.052,.697),(x,-.065,.697),.018,'24211b',19,7,caps=True)
    if is_avenue:
        strip(f,0,-.019,h-.177,w-.088,.197,.038,'2e393a',14)
        square_frame(f,0,-.052,h-.19,w-.059,.235,.037,.067,'64655e')
        for u in (-.511,0,.511):strip(f,u,-.057,h-.153,.029,.162,.049,'4f5654')
        h-=.182
    strip(f,side-.177,-.036,h-.119,.276,.066,.073,'9b9484')
    f.tube((side-.21,-.083,h-.088),(side-.031,-.15,h-.031),.012,'333635',19,5)
    f.tube((side-.031,-.15,h-.031),(side+.051,-.023,h+.01),.012,'333635',19,5)


def trim(f,w,h,uv,level):
    """Use the same stile positions as the shader. Real depth at arm's reach."""
    a,b=uv[0]
    k=int(a*8)+8*int(b*8)
    x0,x1=[((u*8)%1-.018)/.964 for u in (a,uv[1][0])]
    if abs(x1-x0)<.01:return
    tone=('d7d4c6','c4c3b7','e3e0d8','dfdcd2','c7c4b9','b3a99c','e0e1d9')[k%7]
    if k%17==3:tone='8a6951'
    wide=k>=32
    stile=[.333,.667] if wide else [.58 if k%2==0 else .427]
    # Three faces per stile and a top rail with a shadowed lip.
    for u in [0,*stile,1]:
        x=w*(u-x0)/(x1-x0)
        if x<-.002 or x>w+.002:continue
        x=max(.023,min(x,w-.023))
        width=min(.071,w*(.034 if wide else .044)/abs(x1-x0))
        if u in (0,1):width=.049
        if level>9 and u in (0,1):continue
        if level>13:continue
        f.box(x,-.029,.009,width,.061,h-.018,tone,FRAME,11)
    if level<9:
        f.box(w*.5,-.029,h-.047,w,.068,.046,tone,FRAME,33)
        f.box(w*.5,-.044,.003,w+.038,.101,.036,'d6d6ca',FRAME,17)
        if k%6==1 and x1-x0>.9:
            f.box(w*.5,-.029,h*.758,w,.065,.049,tone,FRAME,49)
        if level<4:
            # A small handle and a drainage cover in the lower rail.
            x=w*(stile[-1]-.018-x0)/(x1-x0)
            if .035<x<w-.035:
                strip(f,x,-.071,h*.421,.021,.094,.033,'e0dfd7')
                strip(f,x,-.099,h*.415,.021,.117,.025,'d5d2c1')
            strip(f,w*.15,-.092,.016,.068,.014,.024,'98998d')
            # Two narrow facets on the exterior sill catch grazing light.
            f.face([(-.027,-.098,.008),(w+.027,-.098,.008),
                    (w+.027,-.142,-.013),(-.027,-.142,-.013)],'aaa89e',19)
            f.face([(-.027,-.142,-.033),(w+.027,-.142,-.033),
                    (w+.027,-.142,-.013),(-.027,-.142,-.013)],'858581',19)
