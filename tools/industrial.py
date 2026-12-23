"""Bondarny Lane tyre workshop and service-street details.
Mapped frame and east elevation triangulated from the two 2025 vistas in SOURCES.md.
"""
def workshop(b):
 f=Form()
 pts=b['outline']
 p,q=pts[3],pts[0]
 a=atan2(q[1]-p[1],q[0]-p[0]);L=math.dist(p,q);d=math.dist(pts[2],p)
 steel='6c756c';silver='a7aaa1'
 # Long shop face east-northeast, short windowless end southeast.
 f.frame(*p,a)
 f.box(L*.5,d*.5,0,L,d,3.42,'a8a99f',19,15)
 f.box(L*.5,d*.5,.04,L+.04,d+.04,.47,'656760',5,15)
 for j in range(32):
  u=.203+j*.612
  f.box(u,d,.09,.031,.065,3.29,'94968e',19,15)
  f.box(u,0,.528,.024,.061,2.93,'888e87',19,15)
 for x in [3.23,8.81,14.14]:
  f.box(x,-.062,.09,3.83,.104,3.085,'5b6261',19,31)
  f.panel(x,-.119,.114,3.61,2.961,'9fa1a0',19)
  for j in range(12):f.box(x,-.126,.192+j*.24,3.6,.052,.027,'6a7171',0,27)
  for u in [-1.311,-.439,.439,1.311]:
   f.panel(x+u,-.154,2.03,.774,.391,'3e4a58',14)
  f.box(x,-.155,.134,3.66,.048,.092,'3d4345')
 f.box(17.78,-.071,.094,1.24,.16,2.22,'434648',7)
 f.panel(17.78,-.157,.14,1.089,2.09,'3c5372',19)
 f.panel(17.78,-.17,1.07,.85,.916,'465e73',14)
 f.box(18.18,-.199,1,.168,.082,.046,silver)
 f.panel(17.744,-.04,2.402,1,.45,white,11,23)
 # Curved blue steel roof, short raised ridge, ribbed light grey end.
 for j in range(21):
  v=j/21;u=(j+1)/21
  y0=(d+.94)*v-.47;y1=(d+.94)*u-.47
  z0=3.37+1.365*sin(v*pi)**.68;z1=3.37+1.365*sin(u*pi)**.68
  f.face([(-.39,y0,z0),(L+.33,y0,z0),(L+.33,y1,z1),(-.39,y1,z1)],'375c9d',13)
  for x in (0,L):
   f.face([(x,y0,3.35),(x,y1,3.35),(x,y1,z1),(x,y0,z0)],'c2c1b7',19,[(y0,3.35),(y1,3.35),(y1,z1),(y0,z0)])
  for x in [-.39,L+.33]:f.tube((x,y0,z0),(x,y1,z1),.059,'45597d',13,5)
  for x in np.arange(.5,L,.87):
   f.face([(x,y0,z0+.016),(x+.033,y0,z0+.016),(x+.033,y1,z1+.016),(x,y1,z1+.016)],'315083',13)
 f.box(L*.5,-.42,3.27,L+.76,.15,.163,'4f6393',13)
 f.box(L*.5,d+.42,3.27,L+.76,.15,.163,'4f6393',13)
 f.box(L*.501,-.539,2.92,7.68,.186,.931,'723130',19)
 f.panel(L*.501,-.65,2.968,7.59,.826,white,11,5)
 for x in (0,L):
  f.tube((x,-.287,.196),(x,-.287,3.365),.084,silver,13,8)
 f.frame(*pts[2],atan2(p[1]-pts[2][1],p[0]-pts[2][0]))
 for x in (.66,3.06,4.36,6.15,6.58,6.99,7.4,7.81):
  f.panel(x,-.036,2.54,.328,.48,'5e6770',14)
 for x in [3.41,4.53]:
  f.panel(x,-.034,.1,1.059,2.223,'757c72',19)
 f.box(3.96,-.46,2.39,2.53,.965,.094,steel,7)
 f.panel(4.16,-.055,3.19,1.34,.347,'5b6061')
 for j in range(5):f.box(4.16,-.074,3.19+j*.069,1.34,.082,.03,'a29c8a')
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

