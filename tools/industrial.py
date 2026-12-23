"""Bondarny Lane tyre workshop and service-street details.
Mapped frame and east elevation triangulated from the two 2025 vistas in SOURCES.md.
"""
def workshop(b):
 """51 к4. Same shell, post centres and door axes as architecture/shops.py."""
 f=Form()
 pts=b['outline']
 p,q=pts[3],pts[0]
 L=math.dist(p,q);D=math.dist(pts[0],pts[1])
 peak,low,wallh=4.385,2.996,3.197
 front,back,eave,header=-3.405,.763,2.962,2.693
 posts=(.064,5.963,9.409,15.174,L-.059)
 def side(i):
  u,v=pts[i],pts[(i+1)%4]
  f.frame(*u,atan2(v[1]-u[1],v[0]-u[0]))
  return math.dist(u,v)
 def arch(t):
  return front+(back-front)*(1-cos(t*pi*.5)),eave+(peak-eave)*sin(t*pi*.5)
 def hatch(x,z,w,h):
  f.box(x,-.037,z-.046,w+.103,.111,h+.093,'494e4c',19,27)
  f.panel(x,-.097,z,w,h,'586774',14)
  for t in (-1,1):f.panel(x+t*w/6,-.114,z,.041,h,'c5c5bc',19)
  for j in range(1,10):f.panel(x+w*(j/10-.5),-.133,z,.018,h,'343b3d')
  for v in (.19,.49,.82):f.panel(x,-.14,z+v*h,w,.017,'373c3d')
  f.box(x,-.077,z-.046,w+.158,.207,.034,'949997',19,27)
 def leaves(x,w,h,c1,c2=None):
  f.box(x,-.025,.081,w+.059,.086,h+.035,'393d3e',19,27)
  colours=[c1,c2] if c2 else [c1]
  for j,c in enumerate(colours):
   u=x+w*((j+.5)/len(colours)-.5)
   f.panel(u,-.077,.117,w/len(colours)-.039,h-.067,c,19)
   f.panel(u,-.089,.122,w/len(colours)-.057,.103,'666a69')
   for z in (.31,1.036,h-.121):
    f.box(u+(w*.5/len(colours)-.027)*(-1 if j==0 else 1),-.091,z,.045,.066,.104,'797b78',19,11)
  f.box(x+(-.084 if c2 else w*.312),-.117,1.082,.165,.077,.039,'b3b6ac',19,27)
 # Gables, longitudinal walls and the light roof sloping away from the street.
 for i in range(4):
  W=side(i)
  f.panel(W*.5,0,.019,W,.064,'63635f',5)
  if i==3:
   f.panel(2.7125,0,.081,5.425,wallh-.081,'b9bbb9',19)
   f.panel((W+5.425)*.5,0,.081,W-5.425,wallh-.081,'829eb0',19)
   continue
  f.panel(W*.5,0,.081,W,low-.056,'b4c0c1' if i==0 else 'a6aaa4',19)
  if i==1:
   for x in (1.418,6.61,14.25):
    f.panel(x,-.036,2.11,1.003,.516,'53585a')
    for j in range(5):f.panel(x,-.052,2.15+.099*j,1.003,.042,'858c8b')
   for x in (.202,W-.185):f.tube((x,-.14,.079),(x,-.14,low),.067,'768083',19,6)
   f.box(W*.5,-.159,low-.138,W+.335,.188,.148,'606e70',19,27)
   continue
  k=back if i==0 else W-back
  z0,z1=(peak-.055,low+.029) if i==0 else (low+.029,peak-.055)
  for a,t,z,Z in ((0,k,z0,peak),(k,W,peak,z1)):
   f.face([(a,0,low+.025),(t,0,low+.025),(t,0,Z),(a,0,z)],'b4c0c1' if i==0 else 'a6aaa4',19,
          [(a,low),(t,low),(t,Z),(a,z)])
  if i==2:
   for x in (1.608,4.832):hatch(x,2.118,1.374,.637)
   continue
  for i0 in range(1,16):f.panel(W/2,-.008,.094+.205*i0,W,.013,'97a3a5')
  leaves(1.027,.997,2.25,'aaada6')
  x=W*.586
  leaves(x,3.406,2.798,'828681','898e8a')
  f.panel(x-.491,-.052,3.002,1.779,.476,'966965',19)
  for a in (x-1.597,x-.099,x+.097,x+1.597):f.panel(a,-.112,.144,.044,2.665,'606764')
  # Blue arc end and the small faded АРГОН panel, drawn in the mesh.
  for j in range(1,14):
   u,z=arch(j/14);v,Z=arch((j+1)/14)
   if u>=0:break
   if v>0:Z=z+(Z-z)*(-u)/(v-u);v=0
   f.face([(u,-.105,eave-.01),(v,-.105,eave-.01),(v,-.105,Z-.041),(u,-.105,z-.041)],'397bbc',13,
          [(u,eave),(v,eave),(v,Z),(u,z)])
  strokes=(((0,0,2,6,4,0),(1,2,3,2)),((0,0,0,6,3,6,4,5,4,4,3,3,0,3),),
           ((0,0,0,6,4,6),),((0,1,0,5,1,6,3,6,4,5,4,1,3,0,1,0,0,1),),
           ((0,0,0,6),(4,0,4,6),(0,3,4,3)))
  for k,lines in enumerate(strokes):
   for line in lines:
    nodes=list(zip(line[::2],line[1::2]))
    for (u,v),(t,h) in zip(nodes,nodes[1:]):
     x=-2.238+.394*k+u*.071;z=3.192+v*.083
     X=x+(t-u)*.071;Z=z+(h-v)*.083
     scale=.029/math.hypot(Z-z,X-x)
     dx,dz=(Z-z)*scale,(x-X)*scale
     f.face([(x+dx,-.122,z+dz),(X+dx,-.122,Z+dz),(X-dx,-.122,Z-dz),(x-dx,-.122,z-dz)],'dbc373')
  for x in (-1.322,.492):f.box(x,.173,4.008,.056,.056,.746,'555758',19,15)
  f.box(-.39,.173,4.508,2.348,.132,.595,'383534',19)
  f.panel(-.39,.246,4.533,2.251,.546,'b8b09c',19,reverse=True)
 side(3)
 # One roller shutter. Low paired grilles and contrasting leaves to the right.
 for j in range(25):
  x=.109+j*.218
  z=3.024 if .785<x<4.544 else .089
  f.panel(x,-.012,z,.043,wallh-z,'9ca0a0')
 f.box(2.6635,-.031,.081,3.701,.104,2.944,'4a4847',19,27)
 f.panel(2.6635,-.094,.091,3.537,2.846,'b8b7af',19)
 for j in range(7):f.panel(2.6635,-.118,.091+j*.407,3.534,.024,'797d7a')
 for j in range(21):f.panel((5.425+L)*.5,-.007,.093+j*.143,L-5.425,.011,'688497')
 for x in (5.425,6.289,9.393,12.554,16.141,L-.065):f.box(x,-.022,.079,.067,.062,wallh-.079,'a7b8c2',19,11)
 hatch(11.248,.997,1.679,.932)
 hatch(17.233,1.013,1.516,.904)
 leaves(15.218,1.705,2.181,'b8b8ac','766355')
 f.panel(15.64,-.103,1.485,.277,.34,'dddacc')
 for x,r in ((11.366,.313),(12.004,.307),(13.175,.291)):
  def ring(i,R,y):return (x+R*cos(pi*i/8),y+.154*R*sin(pi*i/8),r+.011+R*sin(pi*i/8))
  for j in range(16):
   for R,y,Q,v,c in ((.59*r,-.257,r,-.257,'27292b'),(r,-.257,r,-.092,'2c3032'),
                     (r,-.092,.59*r,-.092,'292b2c'),(.59*r,-.092,.59*r,-.257,'151719')):
    f.face([ring(j,R,y),ring(j,Q,v),ring(j+1,Q,v),ring(j+1,R,y)],c)
 # Exact post and roof positions are shared with the detailed Unity overlay.
 for x in posts:
  f.tube((x,front+.128,-.382),(x,front+.128,header+.065),.063,'c4c4bc',19,8)
  f.tube((x,front+.128,-.087),(x,front+.128,.161),.067,'817462',19,8)
 f.box(L*.5,front+.142,header,L+.433,.114,.075,'afb5b3',19)
 f.box(L*.5,front+.019,eave-.059,L+.472,.061,.069,'325888',13)
 for k in range(28):f.box(.071+k*(L-.142)/27,front+.136,header+.064,.045,.074,eave-header-.061,'8f989b',19,15)
 for i in range(11):
  x=.065+(L-.124)*i/10
  f.box(x,(front+.14)*.5,header+.02,.065,.16-front,.082,'99a5a6',19)
  for j in range(1,5):
   a,z=arch(j/5);t,Z=arch((j+1)/5)
   f.tube((x,a,header+.088),(x,t,Z-.036),.018,'98a6a6',19,4)
 for j in range(14):
  y,z=arch(j/14);Y,Z=arch((j+1)/14)
  corners=[(-.217,y,z),(L+.208,y,z),(L+.208,Y,Z),(-.217,Y,Z)]
  f.face(corners,'316cbb',13)
  f.face([(x,u,v-.018) for x,u,v in corners[::-1]],'3b6795',13)
  for x in (-.217,L+.208):f.tube((x,y,z),(x,Y,Z),.034,'335788',13,5)
 f.panel(L*.5,back,wallh-.004,L,peak-wallh,'979f9e',19)
 f.face([(0,0,wallh),(0,back,wallh),(L,back,wallh),(L,0,wallh)],'77827f',19)
 roof=[(-.219,back,peak),(L+.209,back,peak),(L+.209,D+.237,low),(-.219,D+.237,low)]
 f.face(roof,'9eb1b6',7)
 for j,p in enumerate(roof):
  q=roof[j-1]
  f.face([(*q[:2],q[2]-.062),(*p[:2],p[2]-.062),p,q],'79888b',19)
 for j in range(28):
  x=-.114+j*(L+.228)/27
  f.face([(x,back,peak+.009),(x+.026,back,peak+.009),(x+.026,D+.237,low+.009),(x,D+.237,low+.009)],'bcc6c8',19)
 sx=(posts[2]+posts[3])*.5
 f.box(sx,front-.075,2.708,5.814,.147,.766,'a63433',19)
 f.panel(sx,front-.157,2.723,5.773,.743,white,11,5)
 for x in (sx-2.437,sx+.375,sx+2.229):
  f.tube((x,front-.113,3.458),(x+.126,front-.431,3.673),.018,'45494c',19,5)
  f.box(x+.127,front-.439,3.615,.139,.113,.072,'4f5659',19)
 return f

def recycle():
 f=Form()
 # Eight colour-coded collection cabinets and an open green screened bay.
 palette=['daab2b','d79516','8c62a5','88a737','babdb5','4183ad','ae3743','cd657c']
 for j,c in enumerate(palette):
  x=(j-3.5)*1.146
  f.box(x,0,.039,1.114,1.16,2.252,c,19,31)
  f.box(x,-.046,2.272,1.15,1.28,.105,col(c,.83),13)
  f.box(x,-.59,.145,1,.055,1.458,col(c,1.13),0,27)
  f.panel(x,-.624,.344,.85,.901,'cfcfc1')
  f.panel(x,-.632,1.044,.85,.202,col(c,.91))
  f.panel(x,-.624,1.394,.76,.159,'363c3a')
  f.box(x,-.69,1.547,.76,.212,.058,col(c,1.14))
  f.panel(x,-.596,1.783,.837,.23,'ebe7d4')
  for u in [-1,1]:f.box(x+u*.475,-.615,.355,.04,.041,.212,'75756b')
  f.box(x,-.60,.059,1.08,.053,.072,'484a46')
 for i in range(3):
  x=5.201+i*1.32
  f.box(x,0,.031,1.239,1.49,1.54,'4b665a',19)
  f.box(x,-.13,1.565,1.29,1.72,.149,'697965',19)
  for u in [-.55,.55]:f.box(x+u,-.77,.15,.056,.074,1.49,'596761')
 f.box(6.59,.786,.04,4.12,.056,2.324,'5d6c61',19)
 return f
def mast():
 f=Form()
 f.box(0,0,-.08,1.66,1.66,.65,'838177',5)
 f.tube((0,0,.56),(0,0,24.62),.335,'a6afb2',13,10,.137,True)
 for z in [2,9,17.32,20.01,23.08]:f.tube((0,0,z),(0,0,z+.074),.345,'727574',13,10)
 for b in range(3):
  f.frame(0,0,b*2*pi/3)
  for z in [17.18,19.01,21.09]:
   f.box(.467,0,z, .88,.047,.072,'747b80',13)
   f.box(.85,0,z-.25,.215,.439,1.6,'d7d7d5',13)
   f.box(.725,0,z-.094,.082,.323,.849,'808687',13)
  f.tube((.26,0,16.35),(.776,0,16.35),.397,'eeeeee',0,14,.33,True)
 return f
def board(variant):
 f=Form()
 f.tube((0,0,-.06),(0,0,4.19),.184,'7f8581',13,9)
 f.box(0,0,3.37,6.18,.194,3.155,'686b66',19)
 f.panel(0,-.115,3.45,6,3,white,11,96+variant)
 f.panel(0,.115,3.45,6,3,white,11,96+(variant+1)%4,True)
 for x in [-2.34,0,2.34]:
  f.box(x,0,6.55,.05,1.122,.052,'919292')
  for s in [-1,1]:f.box(x,s*.52,6.46,.392,.153,.098,'5f666a')
 return f

