"""Measured plan for Frunze 56Д shared by layout and the two Blender passes.
Along the entry edge, u increases rightwards. v increases toward the yard.
The membrane and plant have the same walkable surfaces in both editions.
See architecture/shops_evidence.md for the limits of the overhead survey.
"""
from math import atan2, dist, cos, sin, pi


class Market:
    hall, front, annex = 11.58, 6.334, 5.78
    setback, dock = 6.36, 81.84
    # The number of bays remains an estimate. Keep both groups and their
    # buffer stops on the long recessed wall, edge 6, between the leaders.
    bays = (5.62,12.18,18.74,31.37,37.93,44.49)

    def __init__(self,p):
        self.width = dist(p[2],p[3])
        self.start = p[2]
        self.du = tuple((b-a)/self.width for a,b in zip(p[2],p[3]))
        if len(p)==4:
            # Preserve the original sides, entry and corner points. The
            # shorter rear wings shelter a 10 m deep truck manoeuvring area.
            a,b,c,d=p
            end=dist(a,b)
            rear=lambda u:[round(i+(j-i)*u/end,3) for i,j in zip(b,a)]
            at=lambda u:[round(v,3) for v in self.xy(u,self.dock)]
            p=[rear(14.4),b,c,d,a,rear(82.3),at(66.22),at(14.55)]
        assert len(p)==8
        self.p=p
        self.lengths=[dist(a,b) for a,b in zip(p,p[1:]+p[:1])]
        self.notch=self.lengths[7]

    def xy(self,u,v):
        x,y=self.start
        a,b=self.du
        return x+a*u-b*v,y+b*u+a*v

    def origin(self,i,u=0,v=0):
        a,b=self.p[i],self.p[(i+1)%8]
        theta=atan2(b[1]-a[1],b[0]-a[0])
        return a[0]+cos(theta)*u-sin(theta)*v,a[1]+sin(theta)*u+cos(theta)*v,theta

    def decks(self):
        p=self.p
        left=self.origin(1,self.lengths[1]-self.setback)[:2]
        right=self.origin(3,self.setback)[:2]
        back=self.origin(1,self.notch)[:2]
        yield [left,right,p[4],p[5],p[6],back],self.hall-.31
        yield [p[2],p[3],right,left],self.front-.31
        yield [back,p[7],p[0],p[1]],self.annex-.31

    def walls(self):
        # Edge index, distance along it, length, parapet height, lower limit.
        L=self.lengths
        v=self.setback
        yield 0,0,L[0],self.annex,0
        yield 1,0,self.notch,self.annex,0
        yield 1,self.notch,L[1]-v-self.notch,self.hall,0
        yield 1,L[1]-v,v,self.front,0
        yield 3,0,v,self.front,0
        yield 3,v,L[3]-v,self.hall,0
        for i in (4,5,6):
            yield i,0,L[i],self.hall,0
        yield 7,0,L[7],self.annex,0
        # Exposed part of the hall wall directly above the low plant room.
        yield 6,L[6],L[0],self.hall,self.annex-.32

    def pipes(self,i):
        L=self.lengths[i]
        if i in (1,3):return tuple(j*L/9 for j in range(1,9))
        if i==6:return (1.45,22.5,27.2,49.68)
        return (.53*L,)

    def braces(self,s,detail=None,metal=19,frame=19):
        """Tie frame behind the roof letters, in the upper fascia frame."""
        C=self.width/2
        H=self.hall
        for y in (.185,5.975):
            s.box(C,y,H-.315,21.986,.191,.152,'82817e',metal,31)
        for q in (-1,1):
            s.box(C+q*10.913,3.055,H-.199,.115,5.862,.113,'747571',metal,31)
        for j in range(13):
            x=C-9.672+j*1.38
            top=H+3.373
            s.box(x,.154,H-.218,.079,.074,top-H+.219,'656864',metal,31)
            s.tube((x,.218,top-.171),(x,5.967,H-.182),.046,'737575',metal,6)
            s.box(x,3.055,H-.199,.115,5.862,.113,'747571',metal,31)
            s.box(x,5.975,H-.315,.371,.391,.187,'76746e',frame,31)
            if detail:
                for t in (1.122,2.728):
                    detail.box(x,.228,H+t,.134,.071,.206,'999a91',metal,31)
                if j%2==0:
                    detail.tube((x,.253,H+.096),(x,3.091,H+1.598),.027,'71736f',frame,5)
        for z in (H+1.143,H+2.744):
            s.box(C-1.401,.125,z,16.776,.088,.081,'635f56',metal,31)

    def plant(self,s,detail=None,metal=19,frame=19):
        """The three long service runs and the larger rear equipment.
        Dimensions and profiles fitted to overhead traces and shadow lengths.
        All contact surfaces are built on their own membrane, never at grade.
        """
        s.frame(*self.origin(2))
        if detail:detail.frame(*self.origin(2))
        deck=self.hall-.31

        def box(x,y,z,w,l,h,c,k=metal,mask=31):
            s.box(x,y,deck+z,w,l,h,c,k,mask)

        def run(x,y,X,Y):
            assert x==X or y==Y
            w,l=abs(x-X) or .335,abs(y-Y) or .335
            box((x+X)/2,(y+Y)/2,-.02,w,l,.161,'7f8280')
            box((x+X)/2,(y+Y)/2,.135,w+.037,l+.037,.051 if x==X else .056,'a9a99e')

        def hood(x,y):
            # Wide patches of renewed membrane around a much smaller head.
            box(x,y,.006,5.48,5.75,.012,'c0c0b6',frame,16)
            box(x,y,.014,2.35,2.57,.174,'8a8980')
            box(x,y,.184,1.814,2.13,.561,'6a7272',frame)
            box(x,y,.731,2.053,2.326,.153,'c3c7c4')
            if detail:
                for j in range(3):
                    detail.box(x,y,deck+.263+j*.143,1.922,2.234,.036,'9a9e98',metal,31)

        # Centre line is displaced toward the end wall, not at half-span.
        for x,n in ((18.96,3),(50.79,3),(76.35,4)):
            y0=self.setback+.133
            for j in range(n):
                y=18.91+j*19.73
                run(x,y0,x,y-2.89)
                hood(x,y)
                y0=y+2.89
        for x,u,end in ((18.96,25.48,63.66),(50.79,46.42,69.7)):
            run(x,61.26,u,61.26)
            run(u,61.26,u,end)
        run(18.59,66.13,18.59,81.38)
        run(18.59,66.3,23.6,66.3)
        run(23.6,66.3,23.6,69.41)
        run(5.08,65.49,5.08,75.6)
        run(5.08,75.6,13.79,75.6)
        for x,y in ((18.59,69.5),(17.6,71.9),(20.2,72.56)):
            box(x,y,0,.9,.83,.23,'827e75')
            box(x,y,.226,.61,.56,.609,'676c69')
            box(x,y,.815,.76,.764,.094,'b5b8b3')
        # The transverse line casts a narrow shadow on the October roof.
        box(self.width/2+.103,65.12,0,self.width-.226,.343,.397,'797971',frame)
        box(self.width/2+.103,65.12,.395,self.width-.167,.427,.086,'c0bfb7')
        # Rectangular plant room at the dock edge, with a raised access hood.
        box(35.22,79.411,0,8.19,4.538,1.817,'aba697')
        box(35.22,79.411,1.809,8.305,4.611,.155,'706e65')
        box(35.22,79.411,1.949,8.087,4.436,.069,'c2b9a5')
        box(32.57,79.51,2.014,1.676,2.263,.562,'80827e')
        box(32.57,79.51,2.569,1.78,2.336,.116,'a4a49b')

        def bank(x,y,w,l,h,count=0):
            # Pair of support rails under each skid. Recessed upper fans on
            # the pale cross-bank and the parallel equipment on the annex.
            for side in (-1,1):
                box(x+side*w*.373,y,0,.164,l+.149,.31,'565953',frame)
            box(x,y,.287,w,l,h-.387,'868c89',metal,63)
            box(x,y,h-.126,w+.085,l+.104,.138,'c4c7c1')
            if count:
                for j in range(count):
                    f=(j+.5)/count-.5
                    a=x+(w*f if w>l else 0);b=y+(l*f if w<=l else 0)
                    r=min(w,l,max(w,l)/count)*.352
                    s.tube((a,b,deck+h+.006),(a,b,deck+h+.047),r,'424a49',frame,10,caps=True)
                    if detail:
                        detail.tube((a,b,deck+h+.034),(a,b,deck+h+.082),r*.239,'a9aaa1',metal,8,caps=True)
                        for k in range(3):
                            dx=r*cos(k*pi/3);dy=r*sin(k*pi/3)
                            detail.tube((a-dx,b-dy,deck+h+.06),(a+dx,b+dy,deck+h+.06),.017,'8a8e86',metal,4)
            else:
                box(x,y,h+.007,w*.482,l-.326,.086,'a8aca9')
                for j in range(1,5):
                    box(x,y+l*(j/5-.5),h+.007,w+.081,.052,.089,'737a79')
            if detail:
                for side in (-1,1):
                    for j in range(3):
                        detail.box(x+side*w*.501,y+l*(j-1)/3,deck+.463,.052,l*.307,h-.721,'616a6b',frame,31)
                    for j in range(4):
                        detail.box(x+side*w*.499,y,deck+.579+(h-.89)*j/4,.092,l-.097,.039,'9c9f9b',metal,31)
        bank(44.23,75.07,2.411,7.59,2.147)
        bank(58.27,74.41,2.342,8.485,2.263)
        bank(52.21,70.588,7.069,2.322,1.947,4)
        run(39.33,71.25,39.33,77.24)
        run(39.33,71.25,43.42,71.25)
        run(46.42,69.7,46.42,71.93)
        run(45.12,71.99,49.3,71.99)
        run(55.31,71.99,57.28,71.99)
        deck=self.annex-.31
        for x in (1.826,4.143,6.713):
            bank(x,86.699,1.91,6.722,1.416,4)
