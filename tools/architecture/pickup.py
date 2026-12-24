"""Ilyinsky Lane 25. See ../ilyinsky_references.md for the November 2026
shop photographs. Window divisions, the side windows and the stepped plan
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
PITCH, PIER = 3.674, 1.16
POSTS = [4.892 + i*PITCH for i in range(6)]
DISPLAY = [p + .5*PITCH for p in POSTS[:-1]]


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
        for a,b in ((.198,3.202),(3.33,6.537),(6.814,10.331)):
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
    letters(s,'OZON',1.52,-.315,3.094,2.124,.417,'fff8f6','af5091',.119)
    blades(d,2.915,-.29,3.287,.486,'d72d9e','OZON')
    letters(s,'wildberries',4.63,-.311,3.083,2.13,.414,'ee52bf','632648',.114)
    blades(d,6.25,-.29,3.289,.483,'c632a8','wb')
    strip(s,7.38,-.235,3.021,1.06,.536,.132,'eb3926',ENAMEL)
    letters(d,'Я',7.137,-.325,3.118,.268,.39,'fffbf5','f1baa7',.051)
    letters(d,'м',7.636,-.331,3.128,.62,.381,'ffcf29','f19317',.05,.163)
    letters(s,'Маркет',9.137,-.321,3.095,2.253,.408,'fcfffa','373435',.124,.068)
    # Door flags, separate conduits and the small high security light.
    for x,c,word in [(.923,'d8329e','OZON'),(3.425,'da2ba9','wb'),(3.979,'e83e28','Я')]:
        d.tube((x,-.042,1.581),(x,-.042,3.235),.013,'e9e5dc',ALLOY,6)
        blades(d,x,-.087,1.779,.428,c,word)
    strip(d,.61,-.043,3.677,.109,.164,.09,'bbb6a2',ALLOY)
    d.tube((.61,-.071,3.744),(.682,-.266,3.706),.063,'cec8bc',ALLOY,9,caps=True)
    d.tube((.682,-.266,3.706),(.695,-.29,3.699),.047,'202220',FRAME,9,caps=True)


def room(s,d,x,w,index):
    """Short interior views, with the visible partition and ladder in place."""
    depth=4.22 if index<=1 else 3.65
    indoor(s,x,.262,FLOOR,w+.16,3.372,depth,
           c='b1b6b5' if index<2 else '636362',side='858589',
           floor='a1978c' if index<2 else '726f69',ceiling='d2d1ce')
    for k in (1.05,2.44):
        strip(d,x,k,3.336,1.681,.053,.121,'a8acb4',ALLOY)
        strip(s,x,k,3.32,1.544,.022,.097,'eae8df' if index<2 else 'aaa9a8',LIGHT)
    if index==1:
        # A leaning ladder and paint tubs are visible in the second bay.
        for u in (.361,.797):
            d.tube((x+u,1.218,FLOOR),(x+u+.241,2.36,2.725),.023,'b3b1a8',ALLOY,7)
        for j in range(9):
            strip(d,x+.592+j*.027,1.307+j*.122,.391+j*.273,.469,.028,.059,'aaa79c',ALLOY)
        for u,v,c in ((.501,1.733,'beb7ac'),(.164,1.397,'9c9b8e')):
            d.tube((x+u,v,FLOOR),(x+u,v,.462),.128,c,ALLOY,10,.144,True)
            d.tube((x+u,v,.444),(x+u,v,.472),.149,'bbb299',ALLOY,10)
    if index:return
    # Low screen visible from the apron. The more distant service counter
    # and parcel storage are approximate and kept behind the partition.
    strip(s,x+.213,1.468,.188,1.576,1.758,.069,'858582',ROOM)
    strip(d,x+.213,1.478,1.941,1.587,.024,.098,'989790',ALLOY)
    strip(s,x,3.944,.192,2.316,2.494,.213,'706e6e',ROOM)
    for n in range(6):
        strip(d,x,3.811,.327+.425*n,2.323,.052,.481,'b3b2b2',ALLOY)
    rng=Random(25123)
    for row in range(5):
        u=x-1.08
        for j in range(8):
            width=rng.uniform(.19,.494)
            if u+width>x+1.08:break
            h=rng.uniform(.10,.324)
            z=.38+row*.425
            strip(d,u+width*.5,3.73,z,width-.019,h,.283,
                  rng.choice(['ae825d','cfaf7c','8e735b','b8b1b0','b89a6d']),ROOM)
            strip(d,u+width*.5,3.586,z+.029,.083,.051,.01,'e2e0cf',ROOM)
            u+=width
    strip(s,x+.107,2.65,.176,1.69,.894,.63,'c7c7c4',ROOM)
    strip(d,x+.107,2.645,1.063,1.747,.054,.708,'dddcdb',ROOM)
    strip(d,x+.107,2.327,.24,1.607,.679,.023,'a33283',ENAMEL)


def entrance(s,d,g,x):
    # The right leaf swings, the narrow left light and lower panes are fixed.
    w,h=1.622,2.34
    recess(s,x,FLOOR,w,h,0,.271,'62544a',DARK_JOINT)
    divide=x-.198
    for a,b in ((x-w*.5+.047,divide),(divide,x+w*.5-.047)):
        glazed(s,d,g,(a+b)*.5,.158,FLOOR+.056,b-a,h-.102,1,(.711,),IRON,CLEAR,.073)
    handle(d,divide+.152,.081,FLOOR+.828,.733)
    for j in (.271,1.201,2.133):
        d.tube((x+.738,.06,j),(x+.738,.06,j+.132),.018,'8e8d86',ALLOY,8)
    strip(d,x+.137,.057,1.377,.144,.163,.011,'d8cdcb',ENAMEL)
    strip(d,x+.137,.048,1.47,.128,.063,.012,'93479d',ENAMEL)
    strip(s,x,-.026,FLOOR-.032,w+.081,.039,.285,'8a8888',ALLOY)
    indoor(s,x,.258,FLOOR,w+.18,2.984,4.35,'cfcac0','ddd8d2','817977','bebdbd')
    strip(d,x+.184,3.48,.174,1.112,2.23,.08,'73726e',ROOM)
    strip(d,x+.184,3.423,.237,.924,2.13,.078,'979590',ROOM)
    strip(d,x,2.278,2.823,1.067,.044,.184,'ece7d9',LIGHT)


def shop_door(s,d,g,x,aperture):
    """Third bay. The central leaves extend to grade under a transom."""
    # There is no raised sill across this threshold. The two narrow
    # sidelights keep the lower joint visible in the other bays.
    head=2.343
    pane_top=2.881
    for sign in (-1,1):
        centre=x+sign*.991
        glazed(s,d,g,centre,.15,.286,.458,pane_top-.286,1,
               (.536,head-.286),IRON,DARK,.062)
        strip(s,centre,.066,.194,.467,.071,.303,'615450',ALLOY)
        u=x+sign*.764
        strip(s,u,.132,FLOOR,.088,head-FLOOR,.143,IRON,FRAME)
        for z in (.273,1.15,2.065):
            d.tube((u,.044,z),(u,.044,z+.116),.018,'98928a',ALLOY,8)
    glazed(s,d,g,x,.154,head,1.524,pane_top-head,1,(),IRON,DARK,.066)
    glazed(s,d,g,x,.111,FLOOR+.057,1.415,head-FLOOR-.105,2,(.602,),IRON,DARK,.093)
    strip(s,x,.089,head-.084,1.492,.101,.154,IRON,FRAME)
    strip(s,x,.031,FLOOR-.032,1.523,.046,.22,'898680',ALLOY)
    for sign in (-1,1):
        strip(d,x+.355*sign,.039,FLOOR+.05,.668,.079,.021,'50504d',ALLOY)
        handle(d,x+sign*.116,.038,1.021,.516)
    strip(d,x-.329,.022,head-.148,.311,.083,.096,'434344',ALLOY)
    room(s,d,x,aperture,2)


def front(s,d,g,L):
    aperture=PITCH-PIER
    holes=[(p-aperture*.5,p+aperture*.5,FLOOR if i==2 else .264,2.914)
           for i,p in enumerate(DISPLAY)]
    holes.append((2.181-.811,2.181+.811,FLOOR,FLOOR+2.34))
    wall(s,L,CROWN,BRICK,DARK_JOINT,holes,z0=.164)
    for p in POSTS:
        strip(s,p,-.046,.142,PIER,4.731,.124,COFFEE,DARK_JOINT)
        # A single contrasting stretcher course wraps the foot of each pier.
        for j in range(6):
            strip(d,p+(j-2.5)*PIER/6,-.113,.274,PIER/6-.012,.064,.014,'999681',6)
        strip(s,p,-.016,4.853,PIER+.082,.065,.347,'4e4c49',ALLOY)
    for i,x in enumerate(DISPLAY):
        sill=holes[i][2]
        recess(s,x,sill,aperture,2.914-sill,0,.27,'5a4940',DARK_JOINT)
        if i==2:
            shop_door(s,d,g,x,aperture)
            continue
        edges=[x-aperture*.5+.028,x-.762,x+.745,x+aperture*.5-.028]
        for u,v in zip(edges,edges[1:]):
            glazed(s,d,g,(u+v)*.5,.153,.3,v-u,2.581,1,(.522,2.043),IRON,
                   CLEAR if i<2 else DARK,.054)
        strip(s,x,.062,.203,aperture+.004,.075,.308,'615450',ALLOY)
        strip(d,x,-.113,.188,aperture+.026,.045,.042,'4a403b',ALLOY)
        room(s,d,x,aperture,i)
    entrance(s,d,g,2.181)
    steel_door(s,d,L-1.972,-.043,FLOOR,1.212,2.262,'413c39')
    signs(s,d)


def lane_side(s,d,g,L):
    # Use distance along the east wall, from the back of the shop.
    windows=[(4.593,1.669),(L-3.554,1.413)]
    holes=[(x-w*.5,x+w*.5,.975,2.56) for x,w in windows]
    wall(s,L,CROWN,BRICK,DARK_JOINT,holes,z0=.164)
    for x,w in windows:
        recess(s,x,.975,w,1.585,0,.285,'836d54',DARK_JOINT)
        glazed(s,d,g,x,.156,1.008,w-.074,1.518,1,(),IRON,FROST,.069)
        indoor(s,x,.257,.905,w+.193,1.886,1.73,'5a544d','736960','877b71')
        strip(d,x,.046,.947,w+.119,.047,.315,'635953',ALLOY)
        strip(d,x,-.148,.917,w+.127,.052,.073,'584f49',ALLOY)
    # Gas line and three boxes at the lane. Keep the uprights flush to
    # the wall, clear of the narrow path and both window openings.
    for x in (.904,10.079):
        s.tube((x,-.164,.14),(x,-.164,2.871),.047,'dfad38',ENAMEL,9)
        for z in (.55,1.671,2.808):
            strip(d,x,-.093,z,.081,.057,.209,'947541',ALLOY)
        d.tube((x,-.164,.205),(x,-.164,.473),.073,'47463c',ALLOY,9)
    s.tube((.904,-.164,2.871),(10.079,-.164,2.871),.047,'e1ac32',ENAMEL,10)
    for x in (1.485,2.041,2.618):
        strip(d,x,-.076,2.285,.298,.263,.173,'c9c6bb',ALLOY)
        strip(d,x,-.161,2.532,.329,.037,.097,'898478',ALLOY)
        d.tube((x,-.148,2.55),(x,-.148,2.833),.021,'aa894d',ALLOY,6)
    for x in (3.32,5.612,7.948):strip(d,x,-.093,2.812,.067,.121,.197,'887b65',ALLOY)
    strip(d,L-.78,-.026,2.993,.411,.304,.032,'e2dfd7',ENAMEL)
    letters(d,'25',L-.78,-.052,3.057,.246,.167,'414453','afaeaa',.012)


def retrofit(b,p,uv,col,norm,offsets,starts,tri,base,kit):
    """Use the same deck elevation as the base mesh and landing map."""
    return _build(b,kit['Form'])


def _build(b,Form):
    s,d,g=[Form() for _ in range(3)]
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


def browser_mesh(f,b):
    """Use identical piers, doorways and folded caps in the browser.
    Keep its compact palette and omit rooms hidden by the reflective glass.
    """
    s,d=_build(b,type(f))
    f.frame()
    finishes={FRAME:19,34:5,ENAMEL:13,ALLOY:19,LIGHT:16,DARK_JOINT:6}
    glass={CLEAR:'405056',DARK:'2b3438',FROST:'586362'}
    for part in (s,d,s.storefront):
        for face,colour,tag in zip(part.faces,part.colors,part.tags):
            if tag in (ROOM,46):continue
            k=14 if tag in glass else finishes.get(tag,tag)
            # Match bake.geometry on the two small vent caps. The roof
            # index filters by projected area, so the diagonals matter.
            pieces = ([face] if len(face)<=4 else
                      [(face[0],face[i],face[i+1]) for i in range(1,len(face)-1)])
            for piece in pieces:
                f.face([part.verts[i] for i in piece],glass.get(tag,colour),k,
                       [part.uv[i] for i in piece])
    return f
