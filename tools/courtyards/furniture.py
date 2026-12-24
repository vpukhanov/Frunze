"""District-scale furniture. X along the bench, the sitter looks down local -Y."""
from math import sin, cos, radians, pi, sqrt
from random import Random

IRON='383d3e'
EDGE='575d59'
PINE=['a27651','956948','a27a53','966c45']
BACK=['9d6e46','ad7f56','a57651']
TEAL='397760'
ZINC='8c928d'
B= -radians(13)

def arm(x):
    # Constant cross section bent from rear leg up and over the seat.
    return [(x,.294,-.102),(x,.214,.319)]+[
        (x,.228*cos(pi*i/14)-.005,.433+.205*sin(pi*i/14))for i in range(15)
    ]+[(x,-.222,.324),(x,-.293,-.102)]

def slat(i):
    return .2+.118*i*(-sin(B)), .557+.118*i*cos(B)

def bench(f):
    for x in [-.815,.815]:
        f.rail(arm(x),.0205,IRON,7,8)
        f.strap((x,-.218,.389),(x,.224,.389),.047,.041,IRON,7)
        f.strap((x,.202,.358),(x,.324,.886),.038,.04,IRON,7,(1,0,0))
        for s in [-1,1]:
            f.tube((x,s*.303,-.11),(x,s*.284,.018),.027,'323131',7,7,.021)
    f.strap((-.845,.112,.362),(.845,.112,.362),.032,.032,IRON,7)
    for i,c in enumerate(PINE):
        f.batten(0,-.174+.112*i,.437,1.922,.1,.046,c)
    for i,c in enumerate(BACK):
        y,z=slat(i)
        f.batten(0,y,z,1.922,.041,.097,c,B)

def bench_detail(f):
    # Inset screw heads, slivers of exposed timber and end grain near the loops.
    rng=Random(310)
    for x in [-.815,.815]:
        for i in range(4):
            f.bolt((x,-.174+.112*i,.461),(0,0,1),.009)
        for i in range(3):
            y,z=slat(i)
            f.bolt((x,y-.021*cos(B),z-.021*sin(B)),(0,-cos(B),-sin(B)),.009)
        f.bolt((x+(.022 if x>0 else -.022),.212,.412),(1 if x>0 else -1,0,0),.014)
        for s in [-1,1]:
            f.tube((x,s*.283,.012),(x,s*.273,.07),.021,'565048',7,7)
    for i in range(7):
        for j in range(29):
            a=rng.uniform(-.947,.8);b=min(.931,a+rng.uniform(.022,.39))
            c=rng.choice(['b89266','805134','90643d','c69e78','99603d'])
            v=rng.uniform(-.04,.04);w=rng.uniform(.0006,.0026)
            def p(x,r):
                if i<4:return (x,-.174+.112*i+r,.4608)
                y,z=slat(i-4)
                return x,y-.0216*cos(B)-r*sin(B),z-.0216*sin(B)+r*cos(B)
            f.face([p(a,v),p(b,v+w),p((a+b)*.5,v+2.1*w)],c,19)

def bin_body(f):
    # Tilting metal drum with a pressed rain hood, as in the municipal photograph.
    for x in [-.218,.218]:
        f.tube((x,0,-.094),(x,0,.822),.016,IRON,7,7)
        f.tube((x,0,.816),(x*.53,0,.9),.016,IRON,7,7)
        f.tube((x,0,-.07),(x,0,.043),.026,'575a53',7,7,.023,True)
    f.tube((-.242,0,.398),(.242,0,.398),.0235,IRON,7,8,caps=True)
    f.tube((0,0,.11),(0,0,.688),.158,TEAL,7,14,.182,True)
    f.tube((0,0,.6885),(0,0,.69),.163,'232526',0,14,caps=True)
    f.tube((0,0,.823),(0,0,.914),.237,'397b67',7,16,.068,True)
    f.tube((0,0,.799),(0,0,.823),.237,'255247',7,16)
    f.tube((0,0,.798),(0,0,.799),.223,'283730',0,14,caps=True)
    for x in [-.218,.218]:f.tube((x,0,.8),(x*.613,0,.888),.017,IRON,7,7)

def bin_detail(f):
    for i in range(6):
        z=[.13,.161,.214,.585,.636,.688][i]
        f.rim(0,0,z,.16+(z-.11)*.042,.0059 if i<5 else .01,
              '49836e',7,16)
    for s in [-1,1]:
        f.bolt((.235*s,0,.397),(s,0,0),.018)
        f.bolt((.226*s,0,.847),(s,0,0),.011)
    f.tube((0,0,.914),(0,0,.942),.037,IRON,7,10,.022,True)
    for i in range(12):
        a=2*pi*i/12
        f.tube((.068*cos(a),.068*sin(a),.914),(.237*cos(a),.237*sin(a),.823),.0026,'56907d',7,4)

def mast(f):
    # Retain the survey lamp and lens exactly. Concrete socket, steel flange and access panel.
    f.tube((0,0,-.16),(0,0,.083),.217,'77736a',5,10,.211,True)
    f.tube((0,0,.081),(0,0,.102),.205,'555a58',7,12,.196,True)
    for j in range(6):
        a=pi*j/3
        f.tube((.19*cos(a),.19*sin(a),.097),(.19*cos(a),.19*sin(a),.132),.012,'747a72',7,6,caps=True)
    f.box(0,-.17,.522,.128,.026,.408,'494d49',7)
    f.box(0,-.183,.534,.111,.018,.383,'787e75',7)
    for z in [.553,.893]:
        f.tube((0,-.19,z),(0,-.197,z),.009,'2e3332',7,6,caps=True)
    f.rim(0,0,1.321,.158,.011,'828474',7,12)
    f.rim(0,0,1.366,.158,.011,'656762',7,12)

def container(f):
    # A 1.3 m wide wheeled street container. The handles fit its original obstacle.
    for x in [-.448,.448]:
        for y in [-.321,.321]:
            f.tube((x-.039,y,.09),(x+.039,y,.09),.11,'393b39',7,9,caps=True)
            f.box(x,y,.145,.124,.095,.122,ZINC,7)
    for z,h,w,d,c in [(.231,.924,1.136,.934,'436754'),(1.131,.065,1.267,1.036,'354e42'),
                      (1.196,.065,1.304,1.049,'374140')]:
        f.box(0,0,z,w,d,h,c,7)
    for s in [-1,1]:
        f.tube((s*.563,0,.88),(s*.664,0,.88),.061,'5c6459',7,9,caps=True)
        f.tube((s*.642,0,.88),(s*.673,0,.88),.091,'777c73',7,9,caps=True)
        # Two moulded, independently opening lids.
        f.batten(0,s*.229,1.311,1.25,.531,.057,'444b48',-s*.204,.014,7)
    for x in [-.47,.47]:
        f.rail([(x-.09,-.522,1.227),(x-.09,-.556,1.198),(x+.09,-.556,1.198),(x+.09,-.522,1.227)],.013,'8a8b78')

def container_detail(f):
    for x in [-.448,.448]:
        for y in [-.321,.321]:
            for s in [-1,1]:
                f.tube((x+.036*s,y,.09),(x+.048*s,y,.09),.06,'9b9d93',7,9,caps=True)
                f.bolt((x+.048*s,y,.09),(s,0,0),.014)
    for s in [-1,1]:
        for j in range(6):
            x=-.5+.2*j
            f.strap((x,.012*s,1.39),(x,.483*s,1.287),.022,.036,'515954',7)
        for j in range(5):
            x=-.493+j*.246
            f.box(x,s*.468,.297,.052,.036,.815,'4d705e',7)
        for x in [-.554,.554]:
            f.box(x,.0,.334,.065,.937,.077,'37594a',7)
    f.box(0,-.481,.733,.395,.022,.198,'d5d1b6',5)
    for j in range(3):
        f.box(0,-.494,.775+j*.044,.285-.05*j,.003,.015,'566660',7)
