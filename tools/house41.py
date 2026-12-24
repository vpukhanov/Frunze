"""Frunze 41 · the three stepped sections beyond the Leskova shops.

Run in the model.py namespace. Geometry uses the 36 original way edges and
the shared finish library. Sources and limits are in house41_references.md.
"""


class _H41:
    # The shop floor is taller than each of the eleven residential rows.
    first = 3.966
    pitch = 2.914
    deck = 36.814
    cap = 43.627
    pale = 'd3cfc4'
    rose = 'c77b72'
    berry = 'b0675d'
    ledge = 'dcd5c3'
    dark = '595552'
    felt = '575456'
    zinc = '929696'
    grey = '817d78'
    frame = 'dedcd4'
    tint = '536470'

    def __init__(self, b):
        self.p = b['outline']
        self.r = random.Random(94687310)
        self.f = Form()

    def align(self, k):
        p, q = self.p[k], self.p[(k+1) % len(self.p)]
        self.f.frame(*p, atan2(q[1]-p[1], q[0]-p[0]))
        return math.dist(p, q)

    def side(self, a, b, z, t, c, tag=6, shift=0, uv=None):
        dx, dy = b[0]-a[0], b[1]-a[1]
        L = hypot(dx, dy)
        u, v = dy*shift/L, -dx*shift/L
        p = (a[0]+u, a[1]+v)
        q = (b[0]+u, b[1]+v)
        self.f.face([(*p,z), (*q,z), (*q,t), (*p,t)], c, tag,
                    uv or [(0,z), (L,z), (L,t), (0,t)])

    def outside(self):
        f, H, z, t = self.f, self.deck, self.first, self.pitch
        f.roof(self.p, H, self.felt)
        for k in range(36):
            w = self.align(k)
            x = w*.5
            # The three stairs project towards the courtyard. Model the
            # open half of each one separately, down to the ground porch.
            if k in (1,25,31):
                self.gallery(w)
            else:
                f.panel(x, 0, .026, w, .548, self.grey, 5)
                if k in (0,2,6,7,8,12,13,14,18,19,20,24,26,30,32):
                    f.panel(x, 0, .574, w, H-.574, self.rose, 6)
                else:
                    bottom, top = z+2*t, z+9*t
                    # Pale brick between the rose bands. Split the strip
                    # geometry at the colour changes to avoid depth fighting.
                    for a,b,colr in ((.574,bottom,self.rose),
                                     (bottom,top,self.pale),
                                     (top,H-.509,self.rose),
                                     (H-.509,H,self.ledge)):
                        f.panel(x, 0, a, w, b-a, colr, 6)
                    for a in (z-.211,bottom-.184,top-.13):
                        f.box(x, -.061, a, w+.032, .161, .158, self.ledge, 5, 49)
                    f.panel(x,-.027,.578,w,.16,self.ledge,5)
                    # A thin dark course above the shop wall and outer sill.
                    f.panel(x,-.043,bottom+.046,w,.108,self.grey,6)
            f.box(x,.067,H-.012,w+.066,.221,.248+(k%2)*.009,self.zinc,19,31)

    def lights(self, x, w=1.514, h=1.474, front=True, ac=None):
        f = self.f
        for j in range(11):
            z = self.first+j*self.pitch+1.018
            if h < 1:
                z += .397
            f.panel(x, -.044, z-.058, w+.133, h+.142, '827c73', 5)
            f.panel(x, -.083, z, w, h, white, 12, self.r.randrange(32))
            if front:
                f.box(x,-.095,z-.079,w+.199,.158,.083,self.ledge,19,17)
            if ac == j:
                f.box(x+.397,-.183,z-.759,.792,.366,.515,'cbc8bf',19,59)
                f.panel(x+.511,-.384,z-.692,.398,.364,'828586',19)

    def bevel_light(self, a, b, z, top):
        # Crop a single lite from the procedural window atlas on each bevel.
        self.side(a, b, z-.016, top+.012, self.frame, 19, .012)
        u, v = ((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
                for t in (.061,.939))
        i = self.r.randrange(32)
        lo, hi = (.504,.944) if i%2 else (.056,.498)
        uv = [((i%8+x)/8,(i//8+y)/8) for x,y in
              ((lo,.051),(hi,.051),(hi,.949),(lo,.949))]
        self.side(u,v,z+.041,top-.052,white,12,.047,uv)

    def loggia(self, x, w, depth, light=False, show_lip=True):
        """Stack of chamfered brick aprons, glazed on three faces."""
        f, z0 = self.f, self.first
        q = .52 if light else .587
        l, r, y = x-w/2, x+w/2, -depth
        pts = [(l,.008),(l,y+q),(l+q,y),(r-q,y),(r,y+q),(r,.008)]
        H = self.deck+(.79 if light else .174)
        colour = self.pale if light else self.rose
        dark = 'bfbbb0' if light else self.berry
        f.face([(*p,z0-.093) for p in reversed(pts)],'918a81',5)
        for j,(a,b) in enumerate(zip(pts,pts[1:])):
            self.side(a,b,z0-.093,H,dark if j in (0,4) else colour)
            self.side(a,b,H-.112,H+.038,self.zinc,19,.014)
        self.side(pts[-1],pts[0],self.deck-.012,H+.039,self.grey,19)
        f.face([(*p,H+.039) for p in pts],self.felt,5)
        for j in range(11):
            z = z0+j*self.pitch
            low, top = z+1.047, z+self.pitch-.10
            self.bevel_light(pts[1],pts[2],low,top)
            self.bevel_light(pts[3],pts[4],low,top)
            span = w-2*q
            for sign in (-1,1):
                idx = self.r.randrange(32)+(32 if light else 0)
                f.panel(x+sign*span*.25,y-.048,low,span*.5,top-low,white,12,idx)
            if show_lip:
                f.panel(x,y-.033,z-.038,span,.094,dark,6)
            # Occasional thicker dividers at the centre of the glazed bank.
            if j in (1,6,9):
                f.panel(x,y-.069,low,.061,top-low,self.frame,19)

    def avenue(self, k, w):
        if k in (7,13,19):
            x = w*.5
            self.loggia(x,6.596,.828,True)
            self.shop(k,x)
            self.head(x)
            return
        # The paired rose bay is close to the projecting white stack, not
        # centred on the wing. The two plain windows stay towards the end.
        if k in (5,11,17):
            xs = (w-11.837,w-8.075)
            bay = w-2.739
        else:
            xs = (6.862,9.237)
            bay = 2.674
        self.loggia(bay,4.766,1.693)
        for i,x in enumerate(xs):
            self.lights(x,ac={(5,0):8,(11,1):6,(15,1):2,(17,1):8}.get((k,i)))
            self.shutter(x)
        self.shutter(bay,2.951)

    def end(self, k, w):
        # The south-facing return is visible above the bright shop roof.
        # The reverse sides have a much larger uninterrupted brick panel.
        if k in (10,16,22):
            self.loggia(w*.328,4.693,1.387)
            self.lights(w*.786)
            self.shutter(w*.32,2.96)
            self.shutter(w*.786)
        else:
            self.lights(w*.231,front=False)
            self.shutter(w*.231)

    def court(self, k, w):
        if k in (3,27,33):
            self.lights(1.127,1.086,.617,False)
            self.lights(4.071,front=False,ac=1 if k==3 else None)
            self.loggia(8.171,4.759,1.297,show_lip=False)
            self.lights(w-1.8,front=False)
            for x in (4.071,8.17,w-1.8):
                self.shutter(x,2.004)
        else:
            self.loggia(w-2.973,4.596,1.29,show_lip=False)
            self.lights(2.288,front=False)
            self.shutter(2.288)
            self.shutter(w-2.973,2.838)

    def shutter(self, x, w=1.741):
        f = self.f
        f.panel(x,-.048,1.071,w+.241,1.989,self.ledge,5)
        f.panel(x,-.079,1.164,w,1.798,'b5b2af',19)
        f.panel(x,-.131,1.073,w+.154,.087,'b6af9f',5)
        f.box(x,-.083,2.888,w+.213,.215,.204,'d5d1ca',19,33)
        f.panel(x,-.03,.184,.661,.251,self.dark,19)

    def gallery(self, w):
        f, H = self.f, self.deck
        l, r = .323, 3.379
        mid = (l+r)*.5
        for a,b in ((0,l),(r,w)):
            f.panel((a+b)*.5,0,.026,b-a,H-.026,self.rose,6)
        f.panel(mid,1.147,-.178,r-l,H+.178,'594342',6)
        self.side((l,0),(l,1.147),-.178,H,self.berry)
        self.side((r,1.147),(r,0),-.178,H,self.berry)
        for j in range(11):
            z = self.first+self.pitch*j
            f.box(mid,.556,z-.155,r-l,1.143,.163,'96857a',5,49)
            f.box(mid,.061,z,r-l,.169,.571,self.berry,6,21)
            f.panel(mid,-.037,z+.986,r-l,.076,'877961',19)
            f.panel(mid,-.036,z+.699,r-l,.043,'605249',19)
            for side in (-1,1):
                f.panel(mid+side*.778,-.044,z+.544,.042,.463,'786f5c',19)
            # Narrow landing lights with a dark head and a slim central post.
            f.panel(5.356,-.044,z+1.246,1.706,.678,'754f48',6)
            f.panel(5.356,-.069,z+1.284,1.575,.461,self.frame,19)
            for d in (-.385,.385):
                f.panel(5.356+d,-.096,z+1.331,.704,.364,'434d52',14)
            f.panel(mid+.216,1.114,z+.149,1.202,2.121,'453c38',19)
            f.panel(mid+.216,1.084,z+1.199,1.048,.914,'504846',19)
        f.panel(mid,-.023,self.first+11*self.pitch-.168,r-l,
                H-self.first-11*self.pitch+.168,self.rose,6)
        # Dark folded metal over the gated approach. A raised centre blade
        # divides the two openings under the porch canopy.
        f.box(w*.5,-1.306,-.148,w+.323,2.767,.668,self.grey,5,27)
        f.box(w*.5,-1.341,3.146,w+.419,2.903,.731,'656d77',7)
        for x in (.194,3.719,7.196):
            f.box(x,-2.456,.517,.369,.482,2.669,self.rose,6,15)
        f.box(4.062,-2.753,.521,1.737,.382,3.993,self.rose,6,27)
        f.panel(4.197,-2.975,.629,.612,3.585,'615c61',19)
        for i in range(14):
            f.panel(4.197,-2.993,.687+i*.252,.609,.124,'777478',19)
        f.box(4.062,-2.753,4.502,1.837,.477,.088,self.dark,19,31)
        f.panel(mid,-.152,.524,3.323,2.611,'473934',19)
        f.panel(5.796,-.124,.524,2.939,2.612,'6a4e49',19)
        for i in range(29):
            f.panel(.296+i*.248,-2.595,.506,.047,2.645,'9c7367',19)
        for z in (1.183,2.431):
            f.panel(w*.5,-2.602,z,7.269,.071,'8d574d',19)
        for i in range(2):
            f.box(w+.457-i*.232,-1.304,-.151,1.197-i*.468,2.406,
                  .319+i*.173,'a1988e',5,19)

    def shop(self, k, x):
        """Ground glass lobby under a shallow folded fascia."""
        f = self.f
        metal = 'dfdfd9'
        f.box(x,-.948,-.147,7.804,1.987,.43,'96948e',5,27)
        f.box(x,-2.189,-.136,3.775,.558,.285,'aaa59c',5,27)
        f.box(x,-.066,.279,7.575,.142,2.734,metal,19,11)
        for d in (-2.811,-1.731,1.731,2.811):
            f.panel(x+d,-.18,1.248,1.009,1.598,self.tint,14)
            f.panel(x+d,-.215,1.728,1.015,.061,self.frame,19)
        for d in (-.522,.522):
            f.panel(x+d,-.183,.339,.92,2.466,'aba9a5',19)
            f.panel(x+d,-.213,1.326,.817,1.334,'5c6b73',14)
            f.panel(x+d*.24,-.249,1.072,.053,.469,self.grey,19)
        pts = [(x-6.352,2.914),(x-3.702,-2.076),(x+3.702,-2.076),(x+6.352,2.914)]
        f.face([(*p,2.938) for p in reversed(pts)],'c4c1b6',5)
        f.face([(*p,3.869) for p in pts],self.zinc,19)
        for j,(a,b) in enumerate(zip(pts,pts[1:])):
            c = '274278' if k==19 and j!=0 else metal
            self.side(a,b,2.938,3.869,c,19)
            self.side(a,b,2.928,3.011,'71777d',19,.016)
        for side in (-1,1):
            f.panel(x+side*3.486,-.164,.341,.307,2.535,'eeece6',19)
            f.box(x+side*3.54,-1.818,2.784,.355,.373,.144,'cecbc7',19,43)
        for dx in (-3.54,-1.547,1.547,3.54):
            f.tube((x+dx,-1.818,.267),(x+dx,-1.818,2.95),.106,metal,19,6)
            f.tube((x+dx,-1.818,.269),(x+dx,-1.818,.519),.119,'858682',19,6)

    def head(self, x):
        """Street screen and the crosshead over the long central stair."""
        f, H, T = self.f, self.deck, self.cap
        # The open U-shaped upper parapet sits above the broad white bay.
        # A separate set-back, dark-capped plant housing is visible above it.
        for sign in (-1,1):
            f.box(x+sign*3.587,1.381,H-.065,.568,3.161,3.746,self.berry,6,15)
            f.box(x+sign*3.587,1.381,H+3.679,.644,3.219,.174,self.zinc,19,31)
        f.box(x,-.039,H-.041,6.743,.377,3.379,self.rose,6,15)
        f.box(x,-.071,H+3.332,6.766,.484,.197,self.dark,19,31)
        f.panel(x,-.26,H+.226,6.583,1.361,self.pale,6)
        f.panel(x,-.28,H+1.581,6.721,.286,'87726b',19)
        f.box(x,-.258,H+1.867,6.939,.175,.196,self.ledge,5,49)
        f.panel(x,-.266,H+2.287,6.627,.329,'794337',6)
        f.box(x,-.263,H+2.599,6.929,.219,.305,self.ledge,5,49)
        # The dark roof is a long rectangle with an overhanging transverse
        # head, repeated three times at the offsets in the mapped footprint.
        f.box(x,14.454,H-.012,7.539,9.516,3.607,self.rose,6,15)
        f.box(x,14.454,H+3.579,7.741,9.718,.173,self.zinc,19,31)
        f.box(x,14.454,H+3.74,7.266,9.248,.073,self.felt,5,31)
        f.panel(x,19.232,H+.491,1.859,1.192,white,12,self.r.randrange(32),True)
        f.box(x,8.818,H-.017,9.763,3.927,T-H-.269,self.rose,6,15)
        f.box(x,8.818,T-.298,9.999,4.18,.302,self.dark,19,31)
        f.box(x,8.818,T,9.515,3.738,.072,self.felt,5,31)
        for i in (-1,1):
            f.panel(x+i*2.307,6.831,T-1.675,4.297,1.129,'aaa9a3',19)
            f.panel(x+i*2.307,6.795,T-1.54,4.089,.823,'696d70',7)
            # The paired pale caps are visible against the sky over the shops.
            f.box(x+i*2.236,7.945,T+.063,4.074,1.779,.928,'b7b8b4',19,31)
            f.box(x+i*2.236,7.945,T+.986,4.219,1.881,.142,self.dark,19,31)
            f.panel(x+i*2.236,7.034,T+.104,3.972,.196,'757878',19)
        # Carry the horizontal courses around the narrow returns. End-on
        # from Leskova this is the only part of the crosshead above the eaves.
        for a,b in (((x+4.882,6.854),(x+4.882,10.782)),
                    ((x-4.882,10.782),(x-4.882,6.854))):
            self.side(a,b,T-1.684,T-.546,'999791',19,.026)
            self.side(a,b,T-1.504,T-.724,'65686a',19,.053)
            self.side(a,b,T-2.153,T-1.876,self.ledge,5,.088)
        f.box(x,6.827,T-2.153,9.816,.153,.277,self.ledge,5,49)

    def create(self):
        self.outside()
        for k in (5,7,9,11,13,15,17,19,21):
            self.avenue(k,self.align(k))
        for k in (4,10,16,22,28,34):
            self.end(k,self.align(k))
        for k in (3,23,27,29,33,35):
            self.court(k,self.align(k))
        return self.f


def house41_building(b):
    return _H41(b).create() if b['id'] == 94687310 else None
