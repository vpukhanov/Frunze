"""Volga Park, Frunze 54Б. Register ahead of north_skyline in tools/bake.py.
Uses only the existing Form, Finish palette and generated window atlas. See
volga54_references.md for the dated views and the limits of the reconstruction.
"""


def volga54_building(b):
    if b.get('id') != 837349635:
        return None

    from math import atan2, dist
    from random import Random

    f = Form()
    panel, box, face = f.panel, f.box, f.face
    pts = b['outline']
    shell, coral, granite = 'd9d6cf', 'e1432e', '83898b'
    ink, metal = '252c33', '464b50'
    deck, pitch, parapet = 3.89, 2.91, 51.21
    roof = parapet - .56

    def frame(k):
        p, q = pts[k], pts[(k+1) % 4]
        f.frame(*p, atan2(q[1]-p[1], q[0]-p[0]))
        return dist(p,q)

    # Bay numbers count from the Leskova corner looking at the avenue shops.
    # The end walls have just three stacks, with a double light in the middle.
    street = (3,2,2,1,1,3,2,3,2, 2,2,3,2,3,1,1,3,2,2,2,2,3, 2,3,1,1,3,2,2,2,3)
    yard = (3,2,2,3,2,2,3,2,3, 2,2,3,2,3,2,2,3,2,2,2,2,3, 2,3,2,2,3,2,2,2,3)
    # Metal service baskets under the windows. On the three-light windows
    # the rack stops under the second light. Some have a coloured infill
    # panel between windows instead of a projecting cage.
    baskets = {1,2,5,6,8,9,10,12,17,18,19,20,22,23,26,27,29,30}
    # The oblique overhead view also resolves some projecting ranks on the
    # back. Use their approximate positions, without copying the front grid.
    courtyard_baskets = {1,3,4,5,7,9,15,17,18,19,23,24,25,26,27,29}
    lime = '91bc2b'
    screen = 'e2e3df'
    # The wide view shows an eight-floor repeat. Read each row bottom up.
    # A dash leaves painted render between windows, without a rack or screen.
    accents = {
        1:'WGWKWRWW',  5:'WRWWWGWK',  7:'-K-R---G',
        9:'RGRKRRRR', 11:'-K-G---K', 13:'-K---G--',
       17:'RGRKRRRR', 19:'RKRGRRRK', 21:'-W---G--',
       23:'WKWRWWWG', 27:'WKWGWWWR', 29:'WRWKWGWK'
    }
    swatches = {'K':'535d69','G':lime,'R':coral,'W':screen}

    def lite(x,y,z,w,h,tile,side):
        # Sample one pane of a locally painted curtain/blind tile. Splitting
        # adjacent panes lets the anthracite outer frame form the mullions.
        a,c = x-w*.5,x+w*.5
        if side:
            l,r = (.667,.92) if tile%2==0 else (.547,.92)
        else:
            l,r = (.080,.524) if tile%2==0 else (.080,.365)
        uv = [((tile%8+u)/8,(tile//8+v)/8) for u,v in
              ((l,.07),(r,.07),(r,.924),(l,.924))]
        face([(a,y,z),(c,y,z),(c,y,z+h),(a,y,z+h)],'ffffff',12,uv)

    def upper(k,L):
        side = k in (1,3)
        cols = (1,2,1) if side else (street if k==2 else yard)
        r = Random(837349635+83*k)
        if side:
            panel(L/2,0,deck,L,parapet-deck,shell,5)
        else:
            for a,c,tint in ((0,9,shell),(9,22,coral),(22,31,shell)):
                panel(L*(a+c)/62,0,deck,L*(c-a)/31,parapet-deck,tint,5)
        for j,n in enumerate(cols):
            if side:
                # The long blank pier is nearest the shops on each return.
                x = L*((.224,.421,.622)[j] if k==1 else (.378,.579,.776)[j])
            else:
                x = L*(j+.5)/31
                if k==0:
                    x = L-x
            w = (0,1.11,1.795,2.42)[n]
            h = 1.775
            red = 9<=j<22
            tint = coral if red else screen
            rack = not side and j in (baskets if k==2 else courtyard_baskets)
            for level in range(16):
                z = deck+pitch*level+.775
                # At ground viewpoints the avenue face and short ends keep
                # separate lights and the characteristic low safety rail.
                if k:
                    tile = r.choice((0,2,4,6,7,8,10,11,14,15,16,18,19,20,21,22,23,24,26,27,28,30,31))
                    panel(x,-.036,z,w,h,ink,19)
                    cell = (w-.077)/n
                    for q in range(n):
                        lite(x+(q-.5*(n-1))*cell,-.063,z+.083,cell-.069,h-.156,tile,q*2+1>n)
                    panel(x,-.089,z+.344,w-.088,.085,ink,19)
                else:
                    tile = r.randrange(32,64) if n==3 else r.randrange(32)
                    a,c = x-w/2,x+w/2
                    face([(a,-.044,z),(c,-.044,z),(c,-.044,z+h),(a,-.044,z+h)],
                         'ffffff',12,atlas(tile,8,8,.049))
                if side:
                    continue
                accent = accents[j][level%8] if k==2 and j in accents else '-'
                if rack:
                    if k==2:
                        colour = swatches.get(accent,tint)
                    else:
                        v = r.random()
                        colour = tint if v>.24 else (lime if v<.068 else (
                                 swatches['K'] if v<.157 else (screen if red else coral)))
                    width = 1.455 if n==2 else 1.607
                    u = x + (w-width)*(-.48 if k==2 else .48)
                    # Open-backed folded boxes, anchored right into the wall.
                    box(u,-.345,z-.845,width,.711,.796,colour,19,59 if k==2 else 11)
                elif level and n==3:
                    if k==2:
                        if accent=='-':
                            continue
                        colour = swatches[accent]
                    else:
                        if r.random()>.215:
                            continue
                        colour = r.choice(('858a8b','757e88','b9bebb',lime))
                    panel(x,-.028,z-1.137,w,1.137,colour,13)

    # The recessed common entrances are distinct from the many flush doors of
    # the small shops. Their canopies are thin sheets over individual doors.
    entries = (2,13,23)
    shops = {0,5,6,9,11,16,17,20,21,27,28}
    signs = {
        0:('2c2c2d','f6c028'), 1:('352922','efe8df'), 5:('433e36','ccad68'),
        6:('246e5c','ecece2'), 9:('53302a','ebdcd2'), 11:('694c59','dfc7da'),
        16:('30443e','adbca1'), 17:('593435','e5ccba'), 20:('a32625','faf1dd'),
        21:('312c31','ece9df'), 26:('2b302e','eeeadd'), 27:('387942','e6ebba'),
        28:('396479','b9e3e1')
    }

    def vestibule(x,w,d):
        a,c = x-w/2,x+w/2
        t = deck-.036
        for points,shade in (
            ([(a,0,.093),(c,0,.093),(c,d,.093),(a,d,.093)],'999993'),
            ([(a,0,t),(a,d,t),(c,d,t),(c,0,t)],'555957'),
            ([(a,0,.092),(a,d,.092),(a,d,t),(a,0,t)],'65696b'),
            ([(c,d,.092),(c,0,.092),(c,0,t),(c,d,t)],'646b70')
        ):
            face(points,shade,5)
        panel(x,0,t,w,deck-t,granite,5)
        panel(x,0,.026,w,.067,'707579',5)
        panel(x,d,.093,w,t-.093,ink,19)
        for s,colour in ((-1,'33454a'),(1,'414d4e')):
            panel(x+s*w*.224,d-.035,.227,.415*w,2.118,colour,14)
            panel(x+s*w*.224,d-.035,2.49,.415*w,.786,'546368',14)
        panel(x-.109,d-.082,.92,.055,.702,'bbb6ab',19)

    def shop(x,w,door,slot,end=False):
        z = .11 if door else .636
        h = 3.294-z
        panel(x,-.047,z,w,h,ink,19)
        # Different sill heights, transoms, dark entrance frames and opaque
        # blinds are legible from the island. Avoid a continuous shop strip.
        blind = not door and slot in (7,10,12,18,19,22,28,29,30)
        tone = ('506269','4c5657','455158','58656b','404d51')[slot%5]
        if blind:
            lite(x,-.073,z+.094,w-.141,2.27-z,21 if slot%3 else 28,False)
        else:
            panel(x,-.073,z+.094,w-.141,2.27-z,tone,14)
        if door or w>1.31:
            panel(x+(-.12 if door else 0),-.095,z+.086,.068,2.29-z,ink,19)
        tint = 'ac9d55' if end and slot else ('7d8587' if blind else '526569')
        panel(x,-.083,2.45,w-.143,.745,tint,14 if not end else 13)
        if door:
            panel(x+.011,-.129,1.073,.059,.636,'baafa2',19)
        else:
            panel(x,-.093,z-.034,w+.095,.062,'595e5d',19)

    def lettering(text,x,y,z,w,h,colour):
        # Hand-drawn straight strokes on the most exposed signs, at a reading
        # height of 18–24 cm. Coordinates cover a 4 by 6 unit cap height.
        shapes = {
            '5':'0646 0603 0343 4340 4000',
            '4':'0603 0343 3630',
            'Б':'0600 0646 0343 4340 4000',
            'B':'0600 0646 0343 0040 4640',
            'E':'0600 0646 0343 0040',
            'R':'0600 0646 0343 4643 1340',
            'Ш':'0600 0040 2620 4640',
            'Т':'0646 2620',
            'О':'0600 0646 4640 0040',
            'Р':'0600 0646 0343 4643',
            'Ы':'0600 0323 2320 0020 4640',
            'У':'0603 0343 4640 0040',
            'П':'0600 0646 4640',
            'А':'0600 0646 4640 0242',
            'Л':'0016 1646 4640',
            'Ч':'0603 0343 4640',
            ' ':''
        }
        unit = w/len(text)
        for i,ch in enumerate(text):
            start = x-w*.5+i*unit+unit*.147
            for stroke in shapes[ch].split():
                a,c,b,d = map(int,stroke)
                u,v = start+a*unit*.176,z+c*h/6
                r,s = start+b*unit*.176,z+d*h/6
                dx,dz = r-u,s-v
                thick = h*.071/(dx*dx+dz*dz)**.5
                du,dv = dz*thick,-dx*thick
                face([(u+du,y,v+dv),(r+du,y,s+dv),(r-du,y,s-dv),(u-du,y,v-dv)],colour,13)

    def nameplate(x,w,j):
        bg,fg = signs[j]
        if j in (6,27):
            # These are the two actual pharmacy positions. The label
            # uses the existing generic Cyrillic pharmacy face.
            panel(x,-.118,3.334,w,.348,'ffffff',11,4)
            x0=x-w*.5-.193
            panel(x0,-.15,3.264,.147,.465,'52c34e',16)
            panel(x0,-.154,3.413,.467,.143,'52c34e',16)
        elif j in (0,1,21):
            panel(x,-.117,3.32,w,.32,bg,13)
            lettering({0:'BEER',1:'У ПАЛЫЧА',21:'ШТОРЫ'}[j],x,-.148,3.373,
                      1.079 if j==0 else w-.155,.213,fg)
        else:
            panel(x,-.117,3.32,w,.32,bg,13)
            # Small groups of lit strokes represent lettering below readable
            # size at the bus stop. No brands, imported graphics or contact data.
            for a,c in ((.054,.199),(.23,.434),(.474,.612),(.67,.922)):
                panel(x+(.5*(a+c)-.5)*w,-.14,3.412,w*(c-a),.133,fg,13)
        if j in shops:
            box(x,-.53,3.676,w+.22,1.093,.048,'9aabae',14,49)

    def railing(x,width):
        box(x,-.63,.059,width,1.31,.143,'b5b4ac',5,27)
        box(x,-1.255,1.122,width,.049,.054,metal,19,25)
        panel(x,-1.257,.304,width,.043,metal,19)
        n = round(width/.287)
        for i in range(n+1):
            panel(x+width*(i/n-.5),-1.263,.20,.037,.93,metal,19)
        for sign in (-1,1):
            box(x+sign*width/2,-.621,1.12,.058,1.269,.054,metal,19,27)

    def ground(k,L):
        side = k in (1,3)
        def loc(j):
            return L*(j+.5)/31 if k==2 else L*(1-(j+.5)/31)
        def solid(a,c):
            panel((a+c)*.5,0,.026,c-a,deck-.026,granite,5)
        if side:
            solid(0,L)
            for j,rel in enumerate((.224,.421,.622) if k==1 else (.378,.579,.776)):
                shop(L*rel,1.257 if j!=1 else 1.62,False,j,True)
            # The cellar guard and blue/white address plate flank the corner.
            railing(L*(.482 if k==1 else .539),7.03)
            px=L-1.02 if k==1 else 1.02
            panel(px,-.077,4.05,1.324,.32,'465977',13)
            lettering('54Б',px,-.105,4.099,.662,.215,'e2e4df')
            return
        a = 0
        for j in (entries if k==2 else reversed(entries)):
            x = loc(j)
            w = (2.71 if j==2 else 2.79) if k==2 else 3.704
            solid(a,x-w/2)
            vestibule(x,w,(1.37 if j!=23 else .51) if k==2 else .748)
            a = x+w/2
        solid(a,L)
        for j,n in enumerate(street if k==2 else yard):
            if j in entries:
                continue
            x = loc(j)
            if k==2:
                door = j in shops
                w = 1.777 if door else (1.182 if n==1 else 1.584)
                shop(x,w,door,j)
                if j in signs:
                    nameplate(x,max(1.765,w+.23),j)
                if j in (0,5,9,26):
                    box(x-1.247,-.27,.059,.367,.385,.934,'514c47',19,27)
            else:
                w = 1.89
                panel(x,-.041,.641,w,2.592,ink,19)
                panel(x,-.075,.718,w-.147,2.426,'ffffff',12,24 if j%2 else 8)


    f.roof(pts,roof,'636566')
    for k in range(4):
        L = frame(k)
        upper(k,L)
        ground(k,L)
        # Inside face of the upstand, with a thin folded perimeter cap.
        panel(L/2,.159,roof-.026,L,parapet-roof+.026,'888d8b',19,reverse=True)
        box(L/2,.079,parapet-.027+.004*(k%2),L+.083,.231,.128,'c7cbc9',19,31)

    # Pairs of rectangular rooftop plant enclosures, transverse expansion
    # strips, and the broken ranks of low silver vent caps from the aerial.
    L = frame(2)
    D = dist(pts[1],pts[2])
    for x in (L*.321,L*.612):
        box(x,D/2,roof,.158,D-.347,.124,'b2b6b5',19,31)
    for x in (10.80,47.71,81.18):
        for dx,w,d in ((0,2.93,5.347),(4.321,3.52,4.789)):
            h = 1.655 if dx==0 else 1.41
            v = 3.415 if dx==0 else 3.157
            box(x+dx,v,roof,w,d,h,'afb2ad',5,31)
            box(x+dx,v,roof+h-.019,w+.144,d+.16,.124,'dbddd3',19,31)
            panel(x+dx,v-d/2-.024,roof+.289,w*.689,.804,'676b6a',7)
            box(x+dx,v,roof+h+.096,w-.996,d-1.22,.043,'787a76',19,16)
        box(x-2.14,6.013,roof,2.37,1.457,.895,'d6d7cf',19,31)
        box(x+7.268,6.077,roof,2.38,1.412,.813,'d6d7cf',19,31)
    for y,rows in (
        (8.47,((4.97,3.2),(10.15,4.93),(16.59,4.26),(22.2,2.3),(25.27,2.896),
               (40.59,3.61),(46.86,4.63),(53.09,4.04),(73.82,4.38),(81.52,4.277),
               (86.11,3.87),(93.24,4.84),(98.69,2.76))),
        (6.51,((23.45,4.78),(40.3,3.95),(74.0,4.48),(93.4,4.8))),
        (7.41,((28.92,2.46),(31.83,2.27),(34.99,2.41),(58.85,2.1),(62.36,2.51),
               (65.12,2.36),(68.24,2.79)))
    ):
        for x,w in rows:
            box(x,y,roof,w,1.393,.75,'d2d4cf',19,31)
    for x in (9.67,26.52,46.57,60.77,73.53,93.39):
        box(x,11.56,roof,.772,.952,.727,'b8bcbe',19,31)
    f.frame()
    return f
