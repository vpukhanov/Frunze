"""Reusable Blender mesh prototypes. Local +X is forward for traffic."""
def wheel(f,x,y,r):
 sign=1 if y>0 else -1
 z=r+.012
 def disk(r,d0,d1,c,n=14):
  f.tube((x,y+sign*d0,z),(x,y+sign*d1,z),r,c,0,n,caps=True)
 disk(r,-.21,-.015,'222427',18)
 disk(r*.943,-.02,.002,'2b2c2e',18)
 disk(r*.64,0,.014,'9c9c98',12)
 disk(r*.5,.014,.02,'464a50',12)
 disk(r*.2,.022,.026,'b8b8b7',7)
 for k in range(7):
  a=k*2*pi/7+.1
  p=(x,y+sign*.023,z)
  q=(x+cos(a)*r*.53,y+sign*.023,z+sin(a)*r*.53)
  f.tube(p,q,r*.069,'babab8',0,4)
def vehicle(kind):
 if kind in ('SUV','City','Estate','Liftback'):return profile_car(kind)
 if kind=='Bus':
  import runpy
  return runpy.run_path(str(ROOT/'tools/city_bus.py'))['street_shell'](Form)
 return motor(kind)
def bench(f,y=0):
 for i in [-.83,.83]:
  for y0 in [-.22,.22]:f.box(i,y+y0,.04,.072,.068,.47,coal)
  f.box(i,y+.226,.49,.066,.064,.5,coal)
 for a in range(5):f.box(0,y+a*.115-.23,.474,2,.103,.068,'9e6332',19)
 for a in range(3):f.box(0,y+.23,.614+a*.14,2,.06,.119,'a86936',19)
def zinc_hoarding():
 """Bent galvanized sheets and exposed clips at the Leskova works."""
 f=Form()
 # The horizontal courses are pressed into the sheet. Altering the
 # normal at each fold keeps the shallow shadows at oblique angles.
 for x in [-1.508,1.508]:f.box(x,-.041,-.09,.051,.071,2.115,'818583',19,31)
 for z in [.344,1.217,1.855]:f.box(0,-.037,z,3.04,.047,.063,'595756',19,31)
 start=.052; pitch=.1035
 for i in range(19):
  hue='aeb7bd' if i>1 else '888f8d'
  for a,b,c,d,key in ((0,0,.38,0,hue),(.38,0,.52,.02,'d0d7da'),
                      (.52,.02,.866,.02,hue),(.866,.02,1,0,'909697')):
   z=start+pitch*(i+a);Z=start+pitch*(i+c)
   f.face([(1.527,b,z),(-1.527,b,z),(-1.527,d,Z),(1.527,d,Z)],key,7,
          [(3.054,z),(0,z),(0,Z),(3.054,Z)])
 for z in (.052,2.015):f.box(0,.006,z,3.056,.041,.023,'a0a69f',19)
 # Slightly overlapping lap joint and washer heads at the sheet ends.
 for x in [-1.49,0,1.49]:
  f.box(x,.024,.048,.017,.01,1.985,'969da0')
  for z in [.319,.912,1.849]:
   f.tube((x,.022,z),(x,.039,z),.015,'515558',19,5,caps=True)
 return f


def permit_panel():
 """Two supplementary plates on the observed parking sign."""
 f=Form()
 for z in (1.602,2.003):
  f.box(0,0,z,.739,.077,.377,'c3c6c2',19)
  f.panel(0,-.041,z+.011,.716,.35,'30373b')
  f.panel(0,-.044,z+.028,.684,.315,'e9e9e2')
 def stroke(points,r=.013):
  for a,b in zip(points,points[1:]):
   f.tube((a[0],-.058,a[1]),(b[0],-.058,b[1]),r,'273037',0,6,caps=True)
 stroke([(-.21,1.713),(-.21,1.782),(-.134,1.803),(-.096,1.859),(.058,1.859),
         (.119,1.806),(.217,1.782),(.217,1.713),(-.21,1.713)])
 for x in [-.128,.128]:
  f.tube((x,-.053,1.699),(x,-.069,1.699),.043,'273037',0,12,caps=True)
  f.tube((x,-.068,1.699),(x,-.074,1.699),.02,'d7d7d5',0,10,caps=True)
 f.tube((-.046,-.047,2.288),(-.046,-.074,2.288),.03,'273037',0,12,caps=True)
 stroke([(-.046,2.251),(-.029,2.147),(.076,2.147),(.113,2.079),(.151,2.098)])
 stroke([(-.038,2.213),(.031,2.213)])
 stroke([(-.041+.093*cos(.75*pi+i*.126*pi),2.149+.093*sin(.75*pi+i*.126*pi)) for i in range(10)],.012)
 return f


def lane_object(key):
 """Powder-coated yard rail, folded green sheet and a distribution post."""
 f=Form()
 if key=='Line post':
  f.box(0,0,-.28,.208,.241,7.854,'aaa69b',5)
  f.box(0,0,-.17,.269,.331,2.085,'93897e',5)
  for z in (1.33,1.77,5.349,6.32,7.01):
   f.box(0,0,z,.288 if z<2 else .247,.365 if z<2 else .28,.054,'515557',19)
  for z in (6.45,7.14):
   f.box(0,0,z-.131,.114,.755,.067,'57585b',19)
   for t in (-.272,.272):
    f.tube((0,t,z-.12),(0,t,z+.093),.051,'3e403c',19,8,caps=True)
    for h in (-.075,-.016,.061):f.tube((0,t,z+h),(0,t,z+h+.02),.076,'543f2d',19,8)
  for x in (-.108,.108):
   f.box(x,0,2.1,.009,.162,.187,'dedbd0',19)
   f.box(x*1.067,0,2.129,.007,.126,.046,'343b3f',19)
  return f
 if key=='Yard railing':
  for x in (-1.501,1.501):
   f.box(x,0,-.109,.063,.081,1.983,'22292e',19)
   f.box(x,0,1.86,.085,.099,.044,'535558',19)
  for h in (.205,1.696):
   f.box(0,0,h,3.059,.064,.051,'363b40',19)
  for j in range(1,19):
   f.box(-1.5+3*j/19,0,.122,.027,.034,1.68,'2e3435',19)
  return f
 for x in (-1.507,1.507):
  f.box(x,.043,-.149,.072,.081,2.029,'494e48',19)
 for z in (.43,1.602):
  f.box(0,.048,z,3.05,.044,.071,'45463e',19)
 blue=key=='Blue works fence'
 colors=('365985','51749b','3c6190','28476f') if blue else ('246156','397872','317063','234e4c')
 # C18 box profile with folded edge capping. Draw both sides.
 for j in range(22):
  for a,b,y,v,t in [(0,.525,0,0,colors[0]),(.525,.676,0,-.024,colors[1]),
                    (.676,.878,-.024,-.024,colors[2]),(.878,1,-.024,0,colors[3])]:
   x,X=[-1.528+3.056*(j+u)/22 for u in (a,b)]
   f.face([(x,y,.041),(X,v,.041),(X,v,1.937),(x,y,1.937)],t,7,[(x,0),(X,0),(X,1.9),(x,1.9)])
 for h in (1.919,.032):f.box(0,-.011,h,3.057,.046,.022,colors[2],19)
 if blue:
  # Low coil visible against the sky above the Frunze run. End phases
  # coincide on successive panels, including short sections near corners.
  def coil(i):
   t=i/40
   return -1.525+3.05*t,-.027+.138*cos(t*10*pi),2.064+.147*sin(t*10*pi)
  for i in range(40):
   f.tube(coil(i),coil(i+1),.009,'8a8984',19,4)
  f.tube((-1.51,.024,1.9),(-1.51,-.115,2.176),.021,'696763',19,5)
  f.tube((-1.527,-.004,2.008),(1.527,-.004,2.008),.009,'807d76',19,4)
  for x in (-1.486,0,1.486):
   for h in (.469,1.657):f.tube((x,-.027,h),(x,-.038,h),.012,'b6b2ab',19,5,caps=True)
 return f


def works_object(key):
 """Individual temporary stores, precast loads, rusted shuttering and weeds."""
 f=Form()
 r=random.Random(889+len(key))
 if key=='Works store':
  # Base hue stays close to neutral. The placement tint varies the oxide paint.
  f.box(0,0,-.086,6.032,2.408,.283,'585752',19)
  f.box(0,0,.177,5.929,2.347,2.215,'554e48',19)
  for x in (-2.963,2.963):
   for y in (-1.186,1.186):
    f.box(x,y,.085,.149,.148,2.396,'75635b',19)
    for z in (.039,2.336):
     f.box(x,y,z,.202,.204,.171,'564d48',19)
  for k in range(2):
   f.frame(a=k*pi)
   for z in (.187,2.249):f.box(0,-1.199,z,5.869,.078,.128,'8d7665',19)
   for j in range(23):
    x=-2.897+j*.252
    hue=col('b7aa9a',r.uniform(.879,1.09))
    for u,v,l,m,colr in ((0,.343,0,0,'827872'),(.343,.489,0,-.052,'928886'),
                         (.489,.875,-.052,-.052,hue),(.875,1,-.052,0,'c3b5ab')):
     x0,x1=x+.252*u,x+.252*v
     y0,y1=-1.182+l,-1.182+m
     f.face([(x0,y0,.31),(x1,y1,.31),(x1,y1,2.262),(x0,y0,2.262)],colr,19,
            [(x0,0),(x1,0),(x1,1.952),(x0,1.952)])
    # Rain streaks below the top rail and mud staining along the sill.
    if r.random()<.4:
     f.panel(x+.157,-1.237,.315,.075,r.uniform(.12,.529),'7d6e63',19)
    if r.random()<.38:
     h=r.uniform(.193,.839)
     f.panel(x+.187,-1.237,2.253-h,.031,h,'958172',19)
  f.frame(a=pi*.5)
  for sign in (-1,1):
   x=sign*.567
   f.box(x,-2.991,.267,1.105,.121,2.041,'8f8076',19)
   for j in range(4):
    f.box(x,-3.06,.429+j*.467,.936,.055,.279,'9c9086',19)
   for z in (.355,.987,1.641,2.087):
    f.box(1.12*sign,-3.056,z,.213,.098,.115,'645e52',19)
   for u in (x-.346,x+.346):
    f.tube((u,-3.129,.257),(u,-3.129,2.329),.024,'b8afa4',19,6)
    for z in (.345,1.84):f.box(u,-3.129,z,.078,.066,.078,'746d60',19)
    f.box(u+sign*.135,-3.15,1.0,.293,.054,.046,'888175',19)
  f.box(0,3.006,.23,2.34,.066,2.142,'978475',19)
  for j in range(10):
   f.box(-1.035+.23*j,3.055,.344,.106,.044,1.959,'aa998c',19)
  f.frame()
  f.box(0,0,2.36,5.939,2.389,.105,'b79d83',19)
  for i in range(21):
   f.box((i-10)*.271,0,2.462,.138,2.255,.052,col('c5ac92',r.uniform(.84,1.08)),19,31)
 elif key=='Stacked shutters':
  for x in (-1.253,1.253):f.box(x,0,-.121,.18,2.185,.324,'938673',9)
  for i in range(6):
   f.frame(r.uniform(-.02,.05),r.uniform(-.026,.048),r.uniform(-.034,.041))
   base=.2+i*.157
   f.box(0,0,base,3.48,2.148,.062,col('b8afa0',r.uniform(.7,1.13)),19)
   for y in (-1.024,1.024):
    f.box(0,y,base+.056,3.482,.068,.092,'aba69e',19)
   for j in range(7):
    f.box(-1.683+j*.555,0,base+.056,.069,2,.092,'cac3b6',19)
  f.frame()
  for x in (-1.351,1.351):
   f.box(x,0,1.134,.059,2.304,.015,'473c34',19)
   for s in (-1,1):f.box(x,s*1.131,.2,.059,.037,.94,'473c34',19)
 elif key=='Stacked slabs':
  for x in (-1.011,1.011):f.box(x,0,-.11,.326,1.256,.304,'756550',9)
  for i in range(4):
   f.frame(r.uniform(-.018,.058),r.uniform(-.027,.034),r.uniform(-.033,.044))
   z=.19+i*.205
   f.box(0,0,z,2.962,1.301,.175,col('c0bcb3',r.uniform(.891,1.041)),5)
   for x in (-1.0,1.0):
    if i<3:f.box(x,0,z+.174,.098,1.287,.04,'6c5d4e',9)
   # Hollow-core ends remain distinct at walking height.
   for side in (-1,1):
    for j in range(6):
     y=(j-2.5)*.205
     f.tube((side*1.477,y,z+.087),(side*1.488,y,z+.087),.065,'484842',5,8,caps=True)
   if i==3:
    for x in (-1.1,1.1):
     for y in (-.479,.479):
      for sign in (-1,1):f.tube((x+sign*.047,y,z+.172),(x,y,z+.214),.0078,'6e503d',19,5)
 else:
  # Shared low instanced clusters. Individual bent stalks give a coherent
  # profile against the steel even when the grass cards fade at a distance.
  bloom=key=='Rosebay'
  for j in range(5 if bloom else 9):
   theta=r.uniform(-pi,pi);c,s=cos(theta),sin(theta)
   length=r.uniform(.06,.75)
   base=Vector((length*c,length*s,-.046))
   lean=Vector((c,s,0))
   cross=Vector((-s,c,0))
   up=Vector((0,0,1))
   h=r.uniform(.54,1.12) if bloom else r.uniform(.47,.917)
   top=base+up*h+lean*r.uniform(.073,.318)
   hue=col('7a8741' if bloom else 'a1a35c',r.uniform(.855,1.14))
   f.tube(base,top,.011,hue,0,3,.004)
   for m in range(6 if bloom else 5):
    middle=base.lerp(top,.14+m*.106)
    out=lean*math.cos(m*2.38)+cross*math.sin(m*2.38)
    if bloom:
     half=out.cross(up)*(.033-.002*m)
     p=middle+out*(.125+.015*m)+up*.083
     f.face([middle,p-half,p+out*.089-up*.033,p+half],hue)
     f.face([middle,p+half,p+out*.089-up*.033,p-half],col(hue,.84))
    else:
     half=out.cross(up)*.013
     p=middle+out*.174+up*.145
     f.face([middle-half,middle+half,p+half*.58,p-half*.58],hue)
     f.face([p-half*.58,p+half*.58,p+out*.118-up*.053],col(hue,1.141))
   if bloom and j%2:
    for idx in range(5):
     q=top-up*(idx*.024)
     c=col('d190a2',r.uniform(.899,1.17))
     f.tube(q,q+up*.023,.017+.003*idx,c,0,4,.011+.003*idx,caps=True)
 return f


def bus_shelter(name):
 # Street is local -Y. Keep the U barrier, bench solid and roof cap in layout.py.
 f=Form()
 frame='343c45'
 lip='20262d'
 # Drip edges, folded yellow fascia and a four-panel soffit with recessed lights.
 f.box(0,0,2.538,5.54,2.26,.052,frame,19,47)
 f.box(0,0,2.59,5.54,2.26,.247,'f7ce32',13,14)
 f.panel(0,-1.13,2.59,5.54,.247,'f7ce32')
 f.panel(1.68,-1.134,2.607,1.45 if name=='Dyadkovo stop' else 1.63,.208,white,11,36 if name=='Dyadkovo stop' else 37)
 f.box(0,0,2.837,5.54,2.26,.004,'81898a',7,31)
 for y in (-1.115,1.115):f.box(0,y,2.841,5.54,.03,.009,'a1a6a0',7,31)
 for x in (-1.36,0,1.36):
  f.box(x,0,2.532,.016,2.2,.006,lip,0,47)
  f.box(x,0,2.841,.021,2.2,.009,'a1a6a0',7,31)
 for i in range(4):
  x=(i-1.5)*1.36
  f.box(x,0,2.522,.108,1.51,.016,lip,0,47)
  f.box(x,0,2.516,.064,1.401,.006,'d7d6c6',16,47)

 # Two pale corner housings seen on the Frunze installation.
 for x in (-2.48,2.48):
  f.tube((x,-.8,2.509),(x,-.8,2.538),.068,'b8beba',19,8)
  f.tube((x,-.8,2.446),(x,-.8,2.509),.035,'e6e4dc',13,8,.067,True)
  f.tube((x,-.8,2.436),(x,-.8,2.446),.022,'232c32',14,8,.029,True)

 # Four equal rear bays, one clear end. The street kit uses opaque materials.
 # Reflective edge strips in the steel channels leave the sightlines open.
 def bay(x,width):
  f.box(x,0,.217,width,.078,.069,frame,19,53)
  f.box(x,0,2.454,width,.084,.084,lip,19,37)
  for z in (.286,2.435):f.box(x,0,z,width,.014,.019,'86a5a6',14,5)
  for sign in (-1,1):
   u=x+sign*(width*.5-.014)
   f.box(u,0,.286,.028,.039,2.168,lip,13,15)
   f.box(u-sign*.019,0,.296,.010,.012,2.145,'84a4a8',14,5)
  f.box(x-width*.5+.067,0,2.373,.062,.013,.062,'d9dbd0',13)
 for x in (-2.6,-1.30,0,1.30,2.6):
  for y in ((.8,-.8) if abs(x)>2 else (.8,)):
   f.box(x,y,-.035,.076,.076,2.573,frame,19,15)
   f.box(x,y,-.035,.082,.082,.164,'505960',7,31)
   f.box(x,y,2.482,.082,.082,.056,lip,13,47)
 f.frame(0,.8)
 for i in range(4):bay((i-1.5)*1.30,1.224)
 f.frame(2.6,0,pi*.5)
 bay(0,1.524)

 # Left information case with a small map of the playable service. Both
 # faces are north-up. Gold dots identify the current pair of shelters.
 f.frame(-2.6,0,pi*.5)
 f.box(0,0,.182,1.524,.074,2.356,'bcc0bd',19)
 f.box(0,0,.454,1.29,.082,1.931,lip,13)
 for z in (.463,2.343):f.box(0,0,z,1.276,.114,.032,lip,13)
 for x in (-.624,.624):f.box(x,0,.495,.031,.114,1.848,lip,13)
 for s in (-1,1):
  f.panel(0,s*.043,.495,1.215,1.851,'edbf48',19,reverse=s>0)
  f.panel(0,s*.045,1.979,.949,.181,white,11,46,s>0)
  f.panel(0,s*.045,.674,1.046,1.224,'edead9',0,reverse=s>0)
  # Crop survey centre-lines to the card and extrude their width at 1:425.
  def line(points,y,w,c):
   for (x,z),(u,v) in zip(points,points[1:]):
    dx,dz=u-x,v-z
    d=hypot(dx,dz)
    if d<.01:continue
    lo,hi=0.,1.
    for a,b,p,t in ((-133,277,x,dx),(-186,311,z,dz)):
     if abs(t)<.0001:
      if not a<=p<=b:hi=0
      continue
     i,j=(a-p)/t,(b-p)/t
     lo,hi=max(lo,min(i,j)),min(hi,max(i,j))
    if (hi-lo)*d<.3:continue
    f.face([(-s*(x+dx*q-72+h*dz/d)/425,s*y,(z+dz*q-62.5-h*dx/d)/425+1.286)
            for q,h in ((lo,w),(hi,w),(hi,-w),(lo,-w))],c)
  for width,p,*_ in world['roads']:
   if width>=4.75:line(p,.047,max(1.9,width*.42),'c1c8bb')
  for p in world['routes']:line(p,.049,3.7,'2a6263')
  for label,key in ((36,'Dyadkovo stop'),(37,'Leskova stop')):
   for x,z,*_ in world['props'][key]:
    if not (-130<x<274 and -184<z<309):continue
    for r,y,color in ((.03,.051,'244051'),(.018,.053,'f7ce32' if key==name else 'fcf8e8')):
     f.face([(-s*((x-72)/425+r*cos(j*pi/6)),s*y,(z-62.5)/425+1.286+r*sin(j*pi/6)) for j in range(12)],color)
   u,v=(-.138,.975) if label==36 else (.194,1.639)
   f.panel(-s*u,s*.055,v,.529,.103,white,11,label,s>0)
  for z in (.57,2.187):f.box(.66,s*.041,z,.038,.018,.096,'9fa29c',7)
 f.frame()
 # Low backless timber seat. Leave space in front for the waiting pedestrian.
 for x in (-1.44,-.48,.48,1.44):
  f.box(x,.188,-.034,.093,.101,.473,frame,19,15)
  f.box(x,.188,.439,.08,.309,.051,lip,13)
  f.box(x,.188,-.034,.12,.154,.157,'505960',7,31)
  for y in (.084,.292):f.tube((x,y,.538),(x,y,.542),.01,'777973',7,6,caps=True)
 for j,c in enumerate(('b87943','c38e56','ad723f')):
  y=.084+j*.104
  f.box(0,y,.49,3.448,.095,.05,c,19)
  f.panel(0,y-.049,.53,3.448,.008,'d79b5d')
 return f

def shelter_led(name):
 # Overlay on the original shelter transform. The dark band hides the printed
 # front name. Seven-row letters keep the station legible without a new atlas.
 f=Form()
 label='ДЯДЬКОВСКАЯ' if name=='Dyadkovo LED' else 'УЛИЦА ЛЕСКОВА'
 glyphs={
  'А':(14,17,17,31,17,17,17), 'В':(30,17,17,30,17,17,30),
  'Д':(14,10,10,10,10,31,17), 'Е':(31,16,16,30,16,16,31),
  'И':(17,17,19,21,25,17,17), 'К':(17,18,20,24,20,18,17),
  'Л':(15,9,9,9,9,9,17),       'О':(14,17,17,17,17,17,14),
  'С':(14,17,16,16,16,17,14), 'У':(17,17,17,15,1,17,14),
  'Ц':(18,18,18,18,18,31,1),  'Ь':(16,16,16,30,17,17,30),
  'Я':(15,17,17,15,5,9,17),   ' ':()}
 f.box(0,-1.159,2.578,5.45,.061,.26,'21262b',19)
 f.panel(0,-1.192,2.598,5.376,.22,'181c22',13)
 for x in (-2.14,2.14):
  for j in range(4):f.panel(x,-1.196,2.606+.052*j,1.057,.044,'e7b844',16)
 for j,ch in enumerate(label):
  for row,bits in enumerate(glyphs[ch]):
   for i in range(5):
    if bits&(16>>i):
     x=((j-(len(label)-1)*.5)*6+i-2)*.032
     f.panel(x,-1.198,2.77-.024*row,.026,.02,'e5ebdf',16)

 # Information console in the right rear bay. The two dark recesses can carry
 # live readouts. Display text faces the kerb (-Y) at y=.744 in these axes.
 f.box(1.5,.801,1.922,1.19,.102,.611,'666f74',7)
 f.panel(1.5,.749,1.948,1.137,.561,'232a32',13)
 f.panel(1.5,.747,1.961,1.108,.338,'111920',13)
 f.panel(1.272,.747,2.348,.651,.143,white,11,36 if name=='Dyadkovo LED' else 37)
 f.panel(1.834,.747,2.348,.438,.143,'151b20',13)
 for x in (.918,2.082):
  for z in (1.943,2.512):f.panel(x,.747,z,.011,.011,'25292a',7)
 return f

def street(k):
 if k=='Bondarny gate':
  import runpy
  return runpy.run_path(str(ROOT/'tools/bondarny.py'))['slide_gate'](Form)
 if k in ('Blue entrance gate','Screened bin','Nursery rail'):
  from pathlib import Path
  from runpy import run_path
  courts=run_path(str(Path(__file__).resolve().parent/'school_courts.py'))
  return courts['street_mesh'](k,Form)
 if k in ('Dyadkovo LED','Leskova LED'):return shelter_led(k)
 if k in ('Dyadkovo stop','Leskova stop'):return bus_shelter(k)
 if k in ('Works store','Stacked slabs','Stacked shutters','Rosebay','Bent grass'):return works_object(k)
 if k in ('Yard railing','Line post','Lane sheet','Blue works fence'):return lane_object(k)
 if k=='Dunayka footbridge':return river_bridge()
 if k=='River culvert':return river_culvert()
 if k.startswith('Dunayka plants '):return river_plants(int(k.split()[-1]))
 if k=='Park fence':return park_fence()
 if k=='Hoard':return zinc_hoarding()
 if k=='Permit panel':return permit_panel()
 f=Form()
 if k.startswith('Garage'):
  depth,_,variant=k[6:].partition('_')
  return garage_bay(int(depth)*.1,int(variant or 0))
 elif k=='Co-op gate':return steel_gate()
 elif k=='Timber pole':return timber_light()
 elif k=='Washer kiosk':return washer_kiosk()
 elif k=='Collection point':return recycle()
 elif k=='Mast':return mast()
 elif k.startswith('Billboard'):return board(int(k[-1]))
 elif k in ('Cross rail','Rail','Fence'):
  h={'Fence':1.93,'Rail':1.02,'Cross rail':.95}[k]
  c={'Fence':'41584e','Rail':'41474b','Cross rail':'d6d9d3'}[k]
  for x in [-1.511,1.511]:f.box(x,0,0,.039,.072,h+.155,c,0,31)
  for z in [.23,h+.048]:f.box(0,0,z,3.066,.041,.056,c,0,51)
  if k=='Cross rail':
   for x in [-1,0,1]:
    for s in [-1,1]:f.tube((x-s*.488,0,.28),(x+s*.488,0,1.006),.022,c,0,4)
  else:
   for j in range(1,16):
    x=-1.526+j*3.05/16
    f.box(x,0,.182,.019,.027,h-.039,c,0,15)
 elif k in ['Twin light','Lamp','Lot light']:
  h=10.3 if k!='Lamp' else 6.7
  f.tube((0,0,.05),(0,0,h),.143,'888984',5,9,.081)
  f.tube((0,0,0),(0,0,1.4),.183,'666a67',5,9,.155)
  for s in ([1] if k=='Lamp' else [1,-1]):
   d=3.85 if k=='Twin light' else 1.35
   f.tube((0,0,h-.56),(d*s,0,h+.47),.046,steel,0,6)
   f.box(d*s,0,h+.44,.86,.37,.151,coal)
   f.box(d*s,0,h+.4,.73,.31,.052,'dfdfcb')
 elif k in ['Parking','Crossing','Stop sign','Signal','Flag']:
  h={'Signal':4.9,'Flag':8.7}.get(k,3.16)
  # The face is thinner than the pole. End the pole at the lower bracket
  # so its tip never crosses the parking, crossing or stop pictogram.
  top=h if k in ('Signal','Flag') else h-(.925 if k=='Crossing' else .75)
  f.tube((0,0,-.045),(0,0,top),.062,steel,0,7)
  if k=='Signal':
   f.box(0,0,2.83,.47,.367,1.414,'252829')
   for j,c in enumerate(['55312d','554333','43d396']):
    z=4.013-j*.456
    f.tube((0,-.176,z),(0,-.25,z),.166,c,0 if j<2 else 16,12,caps=True)
    f.box(0,-.285,z+.172,.385,.254,.045,coal)
  elif k=='Flag':
   f.box(.846,0,h-3.69,1.664,.05,3.66,'354baf')
   f.panel(.846,-.033,h-2.25,1.63,.59,white,11,1)
  else:
   w=.925 if k=='Crossing' else .75
   f.box(0,0,h-w,w,.065,w,steel)
   for v in [-1,1]:f.panel(0,.038*v,h-w,w,w,white,11,{'Crossing':8,'Stop sign':9,'Parking':10}[k],v>0)
 elif k=='Manhole':
  f.tube((0,0,-.02),(0,0,.013),.411,'464743',5,20,caps=True)
  f.tube((0,0,.013),(0,0,.023),.379,'625c53',19,20,caps=True)
  for j in range(-4,5):
   f.box(0,j*.07,.023,2*sqrt(.34**2-(j*.07)**2),.025,.01,'494a45')
 elif k=='Drain':
  f.box(0,0,-.03,.7,.38,.04,'41413f')
  for j in range(-5,6):f.box(j*.055,0,.01,.03,.32,.015,'7c7771')
 elif k=='Bench':bench(f)
 elif k=='Bin':
  f.tube((0,0,.14),(0,0,.784),.224,'3c4446',0,10,.25,True)
  f.tube((0,0,.787),(0,0,.797),.202,'19191a',0,10,caps=True)
  for x in [-.26,.26]:f.box(x,0,.046,.052,.074,.6,steel)
 elif k=='Dumpster':
  f.box(0,0,.23,1.4,.95,1.17,'4a6255',5);f.box(0,0,1.4,1.54,1.07,.1,coal)
 elif k=='Climbing frame':
  for x in [-1,1]:
   for y in [-1,1]:f.tube((x,y,.05),(x,y,2.82),.065,'da7c33')
  f.box(0,0,1.23,2.17,2.17,.15,'467a85')
  f.box(0,0,2.69,2.3,2.3,.16,'e4ab4a')
  for j in range(5):f.box(1,0,.28+j*.227,.081,2,.096,'b15033')
  f.face([(-1,-.56,1.37),(-1,.56,1.37),(-3.85,.56,.17),(-3.85,-.56,.17)],'df943a')
  for y in [-.56,.56]:f.tube((-1,y,1.48),(-3.85,y,.235),.105,'c36228')
 elif k=='Swings':
  for x in [-2,2]:
   for y in [-1,1]:f.tube((x,y,.04),(x,0,2.85),.067,'b85636')
  f.tube((-2.2,0,2.8),(2.2,0,2.8),.091,'467482')
  for x in [-1,1]:
   for s in [-1,1]:f.tube((x+.33*s,0,2.81),(x+.33*s,0,.61),.013,coal)
   f.box(x,0,.535,.724,.39,.102,'e6a133')
 elif k=='Cypress':
  f.tube((0,0,-.09),(0,0,1.73),.04,'725844',8,5,.018)
  for j in range(7):
   z=.37+j*.249
   r=.485*(1-j*.108)
   f.tube((0,0,z-.129),(0,0,z+.52),r*.89,'36552f',0,7,r*.15)
   for q in range(7):
    t=q*.898+j*.637
    x,y=r*cos(t)*.8,r*sin(t)*.8
    def p(dx,dz):return (x-sin(t)*dx,y+cos(t)*dx,z+dz)
    f.face([p(-r*.84,-.264),p(r*.84,-.264),p(r*.424,.42),p(-r*.424,.42)],col('dde7ad',.64+j*.052),10,atlas(0,2,2))
 elif k=='Parasol':
  f.tube((0,0,.08),(0,0,2.91),.038,coal,0,10)
  f.box(0,0,.118,.69,.69,.065,'787673',5)
  for j in range(4):
   a=j*pi/2;w=1.905
   f.frame(0,0,a)
   f.face([(-w,-w,2.364),(w,-w,2.364),(.0,.0,2.917)],'dec8ae')
   f.tube((-w,-w,2.344),(0,0,2.894),.015,coal,0,6)
   f.tube((0,-w,2.344),(0,0,2.894),.016,coal,0,6)
   f.panel(0,-w,2.205,2*w,.166,'ddc9b2')
   f.panel(0,-w-.005,2.209,1.56,.154,white,11,77)
  f.frame()
  for s in (-1,1):
   f.box(s*.83,0,.88,1.44,.78,.064,'996245',19)
   for d in [-1,1]:
    for z in [-1,1]:
     x=s*.83+d*.57
     f.box(x,z*.28,.12,.046,.054,.774,'353736')
     y=z*.68
     c='b74838' if z*d+s<2 else 'e0e2da'
     f.box(x,y,.531,.4,.43,.047,c)
     for a in [-.174,.174]:
      f.tube((x+a,y-z*.19,.12),(x+a,y-z*.16,.546),.014,c,0,5)
      f.tube((x+a,y+z*.19,.12),(x+a,y+z*.155,.546),.014,c,0,5)
      f.tube((x+a,y+z*.155,.54),(x+a,y+z*.25,.98),.021,c,0,6)
      f.tube((x+a,y+z*.169,.65),(x-a,y+z*.225,.928),.013,c,0,5)
     f.tube((x-.18,y+z*.247,.974),(x+.18,y+z*.247,.974),.028,c,0,7)
 elif k=='Trolley return':
  for s in [-1,1]:
   for v in [-1,1]:f.box(2*s,.94*v,0,.084,.084,2.15,'244788')
   f.box(0,s*.94,.85,4,.1,.13,steel)
  f.box(0,0,2.14,4.25,2.1,.17,'294a8f')
  for j in range(7):
   f.box(j*.31-1.2,0,.48,.61,.495,.49,steel)
   f.box(j*.31-1.2,0,1,.09,.62,.054,'e1b132')
 return f

def tree(variant,low=False):
 f=Form()
 rng.seed(3805+variant)
 if variant==7:
  # Scots pine at Leskova 23A. A tall straight leader, a visible interval of
  # bare bark above the guard and an open crown that fits beside the roof.
  up=Vector((0,0,1))
  def trunk(h):
   return Vector((.04*sin(.82*h),-.024*sin(.66*h),h))
  def tuft(a,b,cross,radius,fac):
   # Edge-on cards and the shorter terminal tufts leave holes in the crown.
   center=(a+b)*.5
   end=(b-a)*.796
   f.face([center-end-cross*radius,center-end+cross*radius,
           center+end+cross*radius*.737,center+end-cross*radius*.737],
          col('a7abd9',fac),10,atlas(1,2,2,.021))
  for j in range(8):
   z=1.25*j
   f.tube(trunk(z-.145 if not j else z),trunk(z+1.25),.139-.015*j,
          '79604f' if j<3 else '98684c',8,6 if low else 10,.124-.015*j)
  # The two long arms on the car side of the trunk stand out against the
  # school. Several stubs under the lowest living bough carry no needles.
  if not low:
   for j in range(10):
    z=2.013+j*.203
    a=j*2.4
    p=trunk(z)
    f.tube(p,p+Vector((cos(a),sin(a),uni(-.15,.68)))*uni(.17,.396),
           .031,'805c43',8,5,.014)
  tiers=[(3.51,2.083,3),(4.27,1.853,4),(5.152,2.223,4),
         (6.331,2.373,5),(7.086,1.692,4),(7.638,1.434,5),
         (8.309,1.18,5),(8.917,.779,4),(9.347,.482,3)]
  for j,(z,r,n) in enumerate(tiers):
   if low and j in (2,4,7):continue
   for i in range(n):
    a=2*pi*i/n+j*2.39997+uni(-.282,.282)
    along=Vector((cos(a),sin(a),0))
    cross=Vector((-sin(a),cos(a),0))
    origin=trunk(z+uni(-.148,.176))
    length=r*uni(.587,1.122)*(.943+.16*cos(a-.302))
    scoop=uni(.278,.642)
    elbow=origin+along*(length*.416)+cross*uni(-.184,.141)+up*uni(-.157,.198)
    tip=origin+along*length+up*scoop
    bright=uni(.924,1.37)
    width=(.388+.128*length)*(1.51 if low else 1)
    if not low:
     f.tube(origin,elbow,.044-.003*j,'866146',8,5,.023-.001*j)
     f.tube(elbow,tip,.023-.001*j,'74533b',8,4,.008)
     for sign in (-1,1):
      twig=tip.lerp(elbow,uni(.242,.661))+cross*sign*length*uni(.139,.294)+up*uni(.008,.298)
      f.tube(elbow,twig,.016,'917655',8,4,.006)
      tuft(elbow.lerp(twig,.39),twig,up*.75+cross*.43,width*.626,bright*.871)
      tuft(twig-cross*sign*.078,twig+up*uni(.15,.386)+along*.187,up*.52+cross*.86,width*.485,bright)
    base=elbow-along*.172 if low else elbow.lerp(tip,.254)
    tuft(base-up*.092,tip+up*.083,up+cross*.19,width*.618,bright*.829)
    tuft(base,tip+up*.168,cross,width,bright)
  return f
 if variant==6:
  # Spruces on the lawn at No. 53. Pitch the narrow sprays down from
  # each whorl, with a smaller rising tuft at the end of the bough.
  f.tube((0,0,-.16),(0,0,9.77),.171,'685849',8,5 if low else 8,.019)
  leaf_uv=atlas(3,2,2,.007)
  def spray(p,q,across,color):
   f.face([p-across,p+across,q+across*.73,q-across*.73],color,10,leaf_uv)
  tiers,count=(9,5) if low else (11,8)
  up=Vector((0,0,1))
  for k in range(tiers):
   t=k/(tiers-1)
   phase=k*2.396+uni(-.283,.283)
   z=1.73+7.34*t
   radius=(2.65*(1-t)**.803+.377)*(.893 if not k else 1.)
   for j in range(count):
    theta=phase+2*pi*j/count+uni(-.164,.164)
    along=Vector((cos(theta),sin(theta),0))
    across=Vector((-sin(theta),cos(theta),0))
    r=radius*uni(.891,1.104)
    start=up*(z+uni(-.129,.129))
    end=start+along*r+up*(.463-.391*r)
    w=(r*.383+.268)*(1.39 if low else 1.)
    tint=col('86acee',uni(.802,1.085)*(.843+.164*t))
    if not low:f.tube(start,start.lerp(end,.824),.032+.013*r,'73604c',8,4,.012)
    spray(start-along*.27+up*.146,end+along*.351+up*.168,across*w,tint)
    depth=max(.73,w*.894) if low else max(.521,w*.694)
    spray(start-along*.14,end+up*.063,up*depth,col(tint,.936))
    if low:
     spray(start-up*.521+along*.217,start.lerp(end,.875)+up*.697,across*(w*.857),col(tint,1.03))
    if not low:
     for s in (-1,1):
      mid=start.lerp(end,.514)+up*.065
      tip=end+across*(s*w*.64)+up*.429
      spray(mid,tip,(across*1.23+up*s)*(.329*w),col(tint,1.102))
  for j in range(3):
   a=2.093*j
   spray(up*8.46,up*10.023,Vector((cos(a),sin(a),0))*.453,'8db6f2')
  return f
 birch=variant==1
 diameter=[.163,.121,.177,.18,.12,.313][variant]
 wood=15 if birch else 8
 branch='e1dbce' if birch else '877366'
 width=[3.56,2.68,2.42,3.87,4.9,3.14][variant]
 bottom=[2.77,2.6,2.21,3.16,1.21,4.46][variant]
 def sprig(center,theta,lean,size,b):
  # Tangent plane for a spray of translucent leaves. Layered at varying pitch.
  cc=Vector(center)
  axis=Vector((cos(theta),sin(theta),0))
  up=Vector((-sin(theta)*sin(lean),cos(theta)*sin(lean),cos(lean)))
  a=axis*size*.54;g=up*size*.57
  f.face([cc-a-g,cc+a-g,cc+a+g,cc-a+g],col('fffaf3',b),10,atlas(variant%4,2,2,.006))
 prev=(0,0,-.12)
 k=uni(0,pi*2)
 if low:
  f.tube(prev,(0,0,6.55),diameter,branch,wood,5,.062)
  for j in range(6):
   a=j*pi/3.0
   sprig((.39*cos(a),.36*sin(a),5.37+j%2),a,.31*((j%3)-1),min(8.5,width*2.33),.84+j*.043)
  for j in range(3):sprig((0,0,8.14),j*1.21,0,4.74,1)
  return f
 if variant==5:
  # Pollarded median poplars. Short radial stubs carry a second green crown.
  f.tube(prev,(.1,.09,3.08),.347,branch,wood,10,.241)
  for j in range(6):
   a=j*2.3999+.13*k
   w=1.46+uni(-.47,.48);z=uni(4.15,5.37)
   p=(w*.86*cos(a),w*.86*sin(a),3.82)
   f.tube((.1,.09,2.83),p,.177,branch,wood,7,.115)
   for j2 in [-1,1]:
    b=a+j2*.439
    q=(w*1.22*cos(b),w*1.22*sin(b),z+.62)
    f.tube(p,q,.112,branch,wood,6,.085,True)
    for j3 in range(4):
     b+=j3*2.3
     u=Vector(q)+Vector((1.01*cos(b),1.03*sin(b),uni(.42,2.69)))
     f.tube(q,u,.034,'654a34',wood,4,.016)
     sprig(u,b,uni(-.89,.89),uni(3.22,4.16),uni(.78,1.12))
     sprig(u,b+1.58,uni(-.91,.91),3.24,uni(.85,1.14))
  return f
 for level in range(5):
  pos=(.14*(level+1)*cos(k+level*.33),.14*(level+1)*sin(k+level*.33),2+level*1.77)
  f.tube(prev,pos,diameter*(1.26-level*.23),branch,wood,9 if level<2 else 6,diameter*(1.013-level*.23))
  prev=pos
 for i in range(15):
  a=i*2.399+k
  t=i/15
  h=bottom+t*(8.33-bottom)+uni(-.36,.24)
  w=width*(.9+.17*sin(t*pi)-.56*t**3)*uni(.7,1.07)
  p0=Vector((.15*cos(k),.15*sin(k),h-.8))
  p1=Vector((w*.48*cos(a),w*.48*sin(a),h+.33))
  p2=Vector((w*.83*cos(a+.12),w*.83*sin(a+.12),h+uni(1.05,1.89)))
  f.tube(p0,p1,diameter*.48,branch,wood,5,.037)
  f.tube(p1,p2,.042,'655440',8,5,.015)
  for s in (-1,0,1):
   p3=p2+Vector((-.74*s*sin(a),.74*s*cos(a),uni(-.43,.62)))
   if s:f.tube(p1,p3,.028,'645843',8,4,.008)
   z=uni(2.15,3.2)*(.9 if birch else 1)
   if variant==4:z*=1.34
   lum=uni(.76,1.18)*(.8+.23*t)
   sprig(p3,a+s*.8,uni(-1.15,1.15),z,lum)
   sprig(p3*.82+p1*.18,a+s*.8+1.3,uni(-1,1),z*.94,lum)
   if birch and i%2==0:sprig(p3-Vector((0,0,1.16)),a+s+.6,.06,z*.89,lum*.95)
 return f
def library():
 assets={}
 for k in list(world['props'])+['Bus','Compact','Courier']:
  f=vehicle(k) if k in ('Saloon','Crossover','Wagon','Bus','Compact','Courier','SUV','City','Estate','Liftback') else street(k)
  if not f.faces:raise Exception('Missing geometry for '+k)
  assets[k]=f
 assets['Distant bay']=far_garage()
 assets['Distant car']=profile_car('Liftback',True)
 assets['Distant wagon']=profile_car('SUV',True)
 for i in range(8):
  assets['Tree'+str(i)]=tree(i)
  assets['Grove'+str(i)]=tree(i,True)
 for i in range(6):assets['Walker'+str(i)]=pedestrian(i)
 # Short spans of distribution cable along the road verges.
 if world['wires']:
  f=Form()
  for a,b,h in world['wires']:
   length=math.dist(a,b)
   def at(t):
    return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,h+elevation(*a)*(1-t)+elevation(*b)*t-.049*length*t*(1-t))
   for k in range(10):f.tube(at(k/10),at((k+1)/10),.022,'353939',0,5)
   f.tube((*a,elevation(*a)+h-.063),(*a,elevation(*a)+h+.063),.167,'373839',0,9)
  assets['Wires']=f
 return assets
def place(stage,coll,kit):
 # Separate linked instances share their prototype mesh data and stay editable.
 roadway=coll('04  Streets and transport')
 plants=coll('05  Planting')
 service=coll('06  Garage cooperative')
 def instance(k,p,c):
  x,y,a,s,shade=p
  z=0 if k=='Wires' else elevation(x,y)
  if k=='Dunayka footbridge':z+=.068
  if k.startswith('Dunayka plants '):z+=.01028
  ob=bpy.data.objects.new(k,kit[k].data);ob.location=(x,y,z);ob.rotation_euler[2]=a
  if k.startswith('Garage') or k in ('Wagon','Crossover','Compact','Saloon','Courier','SUV','City','Estate','Liftback','Fence','Bondarny gate','Park fence','Rail','Hoard','Cross rail','Manhole','Drain','Yard railing','Lane sheet','Blue works fence','Works store','Stacked slabs','Stacked shutters'):
   ob.rotation_euler[1]=-math.atan((elevation(x+cos(a),y+sin(a))-elevation(x-cos(a),y-sin(a)))*.5)
   ob.rotation_euler[0]=math.atan((elevation(x-sin(a),y+cos(a))-elevation(x+sin(a),y-cos(a)))*.5)
  ob.scale=(s,s,s) if isinstance(s,(float,int)) else s
  ob.color=tuple(v/255 for v in col(shade))+(1,)
  c.objects.link(ob)
 if 'Wires' in kit:instance('Wires',(0,0,0,1,white),roadway)
 for k,rows in world['props'].items():
  for p in rows:
   shade=p[-1]
   K=k
   instance(K,(*p[:-1],shade if K!='Courier' else 'edece9'),service if k.startswith('Garage') else roadway)
 for x,y,h,i,a in world['trees']:
  instance('Grove'+str(i),(x,y,a,h*.1,white),plants)
 terrain_objects(coll('07  Survey terrain'))
