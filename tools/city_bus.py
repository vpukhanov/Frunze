"""Original low-floor city bus. Generated in metres for the street kit and driving library.

Blender X points forwards, Y to the driver, Z up. The body is built around
the two existing stop paths and axle spacings. See Unity/Transit.md for
photo references and the difference between this fleet and a factory model.
"""
from math import pi, sin, cos, sqrt
from mathutils import Vector

ENTRY, EXIT, SILL, POST = 4.415, -.35, .355, .70
REAR, FRONT, HALF = -5.13, 5.13, 1.235
YELLOW='f4c21e'
SHADE='b48e23'
UNDER='282c2e'
SHADOW='171a1e'
BLACK='23282c'
GLASS='385364'
RUBBER='24272b'
DARK='353b40'
MID='626e74'
STEEL='a2aaad'
CLOUD='d1d4d0'
RAIL='ffcb22'
WHITE='ffffff'
PAINT, PANE, LIT, CHROME, PLATE, LENS, MIRROR = 13,14,16,74,81,82,84
ROUTE, NOTICE, LINE, ACCESS, FABRIC = 95,96,97,98,99
UV=((0,0),(1,0),(1,1),(0,1))

def pairs(points):
    return zip(points,points[1:])

def seq(a,b,count):
    return [a+(b-a)*i/count for i in range(count+1)]

def mix(a,b,t):return a+(b-a)*t

def texture(a,b,c,d):
    return [(x/1024,1-y/512) for x,y in ((a,d),(c,d),(c,b),(a,b))]

def placard(f,center,right,up,rgb,finish,uv=UV):
    o,a,b=map(Vector,(center,right,up))
    f.face((o-a-b,o+a-b,o+a+b,o-a+b),rgb,finish,uv)

def sign(f,center,axis,width,height,finish,region):
    placard(f,center,Vector(axis)*(.5*width),(0,0,.5*height),WHITE,finish,texture(*region))

def drum(f,center,axis,r,z,ink,finish=0,n=12,r2=None):
    start=Vector(center)
    f.tube(start,start+Vector(axis)*z,r,ink,finish,n,r2,caps=True)

def trim(f,section,path,rgb,k=0,reverse=False):
    """Surface whose consecutive sections share stations, including fillets."""
    for a,b in pairs(section):
        face=[path(a,0),path(b,0),path(b,1),path(a,1)]
        if reverse:face.reverse()
        f.face(face,rgb,k,UV)

def near_shell(make):
    return Coach(make,True).models

def street_shell(make):
    return Coach(make,False).body

class Coach:
    def __init__(self,make,near):
        self.near=near
        b=self.body=make()
        self.glass=make() if near else b
        self.axle=make() if near else b
        self.leaf=make() if near else b
        self.lights=make() if near else b
        self.indicator=make() if near else b
        self.door=make() if near else b
        self.models={
            'Bus shell':b,'Bus door':self.leaf,'Bus brakes':self.lights,
            'Bus indicators':self.indicator,'Bus axle':self.axle,
            'Bus windows':self.glass,'Bus door windows':self.door,
        }
        # A shallow bevel and a continuous windscreen in the two LODs.
        self.stations=[-v for v in (1.235,1.229,1.205,1.15,1.04,.84,.6,.35)] if near else [-1.235,-1.195,-1.05,-.65]
        self.stations=self.stations+[0]+[-i for i in reversed(self.stations)]
        self.nose()
        self.tail()
        self.sides()
        self.roof()
        self.wheels()
        self.doors()
        if near:
            self.identification()
            self.saloon()
            self.cab()

    @staticmethod
    def nose_x(y,z):
        q=abs(y)/HALF
        return 5.395-.068*q*q-.145*q**16-.052*q**66-.069*max(0,(z-1.31)/1.6)**2

    @staticmethod
    def tail_x(y,z):
        q=abs(y)/HALF
        return -5.374+.063*q*q+.124*q**12+.057*q**64+.003*max(0,z-2)

    def end(self,front,base,top,ink,k=0,bias=0,glass=False,span=None,bevel=0):
        f=self.glass if glass else self.body
        profile=self.nose_x if front else self.tail_x
        zz=self.stations if span is None else span
        def edge(a,y):
            return a(y) if callable(a) else a
        def p(y,z,t):
            return (profile(y,z)+(bias+t*bevel)*(1 if front else -1),y,z)
        if self.near:f.soften()
        for a,b in pairs(zz):
            c,d=edge(base,a),edge(base,b)
            e,h=edge(top,a),edge(top,b)
            u=(a-zz[0])/(zz[-1]-zz[0])
            v=(b-zz[0])/(zz[-1]-zz[0])
            quad=(p(a,c,0),p(b,d,0),p(b,h,1),p(a,e,1))
            tex=[(u,0),(v,0),(v,1),(u,1)]
            if not front:quad=quad[::-1];tex=tex[::-1]
            f.face(quad,ink,k,tex)
        if self.near:f.finish()

    def nose(self):
        b=self.body
        def bow(y):
            return .594+.214*min(1,max(0,(abs(y)-.48)/.745))**1.35
        # Curved lower valance wraps up towards the outer lamps.
        self.end(True,.293,.347,'c59b1d',PAINT,-.044,bevel=.035)
        self.end(True,.347,.513,YELLOW,PAINT,-.009,bevel=.009)
        self.end(True,.513,bow,YELLOW,PAINT)
        self.end(True,bow,1.218,'1c2228',LENS if self.near else 14)
        self.end(True,1.218,1.259,'161b1f')
        self.end(True,1.259,2.528,'7e9bb0' if self.near else '283840',PANE,glass=True)
        self.end(True,2.528,2.874,'192128',LENS if self.near else 0)
        self.end(True,2.874,2.947,'242729')
        self.end(True,2.947,2.985,YELLOW,PAINT,bevel=-.031)
        b.box(5.151,0,2.921,.213,2.238,.061,'ebbc23',PAINT)
        # The headsign sits between the corner radii. Its active field takes
        # the direction of the service rather than the local camera heading.
        x=5.366
        b.box(x-.057,0,2.539,.114,1.89,.317,'16191b')
        if self.near:
            sign(b,(x+.004,0,2.697),(0,1,0),1.806,.289,ROUTE,(72,0,952,128))
            placard(b,(5.410,0,.427),(0,.271,0),(0,0,.066),WHITE,PLATE)
            b.box(5.374,0,.348,.069,.608,.157,RUBBER)
            for s in (-1,1):
                b.tube((5.338,s*.365,.429),(5.411,s*.365,.429),.022,SHADOW,0,9,caps=True)
                # Double wipers follow the lower edge of the screen.
                y0=s*.538
                b.tube((5.359,y0+.27,1.16),(5.411,y0+.27,1.16),.024,BLACK,0,10,caps=True)
                def wiper(y,h):return (self.nose_x(y,h)+.025,y,h)
                b.line([wiper(y0+.27,1.16),wiper(y0+.282,1.202),wiper(y0-.051,1.298)],.012,BLACK,0,5)
                b.line([wiper(y0-.465,1.266),wiper(y0+.08,1.303),wiper(y0+.46,1.319)],.015,'15191d',0,6)
            # Mobility, assistance and pushchair pictograms on the dark mask.
            for i in range(3):
                y=-.981+.121*i
                uv=texture(383+136*i,387,505+136*i,509)
                placard(b,(self.nose_x(y,1.053)+.007,y,1.071-.038*i),(-.109*y*.056,.056,0),(0,0,.056),WHITE,ACCESS,uv)
        else:
            for y in (-.67,-.362,.116,.435):
                b.box(x,y,2.633,.024,.141 if y<-.5 else .244,.111 if y<-.5 else .052,'d1e8fd',LIT)
            b.box(5.381,0,.366,.041,.54,.13,'eee9d6')
        for s in (-1,1):
            self.beam(s,bow)
            self.mirror(s)

    def beam(self,s,bow):
        b=self.body
        def pt(y,h,d):return (self.nose_x(y,h)+d,s*y,h)
        def stripe(path,ink,k=0,d=.01):
            points=[pt(y,h,d) for y,h in path]
            if s<0:points.reverse()
            b.face(points,ink,k)
        # Taper both ends of the chrome and smoke-coloured lamp housings.
        stations=[.575,.595,.647,.714,.845,1.002,1.113,1.161,1.186]
        tops=[.659,.712,.799,.853,.869,.884,.925,.938,.921]
        lows=[.654,.648,.645,.655,.68,.719,.756,.787,.837]
        if not self.near:
            stripe([(.58,.657),(.74,.65),(1.132,.77),(1.128,.886),(.737,.795)],'e1e3d8',LIT,.038)
            return
        b.soften()
        for j,(a,c) in enumerate(pairs(stations)):
            l,h=lows[j:j+2];u,v=tops[j:j+2]
            stripe([(a,l),(c,h),(c,v),(a,u)],'c2cbd2',CHROME,.013)
            if 1<=j<=6:
                stripe([(a,l+.027),(c,h+.027),(c,v-.029),(a,u-.029)],'25292b',LENS,.018)
                stripe([(a,l+.006),(c,h+.006),(c,h+.022),(a,l+.022)],'feedd7',LIT,.023)
        b.finish()
        for i,(y,z) in enumerate(((.802,.772),(.979,.805),(1.109,.841))):
            p=Vector(pt(y,z,.016))
            d=Vector((1,s*.15,0)).normalized()
            drum(b,p,d,.068 if i<2 else .036,.011,'14191a',0,14)
            drum(b,p+d*.012,d,.055 if i<2 else .029,.009,'b8c1bd',CHROME,16)
            drum(b,p+d*.022,d,.046 if i<2 else .023,.004,('fff5df','ffdf9b','bc6921')[i],LIT if i<2 else 0,16,.037 if i<2 else .021)
            if i==2 and s<0:drum(self.indicator,p+d*.027,d,.03,.005,'ffba28',LIT,12)
        stripe([(.912,.313),(1.174,.317),(1.179,.57),(.997,.542),(.926,.473)],'282d30',0,.018)
        stripe([(.954,.538),(1.164,.585),(1.158,.608),(.97,.572)],'232628',0,.017)
        stripe([(.974,.551),(1.144,.587),(1.143,.598),(.982,.569)],'f3dfbd',LIT,.027)
        drum(b,pt(1.078,.413,.021),(1,s*.12,0),.059,.023,'838b8b',LENS,12,.046)
        drum(b,pt(.987,.402,.021),(1,s*.12,0),.024,.009,'b8b6a9',LENS,10)

    def mirror(self,s):
        b=self.body
        if self.near:
            b.box(5.078,s*1.241,2.551,.12,.058,.191,DARK)
            b.line([(5.051,s*1.239,2.679),(5.26,s*1.445,2.731),(5.312,s*1.47,2.688),(5.312,s*1.47,2.395)],.029,BLACK,0,9)
            b.round(5.257,s*1.469,2.247,.078,.087,.307,'222729',0,12,8,.39,.012)
            for y,z,h in ((s*1.468,2.315,.187),(s*1.468,2.025,.069)):
                placard(b,(5.173,y,z),(0,-.072,0),(0,0,h),BLACK,MIRROR)
            b.box(5.168,s*1.468,2.094,.015,.163,.028,BLACK)
            b.box(5.332,s*1.465,2.344,.009,.128,.026,STEEL)
        else:
            b.box(5.202,1.389*s,2.605,.066,.342,.056,BLACK)
            b.box(5.217,1.463*s,1.959,.13,.19,.641,BLACK)

    def tail(self):
        b=self.body
        # Paired louvre banks under a high rear window. The narrow black
        # seal follows the rounded corners, independent of the glass sheet.
        self.end(False,.298,.333,'927729',PAINT,-.021,bevel=.022)
        self.end(False,.333,.509,YELLOW,PAINT)
        self.end(False,.509,.528,'513f1f')
        self.end(False,.528,1.567,YELLOW,PAINT)
        self.end(False,1.567,1.722,'fbcd26',PAINT,0,bevel=-.012)
        self.end(False,1.722,1.769,BLACK,0,-.012,span=[-1.012,-.84,-.6,0,.6,.84,1.012])
        self.end(False,1.769,2.69,'3f5e70' if self.near else '2e4148',PANE,-.012,True,span=[-1.012,-.84,-.6,0,.6,.84,1.012])
        self.end(False,2.69,2.741,SHADOW,0,-.012)
        self.end(False,2.741,2.865,YELLOW,PAINT,-.012,bevel=.012)
        self.end(False,2.865,2.949,YELLOW,PAINT,0,bevel=-.05)
        for s in (-1,1):
            self.end(False,1.722,2.69,YELLOW,PAINT,-.012,span=sorted([s*v for v in (.994,1.04,1.15,1.205,1.229,1.235)]))
            self.end(False,1.74,2.696,SHADOW,0,-.006,span=sorted((s*.966,s*1.007)))
            # Recessed paired grilles. Each blade has a lit top and shadow.
            b.box(-5.393,s*.459,.887,.101,.771,.561,'977526')
            b.box(-5.439,s*.459,.918,.018,.74,.523,'4a3d26')
            if self.near:
                for y in (.288,.615):
                    b.box(-5.449,s*y,.918,.009,.012,.522,SHADE)
                for z in seq(.922,1.341,5):
                    b.face([(-5.45,s*.459-.376,z),(-5.45,s*.459+.376,z),
                            (-5.467,s*.459+.376,z+.049),(-5.467,s*.459-.376,z+.049)],'e3b226',PAINT)
                    b.box(-5.461,s*.459,z+.047,.015,.755,.007,'f7d051')
                # Thin coach cut-lines and three small inspection pins.
                points=[(.979,.522),(.979,1.219),(1.096,1.342),(.97,1.735),(1.024,1.824)]
                b.line([(self.tail_x(y,z)-.008,s*y,z) for y,z in points],.007,'7a5a1d',0,4)
                for y,z in ((.936,.695),(.993,1.345),(1.124,2.532)):
                    drum(b,(self.tail_x(y,z)-.009,s*y,z),(-1,0,0),.021,.01,STEEL,CHROME,8)
                for index,z in enumerate((.809,.942,1.075,1.208,2.613,.408)):
                    y=1.059 if index<4 else 1.088
                    x=self.tail_x(y,z)-.012
                    tilt=(-1,.33*s,0)
                    drum(b,(x,s*y,z),tilt,.059,.017,'675031',0,14)
                    base=Vector((x,s*y,z))+Vector(tilt)*.019
                    drum(b,base,tilt,.048,.02,('8c2724','dcdcd2','c7781b','a82516','922f22','902818')[index],85,14,.044)
                    drum(b,base+Vector(tilt)*.021,tilt,.032,.004,('b6301c','f1eed8','d3881b','c13b29','c0452b','b52b17')[index],85,12)
                    if index in (0,3):
                        drum(self.lights,base+Vector(tilt)*.028,tilt,.05,.005,'ff3523',LIT,14)
                    if index==2 and s==-1:
                        drum(self.indicator,base+Vector(tilt)*.028,tilt,.053,.007,'ffba1d',LIT,14)
                b.tube((-5.184,s*.872,.415),(-5.408,s*.872,.415),.016,DARK,0,8,caps=True)
            else:
                for z in seq(.932,1.357,4):
                    b.box(-5.448,s*.459,z,.014,.748,.065,'ddb13d',PAINT)
                for z in (.805,1.116,2.581):
                    b.box(-5.307,s*1.06,z,.079,.113,.125,'9d3021')
        b.box(-5.364,0,.614,.066,.673,.167,SHADE)
        b.box(-5.39,0,.635,.034,.576,.136,RUBBER)
        if self.near:
            placard(b,(-5.411,0,.702),(0,-.261,0),(0,0,.06),WHITE,PLATE)
            b.box(-5.326,-.562,2.223,.112,.47,.281,SHADOW)
            sign(b,(-5.384,-.562,2.36),(0,-1,0),.421,.224,LINE,(73,384,279,512))
            b.box(-5.366,0,2.778,.017,.989,.057,'882723',85)
            self.lights.box(-5.379,0,2.785,.012,.971,.045,'ff3018',LIT)
        else:
            b.box(-5.411,0,.639,.02,.514,.112,'eee9de')

    def sides(self):
        b=self.body
        # Panel joints above each axle, curbside gaps for the turning
        # door leaves, one low window band and a flush yellow gutter.
        for s in (-1,1):
            sections=((REAR,FRONT),) if s>0 else ((REAR,EXIT-POST),(EXIT+POST,ENTRY-POST),(ENTRY+POST,FRONT))
            b.box(0,s*1.204,2.67,FRONT-REAR,.062,.202,'242628')
            b.box(0,s*1.211,2.862,FRONT-REAR,.053,.087,YELLOW,PAINT)
            b.box(0,s*1.232,2.907,FRONT-REAR,.031,.039,'f8d04a',PAINT)
            if self.near:
                b.box(0,s*1.233,2.841,FRONT-REAR,.026,.019,'151a1b')
                b.box(0,s*1.243,2.799,FRONT-REAR,.014,.012,'747771')
                for x in (-4.676,2.224,4.976):
                    b.box(x,s*1.226,2.876,.157,.039,.055,CLOUD)
                    b.box(x,s*1.249,2.884,.125,.017,.035,'fbe5a6',LIT)
            for a,e in sections:
                mid=(a+e)/2
                length=e-a
                if length<.035:continue
                def strip(z,h,w,c,layer=0,y=1.218):
                    b.box(mid,s*y,z,length,w,h,c,layer)
                strip(.303,.942,.054,YELLOW,PAINT,1.208)
                strip(.299,.04,.047,'71583a')
                strip(1.218,.067,.057,BLACK,0,1.223)
                strip(2.369,.04,.035,SHADOW,0,1.237)
                if self.near:
                    strip(.361,.353,.037,'636b6c',0,1.172)
                    strip(1.201,.014,.012,'b89337',0,1.244)
                    strip(2.39,.018,.023,'5b6163',0,1.249)
                    strip(1.263,.019,.028,'465156',0,1.235)
                for x in (a+.04,e-.04):
                    b.box(x,s*1.215,1.241,.081,.079,1.456,BLACK)
                # Horizontal slider bars and stanchions follow the bay
                # lengths. Leave a continuous lower view at the front.
                cuts=[a+.036]+[x for x in (-3.904,-2.516,-1.096,.342,1.801,3.11,3.735)
                                if a+.336<x<e-.336]+[e-.036]
                for j,(l,r) in enumerate(pairs(cuts)):
                    z=1.266
                    placard(self.glass,((l+r)/2,1.239*s,1.981),((r-l)/2,0,0),(0,0,.718),GLASS if self.near else '213542',PANE)
                    if j:
                        b.box(l,1.225*s,z,.098,.054,1.421,SHADOW)
                        if self.near:
                            b.box(l,1.184*s,1.26,.106,.044,1.43,'7d8585')
                            b.box(l,1.242*s,.358,.009,.014,.83,'a77f27')
                            b.box(l+.107,1.264*s,2.4,.148,.019,.025,DARK)
                    if self.near and j%2==0 and r<4.9:
                        x=l+(r-l)*.664
                        b.box(x,1.237*s,2.398,.026,.042,.284,BLACK)
                        b.box(x-.035,1.27*s,2.504,.035,.012,.091,STEEL)
            for axle in (-3.19,3.16):
                # True semicircular reveal, body lip and flexible liner.
                n=24 if self.near else 10
                center=.501
                angles=seq(-.365,pi+.365,n)
                def band(radius,y,t):
                    return (axle+radius*cos(t),y*s,center+radius*sin(t))
                if self.near:b.soften()
                trim(b,angles,lambda t,v:band(.572 if not v else .561,1.237 if not v else 1.261,t),'f3cf50',PAINT)
                trim(b,angles,lambda t,v:band(.559 if not v else .511,1.263,t),RUBBER)
                if self.near:
                    trim(b,angles,lambda t,v:band(.515,1.264 if not v else 1.241,t),SHADOW)
                    b.finish()
                for t,u in pairs(angles):
                    b.face([(axle,1.24*s,.499),band(.562,1.24,t),band(.562,1.24,u)],'181b1d')
                for x in (axle-.57,axle+.57):
                    if x>3.725 and s<0:continue
                    b.box(x,s*1.242,.327,.013,.024,.813,SHADE)
                b.box(axle+.107,1.241*s,1.099,.169,.046,.062,BLACK)
                b.box(axle+.107,1.269*s,1.107,.129,.019,.038,'eea22d')
                if self.near and s<0:
                    self.indicator.box(axle+.107,-1.282,1.105,.137,.009,.049,'ffb514',LIT)
            if self.near:
                for x in (-4.822,1.118,-1.675):
                    b.box(x,1.248*s,.554,.137,.026,.052,BLACK)
                    b.box(x,1.265*s,.563,.111,.009,.033,'dc8c22')
                # Individual service hatches with their own latches.
                for x,w in ((-4.476,1.028),(-1.889,1.216),(1.441,1.941)):
                    b.box(x,s*1.24,.389,w,.023,.47,'bb9121')
                    b.box(x,s*1.255,.401,w-.021,.015,.45,YELLOW,PAINT)
                    if x> -4:
                        b.box(x,s*1.266,.777,.135,.012,.045,'383c3c')
                        b.box(x,s*1.276,.793,.101,.012,.012,'7c8687')
                if s==1:
                    b.box(-4.47,1.265,.478,.937,.017,.586,'574830')
                    for i in range(8):
                        b.box(-4.47,1.279,.485+i*.073,.943,.028,.043,'ddab27',PAINT)
                    b.box(-.488,1.245,.359,1.517,.017,.036,'a58725')
                    b.box(4.269,1.241,.385,.909,.023,.583,'ab8828')
                    b.box(4.269,1.255,.397,.884,.017,.556,YELLOW,PAINT)
                    b.box(4.269,1.269,.844,.214,.012,.049,BLACK)
                else:
                    b.box(2.644,-1.237,2.039,1.717,.108,.321,SHADOW)
                    sign(b,(2.644,-1.296,2.202),(1,0,0),1.672,.278,ROUTE,(72,0,952,128))
                    b.box(1.078,-1.247,1.364,.97,.04,.024,SHADOW)
                    for i in range(3):
                        sign(b,(.681+.143*i,-1.252,1.507),(1,0,0),.122,.122,ACCESS,(383+136*i,387,505+136*i,509))
        if not self.near:
            b.box(2.644,-1.266,2.037,1.713,.069,.34,'1b1e1e')
            b.box(2.644,-1.303,2.168,1.37,.014,.071,'bfcccc',LIT)


    def roof(self):
        b=self.body
        # The folded base turns into the drip rails on each side.
        b.box(0,0,2.802,10.238,2.347,.141,'afa99d')
        b.box(.006,0,2.927,10.289,2.378,.044,'dedcd0')
        b.box(0,0,2.942,10.224,2.341,.071,'dedcd0')
        if self.near:
            for s in (-1,1):
                b.box(.069,s*1.214,2.936,10.477,.058,.043,'d1ccc0')
                b.box(-.069,s*1.121,3.012,10.232,.027,.019,'b1aea3')
        def cowl(stations,ink,height,cap=True):
            # Three radii form the shoulders of the long yellow roof pod.
            def row(x,y,z):
                d=z-height
                h=min(.14,d*.6)
                r=min(.127,y*.38)
                angles=seq(0,pi/2,4 if self.near else 2)
                positive=[(x,y,height)]+[(x,y-r*(1-cos(q)),z-h+h*sin(q)) for q in angles]
                return positive+[(a,-b,c) for a,b,c in positive[::-1]]
            rings=[row(*st) for st in stations]
            if self.near:b.soften()
            for a,c in pairs(rings):
                for i in range(len(a)-1):
                    b.face((a[i],a[i+1],c[i+1],c[i]),ink,PAINT)
            if self.near:b.finish()
            if cap:
                for r in (rings[0][::-1],rings[-1]):
                    # Fan about a central station to avoid skinny polygons.
                    x=r[0][0]
                    m=(x,0,(height+r[len(r)//2][2])*.5)
                    for a,z in pairs(r+[r[0]]):b.face((m,a,z),ink,PAINT)
        # CNG cover, recirculator, the low shroud in front of the driver.
        cowl([(-3.307,.61,3.066),(-2.911,.883,3.302),(-2.675,.919,3.346),
              (1.057,.919,3.346),(1.303,.889,3.306),(1.636,.838,3.195)],YELLOW,2.991)
        cowl([(1.442,.879,3.257),(1.755,.962,3.331),(3.146,.961,3.331),
              (3.569,.882,3.174),(3.933,.781,3.096)],'f5c528',3.013)
        cowl([(3.428,.976,3.151),(4.305,1.064,3.232),(4.658,1.135,3.354),
              (5.108,1.145,3.354),(5.231,1.115,3.294)],YELLOW,2.959)
        b.box(5.239,0,3.116,.023,1.726,.117,'aa8124')
        for s in (-1,1):b.box(5.251,s*.308,3.11,.036,.052,.125,'e9b62b',PAINT)
        if self.near:
            for j in range(3):
                b.box(5.255,0,3.123+.037*j,.012,1.712,.011,'614e26')
            for j in range(32):
                b.box(5.263,-.827+.053*j,3.122,.009,.008,.101,'d4a326')
            for j in range(5):
                x=-2.64+.908*j
                b.box(x,0,3.34,.015,1.626,.008,'bc921c')
                for s in (-1,1):
                    b.box(x,.918*s,3.019,.015,.007,.218,'ab861b')
                    drum(b,(x+.031,.918*s,3.119),(0,s,0),.014,.01,'95731b',0,6)
            # Recessed fan grilles and top hatches visible in flight.
            for s in (-1,1):
                y=.433*s
                for r,h,k in ((.402,3.328,'e2b72c'),(.363,3.339,'a88324'),(.341,3.349,DARK)):
                    drum(b,(2.46,y,h),(0,0,1),r,.012,k,0,20)
                for i in range(10):
                    q=pi*i/5
                    b.tube((2.46,y,3.373),(2.46+.349*cos(q),y+.349*sin(q),3.373),.007,MID,0,4)
                for radius in (.106,.206,.29):
                    b.line([(2.46+radius*cos(q),y+radius*sin(q),3.377) for q in seq(0,2*pi,18)],.006,MID,0,4)
                drum(b,(2.46,y,3.368),(0,0,1),.083,.014,MID,0,12)
                for y in (.915,.978,1.052):
                    b.box(-4.125,s*y,3.017,1.688,.015,.02,'c0b9a6')
            b.box(-4.148,0,3.011,.764,1.129,.038,MID)
            b.box(-4.158,0,3.047,.704,1.055,.031,'e2e2dc')
            for i in range(4):
                b.box(-4.405+i*.172,0,3.078,.023,.984,.012,'c2c4bd')
        drum(b,(-4.885,.852,3.016),(0,0,1),.153,.054,DARK,0,12)
        drum(b,(-4.885,.852,3.067),(0,0,1),.15,.108,YELLOW,PAINT,12,.127)

    def wheels(self):
        f=self.axle
        for s in (-1,1):
            axis=(0,s,0)
            if not self.near:
                for x in (-3.19,3.16):
                    def ring(y,r,h,c,n):
                        drum(f,(x,s*y,.487),axis,r,h,c,0,n)
                    ring(1.047,.493,.209,RUBBER,16)
                    ring(1.256,.319,.009,'aab1b1',12)
                    ring(1.265,.184,.006,'6c797c',10)
                continue
            # Both tyres use their hub origin. Shoulders at the road and the
            # barrel of the wheel have different roughness in the shader.
            def point(r,y,t):return (r*cos(t),s*y,r*sin(t))
            def face(y,r,h,c,k=87,n=20):
                drum(f,(0,s*y,0),axis,r,h,c,k,n)
            contour=[(.332,.946),(.429,.952),(.484,.984),(.493,1.022),
                     (.493,1.195),(.477,1.22),(.429,1.25),(.369,1.254),(.32,1.251)]
            f.soften()
            for (r,y),(R,Y) in pairs(contour):
                trim(f,seq(0,2*pi,28),lambda t,v:point(r if not v else R,y if not v else Y,t),'242628',86,s>0)
            f.finish()
            for r,y,R,Y,c in ((.412,1.252,.416,1.254,'343638'),(.365,1.255,.376,1.258,'393c3d'),
                               (.315,1.262,.341,1.254,'1f2022'),(.321,1.267,.331,1.263,'a6a9a4')):
                trim(f,seq(0,2*pi,28),lambda t,v:point(r if not v else R,y if not v else Y,t),c,86 if R>.334 else 87,s<0)
            face(1.231,.327,.036,'929b9d',n=28)
            face(1.261,.297,.01,'636d71',n=28)
            face(1.269,.264,.009,'a7acad',n=22)
            face(1.275,.163,.016,'c2c3bd')
            face(1.285,.091,.015,'687277')
            face(1.3,.069,.009,'a6ada9')
            for j in range(10):
                a=pi*j*.2
                drum(f,point(.212,1.28,a),axis,.034,.003,'2b3133',86,8)
                drum(f,point(.127,1.292,a+.159),axis,.02,.014,'535e61',87,6)
                drum(f,point(.128,1.306,a+.159),axis,.012,.004,'9a9f9c',87,6)

    def doors(self):
        f=self.leaf
        b=self.body
        # Leaves orbit their outer edge in Unity. Entry and exit share the
        # same one-piece seal, pushbutton and interior rail.
        for x in (ENTRY,EXIT):
            b.box(x,-1.201,2.613,1.404,.114,.081,BLACK)
            b.box(x,-1.211,.327,1.405,.144,.035,RAIL)
            for s in (-1,1):
                b.box(x+.7*s,-1.211,.335,.037,.102,2.337,BLACK)
                if not self.near:
                    f.box(x+.343*s,-1.247,.341,.679,.065,2.313,'191e21')
                    f.box(x+.343*s,-1.284,.488,.567,.012,1.989,'334451',14)
                    f.box(x+.343*s,-1.296,1.423,.592,.013,.038,'272c2f')
            if self.near:
                b.box(x,-.942,.34,1.4,.403,.018,'394243')
                for j in range(5):b.box(x,-1.118+j*.073,.356,1.327,.015,.006,'6b7272')
                b.box(x,-1.283,.339,1.324,.01,.014,'edd888')
                b.box(x,-.418,2.49,1.343,.052,.044,RAIL)
                b.box(x,-.62,2.569,.802,.129,.033,'ffe9b7',LIT)
                for s in (-1,1):
                    b.tube((x+.65*s,-.418,.372),(x+.65*s,-.418,2.513),.021,RAIL,0,9)
                    b.tube((x+.65*s,-.418,1.219),(x+.65*s,-1.1,1.219),.022,RAIL,0,9)
                    b.box(x+.654*s,-1.105,2.372,.037,.139,.108,'5f666c')
                b.round(x+.647,-.437,1.649,.084,.086,.142,'313839',0,8,6,.56)
                b.box(x+.647,-.517,1.657,.126,.025,.071,'75bc8a',LIT)
                b.box(x+.647,-.518,1.555,.081,.023,.032,UNDER)
        if not self.near:return
        for s in (-1,1):
            f.box(.314*s,0,.351,.063,.076,2.273,'25282b')
            f.box(.339*s,-.038,.367,.012,.022,2.249,'111617')
        for z,h in ((.347,.135),(2.516,.111),(1.437,.048)):
            f.box(0,0,z,.627,.078,h,'23282b')
        placard(self.door,(0,-.025,1.5),(.292,0,0),(0,0,1.037),'385566',14)
        f.tube((-.284,.046,1.447),(.284,.046,1.447),.021,RAIL,0,8)
        f.box(0,-.043,.373,.545,.023,.078,'717875')
        f.box(0,-.041,1.171,.604,.021,.024,'d6b345')
        for z,y,r,c,m in ((1.19,-.056,.076,'f2c145',0),(1.19,-.068,.057,'22292d',0),
                           (1.19,-.081,.041,'54c889',16),(1.19,-.089,.027,'244538',0)):
            drum(f,(0,y,z),(0,-1,0),r,.013,c,m,14)
        for x in (-.221,.221):
            f.box(x,.048,.384,.058,.013,.044,MID)
            f.box(x,.048,2.567,.051,.014,.037,MID)


    def identification(self):
        b=self.body
        # White fleet numerals go on the glass mask, black numerals go on
        # the enamel. The vehicle shader selects the five digits per instance.
        def number(center,right,step,height,k):
            for j in range(5):
                p=Vector(center)+Vector(right)*((j-2)*step)
                sign(b,p,right,step,height,k,(784.5+24*j,448,807.5+24*j,478))
        number((5.378,.79,1.119),(-.076,1,0),.056,.094,102)
        number((-5.372,.906,1.484),(-.111,-1,0),.041,.068,103)
        for s in (-1,1):
            number((2.779,s*1.248,1.131),(-s,0,0),.062,.099,103)
            sign(b,(2.184,s*.967,3.158),(-s,0,0),.565,.135,104,(804,487,896,512))
            # Printed film lies just outside the glazing and below the
            # horizontal vent. Both sides read correctly from the pavement.
            sign(self.glass,(-2.965,s*1.27,1.641),(-s,0,0),3.081,1.318,101,(2,258,250,380))
            # Small access panel and the green round door release.
            if s>0:continue
            b.box(3.535,-1.247,1.091,.199,.034,.101,BLACK)
            drum(b,(3.508,-1.267,1.141),(0,-1,0),.041,.009,'5fab7d',LIT,12)
            b.box(1.135,-1.253,1.107,.719,.009,.017,'746632')
            for x in (.863,1.721):
                b.box(x,-1.252,1.023,.137,.009,.012,'746632')
                b.box(x,-1.252,1.061,.185,.009,.012,'806e36')
                b.box(x,-1.252,1.093,.156,.009,.012,'776632')
        # Safety reminders on each moving leaf. Their size and position
        # leave a clear view of the platform at the seated eye level.
        f=self.leaf
        for i,r in enumerate((.094,.079,.064)):
            drum(f,(0,-.038-.005*i,2.196),(0,-1,0),r,.003,('f7f6e2','aa3327','f4f3df')[i],0,20)
        f.tube((-.055,-.058,2.149),(.056,-.058,2.244),.008,'c73829',0,6,caps=True)
        f.box(.008,-.055,2.183,.083,.005,.012,'36393d')
        f.box(-.05,-.055,2.183,.019,.005,.013,'36393d')
        f.tube((-.057,-.054,2.202),(-.049,-.054,2.231),.003,'36393d',0,5)
        for i,r in enumerate((.082,.066)):
            drum(f,(0,-.034+.005*i,2.196),(0,1,0),r,.003,('aa3327','f4f3df')[i],0,20)
        f.tube((-.055,-.018,2.149),(.056,-.018,2.244),.008,'c73829',0,6,caps=True)
        f.box(-.008,-.022,2.183,.083,.005,.012,'36393d')
        f.box(.05,-.022,2.183,.019,.005,.013,'36393d')
        f.tube((.057,-.022,2.202),(.049,-.022,2.231),.003,'36393d',0,5)

    def saloon(self):
        b=self.body
        # Floor leading edge and the rear rises. The first part of the aisle
        # is exactly at the level used to integrate a passenger's footsteps.
        b.box(0,0,.292,10.412,2.414,SILL-.292,'50565a')
        b.box(0,0,.202,9.95,1.956,.102,UNDER)
        b.box(-3.988,0,.351,2.327,2.32,.221,'62686c')
        b.box(-2.797,0,.348,.49,2.24,.114,'62686c')
        for x,z in ((-2.831,.572),(-2.551,.462)):
            b.box(x,0,z-.017,.033,1.566,.023,'ebc546')
        b.box(0,0,2.727,10.279,2.21,.083,'c4c3ba')
        b.box(-5.09,0,.357,.363,2.283,.948,'5d6569')
        b.box(-5.015,0,1.301,.247,2.253,.401,'a5a59d')
        b.box(5.063,0,1.062,.31,2.237,.17,'343c40')
        b.box(5.176,0,2.513,.201,2.165,.272,'414a50')
        for s in (-1,1):
            b.box(.119,s*1.048,2.528,10.285,.218,.205,'b2b5b2')
            b.box(.057,s*.99,2.486,10.215,.13,.076,'bfc1ba')
            b.box(-.035,s*.994,2.467,10.017,.014,.019,MID)
            b.box(.081,s*.874,2.695,10.01,.031,.033,'8b908d')
            for i in range(5):
                x=-4.013+i*2.002
                b.box(x,s*.621,2.686,1.855,.227,.049,'747c7f')
                b.box(x,s*.621,2.676,1.727,.158,.014,'fff2d5',LIT)
                for j in range(7):
                    b.box(x-.748+j*.25,s*1.013,2.461,.094,.035,.014,MID)
            for x in (-3.19,3.16):
                b.box(x,s*.942,.356,1.065,.469,.423,'505859')
                b.box(x,s*.947,.767,.863,.453,.113,'686e72')
            b.tube((-4.868,s*.497,2.323),(4.022,s*.497,2.323),.021,RAIL,0,9)
            for i in range(7):
                x=-4.124+1.318*i
                if s<0 and abs(x-EXIT)<.848:continue
                if s>0 and i==6:continue
                # Leave a full shoulder width opposite the cab screen and
                # align the rails with the backrests at the two transfer seats.
                if i==5:x=1.873 if s>0 else 2.078
                if i==6:x=3.061
                b.tube((x,s*.497,.367),(x,s*.497,2.668),.019,RAIL,0,8)
                drum(b,(x,s*.497,.363),(0,0,1),.037,.056,STEEL,CHROME,8)
                for z in (.826,2.286):
                    drum(b,(x,s*.497,z),(0,0,1),.031,.078,DARK,0,8)
                if i in (1,3,4):
                    # Slim stop-request housing, red face on the aisle side.
                    b.round(x,s*.497,1.245,.039,.038,.085,'53595b',0,8,5,.48)
                    drum(b,(x,s*.466,1.255),(0,-s,0),.021,.013,'c9422d',0,10)
                self.strap(x+.347,s*.497)
                if i in (2,3) or (i==4 and s<0):self.strap(x+.805,s*.497)
                if i==5 and s>0:self.strap(x+.971,s*.497)
        # Shared row positions are also used for the driver's and passengers'
        # eye coordinates. Leave free turning space opposite the centre door.
        for i in range(10):
            x=-4.718+i*.856
            for s in (-1,1):
                if s<0 and i in (4,5,6):continue
                y=.834*s
                lift=.24 if i<3 else .106 if i==3 else 0
                if i in (2,9):lift=max(.155,lift)
                self.seat(x,y,lift)
                if i<=2 and (s>0 or i==0):self.seat(x,.373*s,lift,extra=True)
        # Standing pad beside the low-floor exit and its folding back rest.
        b.box(.957,-1.133,.37,.749,.097,.682,'666e71')
        b.round(.957,-1.081,.985,.322,.056,.208,'334e6a',0,10,6,.43)
        b.tube((.488,-1.048,1.177),(1.497,-1.048,1.177),.022,RAIL,0,8)
        # Next stop board visible from the central aisle.
        b.box(3.491,.121,2.161,.104,1.298,.253,'292e32')
        for y in (-.351,.596):b.box(3.498,y,2.417,.041,.048,.331,STEEL)
        sign(b,(3.433,.121,2.289),(0,-1,0),1.234,.187,NOTICE,(261,256,762,320))

    def strap(self,x,y):
        b=self.body
        # Rubber triangular handgrip with a textile loop and two ferrules.
        b.box(x,y,2.191,.033,.019,.143,'26282c')
        drum(b,(x-.027,y,2.323),(1,0,0),.027,.054,MID,0,7)
        b.line([(x,y,2.215),(x-.083,y,2.076),(x-.067,y,2.055),
                (x+.066,y,2.055),(x+.081,y,2.076),(x,y,2.215)],.013,RAIL,0,5)
        b.tube((x-.059,y,2.056),(x+.059,y,2.056),.018,DARK,0,6)

    def seat(self,x,y,lift,extra=False):
        b=self.body
        z=.662+lift
        if not extra:
            b.box(x,y,.364,.225,.206,z-.349,DARK)
            b.box(x,y,z-.075,.441,.411,.065,'424b51')
        else:
            b.box(x,y+.109*(1 if y>0 else -1),z-.075,.217,.544,.064,'424b51')
        # Formed polypropylene shell with an opening through its top.
        # The centre insert uses a woven shader in local metres.
        b.round(x,y,z+.019,.244,.221,.042,'9ca4ac',0,8,5,.49)
        b.round(x+.022,y,z+.068,.208,.195,.049,'356487',FABRIC,10,6,.53)
        rows=[(-.166,.047,.194),(-.195,.227,.206),(-.209,.398,.217),
              (-.247,.662,.207),(-.25,.754,.19)]
        b.soften()
        for (a,c,w),(d,e,v) in pairs(rows):
            def xy(xx,zz,width,side,amount):
                return (x+xx+amount,y+side*width,z+zz)
            for off in (-.033,.022):
                points=[xy(a,c,w,-1,off),xy(a,c,w,1,off),xy(d,e,v,1,off),xy(d,e,v,-1,off)]
                if off<0:points.reverse()
                b.face(points,'bfc5c7' if off<0 else '969fa5')
            for s in (-1,1):
                face=[xy(a,c,w,s,-.033),xy(a,c,w,s,.022),xy(d,e,v,s,.022),xy(d,e,v,s,-.033)]
                if s>0:face.reverse()
                b.face(face,'828b91')
        b.finish()
        b.round(x-.18,y,z+.425,.052,.18,.301,'305e83',FABRIC,10,7,.46,-.046)
        b.box(x-.249,y,z+.726,.058,.382,.031,'a3abae')
        grip=[(x-.249,y+side,z+h) for side,h in ((-.161,.736),(-.138,.809),(-.116,.824),(.116,.824),(.138,.809),(.161,.736))]
        b.line(grip,.018,'ced4d4',0,6)
        b.tube((x-.292,y-.145,z+.649),(x-.292,y+.145,z+.649),.008,'858f94',0,6)

    def cab(self):
        b=self.body
        # Enclosed cab, A-pillars and sloped shroud. The eye and axle
        # positions correspond to the numerical model in Driving.
        for s in (-1,1):
            b.box(5.097,s*1.164,1.145,.092,.126,1.528,'292e32')
            b.box(-5.113,s*1.128,1.152,.125,.191,1.554,'5d656a')
            b.box(5.054,.549*s,1.118,.262,.772,.093,'25282c')
            b.box(5.036,.541*s,1.197,.164,.509,.026,'15181c')
        b.box(3.584,.583,.366,.083,1.165,.946,'525a5e')
        b.box(3.58,.059,1.226,.053,.051,1.374,BLACK)
        b.box(3.58,.593,2.519,.062,1.156,.049,BLACK)
        placard(self.glass,(3.585,.586,1.908),(0,.538,0),(0,0,.622),'819db2',PANE)
        b.box(4.02,.641,.398,.404,.481,.527,UNDER)
        b.round(4.02,.641,.953,.292,.264,.079,UNDER,0,10,6,.55)
        b.round(3.854,.641,1.263,.081,.259,.423,DARK,0,12,8,.57,-.037)
        b.round(3.808,.641,1.798,.081,.151,.113,'2d3437',0,10,7,.52)
        b.box(4.902,.608,.392,.782,1.112,.798,'33393b')
        b.box(4.927,.607,1.171,.701,1.049,.082,'454e54')
        b.round(4.932,.636,1.377,.162,.33,.152,'282d31',0,14,8,.56)
        b.box(4.876,.636,1.51,.202,.544,.031,'252a2c')
        b.box(4.872,.636,1.224,.236,.599,.156,'303339')
        for s in (-1,1):
            b.box(4.88,.636+s*.255,1.326,.183,.025,.187,'313437')
            b.box(4.852,.636+s*.382,1.238,.228,.194,.132,'272b2e')
            for i in range(3):
                for j in range(3):
                    x=4.767+i*.059
                    y=.636+s*(.323+j*.058)
                    b.box(x,y,1.37,.046,.047,.031,'a33226' if i==2 and j==0 else '181d1e')
                    b.box(x,y,1.402,.023,.008,.004,'7fc681' if i+j==3 else 'b6c5c7')
        placard(b,(4.735,.636,1.427),(0,-.233,0),(.019,0,.088),WHITE,89)
        b.box(4.904,.092,1.296,.172,.248,.199,'212426')
        placard(b,(4.811,.092,1.401),(0,-.11,0),(0,0,.062),WHITE,92)
        self.steering()

    def steering(self):
        b=self.body
        hub=Vector((4.489,.636,1.282))
        axis=Vector((.645,0,-.764)).normalized()
        up=Vector((-axis.z,0,axis.x))
        left=Vector((0,1,0))
        b.tube(hub,hub+axis*.349,.058,'292b30',0,10,caps=True)
        for s in (-1,1):
            a=hub+axis*.099
            b.tube(a,a+left*s*.236,.013,'1e2223',0,7)
            b.tube(a+left*s*.198,a+left*s*.288,.024,'303539',0,7,caps=True)
        rim='292d31'
        b.soften()
        def vertex(t,q):
            radial=left*cos(t)+up*sin(t)
            return hub+radial*(.218+.023*cos(q))+axis*(.023*sin(q))
        b.lathe(vertex,seq(0,2*pi,40),seq(0,2*pi,9),rim,91)
        b.finish()
        for a in (.116,pi-.116,pi*1.379,pi*1.621):
            d=left*cos(a)+up*sin(a)
            b.tube(hub,hub+d*.212,.031,'25282c',91,8,caps=True)
            b.tube(hub+d*.053-axis*.031,hub+d*.157-axis*.031,.008,STEEL,91,6)
        for depth,r,h,col in ((-.044,.094,.06,rim),(-.055,.081,.011,'3a3e43'),
                              (-.058,.039,.003,STEEL),(-.061,.032,.003,'454a51')):
            drum(b,hub+axis*depth,axis,r,h,col,91,20)
