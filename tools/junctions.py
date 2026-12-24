"""Galvanised signal mast, three vehicle lenses and a crossing repeater.

Local +Y follows traffic. The stop line is 2.14 m before the mast.
The road lenses use layers 96–98. Only the red and green pedestrian
pictograms use 99–100. Other road furniture remains in the shared kit.
"""
from math import cos, sin, pi

def mast(Form):
    f=Form()
    steel='8d9699'
    seam='707b80'
    pale='c6cbca'
    iron='434746'
    back='373c3a'
    dark='202526'
    black='15191a'
    # Foot of the post, cover, service hatch, bolts and clips.
    f.tube((0,0,-.25),(0,0,.17),.188,'777975',5,10,.164,True)
    f.box(0,0,.161,.39,.39,.033,seam)
    for x in (-.136,.136):
        for y in (-.136,.136):
            f.tube((x,y,.193),(x,y,.243),.021,pale,7,6,caps=True)
    f.tube((0,0,.18),(0,0,6.96),.112,steel,7,12,.071,True)
    f.box(0,-.099,.643,.116,.022,.433,seam)
    f.box(0,-.114,.669,.091,.01,.385,steel)
    for z in (.19,.29,1.21,3.02,5.45,6.56,6.94):
        r=.118-z*.0054
        f.tube((0,0,z),(0,0,z+.048),r,seam,7,10,r,True)
    # Shallow rising arm with a clamped knee and a sealed end.
    x=-4.77
    f.box(0,0,6.35,.223,.202,.55,steel)
    f.tube((-.077,0,6.718),(x-.084,0,7.085),.087,steel,7,10,.054,True)
    f.tube((-.073,0,6.323),(-.93,0,6.79),.044,seam,7,8)
    for t in (-.195,-.292,-4.42,-4.68):
        z=6.711-t*.077
        r=.102+t*.006
        f.tube((t,0,z),(t-.04,0,z+.003),r,seam,7,10,r,True)
    # The casing is suspended from the cantilever, above the bus roof.
    f.tube((x,0,6.72),(x,0,7.091),.042,iron,0,8,caps=True)
    f.box(x,-.02,5.33,.469,.234,1.441,back)
    f.box(x,-.15,5.325,.506,.056,1.466,dark)
    f.box(x, .106,5.454,.144,.038,1.181,iron)
    for dx in (-.186,.186):
        f.box(x+dx,.102,5.396,.028,.016,1.278,seam)
    def hood(mx,y,z,r,n):
        # Arched visor, open lower half and tapered leading lip.
        for i in range(n):
            def rim(j,lip,edge):
                a=(j/n*1.178-.089)*pi
                return (mx+(r+edge)*cos(a),y-lip*(.154+.087*sin(a)),z+(r+edge)*sin(a))
            a,b,c,d=rim(i,0,.009),rim(i+1,0,.009),rim(i+1,1,.009),rim(i,1,.009)
            e,g,h,l=rim(i,0,0),rim(i+1,0,0),rim(i+1,1,0),rim(i,1,0)
            f.face([a,b,c,d],dark)
            f.face([l,h,g,e],black)
            f.face([d,c,h,l],iron)
    for i,c in enumerate(('ff2920','ffaf19','21f792')):
        z=6.513-i*.452
        f.box(x,-.177,z-.214,.442,.042,.43,black)
        f.tube((x,-.193,z),(x,-.23,z),.195,back,0,18,.186,True)
        f.tube((x,-.229,z),(x,-.244,z),.163,c,96+i,20,.158,True)
        hood(x,-.219,z,.181,12)
        for dx in (-.227,.227):
            f.box(x+dx,-.16,z-.145,.046,.066,.086,iron)
    # Repeater looks across the road. Its two visible symbols, including
    # their individual limbs, switch independently of the lamps above.
    f.frame(0,0,-pi/2)
    f.tube((.016,0,2.77),(.016,-.227,2.77),.044,seam,7,8)
    f.box(0,-.248,2.163,.325,.196,.69,back)
    f.box(0,-.351,2.145,.35,.035,.72,dark)
    for i,c in enumerate(('fb3325','26eb95')):
        z=2.668-i*.33
        k=99+i
        f.tube((0,-.357,z),(0,-.389,z),.137,black,0,16,.129,True)
        f.box(0,-.411,z+.137,.316,.126,.019,dark)
        a=.021*i
        f.tube((a,-.387,z+.082),(a,-.398,z+.082),.022,c,k,8,caps=True)
        def stroke(p,q,h=.009):
            u,v=p
            dx=q[0]-u
            dz=q[1]-v
            m=h/(dx*dx+dz*dz)**.5
            f.face([(u+d*dx+dz*t,-.397,z+v+d*dz-dx*t)
                for d,t in ((0,m),(1,m),(1,-m),(0,-m))],c,k)
        stroke((a,.047),(-a*.29,-.019),.015)
        for s in (-1,1):
            stroke((a,.039),(a+.044*s,.011*s*i-.008),.009)
            stroke((a+.044*s,.011*s*i-.008),(.064*s if i else .044*s,-.019*s*i-.028),.009)
            stroke((-.29*a,-.016),((.062 if i else .019)*s,-.087))
    f.frame()
    return f
