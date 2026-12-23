"""Ilyinsky Lane 25. See ../ilyinsky_references.md for the November 2026
shop photographs. Window divisions, the side window and the stepped plan
are part of the structure. Signs, brickwork, fittings and indoor parcels
are original geometry. There are no photographic textures on the mesh.
"""
from math import pi, sin, cos
from random import Random

from details import FRAME, strip, square_frame
from shops import (frame, wall, flat, coping, footing, recess, pane, glazed,
                   handle, indoor, letters, lamp, exhaust, steel_door,
                   ALLOY, LIGHT, ROOM, CLEAR, DARK, FROST, PORCELAIN, ENAMEL)

IDS = {95867627}
BRICK = 'f3e2ad'
DARK_JOINT = 60
COFFEE = '645042'
IRON = '272729'
CAP = '434142'
# Brick sizes and the counter heights were estimated using the doors.
FLOOR = .173
DECK = 4.643
CROWN = 4.86
# The black uprights are brick projections, not painted pilasters on a pane.
POSTS = [5.35 + i*3.922 for i in range(6)]
DISPLAY = [p + 1.961 for p in POSTS[:-1]]


def blades(d, x, y, z, size, colour, line):
    """Round-corner enamel plate with mounting block and face letters."""
    r = size*(.49 if line=='wb' else .212)
    rim = []
    for i in range(4):
        a = (1,-1,-1,1)[i]*(size*.5-r)
        b = (1,1,-1,-1)[i]*(size*.5-r)
        for j in range(4):
            angle = (i+j/3)*pi*.5
            rim.append((x+a+r*cos(angle),z+b+r*sin(angle)))
    for (u,t),(v,s) in zip(rim,rim[1:]+rim[:1]):
        d.face([(x,y,z),(u,y,t),(v,y,s)],colour,LIGHT)
        d.face([(u,y,t),(u,y+.049,t),(v,y+.049,s),(v,y,s)],'85426d',ALLOY)
    strip(d,x,y+.063,z-size*.273,size*.61,size*.56,.031,IRON)
    if line=='OZON':
        # Diagonal strokes on folded enamel. Clip them to the badge.
        for n in range(-3,4):
            slope=n*.243
            pts=[(-.5,u+slope-.32) for u in (-.064,.071)]+[(.5,u+slope+.32) for u in (.071,-.064)]
            for cut in (-1,1):
                clipped=[]
                for a,b in zip(pts,pts[1:]+pts[:1]):
                    u,v=cut*a[1]-.462,cut*b[1]-.462
                    if u<=0:clipped.append(a)
                    if (u<0<v) or (v<0<u):
                        clipped.append((a[0]+(b[0]-a[0])*u/(u-v),cut*.462))
                pts=clipped
            if len(pts)<3:continue
            verts=[(x+u*size*.867,y-.004,z+v*size) for u,v in pts]
            d.face(verts[::-1],'3448c4' if n%2 else '4a68d9',LIGHT)
    if line=='Я':
        letters(d,line,x-size*.166,y-.017,z-size*.17,size*.286,size*.334,
                'fffffa','d7cfe0',.012)
        letters(d,'м',x+size*.181,y-.018,z-size*.145,size*.48,size*.281,
                'ffc822','e3941f',.012,.058)
    else:
        letters(d,line,x,y-.017,z-size*(.129 if len(line)>2 else .18),
                size*(.89 if len(line)>2 else .71),size*(.238 if len(line)>2 else .379),
                'fffafa','d7cfe0',.012,.019 if line=='OZON' else 0)


def signs(s,d):
    # Two aluminium rails carry the first two names and one carries
    # the short red/yellow mark. Keep daylight between individual letters.
    for z in (3.186,3.426):
        for a,b in ((.39,4.34),(4.47,7.86),(8.04,11.94)):
            strip(s,(a+b)*.5,-.169,z,b-a,.036,.036,'9a9095',ALLOY)
            for t in (a+.124,b-.124):
                strip(d,t,-.103,z-.037,.043,.095,.177,'716c69',ALLOY)
    # A folded bracket and a projecting flag on the left corner.
    strip(d,.136,-.223,3.028,.056,.54,.463,'6f5650',ALLOY)
    strip(s,.14,-.532,3.013,.062,.538,.564,'b83194',ENAMEL)
    # Blade sign seen from both approach directions.
    for side in (-1,1):
        dface=type(d)()
        blades(dface,0,-.051,3.302,.592,'e13395','OZON' if side<0 else 'wb')
        for face,colour,tag in zip(dface.faces,dface.colors,dface.tags):
            vertices=[dface.verts[i] for i in face]
            d.face([(.14-side*v,-.532+side*u,h) for u,v,h in vertices],colour,tag)
    letters(s,'OZON',1.974,-.315,3.098,2.646,.442,'fff8f6','af5091',.119)
    blades(d,3.817,-.29,3.313,.529,'d72d9e','OZON')
    letters(s,'wildberries',5.995,-.311,3.099,2.157,.438,'ee52bf','632648',.114)
    blades(d,7.58,-.29,3.31,.538,'c632a8','wb')
    strip(s,8.951,-.235,3.027,1.123,.564,.132,'eb3926',ENAMEL)
    letters(d,'Я',8.704,-.325,3.118,.268,.39,'fffbf5','f1baa7',.051)
    letters(d,'м',9.231,-.331,3.128,.62,.381,'ffcf29','f19317',.05,.163)
    letters(s,'Маркет',10.851,-.321,3.11,2.404,.427,'fcfffa','373435',.124,.068)
    # Door flags, separate conduits and the small high security light.
    for x,c,word in [(1.026,'d8329e','OZON'),(3.707,'da2ba9','wb'),(4.243,'e83e28','Я')]:
        d.tube((x,-.042,1.581),(x,-.042,3.235),.013,'e9e5dc',ALLOY,6)
        blades(d,x,-.087,1.712,.466,c,word)
    lamp(s,d,.773,4.201,security=True)


def room(s,d,x,w,index):
    # The first bays adjoin reception. Behind the other panes the listing
    # shows empty space, a ceiling and a ladder. Fit an actual deep reveal
    # with a continuous floor instead of a printed interior.
    depth=4.22 if index<=1 else 3.65
    indoor(s,x,.262,FLOOR,w+.16,3.372,depth,
           c='888782' if index<2 else '646364',side='7b7d80',
           floor='6a6864',ceiling='d2d1ce')
    for k in (1.05,2.44):
        strip(d,x,k,3.336,1.681,.053,.121,'a8acb4',ALLOY)
        strip(s,x,k,3.32,1.544,.022,.097,'eae8df' if index<2 else 'aaa9a8',LIGHT)
    if index>1:
        if index==3:
            for u in (-.224,.224):
                d.tube((x+u,2,FLOOR),(x+u,3.43,2.782),.023,'b5b3af',ALLOY,6)
            for i in range(8):
                strip(d,x,2.14+i*.158,.424+i*.287,.467,.032,.055,'9a9997',ALLOY)
        return
    # Pickup room with lockers, a parcel rack, counter, terminal and screen.
    strip(s,x,depth-.28,.192,2.37,2.513,.213,'504b4d',ROOM)
    for n in range(6):
        strip(d,x,depth-.432,.327+.425*n,2.336,.052,.481,'b3b2b2',ALLOY)
    rng=Random(25123+index)
    for j in range(2):
        strip(d,x+(j-.5)*2.24,depth-.578,.212,.035,2.512,.035,'918e8b',ALLOY)
    for row in range(5):
        u=x-1.11
        for j in range(8):
            width=rng.uniform(.19,.494)
            if u+width>x+1.125:break
            h=rng.uniform(.10,.357)
            z=.38+row*.425
            strip(d,u+width*.5,depth-.476,z,width-.019,h,.283,
                  rng.choice(['ae825d','cfaf7c','8e735b','b8b1b0','b89a6d']),ROOM)
            strip(d,u+width*.5,depth-.62,z+.029,.083,.051,.01,'e2e0cf',ROOM)
            u+=width
    strip(s,x-.27,2.16,.176,1.767,.894,.63,'c7c7c4',ROOM)
    strip(d,x-.27,2.15,1.063,1.84,.054,.708,'dddcdb',ROOM)
    strip(d,x-.27,1.837,.24,1.711,.679,.023,'6552b6' if not index else 'a33283',ENAMEL)
    strip(d,x+.06,2.175,1.116,.073,.229,.131,'282935',FRAME)
    strip(d,x+.06,2.15,1.264,.422,.265,.056,'33363b',FRAME)


def entrance(s,d,g,x):
    # The right leaf swings, the narrow left light and lower panes are fixed.
    w,h=1.711,2.43
    recess(s,x,FLOOR,w,h,0,.271,'62544a',DARK_JOINT)
    divide=x-.215
    for a,b in ((x-w*.5+.047,divide),(divide,x+w*.5-.047)):
        glazed(s,d,g,(a+b)*.5,.158,FLOOR+.056,b-a,h-.102,1,(.711,),IRON,CLEAR,.073)
    handle(d,divide+.152,.081,FLOOR+.828,.733)
    for j in (.271,1.201,2.133):
        d.tube((x+.776,.06,j),(x+.776,.06,j+.132),.018,'8e8d86',ALLOY,8)
    strip(d,x+.137,.057,1.377,.144,.163,.011,'d8cdcb',ENAMEL)
    strip(d,x+.137,.048,1.47,.128,.063,.012,'93479d',ENAMEL)
    strip(s,x,-.026,FLOOR-.032,w+.081,.039,.285,'8a8888',ALLOY)
    indoor(s,x,.258,FLOOR,w+.18,2.984,4.35,'cfcac0','ddd8d2','817977','bebdbd')
    strip(d,x+.184,3.48,.174,1.112,2.23,.08,'73726e',ROOM)
    strip(d,x+.184,3.423,.237,.924,2.13,.078,'979590',ROOM)
    strip(d,x,2.278,2.823,1.067,.044,.184,'ece7d9',LIGHT)


def front(s,d,g,L):
    aperture=2.868
    holes=[(p-aperture*.5,p+aperture*.5,.264,3.035) for p in DISPLAY]
    holes.append((2.477-.8555,2.477+.8555,FLOOR,FLOOR+2.43))
    wall(s,L,CROWN,BRICK,DARK_JOINT,holes,z0=.164)
    for p in POSTS:
        # Projected brick faces and independent sheet-metal tops.
        strip(s,p,-.046,.142,1.054,4.731,.124,COFFEE,DARK_JOINT)
        strip(d,p,-.057,.21,1.078,.073,.122,'65574b',6)
        strip(s,p,-.016,4.853,1.136,.065,.347,'4e4c49',ALLOY)
    for i,x in enumerate(DISPLAY):
        recess(s,x,.264,aperture,2.771,0,.27,'5a4940',DARK_JOINT)
        # Unequal sidelights either side of a broad centre panel.
        edges=[x-1.406,x-.893,x+.868,x+1.406]
        for u,v in zip(edges,edges[1:]):
            glazed(s,d,g,(u+v)*.5,.153,.301,v-u,2.704,1,(.556,2.153),IRON,
                   CLEAR if i<2 else DARK,.054)
        strip(s,x,.062,.203,2.872,.075,.308,'615450',ALLOY)
        strip(d,x,-.113,.188,2.894,.045,.042,'4a403b',ALLOY)
        room(s,d,x,aperture,i)
    entrance(s,d,g,2.477)
    # This end has a secondary service leaf with an opaque dark frame.
    steel_door(s,d,27.09,-.043,FLOOR,1.148,2.262,'373332')
    signs(s,d)


def lane_side(s,d,g,L):
    windows=[L*.22,L*.706]
    holes=[(x-.645,x+.645,1.057,2.477) for x in windows]
    wall(s,L,CROWN,BRICK,DARK_JOINT,holes,z0=.164)
    for x in windows:
        recess(s,x,1.057,1.29,1.42,0,.285,'836d54',DARK_JOINT)
        glazed(s,d,g,x,.156,1.09,1.216,1.35,1,(),IRON,FROST,.069)
        indoor(s,x,.257,.905,1.46,1.886,1.73,'5a544d','736960','877b71')
        strip(d,x,.046,1.031,1.408,.047,.315,'635953',ALLOY)
    for j in (0,1):
        # The old street view still shows this short run and two boxes.
        x=.527+j*6.414
        s.tube((x,-.164,.14),(x,-.164,3.02),.052,'dfad38',ENAMEL,9)
        for z in (.55,1.671,2.888):strip(d,x,-.093,z,.081,.057,.209,'947541',ALLOY)
    s.tube((.527,-.164,3.02),(6.941,-.164,3.02),.051,'e1ac32',ENAMEL,10)
    for j in range(3):
        strip(d,1.347+j*.38,-.076,2.412,.277,.353,.177,'d0c8b9',ALLOY)
    strip(d,L-.78,-.026,2.993,.411,.304,.032,'e2dfd7',ENAMEL)
    letters(d,'25',L-.78,-.052,3.057,.246,.167,'414453','afaeaa',.012)


def retrofit(b,p,uv,col,norm,offsets,starts,tri,base,kit):
    """Use the same deck elevation as the base mesh and landing map."""
    s,d,g=[kit['Form']() for _ in range(3)]
    s.storefront=g
    assert len(b['outline'])==6
    footing(s,b,.183,COFFEE)
    flat(s,b,DECK,'7a7775')
    for i in range(6):
        L=frame(s,d,g,b,i)
        if i==0:front(s,d,g,L)
        elif i==5:lane_side(s,d,g,L)
        else:
            wall(s,L,CROWN,BRICK,DARK_JOINT,z0=.164)
            if i==4:
                steel_door(s,d,L*.77,-.045,FLOOR,1.121,2.2,'56493e')
                lamp(s,d,L*.77,2.814)
                for x in (1.462,8.975,L-1.24):
                    strip(d,x,-.047,.182,.114,4.575,.102,'615c58',ALLOY)
                    for j in (.48,1.89,3.4):strip(d,x,-.069,j,.139,.034,.123,'474543',ALLOY)
        # Step the pale courses on a shallow dark base and fold a galvanised
        # drip over the top. Thin inner upstand gives the roof its shadow.
        strip(s,L*.5,-.013,.172,L,.083,.034,COFFEE,DARK_JOINT)
        strip(s,L*.5,.138,DECK,L,.213,.272,'736352',6)
        coping(s,d,L,CROWN,CAP,lip=.084)
    frame(s,d,g,b,0)
    for x,y in ((20.278,12.41),(8.05,15.78)):exhaust(s,d,x,y,DECK,.441,.101)
    return s,d
