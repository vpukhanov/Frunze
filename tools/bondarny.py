"""2nd Bondarny Lane, OSM way 118481775. Coordinates are in metres.
The fee-paying lot has a mapped perimeter but no gate node. See the aerial
comparison in bondarny_references.md for the approach from the lane.
"""
from math import sin,cos,atan2,hypot,pi

LOT=118481775
MID=36.08
HALF=3.51
MODELS=('Wagon','Saloon','Crossover','Courier','Compact','City','SUV','Estate','Liftback')

class Forecourt:
    def __init__(self,polygon):
        self.ring=polygon
        a,b,*_=sorted(polygon.exterior.coords[:-1],key=lambda p:p[1])
        self.start=a
        self.heading=atan2(b[1]-a[1],b[0]-a[0])
        self.u=cos(self.heading)
        self.v=sin(self.heading)
        assert 43<hypot(b[1]-a[1],b[0]-a[0])<46 and .49<self.heading<.56

    def xy(self,s,t):
        return self.start[0]+s*self.u-t*self.v,self.start[1]+s*self.v+t*self.u

    def along(self,x,y):
        x-=self.start[0]
        y-=self.start[1]
        return self.u*x+self.v*y,self.u*y-self.v*x

    def pad(self,s,t,w,h):
        from shapely.geometry import Polygon
        return Polygon([self.xy(s+i*w/2,t+j*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])

    def fence(self,line):
        return line.difference(self.pad(MID,0,HALF*2,1.5))

    def fit(self,props,boxes,solids,prop,solid,orientbox):
        from shapely.geometry import Polygon,Point
        from shapely.ops import unary_union

        # Work after the seeded scatter to leave every other street unchanged.
        # Move the 27 occupants plus two cars that otherwise park in front
        # of the entrance. The open central aisle now faces the kerb cut.
        rows=[]
        for key in MODELS:
            for r in props[key]:
                s,t=self.along(*r[:2])
                if (0<s<44.3 and 0<t<44.3) or (26<s<37 and -4<t<0):
                    rows.append((r,s,t))
        assert len(rows)==29, 'Check the lot and the entrance against the changed survey'
        slots=[(4.15,y,0) for y in (7.25,10.42,13.6,16.78,24.14,27.32,30.5,33.68)]
        slots+=[(x,40.37,-pi/2) for x in (8.94,12.14,15.34,18.54,21.74,24.94,28.14,31.34,MID,39.53)]
        slots+=[(41.18,y,pi) for y in (13.05,16.29,19.53,22.77,26.01,29.25)]
        slots+=[(x,3.94,pi/2) for x in (15.58,20.29,25.11)]
        slots+=[(x,21.38,pi/2) for x in (19.56,22.66)]
        assert len(rows)==len(slots)
        # Capture indices before moving anything. The plate, tint, body and
        # wheelbase follow the same instance when the parking pattern changes.
        assignments=[]
        for j,(s,t,a) in enumerate(slots):
            row=min(rows,key=lambda b:hypot(b[1]-s,b[2]-t))
            rows.remove(row)
            car=row[0]
            x,y=car[:2]
            b=next(i for i,(u,v,_) in enumerate(boxes) if hypot(x-u,y-v)<.0015)
            k=next(i for i,p in enumerate(solids) if len(p)==4 and abs(.25*sum(q[0] for q in p)-x)<.002 and Polygon(p).centroid.distance(Point(x,y))<.002)
            if s!=MID:
                if j%5 in (0,2):a+=pi
                a+=.024*sin(4.37*j)
                s+=.079*cos(2.23*j)
                t+=.143*sin(3.44*j)
            x,y=self.xy(s,t)
            a+=self.heading
            shape=orientbox(x,y,a,4.55,1.83)
            assert self.ring.contains(shape)
            assignments.append((car,b,k,x,y,a,shape))
        assert len(set(m[2] for m in assignments))==len(slots)
        for car,b,k,x,y,a,shape in assignments:
            car[:3]=[round(x,3),round(y,3),round(a,5)]
            boxes[b]=(x,y,shape)
            solids[k]=[[round(u,3),round(v,3)] for u,v in list(shape.exterior.coords)[:-1]]

        # A parking sign should face the street instead of being in a bay.
        signs=[q for q in props['Parking'] if self.ring.contains(Point(q[:2]))]
        assert len(signs)==1
        signs[0][:3]=[*[round(x,3) for x in self.xy(MID-HALF-1.09,-.63)],round(self.heading,5)]
        prop('Bondarny gate',*self.xy(MID,0),self.heading)
        for s in (MID-HALF,MID+HALF):
            solid(self.pad(s,0,.39,.49),2.325)
        solid(self.pad(MID-HALF-3.82,.235,7.16,.134),2.064)
        solid(self.pad(MID-HALF-.65,.477,.579,.477),.71)
        assert not any(self.pad(MID,10,5.08,33).intersects(g) for _,_,g in boxes)
        return unary_union([p for _,_,p in boxes])


def slide_gate(Form):
    """Open steel gate. Local X follows the front fence, +Y faces into the lot.
    Hardware and colours are inferred. All bulk stays outside the driveway.
    """
    f=Form()
    steel='36554c'
    dark='233638'
    rust='83604a'
    metal='909392'
    edge='c4c8bf'
    for sense in (-1,1):
        x=sense*HALF
        f.box(x,0,-.24,.39,.49,.393,'969285',5)
        f.box(x,0,.153,.292,.383,.023,'626563',7)
        for a in (-.106,.106):
            for b in (-.137,.137):
                f.tube((x+a,b,.167),(x+a,b,.206),.026,metal,7,6,caps=True)
        f.box(x,0,.172,.188,.223,2.063,steel,7)
        f.box(x,0,2.224,.251,.282,.038,dark,7)
        f.box(x,0,2.262,.238,.269,.014,metal,7)
        for y in (-.113,.113):
            f.box(x,y,.69,.152,.01,.705,'f2ebd4',7)
            for j in range(3):
                f.box(x,y*1.064,.698+j*.228,.155,.005,.103,'b3442e',7)
        f.box(x-sense*.111,.007,.558,.043,.086,.127,'181f20',7)
        f.tube((x-sense*.13,.008,.61),(x-sense*.14,.008,.61),.021,'a32f20',7,10,caps=True)
        for z in (.44,1.779):
            f.box(x,.011,z,.206,.241,.065,'50655b',7)
            f.tube((x,-.119,z+.034),(x,-.129,z+.034),.018,'888879',7,6,caps=True)
    # Catch and guide rollers at the two ends of travel.
    x=HALF
    for h in (.21,1.88):
        f.box(x,.198,h,.212,.256,.035,'525757',7)
        for y in (.112,.324):f.box(x,y,h,.189,.033,.164,'6a726d',7)
    for u in (-HALF,-HALF-6.884):
        f.box(u,.161,2.052,.207,.433,.042,metal,7)
        for y in (.141,.33):
            f.tube((u,y,1.925),(u,y,2.058),.045,dark,7,10,caps=True)
    # The retracted leaf runs parallel to the inside face of the fence.
    x=-HALF-3.82
    for z,h in ((.164,.105),(1.955,.084)):
        f.box(x,.235,z,7.16,.125,h,steel,7)
    for i in range(5):
        f.box(x-3.545+i*1.7725,.235,.267,.067,.093,1.69,steel,7)
    for i in range(4):
        a=x-3.53+1.7725*i
        lo,hi=(.275,1.953) if i%2==0 else (1.953,.275)
        f.tube((a,.283,lo),(a+1.75,.283,hi),.029,steel,7,5)
    for i in range(40):
        a=x-3.425+i*.1755
        if min(abs(a-x-1.7725*j) for j in range(-2,3))>.07:
            f.box(a,.224,.267,.031,.034,1.696,'426858',7,15)
    for i in range(6):
        a=x-3.19+i*1.275
        f.box(a,.169,.164,.77,.016,.012,rust,7,19)
    # A short pale corrugated strip faces the lane, offset from the leaf.
    f.box(x,.296,1.07,6.93,.048,.42,'b4b9af',7)
    for i in range(42):
        f.box(x-3.403+i*.166,.321,1.074,.029,.022,.409,'d7d8ce',7,31)
    # Motor, rim, conduit and foundation visible from the yard.
    x=-HALF-.65
    f.box(x,.477,-.071,.579,.477,.221,'a49e92',5)
    f.box(x,.477,.15,.456,.407,.082,dark,7)
    f.box(x,.489,.232,.384,.331,.44,'626965',7)
    f.box(x,.485,.672,.427,.377,.038,'e2ad46',7)
    f.box(x,.661,.53,.227,.018,.081,'e1dfce',7)
    for i in range(4):
        f.box(x,.658,.29+.049*i,.252,.017,.019,dark,7)
    for side in (-1,1):
        f.tube((x+side*.137,.56,.08),(x+side*.137,.56,.354),.021,dark,0,7)
    f.tube((-HALF,.084,2.23),(-HALF,.084,2.282),.083,dark,7,10,caps=True)
    f.tube((-HALF,.084,2.282),(-HALF,.084,2.328),.07,'db8c26',7,10,.061,caps=True)
    return f
