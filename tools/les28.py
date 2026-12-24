"""Leskova 28, way 94511645. Executed in the Blender model.py namespace.

Set out from the surveyed corners. Long edges 0 and 2 have different
window and balcony rhythms. See les28_references.md for image provenance.
"""


class _L28:
    wall = 'd2d0c6'
    honey = 'd5ac55'
    sand = 'cfaf65'
    chalk = 'dfdacb'
    base = '817c75'
    folded = 'a7a49a'
    lip = '61625e'
    felt = '59585a'
    sill = 'c2beb2'
    level = .785
    pitch = 2.953
    deck = 31.289
    core = 35.921

    def __init__(self, b):
        self.r = random.Random(94511645)
        self.f = Form()
        self.p = b['outline']

    def edge(self, k):
        a, e = self.p[k], self.p[(k+1) % 4]
        self.f.frame(*a, atan2(e[1]-a[1], e[0]-a[0]))
        return math.dist(a, e)

    @staticmethod
    def axes(w):
        # The middle two staircase axes are noticeably closer together.
        return (13.915, 37.153, w-37.153, w-13.915)

    def band(self, a, b, z0, z1, c, m=6, inset=0, uv=None):
        """One outward face along an arbitrary edge in the local frame."""
        dx, dy = b[0]-a[0], b[1]-a[1]
        U = hypot(dx, dy)
        x, y = dy*inset/U, -dx*inset/U
        p, q = (a[0]+x, a[1]+y), (b[0]+x, b[1]+y)
        self.f.face([(*p,z0), (*q,z0), (*q,z1), (*p,z1)], c, m,
                    uv or [(0,z0), (U,z0), (U,z1), (0,z1)])

    def outside_walls(self):
        f, H = self.f, self.deck
        f.roof(self.p, H, self.felt)
        for k in range(4):
            w = self.edge(k)
            # The first and last courses tie into the foundation in bake.py.
            f.panel(w/2, 0, -.18, w, H+.191, self.wall, 6)
            f.panel(w/2, -.024, -.24, w, self.level+.262, self.base, 5)
            f.panel(w/2, -.045, self.level-.031, w, .153, self.sill, 5)
            if k % 2:
                self.gable(w)
                f.box(w/2, .044, H-.022+.004*(k//2), w+.069, .18, .262, self.folded, 19, 31)
                continue
            # On the broad faces the yellow header crosses above the windows.
            # The lower belt is between the third and fourth residential rows.
            f.panel(w/2, -.016, H-3.289, w, 2.762, self.sand, 6)
            f.panel(w/2, -.014, self.level+3*self.pitch-.414, w, 1.051, self.sand, 6)
            f.panel(w/2, -.033, H-.528, w, .228, self.chalk, 6)
            if k == 0:
                f.box(w/2, .043, H-.029, w+.082, .193, .185, self.lip, 19, 31)
            else:
                # Stop coping at the four projecting yellow stair towers.
                a = .018
                for b in self.axes(w)+(w+3.049,):
                    end = b-3.069
                    f.box((a+end)/2, .048, H-.015, end-a, .198, .166, self.lip, 19, 31)
                    a = b+3.069

    def gable(self, w):
        # Both high ochre rectangles stop at the pale central brick pier.
        f, H = self.f, self.deck
        a = w*.374
        for x in (a*.5, w-a*.5):
            f.panel(x, -.027, H-5.369, a, 4.026, self.honey, 6)
            f.panel(x, -.039, H-5.477, a, .128, self.sand, 6)
        # Slight vertical breaks are visible in raking light on the end wall.
        x = w*.5
        f.box(x, -.015, self.level+.071, .144, .118, H-self.level-.103, 'b8b5a8', 6, 11)
        f.panel(x, -.081, self.level+.071, .071, H-self.level-.113, 'c5c1b6', 6)
        f.panel(x, -.031, H-.546, w, .264, self.chalk, 6)

    def lights(self, x, broad, front):
        # The existing window atlas supplies seals, mullions and interior shade.
        f, r = self.f, self.r
        for j in range(10):
            z = self.level+self.pitch*j+.905
            width = 1.478 if broad else 1.411
            f.panel(x, -.092, z, width, 1.487, white, 12, r.randrange(32))
            if front:
                # The dark head and bent sill remain visible in the approach
                # from the stop, where the sun is almost parallel to this wall.
                f.panel(x, -.061, z-.043, width+.109, 1.594, '8f8c7f', 5)
                f.box(x, -.097, z-.057, width+.144, .181, .082, self.sill, 19, 17)

    def windows(self, w, front):
        # Lay out lights in the masonry BETWEEN full-height loggias.
        X = self.axes(w)
        if front:
            for x in X:
                self.lights(x, 0, True)
            for x in (2.185, 5.327):
                self.lights(x, 1, True)
                self.lights(w-x, 1, True)
            for j in range(3):
                mid = (X[j]+X[j+1])*.5
                delta = (-1.495, 1.495) if j == 1 else (-3.111, 0, 3.111)
                for d in delta:
                    self.lights(mid+d, 1, True)
        else:
            for x in X:
                for side in (-1, 1):
                    self.lights(x+side*4.601, 1, False)
            for x in (1.823, (X[0]+X[1])*.5):
                self.lights(x, 1, False)
                self.lights(w-x, 1, False)

    def bay(self, x, front, index):
        """Glazed chamfers flank sliding banks above solid yellow aprons."""
        f, r = self.f, self.r
        w, cut, depth = (5.301, .918, 1.273) if front else (3.899, .631, 1.146)
        left, right = x-w/2, x+w/2
        y = -depth
        knots = [(left,.012), (left,y+cut), (left+cut,y),
                 (right-cut,y), (right,y+cut), (right,.012)]
        z0 = self.level
        top = self.deck+(.886 if front else .682)
        ab = list(zip(knots,knots[1:]))
        # Shallow foot under the first brick apron. The main outline stays put.
        f.box(x, y*.252, -.217, w-.084, depth*.52, z0+.188, self.base, 5, 11)
        f.face([(*q,z0-.068) for q in reversed(knots)], '858278', 5)
        for j,(p,q) in enumerate(ab):
            if j in (0,4):
                self.band(p, q, z0-.068, top, self.wall)
            else:
                self.band(p, q, z0-.068, top, self.sand)
            self.band(p, q, top-.163, top+.031, self.lip, 19, .009)
        # Close the back of the head above the flat roof.
        self.band(knots[-1],knots[0],self.deck-.033,top+.031,self.folded,19)
        f.face([(*q,top+.031) for q in knots], '69696a', 19)
        # The centre of each bevelled balcony is a pair of double sliders on
        # the southeast side. Along the court it is a shorter three-light run.
        for level in range(10):
            z = z0+level*self.pitch
            z1, z2 = z+.939, z+self.pitch-.146
            for j in (1,2,3):
                p,q = ab[j]
                if j == 2:
                    if front:
                        for dx in (-1,1):
                            f.panel(x+dx*(w-2*cut)*.25, y-.029, z1,
                                    (w-2*cut)*.5, z2-z1, white, 12, r.randrange(32))
                    else:
                        f.panel(x, y-.029, z1, w-2*cut, z2-z1,
                                white, 12, r.randrange(32,64))
                    # The main apron courses have a narrow concrete slab edge.
                    f.panel(x, y-.022, z-.034, w-2*cut, .147, self.sill, 5)
                    continue
                # The chamfer has a single light. Crop one leaf of a generated
                # pair inside a narrow pale surround to keep its true width.
                self.band(p,q,z1-.01,z2+.018,'d7d2c4',19,.022)
                self.band(p,q,z-.034,z+.113,self.sill,5,.024)
                delta = tuple((b-a)*.071 for a,b in zip(p,q))
                u = (p[0]+delta[0], p[1]+delta[1])
                v = (q[0]-delta[0], q[1]-delta[1])
                cell = r.randrange(32)
                # In graphics.py the mullion is displaced in alternate tiles.
                lo,hi = (.496,.948) if cell%2 else (.052,.504)
                uv = [((cell%8+a)/8,(cell//8+b)/8) for a,b in
                      ((lo,.064),(hi,.064),(hi,.94),(lo,.94))]
                self.band(u,v,z1+.057,z2-.052,white,12,.054,uv)
            # A few pale replacement apron panels can be picked out in the
            # April photographs among the predominantly yellow brick sills.
            if (index, level) in ((1,2),(2,8),(5,3),(6,5),(7,4)):
                self.band(knots[2],knots[3],z+.122,z1-.03,'cfcabf',7,.037)
        for sign in (-1,1):
            f.panel(x+sign*(w*.5-cut),y-.041,z0+.153,.082,10*self.pitch-.196,self.chalk,19)
        f.panel(x, y-.019, z0+10*self.pitch, w-2*cut,
                top-z0-10*self.pitch-.166, self.honey, 6)

    def towers(self, w):
        # Roof plan follows the long rear edge. Local -Y faces the courtyard.
        f, H, T = self.f, self.deck, self.core
        for i,x in enumerate(self.axes(w)):
            width, depth, far = 6.184, .945, 6.23
            # Tower here is one vertical shaft. No small plant boxes beside it.
            f.box(x, -depth*.5+.009, -.042, width, depth+.018, H+.037, self.honey, 6, 11)
            f.box(x, -depth*.5-.011, -.178, width+.033, depth+.037, self.level+.172, self.base, 5, 11)
            f.box(x, (far-depth)*.5, H-.005, width+.046, far+depth+.055, T-H-.137, self.sand, 6, 15)
            f.box(x, (far-depth)*.5, T-.151, width+.167, far+depth+.17, .162, self.lip, 19, 31)
            f.box(x, (far-depth)*.5, T+.006, width-.282, far+depth-.276, .045, self.felt, 5, 31)
            for j in range(10):
                z = self.level+(j+1)*self.pitch+.441
                for side in (-1,1):
                    x2 = x+side*1.153
                    f.panel(x2, -depth-.047, z, .849, .959, '5f6057', 5)
                    f.panel(x2, -depth-.083, z+.05, .782, .872, white, 12, self.r.randrange(32))
            self.porch(x,depth)
            if i in (0, 3):
                f.tube((x-1.96,far-.883,T+.018),(x-1.96,far-.883,T+1.292),.064,'686967',19,5)

    def porch(self, x, d):
        # Door furniture is not discernible at this range. Retain dark doors
        # and a restrained metal hood in the original 1.82 m forecourt depth.
        f = self.f
        f.box(x,-1.279,-.12,3.293,1.068,.27,'969287',5,27)
        f.box(x,-1.157,.15,2.886,.791,.129,'afa99b',5,27)
        f.box(x,-d-.018,.272,2.858,.153,2.195,'454846',19,11)
        for side in (-1,1):
            f.panel(x+side*.694,-d-.119,.315,1.287,2.06,'545959',19)
            f.panel(x+side*.239,-d-.167,1.108,.061,.461,'93958e',19)
        f.box(x,-1.328,2.454,3.677,.954,.166,'596772',19)
        f.panel(x,-1.811,2.491,3.693,.139,'718797',19)

    def roof(self, w):
        f, H = self.f, self.deck
        # A transverse joint crosses the deck between the closer middle cores.
        f.box(w*.5, 7.27, H+.001, .19, 14.275, .091, '969591', 19, 27)
        for x in self.axes(w):
            # A low stepped head ties each pair of bays into the parapet.
            f.box(x,.118,H-.074,15.361,.324,.872,self.honey,6,15)
            f.box(x,.118,H+.791,15.394,.349,.132,self.lip,19,31)

    def create(self):
        self.outside_walls()
        for k in (0,2):
            w = self.edge(k)
            front = k == 0
            self.windows(w,front)
            offset = 4.483 if front else 8.051
            for i,x in enumerate(self.axes(w)):
                for side in (-1,1):
                    self.bay(x+side*offset,front,i*2+(side+1)//2+(0 if front else 8))
            if front:
                self.roof(w)
            else:
                self.towers(w)
        return self.f


def les28_building(b):
    """Place this dispatcher before north_building in the city bake."""
    return _L28(b).create() if b['id'] == 94511645 else None
