"""Low-cost silhouettes. All dimensions and pivots follow the close models."""
from math import cos,sin,pi
from play import paint, slide_line, hanger, RED, NAVY, GOLD, IRON, WOOD
from furniture import IRON as FORGED, PINE, BACK, TEAL, slat

def bench(f):
    f.box(0,-.006,.406,1.922,.439,.054,PINE[0],19,31)
    for i,c in enumerate(BACK):
        y,z=slat(i)
        f.box(0,y,z-.048,1.922,.042,.097,c,19,31)
    for x in (-.815,.815):
        f.tube((x,-.276,-.11),(x,-.206,.473),.027,FORGED,7,4)
        f.tube((x,.289,-.11),(x,.21,.438),.028,FORGED,7,4)
        f.tube((x,.21,.438),(x,.324,.886),.026,FORGED,7,4)
        f.rail([(x,.21,.438),(x,0,.636),(x,-.206,.473)],.024,FORGED,7,4)

def bin_body(f):
    for x in (-.218,.218):
        f.tube((x,0,-.094),(x,0,.829),.019,FORGED,7,4)
    f.tube((0,0,.11),(0,0,.688),.16,TEAL,7,8,.182,True)
    f.tube((0,0,.813),(0,0,.918),.237,'397b67',7,8,.064,True)

def tower(f,i):
    primary,second,gold,blue=paint(i)
    for x in (-.941,.941):
        for y in (-.928,.928):
            f.box(x,y,-.22,.111,.111,2.94,'bc9061',19,15)
            f.box(x,y,-.23,.129,.13,.55,second,7,15)
    f.box(0,0,1.075,1.98,1.995,.185,second,7)
    for s in (-1,1):
        f.box(0,s*.964,2.591,2.138,.124,.128,WOOD,19)
        f.tube((-.942,s*.927,2.258),(.942,s*.927,2.258),.046,second,7,4)
        f.strap((2.049,.427*s,-.061),(.914,.427*s,1.148),.143,.057,second,19)
        f.tube((1.941,.427*s,.845),(.926,.427*s,1.97),.037,primary,7,4)
    for j in range(6):
        f.box(1.933-j*.182,0,.116+j*.198,.189,.846,.072,WOOD,19)
    q=1.206
    if i==0:
        for j in range(4):
            a=pi*j*.5
            p=(-q*cos(a)+q*sin(a),-q*sin(a)-q*cos(a),2.711)
            v=(q*cos(a)+q*sin(a),q*sin(a)-q*cos(a),2.711)
            f.face([p,v,(0,0,3.45)],primary,7)
            f.tube(p,(0,0,3.45),.04,gold,7,4)
        f.tube((0,0,3.442),(0,0,3.638),.091,gold,7,5,.016)
    else:
        for s in (-1,1):
            p=[(-q,0,3.284),(q,0,3.284),(q,s*q,2.729),(-q,s*q,2.729)]
            f.face(p if s>0 else p[::-1],primary,7)
            f.tube((-q,q*s,2.729),(q,q*s,2.729),.046,gold,7,4)
    pts=list(slide_line())
    pts=[pts[j]for j in (0,2,5,6,10,13)]
    for (x,z,h),(b,t,g) in zip(pts,pts[1:]):
        f.face([(x,-.368,z),(x,.368,z),(b,.368,t),(b,-.368,t)],'a3aaa9',13)
        for s in (-1,1):
            p=[(x,s*.373,z-.044),(b,s*.373,t-.044),(b,s*.373,t+g),(x,s*.373,z+h)]
            f.face(p if s>0 else p[::-1],gold,19)
    for i in range(6):
        x=-.804+.322*i
        f.tube((x,.921,.242),(x,.921,2.25),.025,blue,7,4)
    # Keep the porthole open in the silhouette as well.
    for j in range(12):
        def p(k,rim):
            a=k*pi/6
            r=.266 if rim else min(.718/max(abs(cos(a)),.001),.435/max(abs(sin(a)),.001))
            return (r*cos(a),-.931,1.854+r*sin(a))
        f.face([p(j,0),p(j+1,0),p(j+1,1),p(j,1)],primary,19)
    f.rail([p(k,1) for k in range(13)],.043,gold,7,4)

def swings(f):
    for s in (-1,1):
        x=s*1.99
        for t in (-1,1):
            f.tube((x,t*1.037,-.23),(x,0,2.596),.065,RED,7,5)
            f.tube((x,t*.222,2.045),(x,0,2.59),.069,NAVY,7,5)
        f.tube((x,-.363,1.647),(x,.363,1.647),.038,NAVY,7,4)
    f.tube((-2.218,0,2.6),(2.218,0,2.6),.084,NAVY,7,6,caps=True)
    for seat in (-.953,.953):
        f.box(seat,0,.426,.664,.354,.082,'3c4241',9)
        for s in (-1,1):
            p,q=hanger(seat,s)
            f.tube(p,(q[0],0,.47),.017,IRON,7,4)
        if seat<0:f.box(seat,.166,.583,.579,.05,.227,GOLD,19)
