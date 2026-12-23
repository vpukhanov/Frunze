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
 f=Form()
 if kind=='Bus':
  f.box(0,0,.31,10.74,2.45,2.68,'ecc52f',13)
  f.box(0,0,2.96,10.45,2.36,.11,'d9d7c9')
  f.box(-.4,0,3.02,4.3,1.88,.25,'dbd9cd')
  for s in [-1,1]:
   for j in range(10):
    x=-4.73+1.055*j
    f.box(x,1.235*s,1.26,1.015,.06,1.44,'25323e',14)
    f.box(x,s*1.276,2.38,1.01,.04,.049,'242523')
   for x in [-3.19,3.16]:
    wheel(f,x,s*1.246,.493)
    f.box(x,s*1.245,.81,.36,.048,.14,'ec9b39')
   f.box(0,1.235*s,.436,10.45,.06,.12,'4a5051')
   f.box(5.1,s*1.37,2.04,.32,.38,.17,coal)
   f.box(5.215,s*.89,.54,.4,.44,.18,'ecdcb2',16)
  for x in [-.72,.02,4.04,4.79]:
   f.box(x,-1.261,.37,.7,.08,2.29,coal)
   f.box(x,-1.31,.47,.56,.036,2.07,'435662',14)
  f.frame(0,0,pi/2)
  f.panel(0,-5.384,.966,2.34,1.91,'2e3f4d',14)
  f.panel(0,-5.397,2.52,1.9,.31,white,11,11)
  f.panel(0,-5.386,.465,.52,.12,white,11,30)
  f.panel(0,5.384,1.3,2.22,1.39,'24333f',14,reverse=True)
  for k in [-.91,.91]:f.box(k,5.39,.52,.21,.09,.47,'b33221')
  return f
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
 return f


def street(k):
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
  f.tube((0,0,.04),(0,0,h),.062,steel,0,7)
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
 elif 'stop' in k:
  bench(f,.16)
  for x in [-2.55,2.55]:
   for y in [-.816,.847]:f.box(x,y,.06,.114,.101,2.67,'353e48')
   for z in [.24,1.24,2.49]:f.box(x,0,z,.113,1.716,.072,coal)
  for x in [-1.23,.07,1.39]:f.box(x,.85,.08,.078,.082,2.64,coal)
  for z in [.21,2.53]:f.box(0,.85,z,5.17,.087,.078,coal)
  f.box(0,0,2.6,5.54,2.26,.268,'f6c827')
  f.frame(0,0,pi*.5)
  f.panel(0,-2.778,2.615,1.98,.222,white,11,36 if k=='Dyadkovo stop' else 37)
  f.panel(0,2.778,2.615,1.98,.222,white,11,36 if k=='Dyadkovo stop' else 37,True)
  f.frame()
  f.panel(1.56,-1.135,2.633,1.91,.203,white,11,36 if k=='Dyadkovo stop' else 37)
  f.box(-1.904,.783,.352,1.11,.093,2.049,'e5c351')
  f.panel(-1.9,.732,1.95,1.01,.289,white,11,46)
  f.panel(-1.9,.732,.68,.819,1.176,'fbf6df')
  f.frame(0,0,pi*.5)
  f.box(0,-2.556,.38,1.48,.057,2.05,'303c44')
  f.panel(0,-2.596,.42,1.39,1.94,'e9bea1',5)
  f.panel(0,-2.604,1.86,1.39,.5,white,11,44)
  f.panel(0,-2.606,1.52,1.41,.38,white,11,45)
  for j in range(7):
   h=[.6,.84,.46,.79,.97,.86,.57][j]
   x=-.61+j*.203
   f.panel(x,-2.61,.429,.192,h,['234b53','245255','446157'][j%3])
   for a in range(int(h/.14)):
    f.panel(x,-2.615,.47+a*.139,.08,.059,'edbd7a')
  f.frame()
  for i in range(14):f.panel(-1.925,.727,.811+i*.069,.7,.021,'798289')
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
 for i in range(7):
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
  if k.startswith('Garage') or k in ('Wagon','Crossover','Compact','Saloon','Courier','SUV','City','Estate','Liftback','Fence','Park fence','Rail','Hoard','Cross rail','Manhole','Drain','Yard railing','Lane sheet','Blue works fence'):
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
