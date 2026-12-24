"""Frunze 51 к4 windshield-fluid vending machine. Loaded by tools/bake.py.
Local front is -Y. Anchor on the tank centre. The canopy clears head level.
"""
WASHER_POSE = (60.94, -5.72, -2.603)
WASHER_TOP = 2.49
WASHER_HULL = ((-.423,-.427),(-.255,-.716),(.188,-.756),(.268,-.911),(.590,-.987),
               (.421,-.438),(.421,.445),(-.423,.445))

def washer_kiosk():
    f=Form()
    black,edge,metal,ink,ivory='1b2023','47494a','adb4b7','24292e','fffdf2'
    gold,shade,ochre='f6af0c','e39909','ac670a'
    # Use the existing OFL typeface to print flat decals without a texture slot.
    cache={}
    existing=set(bpy.data.fonts)
    font=bpy.data.fonts.load(str(ROOT/'Unity/Frunze/Assets/Frunze/Fonts/ManropeBold.ttf'),check_existing=True)
    def text(s,x,y,z,w,h,c=ivory):
        if s not in cache:
            curve=bpy.data.curves.new('Washer decal','FONT')
            curve.font=font
            curve.body=s
            curve.resolution_u=2
            ob=bpy.data.objects.new('Washer decal',curve)
            try:
                me=ob.to_mesh()
                xy=[(v.co.x,v.co.y) for v in me.vertices]
                a,b=map(min,zip(*xy))
                u,v=map(max,zip(*xy))
                pts=[((i-a)/(u-a)-.5,(j-b)/(v-b)) for i,j in xy]
                cache[s]=[[pts[k] for k in p.vertices] for p in me.polygons if p.normal.z>.99 and p.area>1e-8]
            finally:
                ob.to_mesh_clear()
                bpy.data.objects.remove(ob)
                bpy.data.curves.remove(curve)
        for tri in cache[s]:
            f.face([(x+a*w,y,z+b*h) for a,b in tri],c)
    try:
        f.frame(0,-.420)
        text('G',-.191,-.558,2.273,.124,.166,'ffc324')
        text('artex',.060,-.558,2.298,.343,.116)
        text('-20%',-.077,-.038,1.676,.163,.058,'c4cdbd')
        for title,x,z,w in [('МОНЕТЫ',-.116,.946,.090),('КУПЮРЫ',-.052,.735,.089),('СДАЧА',.002,.523,.102)]:
            text(title,x,-.275,z,w,.017)
        for index in [0,-1,1]:
            f.frame(.413*index,-.420,index*pi*.5)
            if index:
                text('gartex',.483*index,-.004,.905,.464,.145)
                # Plain white water drop, no external mark.
                X=.483*index
                pts=[(X+.167*cos(i*pi/10),-.004,1.322+.174*sin(i*pi/10)) for i in range(8,23)]
                f.face(pts+[(X,-.004,1.758)],ivory)
            for i,c in enumerate('СТЕКЛООМЫВАЙКА'):
                text(c,.081*index if index else -.333,-.004,1.836-i*.110,.087 if c=='Ы' else .073,.072)
    finally:
        for added in set(bpy.data.fonts)-existing:bpy.data.fonts.remove(added)

    # Tank, rolled seams, service hatch, concrete bearer and weathered skirting.
    f.frame(0,-.420)
    f.box(0,.420,-.124,.812,.833,.181,'514f47',5)
    f.box(0,.420,.049,.826,.840,2.153,gold,13)
    f.box(0,.420,2.197,.831,.845,.022,'ba7f13',19)
    f.box(0,.420,2.219,.813,.822,.014,'bf9237',19)
    for s in [-1,1]:
        f.box(.409*s,.419,.055,.011,.835,.024,ochre,19)
        f.box(.403*s,.001,.046,.009,.006,2.147,shade,19)
        f.box(.411*s,.167,.059,.007,.007,2.131,shade,19)
        f.box(.411*s,.834,.059,.007,.009,2.135,ochre,19)
    f.box(0,.841,.076,.651,.008,1.97,ochre,19)
    f.box(0,.846,.084,.641,.006,1.952,shade,13)
    for z in [.39,1.68]:f.box(-.326,.850,z,.023,.019,.074,'7f7771',19)
    f.box(.288,.853,1.017,.041,.017,.084,edge,19)
    for i in range(6):f.box(0,.851,1.779+i*.031,.247,.009,.012,'885620',19)
    # Shallow projecting canopy with ribbed black cladding, opal soffit and gussets.
    f.box(0,-.196,2.214,.993,.710,.259,'353538',19)
    f.box(0,-.195,2.473,1.016,.733,.017,'59564e',19)
    f.box(0,-.544,2.214,1.001,.019,.032,'2a2826')
    f.box(0,-.276,2.207,.821,.468,.014,'cbc6b6')
    for u in [-.247,0,.247]:f.box(u,-.244,2.197,.018,.573,.017,edge,13)
    for v in [-.509,-.076]:f.box(0,v,2.183,.886,.022,.033,edge,13)
    f.box(0,-.139,2.183,.30,.059,.029,'c7bda0',16)
    for s in [-1,1]:
        f.box(s*.493,-.196,2.219,.017,.710,.251,'3e3f40',19)
        f.box(s*.415,-.009,2.009,.027,.026,.212,edge,19)
        f.tube((s*.417,-.014,2.018),(s*.420,-.501,2.203),.015,edge,13,6)
        for x in [.414,.420]:
            pts=[(s*x,0,2.015),(s*x,-.491,2.21),(s*x,0,2.21)]
            f.face(pts[::-1] if (s>0)==(x>.416) else pts,'515252',19)
    for i in range(-23,24,1):
        if abs(i)>11:f.panel(i*.020,-.553,2.251,.002,.209,'404043')
    def disc(x,y,z,r,c,d=.013):
        f.tube((x,y,z),(x,y-d,z),r,c,13,10,caps=True)
    disc(-.266,.001,2.028,.024,ochre)
    disc(-.266,-.012,2.028,.018,black)
    # Information display. Keep marks anonymous and omit scannable content.
    f.box(0,-.012,1.393,.495,.034,.426,'ae770c',19)
    f.box(0,-.022,1.397,.478,.023,.409,'595d61',13)
    f.panel(0,-.035,1.448,.384,.305,'293439',13)
    f.panel(0,-.036,1.458,.367,.081,'3a6854')
    for z,w in [(1.646,.154),(1.623,.166),(1.599,.119),(1.581,.152)]:
        f.panel(-.15+w*.5,-.037,z,w,.005,'929c94')
    f.panel(.101,-.036,1.586,.097,.133,'d5d4c6')
    f.panel(.101,-.037,1.613,.075,.092,'62635e',19)
    for i in range(3):f.panel(.101,-.038,1.627+i*.020,.062,.006,'92988f')
    # Projecting payment terminal and the inclined sheet-steel keypad.
    f.box(0,-.129,-.109,.493,.264,.173,'484a4a',5)
    f.box(0,-.129,.059,.502,.268,.999,gold,13)
    for x in (-.251,.251):
        pts=[(x,-.263,1.058),(x,0,1.058),(x,0,1.38)]
        f.face(pts if x>0 else pts[::-1],shade,13)
        f.box(x,-.109,.778,.004,.177,.221,ochre,19)
        f.box(x*1.005,-.109,.784,.006,.170,.209,shade,13)
    def slope(x,z,t=.0):return x,-.263+.263*(z-1.058)/.322-t,z
    def strip(x,z,w,h,c,t,m=0):
        f.face([slope(x+a*w,z+b*h,t) for a,b in [(-.5,0),(.5,0),(.5,1),(-.5,1)]],c,m)
    strip(0,1.058,.502,.322,'54575b',.002,19)
    strip(0,1.066,.485,.309,'72797f',.004,13)
    strip(0,1.264,.458,.101,'d9dacb',.007)
    for i in range(3):
        z=1.274+.03*i
        strip(-.105,z,.213,.023,'facc34',.009)
        strip(-.112,z+.006,.168+.009*i,.007,edge,.011)
        strip(.121,z+.006,.121,.006,metal,.011)
    for i in [.085,.172]:strip(i,1.284,.064,.069,edge,.013,19)
    strip(0,1.16,.166,.088,edge,.008)
    strip(0,1.198,.099,.042,'1e282a',.01)
    for i in range(-2,3):
        f.tube(slope(i*.031,1.178,.008),slope(i*.031,1.183,.017),.008,ivory,13,7,caps=True)
    f.tube(slope(-.164,1.165,.004),slope(-.164,1.17,.016),.051,ivory,0,12,caps=True)
    strip(-.164,1.155,.069,.019,'364353',.024)
    f.tube(slope(-.199,1.197,.027),slope(-.129,1.135,.027),.004,'ad5341',0,5)
    # Steel cash door, coin bezel, contactless reader and lower return flap.
    f.box(0,-.264,.076,.414,.005,.816,ochre,19)
    f.box(0,-.267,.078,.404,.004,.802,'edad13',13)
    f.box(0,-.272,.896,.416,.016,.009,'ad7419',13)
    for x,z,w,h in [(.002,.947,.089,.077),(.118,.754,.107,.096),(.002,.438,.119,.123)]:
        f.box(x,-.273,z-h/2,w,.012,h,'4a5054',13)
        f.box(x,-.281,z-h*.365,w*.767,.008,h*.732,'697076',19)
    f.panel(-.014,-.287,.923,.010,.047,black)
    f.panel(.015,-.287,.923,.010,.047,black)
    f.box(.118,-.291,.759,.112,.019,.021,black)
    f.box(.002,-.293,.461,.095,.036,.015,'444342',13)
    f.panel(.002,-.286,.394,.078,.05,ink)
    f.box(.145,-.286,.817,.093,.046,.101,'27292b',13)
    f.box(.145,-.315,.821,.086,.014,.086,'364148',13)
    f.panel(.145,-.324,.897,.028,.005,'72af83',16)
    disc(.190,-.261,.962,.010,edge)
    disc(.111,-.267,.397,.009,ochre,.009)
    for x,z,w in [(-.119,.929,.104),(-.052,.719,.107),(.003,.507,.114)]:
        f.panel(x,-.273,z,w,.048,ink)
        if z>.7:f.face([(x+w/2,-.273,z),(x+w/2+.029,-.273,z+.024),(x+w/2,-.273,z+.048)],ink)
    for x,z,h,w in [(-.169,.079,.023,.009),(.128,.081,.049,.004),(-.083,.106,.012,.005),(-.029,.082,.026,.003),(.159,.168,.017,.005)]:
        f.panel(x,-.270,z,w,h,'bd812c',19)
    # Right-hand nozzle with recessed holster, guard and metal quick coupling.
    f.box(.289,-.139,1.031,.071,.277,.069,'805116',19)
    f.box(.293,-.118,1.102,.079,.151,.127,'4d5358',13)
    f.tube((.293,-.12,1.201),(.293,-.224,1.191),.043,'55575a',13,8,.041,True)
    f.tube((.293,-.218,1.192),(.306,-.251,1.139),.044,black,13,10,.031,True)
    f.tube((.306,-.251,1.148),(.316,-.323,.993),.026,'191e20',0,9,.023,True)
    f.tube((.310,-.202,1.142),(.317,-.274,1.018),.009,metal,13,6)
    f.tube((.301,-.173,1.125),(.317,-.245,.999),.011,'292d2d',13,7)
    f.tube((.317,-.245,.999),(.316,-.323,1.021),.011,'292d2d',13,7)
    f.tube((.316,-.323,.999),(.318,-.343,.951),.022,metal,13,8,.016,True)
    disc(.308,.007,2.096,.028,'b7750d',.039)
    # Continuous mitred tube keeps the loose loop closed at every joint.
    def bend(a,b,c,d,n):
        return [a*(1-t)**3+b*3*t*(1-t)**2+c*3*(1-t)*t*t+d*t**3 for t in [j/n for j in range(1,n+1)]]
    def sweep(points,r,c):
        for j,q in enumerate(points):
            tangent=(points[min(j+1,len(points)-1)]-points[max(j-1,0)]).normalized()
            if not j:axis=Vector((1,0,0))
            axis=(axis-tangent.dot(axis)*tangent).normalized()
            side=tangent.cross(axis)
            now=[tuple(q+r*(cos(i*pi/4)*axis+sin(i*pi/4)*side)) for i in range(8)]
            if j:
                for i in range(8):f.face([last[i-1],last[i],now[i],now[i-1]],c)
            last=now
    entry=Vector((.308,-.025,2.096))
    neck=Vector((.319,-.161,2.013))
    sweep([entry]+bend(entry,Vector((.308,-.150,2.120)),Vector((.315,-.153,2.077)),neck,6),.018,'de9d24')
    loop=[Vector((.319,-.160,2.020))]
    for a,b,c,n in [((.331,-.221,1.28),(.552,-.534,.734),(.560,-.539,.301),9),
                    ((.569,-.545,-.011),(.281,-.475,.005),(.286,-.458,.272),11),
                    ((.291,-.443,.478),(.346,-.426,.823),(.317,-.341,.957),6)]:
        loop.extend(bend(loop[-1],Vector(a),Vector(b),Vector(c),n))
    sweep(loop,.013,'191b1c')
    f.frame()
    return f
