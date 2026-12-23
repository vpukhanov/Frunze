"""Instanced steel garage bays for the Судостроитель lanes.

The reference photos, dates and approximations are in garage_references.md.
Local -Y faces the driveway. Width includes the drip edges. Layer 22 takes
the placement's paint tint, layer 7 keeps the colour of replacement sheets.
"""

def garage_bay(depth,style=0):
 """Build a single removable steel garage on the site's 3.39 metre pitch."""
 f=Form()
 k=int(style)%6
 half=depth*.5
 # Half-width of the shell, eave height, ridge height, gate width, gate top.
 w,e,h,g,t=(
  (1.638,2.239,2.627,2.771,2.162),
  (1.619,2.194,2.531,2.596,2.119),
  (1.635,2.353,2.649,2.882,2.254),
  (1.601,2.211,2.672,2.529,2.115),
  (1.626,2.358,2.598,2.826,2.270),
  (1.612,2.287,2.558,2.681,2.193))[k]
 oxide='824835'
 shadow='352f29'
 edge='4b403a'
 width=1.695
 offset=3.064*k
 # The bottom edge sinks into the terrain below the slope of the garage.
 f.box(0,0,-.368,2*w,depth,e+.359,'efe7df',22,15)
 f.box(0,0,-.352,2*w+.021,depth+.022,.461,'564c43',7,15)
 # Butt welds run the entire length of the exposed end garages.
 for s in [-1,1]:
  u=s*w
  x=s*(w+.007)
  v=-half*s;V=half*s
  f.face([(x,v,1.103),(x,V,1.103),(x,V,1.128),(x,v,1.128)],'b8a396',22,
         [(0,1.103),(depth,1.103),(depth,1.128),(0,1.128)])
  if k in (2,3,5):
   x=s*(w+.009)
   f.face([(x,-.019*s,.11),(x,.019*s,.11),(x,.019*s,e),(x,-.019*s,e)],'b4a499',22)
  # Solid front and back gables. The top edge runs up inside the roof.
  y=s*half
  f.face([(u,y,e-.009),(-u,y,e-.009),(0,y,h-.012)],'ebe4dc',22,
         [(u,e),(-u,e),(0,h)])
 # Give the steel front a folded return above the opening.
 f.panel(0,-half-.009,e-.064,2*w+.019,.05,'bcaea2',22)
 f.panel(0,half+.011,1.103,w*2,.024,'a69386',22,reverse=True)

 # Separate transverse sheets, as seen over the lower rows by the car park.
 # Joints form narrow folds. UV metres line up across the two slopes.
 a=-half-.119
 b=half+.065
 n=max(3,min(5 if k in (1,4) else 4,round(depth/(1.20 if k in [1,4] else 1.50))))
 def Z(x):return h-(h-e)*abs(x)/w
 def quad(x,X,y,Y,col,m=7,z=0):
  f.face([(x,y,Z(x)+z),(X,y,Z(X)+z),(X,Y,Z(X)+z),(x,Y,Z(x)+z)],col,m,
         [(y+offset,x),(y+offset,X),(Y+offset,X),(Y+offset,x)])
 # Several roofs were replaced independently of the gate paint.
 ink,finish=[
  ('f6e1cf',22),('975440',7),('ead9cd',22),
  ('aaa69b',7),('c5bfb4',22),('69544a',7)][k]
 for s in (-1,1):
  l,r=(0,width) if s>0 else (-width,0)
  for j in range(n):
   y=a+(b-a)*j/n
   Y=a+(b-a)*(j+1)/n
   sheet,layer=ink,finish
   if k==3 and j==1 and s<0:sheet='827365'
   if k==5 and j==n-1:sheet='9f5b47'
   if k==4 and j==0:sheet,layer='9e9587',7
   shade=1-.027*((11*j+s+2*k)%4)
   quad(l,r,y,Y,col(sheet,shade),layer)
   if j:
    quad(l,r,y-.016,y+.014,'685043' if k!=3 else '7f7971',7,.009)
  # Metal fascia, soffit and folded eaves close the visible overhang.
  for y,v,V in [(a,l,r),(b,r,l)]:
   f.face([(v,y,Z(v)-.049),(V,y,Z(V)-.049),(V,y,Z(V)),(v,y,Z(v))],edge,7,
          [(v,0),(V,0),(V,.049),(v,.049)])
  x=width*s
  y,Y=(a,b) if s==1 else (b,a)
  f.face([(x,y,Z(x)-.048),(x,Y,Z(x)-.048),(x,Y,Z(x)),(x,y,Z(x))],edge,7,
         [(y,0),(Y,0),(Y,.048),(y,.048)])
  f.face([(l,b,Z(l)-.045),(r,b,Z(r)-.045),(r,a,Z(r)-.045),(l,a,Z(l)-.045)],'433a34')
  # A slim ridge flashing parallel to the direction of entry.
  quad(.047*s if s<0 else 0,.047*s if s>0 else 0,a,b,col(ink,.84),finish,.017)

 # Small lifting eyes at two corners of some roof sheets. The side-on loops
 # are a feature of the movable sheds shown in photographs of the south row.
 if k in (1,2):
  for x,y in [(-1.43,a+.78),(1.43,b-.605)]:
   z=Z(x)-.003
   for j in range(4):
    def point(i,r):
     u=i*pi/4
     return (x,y+r*cos(u),z+r*sin(u))
    f.face([point(j,.089),point(j+1,.089),point(j+1,.064),point(j,.064)],'4e3a30',7)
 # A few sheds have short flues near the eave.
 if k==5:
  x=1.39;y=-.278*depth;z=Z(x)
  quad(x-.132,x+.132,y-.129,y+.129,'655649',7,.012)
  f.tube((x,y,z-.03),(x,y,z+.299),.059,'686057',7,6)
  for j in range(6):
   a0=j*pi/3;a1=(j+1)*pi/3
   f.face([(x+.098*cos(a0),y+.098*sin(a0),z+.296),
           (x+.098*cos(a1),y+.098*sin(a1),z+.296),(x,y,z+.362)],'87837b',7)

 # Outward opening doors. The surrounding steel frame is recessed slightly.
 y=-half
 bottom=.116 if k in (0,3,4) else .151
 f.box(0,y-.019,bottom-.038,g+.077,.079,t-bottom+.078,shadow,7,27)
 for s in (-1,1):
  f.panel(s*g*.25,y-.066,bottom,g*.5-.029,t-bottom,'ffffff' if s==1 else 'f4f2ee',22)
  for z in (bottom+.217,t-.337):
   f.box(s*(g*.5-.006),y-.079,z,.057,.079,.137,'5e4f45',7,27)
   f.panel(s*(g*.5-.074),y-.079,z+.046,.096,.051,'bba497',22)
  # Lower steel edge and road splash line.
  f.panel(s*g*.25,y-.073,bottom+.003,g*.5-.043,.058,'a69180',22)
 f.panel(-.016,y-.081,bottom+.062,.038,t-bottom-.064,'c2b4a8',22)

 # Some gate leaves carry a sheltered pedestrian wicket.
 if k in (0,2,3,5):
  sign=-1 if k==2 else 1
  x=sign*g*.249
  H=min(1.683,t-.357)
  z=bottom+.117
  f.panel(x,y-.078,z,.797,H,'473c36',7)
  f.panel(x,y-.087,z+.017,.759,H-.039,'f8f1ea',22)
  f.panel(x-sign*.292,y-.095,z+.814,.086,.127,shadow,7)
  f.panel(x-sign*.292,y-.105,z+.85,.032,.073,'938573')
  if k in (0,3):
   z+=H
   # Slim rain hood over the wicket.
   f.face([(x-.459,y-.156,z-.014),(x+.459,y-.156,z-.014),
           (x+.459,y-.066,z+.039),(x-.459,y-.066,z+.039)],'c4afa1',22)
   f.panel(x,y-.157,z-.058,.92,.045,'936e59',7)
 height=(1.014,1.137,1.104,1.031,.949,1.006)[k]
 x=.056 if k%2==0 else -.056
 f.box(.003,y-.097,height,.269 if k%2==0 else .188,.087,.118,'53443b',7,27)
 f.panel(x,y-.148,height-.04,.082,.097,'897e6c',7)
 f.panel(x,y-.154,height-.006,.013,.036,'372f2b')

 # A steel ventilation grille on the exposed rear wall of selected bays.
 if k in (0,2,3,5):
  z=e-.211
  f.box(0,half+.009,z,.34,.039,.376,shadow,7,30)
  for j in range(5):f.panel(0,half+.038,z+.038+.067*j,.311,.021,'95887d',7,reverse=True)
 # Thin oxidation runs on older panels, held close to the weld and hinges.
 if k in (1,3,4):
  for j in range(4):
   x=[-.885,.725,.911,-.716][j]*w
   y=half+.018
   z=1.099 if j<2 else e-.097
   v=[.243,.119,.384,.172][j]
   f.face([(x-.035,y,z),(x+.037,y,z),(x+.007,y,z-v)],oxide,7)
  for s in [-1,1]:
   x=s*(g*.5-.044)
   z=t-.322
   f.face([(x-.024,-half-.081,z),(x+.002,-half-.081,z-.181),(x+.02,-half-.081,z)],'75503e',7)
 return f
