"""Four individually patterned apartment buildings on the east side of Frunze Avenue.

The street elevation schedules follow the 2025 panoramas and the split offsets
in the OSM outlines. No photographed textures. Measurements are in metres.
See avenue_references.md for evidence and remaining artistic estimates.
"""
class av_Facade:
 # Draw in each wall's local frame with the negative Y axis pointing outside.
 def __init__(self,data):
  self.f=Form()
  self.pts=data['outline']
  self.r=random.Random(data['id']+208)
  self.address=data['address']
  self.plaque={'47':15,'49':12,'51':13,'53':14}[self.address]
  self.slab=2.90
  self.z0=.90
  self.base='745549'
  self.cap='747979'
  self.white='e0e0da'
  self.gold='d7ad65'
  self.cement='c6beb0'
  self.wall=6
  self.dark='3d4243'
  self.edge=0
  self.suspended=False

 def span(self,a,b):
  dx=b[0]-a[0];dy=b[1]-a[1]
  self.f.frame(*a,atan2(dy,dx))
  self.L=hypot(dx,dy)
  return self.L
 def start(self,k):
  self.edge=k
  return self.span(self.pts[k],self.pts[(k+1)%len(self.pts)])
 def roof(self,outline,h):
  self.f.frame()
  self.f.roof(outline,h,'676865')
  if h>20:av_roofing(self.f,outline,h)
 def block(self,x,z,w,h,c,m=0,y=-.02,d=.08,mask=59):
  self.f.box(x,y,z,w,d,h,c,m,mask)
 def stone(self,x,z,w,h,c,m=None,y=0,u=None,v=None):
  if w<.0001 or h<.0001:return
  m=self.wall if m==None else m
  if m==23 and u!=None:
   # Map one concrete sheet to a wall module and one storey. The shader
   # renders the caulking, while the projecting side returns are geometry.
   a=x-.5*w;b=x+.5*w;left,step=u
   lo=(z-self.z0)/self.slab*2.91+.57
   hi=lo+h/self.slab*2.91
   l=(a-left)*3.07/step;p=(b-left)*3.07/step
   self.f.face([(a,y,z),(b,y,z),(b,y,z+h),(a,y,z+h)],c,m,[(l,lo),(p,lo),(p,hi),(l,hi)])
  else:self.f.panel(x,y,z,w,h,c,m)
 def sills(self,width,h,base=None):
  f=self.f
  mid=width*.5
  if self.suspended:
   self.block(mid,h-.107,width+.03,.14,self.cap,19,-.03,.21)
   self.block(mid,self.z0+self.slab-.101,width+.013,.107,'aea89f',5,-.014,.126)
   return
  self.stone(mid,.026,width,self.z0-.026,base or self.base,5)
  self.block(mid,self.z0-.068,width,.068,col(base or self.base,1.16),5,y=-.035,d=.12)
  self.block(mid,h-.107,width+.03,.14,self.cap,19,-.03,.21)
  if width<1.8:return
  # Flush basement vents recessed into the plinth.
  count=max(1,round(width/4.6))
  for j in range(count):
   x=(j+.5)*width/count
   self.stone(x,.32,.76,.31,'817568',5,-.022)
   self.stone(x,.35,.67,.235,'2b2824',0,-.041)
   for v in [-1,0,1]:self.stone(x+.16*v,.35,.018,.235,'756a5f',0,-.05)
 def aperture(self,x,z,w,h,style=None,y=0,tint='e5e4dc'):
  # A hole in the wall with splayed reveals. Window sits back 14 cm.
  f=self.f
  k=style if style!=None else self.r.randrange(32)+(32 if w>1.84 else 0)
  a=x-w/2;b=x+w/2
  frame=self.r.choice(['d8d9d7','c5c5bf','dadad4','9f978a','edece0'])
  f.panel(x,y+.15,z-.012,w+.02,h+.024,white,12,k)
  f.face([(a,y,z),(a,y+.154,z),(a,y+.154,z+h),(a,y,z+h)],col(tint,.66))
  f.face([(b,y+.154,z),(b,y,z),(b,y,z+h),(b,y+.154,z+h)],col(tint,.77))
  f.face([(a,y,z+h),(a,y+.154,z+h),(b,y+.154,z+h),(b,y,z+h)],col(tint,.57))
  f.face([(a-.017,y-.076,z-.012),(b+.017,y-.076,z-.012),(b,y+.16,z),(a,y+.16,z)],frame)
  if z<13:
   self.stone(x,z-.045,w+.03,.042,col(frame,.81),0,y-.077)
   if z<5.7 and self.r.random()<.21:
    for off in range(-3,4):
     self.stone(x+off*w/8,z+.034,.016,h-.08,'585a56',0,y+.048)
    for off in [.24,h-.21]:self.stone(x,z+off,w,.021,'505659',0,y+.046)
 def unit(self,x,z):
  # External compressor, including a circular fan shroud, grille and mounts.
  f=self.f;c=self.r.choice(['c9c9bc','dadbd5','dfddcd','cdc8b4'])
  self.block(x,z,.76,.49,c,0,-.231,.32,63)
  if z<18:
   f.tube((x-.118,-.396,z+.237),(x-.118,-.408,z+.237),.194,'686d6b',0,10,caps=True)
   for off in [-2,-1,0,1,2]:
    self.stone(x-.118,z+.237+.059*off,.354-abs(off)*.034,.014,c,0,-.422)
   for s in (-1,1):self.block(x+.24*s,z-.052,.042,.056,'797c7a',19,-.192,.403)
  else:self.stone(x-.118,z+.077,.36,.31,'696e6c',0,-.41)
  self.stone(x+.23,z+.28,.163,.059,'4f6775',0,-.405)

 def regular(self,left,width,count,levels,c,top,windows=None,entry=None,stair=False,shade=None,air=.10):
  # Fill the facade around the apertures. Adjustable bay spacings keep end
  # walls, stairwell glazing and the street loggias from sharing a grid.
  if count==0:
   if callable(c):
    for level in range(levels):self.stone(left+width*.5,self.z0+level*self.slab,width,self.slab,c(level))
    self.stone(left+width*.5,self.z0+levels*self.slab,width,top-self.z0-levels*self.slab,c(levels))
   else:self.stone(left+width*.5,self.z0,width,top-self.z0,c)
   return
  frac=width/count
  for j in range(count):
   x=left+frac*(j+.5);u=(left+j*frac,frac)
   pane=(windows[j%len(windows)] if windows else 1.48)
   w=min(pane,frac*.77)
   ht=1.50 if not stair else 1.35
   bot=.82 if not stair else .6
   for level in range(int(self.suspended),levels):
    z=self.z0+self.slab*level
    C=shade if shade and j%2==0 else (c(level) if callable(c) else c)
    if not level and entry and j==entry[0]:
     self.stone(x,z,frac,self.slab,C,u=u)
     self.porch(x,entry[1],entry[2] if len(entry)>2 else 1)
     continue
    self.stone(x,z,frac,bot,C,u=u)
    self.stone(x,z+bot+ht,frac,self.slab-ht-bot,C,u=u)
    s=(frac-w)/2
    for side in [-1,1]:self.stone(x+side*(s+w)/2,z+bot,s,ht,C,u=u)
    self.aperture(x,z+bot,w,ht,tint=C)
    if self.r.random()<air and level>0:self.unit(x+self.r.choice([-1,1])*(.23 if w<1.6 else .52),z+.118)
   h=self.z0+levels*self.slab
   self.stone(x,h,frac,top-h,c(levels) if callable(c) else c,u=u)

 def porch(self,x,no,mult=1):
  f=self.f
  trim=self.r.choice(['4d5656','675f53','395c63','454a4c'])
  # Stoop, enamel entry, secured transom, intercom and sloped steel hood.
  for j in range(4):
   self.block(x,.04+j*.151,2.37-.016*j,.156,'a9a49a',5,-.765+j*.111,1.59-j*.222)
  self.block(x,.65,1.96,2.31,'464948',0,-.083,.17)
  self.stone(x,.69,1.77,2.12,trim,19,-.19)
  self.stone(x-.249,.69,.025,2.12,'242829',0,-.213)
  self.block(x-.153,1.43,.044,.48,'cccfc8',19,-.26,.102)
  self.block(x+1.04,1.68,.174,.35,'242825',19,-.102,.071)
  for u in [-1,0,1]:
   for v in [-1,0,1]:self.stone(x+1.04+u*.041,1.775+v*.044,.022,.024,'d9dbd8',0,-.15)
  self.block(x,2.942,2.97,.19,trim,5,-.82,1.81)
  self.block(x,3.117,3.05,.104,'6a6f70',19,-.84,1.91)
  self.block(x,2.862,.52,.076,'f8d692',16,-.54,.19)
  if no<=4:f.panel(x,-1.803,2.919,.409,.32,white,11,23+no)
  else:
   self.stone(x,2.919,.408,.320,'234665',0,-1.802)
   for idx,(dx,dz,w,h) in enumerate([(0,0,.094,.023),(0,.084,.094,.023),(0,-.084,.094,.023),(-.043,.044,.019,.087),(.043,-.044,.019,.087),(-.043,-.044,.019,.087)]):
    if idx!=5 or no==6:self.stone(x+dx,3.08+dz-h/2,w,h,'f3ede0',0,-1.814)
  for s in (-1,1):
   f.tube((x+s*1.33,-.11,2.09),(x+s*1.33,-1.526,2.946),.048,trim,0,5)
   for y,h in [(-1.429,.232),(-.66,.683)]:f.tube((x+s*1.10,y,h),(x+s*1.10,y,h+.834),.027,trim,0,6)
   f.tube((x+s*1.10,-1.429,1.07),(x+s*1.10,-.66,1.53),.039,trim,0,6)
  self.stone(x+mult*1.17,2.21,.419,.386,'4e575c',19,-.15)
  for row in range(4):self.stone(x+mult*1.17,2.26+row*.08,.31,.021,'e9e6ce',0,-.163)

 def address_plate(self,x,z=3.38):
  self.block(x,z-.023,1.78,.57,'efeee7',0,-.079,.12)
  self.f.panel(x,-.153,z,1.728,.526,white,11,self.plaque)
 def drain(self,x,h):
  f=self.f
  f.tube((x,-.124,.497),(x,-.124,h-.06),.073,'8c9293',19,7)
  f.tube((x,-.124,.50),(x,-.395,.21),.074,'888e8e',19,7)
  for j in range(1,int(h),4):f.tube((x,-.124,j),(x,-.124,j+.06),.09,'6a6f72',19,6)
 def roofroom(self,x,y,z,w=5.8,depth=4.25,h=2.7,c=None):
  f=self.f;c=c or self.cement
  f.box(x,y,z-.015,w,depth,h,c,self.wall,31)
  f.box(x,y,z+h-.028,w+.28,depth+.28,.184,'6a6e6c',19)
  for s in (-1,1):
   for u in (-1,1):f.panel(x+w*.215*u,y+s*(depth*.5+.018),z+.73,w*.26,.91,'505656',7,reverse=s>0)
  self.roof_access(x,y-depth/2,z)
  f.box(x-.74,y,z+h+.14,.81,.851,.61,c,5,31)
  f.box(x-.74,y,z+h+.75,.97,.97,.127,self.cap)
  if self.r.random()<.63:
   f.tube((x+.36,y-.2,z+h),(x+.36,y-.2,z+h+2.8),.031,'666565',0,5)
   for row in range(3):
    f.tube((x-.33,y-.2,z+h+2.30+row*.16),(x+1.05,y-.2,z+h+2.30+row*.16),.016,'5e615e',0,4)

 def roof_access(self,x,y,z,vertical=False):
  f=self.f
  # Roof door with a zinc threshold and a triangular warning plate.
  f.box(x,y-.065,z,1.155,.139,2.16,'464a47',19,31)
  f.panel(x,y-.144,z+.102,.955,1.976,'707874',19)
  f.box(x,y-.211,z+.052,1.094,.415,.095,'858582',19,31)
  f.box(x+.355,y-.184,z+.912,.042,.072,.266,'d9d8c9',19)
  if vertical:
   # The compact red tower has three narrow openings on the lift housing.
   for dx in [-1.28,.02,1.32]:
    for j in range(15 if abs(dx)>1 else 3):
     f.panel(x+dx,y-.09,z+2.987-j*.187,.48,.025,'7c7771',19)
  else:
   for dx in (-1,1):
    for j in range(6):
     f.panel(x+dx*1.193,y-.029,z+.826+j*.128,1.209,.031,'838686',19)
  for size,col0,off in [(.13,'302f2c',.159),(.096,'d6ad39',.166)]:
   f.face([(x-size,y-off,z+1.351-size*.71),(x+size,y-off,z+1.351-size*.71),(x,y-off,z+1.351+size)],col0)
  # Threshold guard and cable box.
  f.box(x-.742,y-.094,z+1.031,.241,.125,.437,'99978c',19)
  f.tube((x-.742,y-.103,z+.047),(x-.742,y-.103,z+1.038),.027,'75685a',19,5)
  f.box(x,y-.094,z+2.263,1.468,.554,.116,'72746f',19)
 def parapet(self,x,y,width,base,height,c,arched=True):
  # Shallow arched or pitched brick crown and projecting coping.
  f=self.f
  n=16 if arched else 2
  def sample(i):
   t=i/n*2-1
   return x+t*width/2,base+.069+height*((1-t*t) if arched else (1-abs(t)))
  for i in range(n):
   a,h=sample(i);b,k=sample(i+1)
   f.face([(a,y,base-.12),(b,y,base-.12),(b,y,k),(a,y,h)],c,6,[(a,base-.12),(b,base-.12),(b,k),(a,h)])
   f.face([(a,y-.045,h-.01),(b,y-.045,k-.01),(b,y-.045,k+.072),(a,y-.045,h+.072)],'818584',19)
   f.face([(a,y-.045,h+.071),(b,y-.045,k+.071),(b,y+.28,k+.071),(a,y+.28,h+.071)],'818584',19)


 def honey(self,x,width,levels,top,panes=5,curve=False,ground=False,depth=.74,wall=None,base=None,ground_color=None):
  # Honey-brick loggias. The broad bay on 53 is a continuous, faceted bow
  # including the room glazing, sill, brick aprons and coping.
  f=self.f;c=wall or self.gold
  z=self.z0
  if base is None:base=z
  start=0 if ground else 1
  first=base+start*self.slab
  if not ground:
   self.regular(x-width*.5,width,2 if width>4.42 else 1,1,ground_color or self.white,first,[1.42],air=0)
   self.block(x,first-.135,width+.079,.155,self.cement,5,-depth*.5,depth+.163)
  else:self.block(x,-.32,width,base+.32,self.base,5,-depth*.5,depth)
  for sign in (-1,1):
   a=x+sign*(width/2-.078)
   self.block(a,first,.15,top-first,c,6,-depth*.5,depth)
  q=width/panes
  def at(n):
   t=n/panes
   return (x-width*.5+n*q,-depth-(.525*(1-(2*t-1)**2) if curve else 0.))
  groups={3:[3],4:[2,2],5:[2,3],6:[3,3],7:[2,3,2],8:[3,2,3]}.get(panes,[2,3])
  for level in range(start,levels):
   z0=base+self.slab*level
   off=0
   for G in groups:
    a,d=at(off);b,e=at(off+G)
    def band(h1,h2,dy,ink,m=0):
     f.face([(a,d+dy,z0+h1),(b,e+dy,z0+h1),(b,e+dy,z0+h2),(a,d+dy,z0+h2)],ink,m,[(a,z0+h1),(b,z0+h1),(b,z0+h2),(a,z0+h2)])
    if curve:
     # Continue the faceted face down to the plinth. Suspended balcony bays
     # instead have a closed soffit on the first projecting level.
     if level==start:
      if ground:band(-base-.324,0,.002,self.base,5)
      else:
       band(-.135,0,-.014,self.cement,5)
       f.face([(a,-depth+.035,z0-.135),(b,-depth+.035,z0-.135),(b,e-.014,z0-.135),(a,d-.014,z0-.135)],'a19e95',5)
     f.face([(a,d-.018,z0),(b,e-.018,z0),(b,e+.216,z0),(a,d+.216,z0)],self.cement)
     f.face([(a,d-.175,z0+self.slab),(b,e-.175,z0+self.slab),(b,e+.125,z0+self.slab),(a,d+.125,z0+self.slab)],self.cement)
    band(0,.104,-.012,'c4baa8',5)
    band(.102,1.08,0,c,6)
    band(1.08,1.14,-.01,'dcd6c5',0)
    band(1.14,self.slab-.033,.074,'343838')
    variant=self.r.randrange(32)+(32 if G==3 else 0)
    f.face([(a,d+.017,z0+1.116),(b,e+.017,z0+1.116),(b,e+.017,z0+self.slab-.035),(a,d+.017,z0+self.slab-.035)],white,12,atlas(variant))
    band(self.slab-.041,self.slab+.004,-.009,'cfc8b7',5)
    self.stone(a+.035,z0+1.117,.07,self.slab-1.146,'ebeae3',0,d-.019)
    if level<4:
     f.face([(a,d-.042,z0+1.14),(b,e-.042,z0+1.14),(b,e+.074,z0+1.14),(a,d+.074,z0+1.14)],'ddd8ce')
    off+=G
   for j in (0,panes):
    a,d=at(j)
    self.stone(a+(.095 if not j else -.095),z0,.19,self.slab,c,6,d-.026)
  z0=base+levels*self.slab
  for j in range(panes):
   a,d=at(j);b,e=at(j+1)
   f.face([(a,d,z0),(b,e,z0),(b,e,top),(a,d,top)],c,6,[(a,z0),(b,z0),(b,top),(a,top)])
   f.face([(a,d-.033,top-.057),(b,e-.033,top-.057),(b,e-.033,top+.061),(a,d-.033,top+.061)],self.cap)
   f.face([(a,d-.033,top+.06),(b,e-.033,top+.06),(b,.04,top+.06),(a,.04,top+.06)],self.cap)

def av_53(data):
 a=av_Facade(data);f=a.f
 a.white='cecbbf';a.gold='d4a042';a.base='8a5343';a.slab=2.905;a.z0=.905
 p=a.pts
 # The turn in the footprint coincides with a two-floor step, visible from
 # the south end of the boulevard. Both roof decks must terminate at the seam.
 low=a.z0+a.slab*10+1.05
 high=low+2*a.slab
 a.roof([p[0],p[1],p[12],p[13]],low)
 a.roof(p[1:13],high)
 a.span(p[12],p[1]);a.stone(a.L*.5,low-.08,a.L,high-low+.08,a.white)
 a.block(a.L*.5,high-.08,a.L,.106,a.cap)
 for k in range(len(p)):
  L=a.start(k);c=a.white
  n=10 if k in [0,12,13] else 12
  top=low if n==10 else high
  a.sills(L,top)
  if k==0:
   # Avenue wing. Two wide five-light loggias straddle the central entrance.
   span=L*.149;bay=(L-2*span)/3
   for j in range(3):
    x=j*(bay+span)
    a.regular(x,bay,2,n,c,top,[1.55,1.55],entry=(0,1) if j==1 else None,air=.17)
    if j<2:
     a.honey(x+bay+span*.5,span,n,top,5,depth=.57,ground=True)
     a.parapet(x+bay+span*.5,-.625,span+.05,top,.336,a.gold,False)
   a.parapet(L/2,-.13,bay+span*1.84,top,1.204,c)
   for j,(w0,h0,col0) in enumerate([(1.61,.697,'736b59'),(1.18,.538,'efeee4')]):
    z=top-1.176+j*.033
    f.face([(L/2-w0,-.156-j*.018,z),(L/2+w0,-.156-j*.018,z),(L/2,-.156-j*.018,z+h0)],col0)
   a.stone(L/2,top-1.58,bay,.122,'878479',0,-.111)
   av_office(a,L-bay-span*.50,False)
   a.address_plate(1.12,3.52);a.drain(L-.18,top);a.drain(.18,top)
   a.roofroom(L*.5,7.8,top,5.5,5.31,2.7,c)
   for t in (.19,.79):av_duct(f,t*L,8,top,1.01)
  elif k==1:
   a.honey(L/2,L,n,top,4,depth=.31,ground=True)
  elif k==2:
   # Higher wing. Large central convex eight-light bay with an arched
   # crown and a small triangular vent at its apex.
   central=L*.25;small=L*.158;end=(L-central-2*small)*.5
   for x in [0,L-end]:a.regular(x,end,2,n,c,top,[1.51],air=.176)
   for x in [end+small*.5,L-end-small*.5]:
    a.honey(x,small,n,top,5,depth=.491)
    a.parapet(x,-.544,small,top,.53,a.gold,False)
   a.honey(L*.5,central,n,top,8,curve=True,depth=.591,ground=True)
   # Cap follows the bow in plan, so the central relief never floats
   # away from its supports.
   def point(t):return L/2+central*(t-.5),-.616-2.10*t*(1-t),top+.08+1.89*(1-(2*t-1)**2)
   for j in range(24):
    x,y,z=point(j/24);X,Y,Z=point((j+1)/24)
    f.face([(x,y,top-.09),(X,Y,top-.09),(X,Y,Z),(x,y,z)],a.gold,6,[(x,top-.09),(X,top-.09),(X,Z),(x,z)])
    f.face([(x,y-.045,z),(X,Y-.045,Z),(X,Y-.045,Z+.094),(x,y-.045,z+.094)],a.cap)
    f.face([(x,y-.045,z+.094),(X,Y-.045,Z+.094),(X,Y+.4,Z+.094),(x,y+.4,z+.094)],a.cap)
   for j,(ww,hh,ink) in enumerate([(1.17,1.22,'f5eee1'),(.969,1.004,'494f51')]):
    z=top+.32+.102*j
    f.face([(L/2-ww,-1.162-j*.016,z),(L/2+ww,-1.162-j*.016,z),(L/2,-1.162-j*.016,z+hh)],ink)
   a.stone(L/2,top+.353,.065,1.12,'efece4',0,-1.21)
   a.stone(L/2,top+.759,1.35,.066,'efece4',0,-1.209)
   av_office(a,end*.51,True)
   a.address_plate(L-1.27,3.52)
   a.drain(L-.16,top)
   a.roofroom(L*.52,9.38,top,6,5.27,2.84,c)
   for t in (.18,.81):av_duct(f,t*L,7.105,top,.782)
  elif k==12:
   # Rear elevation facing the inner drive with paired balconies.
   for j in range(3):
    start=j*L*.375
    a.regular(start,L*.25,2,n,c,top,[1.49],air=.09)
    if j<2:a.honey(start+L*.3125,L*.125,n,top,4,depth=.65)
   a.parapet(L*.5,-.086,L*.25,top,.76,c);a.drain(.16,top)
  elif k==13:
   a.regular(0,L,0,n,c,top)
   # The northwest gable has a four-storey block of ochre insulation
   # and a narrow uninterrupted stripe above it. It has no windows.
   a.stone(L*.5,a.z0,L,4*a.slab,'d8b567',5,-.016)
   a.stone(L*.59,a.z0+4*a.slab,L*.154,top-a.z0-4*a.slab,a.gold,6,-.014)
   for v in [4,9.88]:a.stone(L*.5,a.z0+v*a.slab,L,.104,'807f76',0,-.047)
  elif k==5:
   b=L*.362
   a.regular(0,b,1,n,c,top,[1.54])
   a.honey(L/2,L-2*b,n,top,3,depth=.524)
   a.regular(L-b,b,1,n,c,top,[1.54])
  elif k==9:
   a.regular(0,L,2,n,c,top,[1.31],(0,2),stair=True,air=0)
   a.address_plate(L-.985,3.48)
  elif k in (8,10):
   a.regular(0,L,0,n,c,top)
   a.stone(.63,a.z0,.66,top-a.z0,a.gold,6,-.011)
  else:
   a.regular(0,L,1,n,c,top,[1.57])
 return f

def avenue_building(data):
 if data['id']==95867660:return av_53(data)
 if data['id']==94511643:return av_47(data)
 if data['id']==95867670:return av_49(data)
 if data['id']==94511646:return av_51(data)
 return None

def av_47(data):
 a=av_Facade(data);f=a.f
 a.white='cecac0';red='ad5546';a.base='865249';a.slab=2.876;a.z0=.823
 n=12;top=a.z0+n*a.slab+1.01
 def color(j):return red if j<3 or 10<=j<12 else a.white
 a.roof(a.pts,top)
 for k in range(12):
  L=a.start(k)
  a.sills(L,top)
  if k in [2,6]:
   # 12 storeys. Glazed red faceted loggias at the two inner corners.
   bay=4.04
   x=L-bay*.5 if k==2 else bay*.5
   start=0 if k==2 else bay
   a.regular(start,L-bay,2,n,color,top,[1.592,1.592],air=.123)
   a.honey(x,bay,n,top,4,curve=True,ground=True,depth=.91,wall=red)
   a.drain(.175 if k==2 else L-.175,top)
   if k==2:a.address_plate(1.35,3.494)
   # Low white bands between the lower red masonry courses.
   for z in (a.z0+.169,a.z0+2*a.slab+.446,a.z0+3*a.slab-.142,a.z0+10*a.slab):
    a.stone(start+.5*(L-bay),z,L-bay,.136,a.white,6,-.023)
   a.stone(x,top-.974,bay,.944,a.white,6,-.992)
   a.stone(x,top-.197,bay,.105,red,6,-.995)
   for s in (-1,1):
    a.stone(x+s*(bay/2-.089),a.z0,.162,n*a.slab,red,6,-.959)
  elif k==4:
   a.honey(L/2,L,n,top,8,depth=.152,wall=a.white,ground_color=red)
   a.stone(L/2,top-.371,L,.184,red,6,-.184)
   a.block(L/2,a.z0+a.slab-.128,L,.12,'91877f',5,-.129,.476)
   for sign in (-1,1):a.stone(L/2+sign*.913,a.z0+.44,.377,2.345,'433c36',5,-.044)
   # The broad lift tower projects above the main roofline.
   f.box(L/2,6.574,top-.028,6.24,9.67,3.46,a.white,6,31)
   for yy in [1.727,11.424]:
    for sx in [-1.28,.02,1.32]:
     y=yy+(-.024 if yy<2 else .024)
     f.box(L/2+sx,y,top+.204,.53,.085,2.87,'453d39',19,63)
    f.box(L/2,yy,top+2.987,6.26,.127,.197,red,6)
   a.roof_access(L/2,1.739,top,True)
   f.box(L/2,6.574,top+3.414,6.44,9.996,.212,'7a7973',19)
   f.box(L/2+1.09,8.452,top+3.63,1.59,.92,.65,'a29787',5)
   f.tube((L/2+1.21,8.429,top+4.2),(L/2+1.21,8.429,top+6.33),.032,'676763',0,6)
  elif k in [1,7]:
   # Blank brick flank walls. The broad cream band wraps both ends.
   end=3.27 if k==7 else 0
   if end:a.honey(L-end/2,end,n,top,4,curve=True,depth=.67,wall=red,ground_color=red)
   a.regular(0,L-end,0,n,color,top)
   for z in (a.z0+.169,a.z0+2*a.slab+.446,a.z0+3*a.slab-.142,a.z0+10*a.slab):
    a.stone(L/2,z,L,.136,a.white,6,-.023)
   for t in (.183,.817):av_duct(f,t*L,7.51,top,.735)
  elif k==10:
   # A single central entrance is accessed from the courtyard.
   a.regular(0,L,3,n,color,top,[1.47,1.59,1.47],(1,1),air=.027)
   a.block(L/2,3.86,2.81,1.066,red,6,-.092,.223)
   a.address_plate(L/2,3.997)
   a.drain(.13,top);a.drain(L-.13,top)
  elif k in [0,8]:
   bay=3.62
   x=bay/2 if k==0 else L-bay/2
   start=bay if k==0 else 0
   a.regular(start,L-bay,2,n,color,top,[1.583,1.583],air=.114)
   a.honey(x,bay,n,top,4,curve=True,depth=.8,wall=red,ground_color=red)
   for z in (a.z0+.169,a.z0+2*a.slab+.446,a.z0+3*a.slab-.142,a.z0+10*a.slab):
    a.stone(start+.5*(L-bay),z,L-bay,.136,a.white,6,-.023)
  else:
   a.regular(0,L,0,n,color,top)
  a.stone(L*.5,top-.308,L,.128,red,6,-.055)
 return f

def av_word(f,x,y,z,word,h,tints):
 # Vector lettering on the small collection point sign. Strokes use one
 # flat quadrilateral each to keep the letters sharp at walking distance.
 glyphs={
 'W':[[(0,1),(.19,0),(.48,.67),(.75,0),(.96,1)]],
 'I':[[(.45,0),(.45,1)]],
 'L':[[(.16,1),(.16,0),(.82,0)]],
 'D':[[(.125,1),(.125,0),(.47,0),(.73,.14),(.85,.44),(.8,.76),(.62,.96),(.125,1)]],
 'B':[[(.125,1),(.125,0),(.60,0),(.79,.09),(.83,.28),(.75,.43),(.6,.51),(.12,.51)],[(.48,.51),(.68,.57),(.79,.72),(.75,.90),(.58,1),(.125,1)]],
 'E':[[(.85,1),(.12,1),(.12,0),(.85,0)],[(.12,.53),(.77,.53)]],
 'R':[[(.12,0),(.12,1),(.56,1),(.76,.92),(.82,.74),(.72,.56),(.54,.49),(.12,.49)],[(.46,.49),(.89,0)]],
 'S':[[(.83,.88),(.65,1),(.35,1),(.16,.9),(.1,.76),(.19,.60),(.70,.44),(.83,.29),(.79,.11),(.59,0),(.3,0),(.10,.11)]]}
 for i,letter in enumerate(word):
  c=tints[min(len(tints)-1,int(i*len(tints)/len(word)))]
  for path in glyphs[letter]:
   for (u,v),(U,V) in zip(path,path[1:]):
    dx=U-u;dy=V-v
    scale=.078/hypot(dx,dy)
    def p(a,b,side,e):return (x+h*((i-len(word)/2)*1.1+a+scale*(dy*side+dx*e)),y,z+h*(b+scale*(-dx*side+dy*e)))
    f.face([p(u,v,-1,-.53),p(u,v,1,-.53),p(U,V,1,.53),p(U,V,-1,.53)],c)

def av_office(a,x,pickup):
 f=a.f
 # Grey and olive cladding with a narrow window and a recessed stair,
 # and an adjoining municipal office recessed below the first yellow bay.
 w=7.12 if pickup else 5.1
 door=x-2.47 if pickup else x-.68
 trim='b3a46a' if pickup else 'a3b5b6'
 box_y=-.83 if pickup else -.63
 depth=.765 if pickup else .54
 a.block(x,.014,w,.657,'675e55',5,box_y,depth)
 a.block(x,.67,w,2.63,'b6bdbc',19,box_y,depth)
 front=box_y-depth/2
 for j in range(4):
  W=w*.25
  X=x-w*.5+(j+.5)*W
  for off in [0,1]:
   a.stone(X,.695+off*1.268,W-.036,1.247,trim if j in ([0,2] if pickup else [1,3]) else 'c7c9c5',19,front-.031)
  if pickup and j in (1,3):
   a.stone(X,1.411,.48,1.52,'e5e7de',19,front-.044)
   a.stone(X,1.48,.384,1.436,'465255',14,front-.063)
  if not pickup and j>1:
   f.panel(X,front-.055,1.11,W-.14,1.71,'82979d',14)
 a.block(x,3.235,w+.136,.496,'e6e3dc',19,box_y-.162,depth+.345)
 a.block(x,3.704,w+.196,.065,'787979',19,box_y-.185,depth+.37)
 a.stone(door,.651,1.293,2.439,'303434',0,front-.08)
 a.stone(door,.695,1.073,2.28,'656c6d',19,front-.094)
 a.stone(door,1.05,.891,1.75,'3e5059',14,front-.115)
 a.stone(door+.33,1.163,.031,.545,'d9dbd5',0,front-.14)
 for j in range(4):a.block(door,.06+.161*j,1.403,.162,'b1aa98',5,front-.448+j*.114,.92-j*.229)
 for s in [-1,1]:
  a.block(door+.716*s,.234,.034,1.537,'b3b8b5',19,front-.829,.04)
  f.tube((door+.716*s,front-.829,1.714),(door+.716*s,front-.06,2.056),.026,'d7d7ce',19,5)
  for j in range(5):
   a.block(door+.716*s,.234+j*.112,.021,1.157,'b3b8b5',19,front-.802+j*.16,.021)
 if pickup:
  av_word(f,x+.39,front-.357,3.322,'WILDBERRIES',.302,['ce1b83','bc197f','ae2687','843289','58398d'])
  a.stone(door-.949,2.28,.45,.45,'bd1a86',0,front-.065)
  av_word(f,door-.949,front-.086,2.425,'WB',.155,['ffffff'])
 else:
  a.stone(x+.332,2.133,.513,.684,'38556a',0,front-.076)
  for j in range(6):a.stone(x+.332,2.221+j*.082,.388,.029,'e6e7e4',0,front-.082)


# Panel blocks. Entries run from southeast to northwest in each courtyard.
# These data are shared by the raw model and the layout, in local metres.
av_entries={95867670:(36,40,44,48,2,6),94511646:(2,8,14,18,22,28)}
av_post_left=(-2.617,-1.423)
av_post_right=(1.349,2.014)
av_porch_depth=2.541
av_porch_lip=2.924
av_step_count=4
av_step_run=.222

def av_balcony_look(key,index,level):
 """One bank schedule shared by both Blender passes. Levels count from 1.
 Only the broad face is reliable on most upper storeys. Glazing hidden
 behind trees or at the far ends retains an estimated mixture of styles.
 """
 north=key==95867670
 opened=({3:{5,6,7,9,10,11,12},4:{7,8},5:{7,9},6:{2,8},7:{3,11},
          8:{7,9},9:{6},10:{10},11:{8,11}} if north else
         {0:{6},1:{3,7},2:{10},3:{7,9},4:{3,4,7},5:{5,9},6:{10},7:{8,11}})
 seed=index*61+level*19+(13 if north else 47)
 exposed=(level in opened[index]) if index in opened else level>2 and seed%13 in (2,6)
 short_open=exposed and (index!=3 or not north) and seed%5 in (1,2,4)
 count=(5,5,4,6,4,5,6,4,5)[seed%9]
 frame=('d5d4c9','cfcdc1','a4a398','d4d5cf','d0cfc6','978574','9c9b98')[seed%7]
 cold=('a7b1b2','b5b9b6','a3adae','b3b9b6','b2b7b2','adb7bb','b1b6b2')
 warm=('b9aea0','ad977e','8e7d6a','c7bdad','a19383')
 patched=level>3 and seed%23 in ((1,10) if north else (4,5,16))
 colour=warm[seed%len(warm)] if patched else cold[seed%len(cold)]
 # Pale blue-grey returns on the projecting wing, dark enclosed corner
 # at 51, and the timber-coloured divider visible at the 49 setback.
 marked=({(1,2):('b8c2c1','e4e4d9',6),(1,3):('a4b1b0','a4a39b',5),
          (2,2):('b8bdb7','8a8277',6),(2,3):('b0bbbd','dfddd3',5),
          (3,2):('9ca8ae','5c5750',5),(3,3):('afb8bc','e6e3dc',6),
          (3,8):('b4b8b3','8d684d',6)} if north else
         {(0,2):('b8bdba','81766c',4),(0,3):('805d4a','59483e',6),
          (0,4):('aab2b5','bfc3bf',5),(0,5):('aeb9bb','756e62',6),
          (1,4):('b2b8ba','726254',5),(1,6):('8e6756','8a6758',5),
          (3,2):('8c6d60','605146',6),(5,2):('afbab9','d3d4c8',6),
          (6,2):('a2adac','b5aca2',6)})
 if (index,level) in marked:
  colour,frame,count=marked[index,level]
  patched=False
 return exposed,short_open,colour,frame,count,patched

def av_contacts(data,ground):
 """Add the projecting lobby cheeks, rails and actual stair contacts.
 Each height is a local offset from the terrain, sampled independently at
 its own tread centre. The building base is level across the whole block.
 """
 import math
 for edge in av_entries.get(data['id'],()):
  a,e=data['outline'][edge:edge+2]
  L=math.dist(a,e)
  u,v=(e[0]-a[0])/L,(e[1]-a[1])/L
  def pt(x,y):return (a[0]+u*(L*.5+x)-v*y,a[1]+v*(L*.5+x)+u*y)
  def rect(left,right,start,end,h):
   z=ground(*pt(.5*(left+right),.5*(start+end)))
   limit='b'+str(data['id']) if h is None else round(h+data['base']-z,4)
   return [pt(left,start),pt(right,start),pt(right,end),pt(left,end)],limit
  for left,right in (av_post_left,av_post_right):
   yield rect(left,right,-av_porch_depth,.013,None)
  yield rect(-.98,.98,-.191,.018,2.96)
  for j in range(av_step_count):
   x=1.185-.008*j
   start=-1.56+j*av_step_run
   yield rect(-x,x,start,start+av_step_run+.003 if j<av_step_count-1 else -.177,.196+j*.151)
  for i in (-1,1):
   yield rect(i*1.10-.039,i*1.10+.039,-1.459,-.192,1.548)

class av_P44(av_Facade):
 """Build each of the twelve sections on its own terminal axis.

 The narrow offset changes in the outline locate the projecting panel faces.
 The loggias face the avenue. Each rear elevation has a bank of stair lights.
 """
 def __init__(self,data):
  super().__init__(data)
  self.slab=2.815;self.z0=1.094;self.wall=23
  self.white='dedbd1';self.gold='c6ac6e';self.base='594f47'
  self.ends='dbd9d0'
  self.data_key=data['id']
  self.bank=0
  self.h=self.z0+self.slab*12
  self.top=self.h+1.893
  self.rim=[]
  self.suspended=True
 def flank(self,p,q,full=False):
  L=self.span(p,q)
  self.sills(L,self.top)
  self.stone(L/2,self.z0+self.slab,L,self.top-self.z0-self.slab,self.ends,23,u=(0,L))
  if full:
   for x in [.097,L-.097]:self.stone(x,self.z0+self.slab,.117,self.top-self.z0-self.slab,'a8a7a2',5,-.019)
   self.f.tube((L-.169,-.125,self.z0+self.slab),(L-.169,-.125,self.top),.079,'8b9090',19,6)
 def panel_bay(self,w,count,bodies):
  # Vertical cream rib with gold infill between narrow windows.
  step=w/count
  self.regular(0,w,count,12,self.white,self.h,bodies,air=.054)
  self.stone(w*.5,self.h,w,self.top-self.h,self.gold,23,-.002,u=(0,step))
  self.stone(w*.5,self.h-.05,w,.103,'b2aca1',5,-.017)
  for level in range(12):
   if not level:continue
   z=self.z0+level*self.slab
   u=w*.50
   self.stone(u,z+.012,1.581,.745,self.gold,5,-.018)
   self.stone(u,z+2.368,1.581,.414,self.gold,5,-.018)
   if level<11:self.stone(u,z+self.slab-.052,1.603,.106,'aaa598',5,-.019)
  self.block(w*.5,self.h+.127,step*.62,.198,'aaa79d',5,-.032,.16)
 def balcony(self,w,flip,depth):
  f=self.f
  # The loggia is split into a long front and a shorter angled return.
  # Reversing each second bay produces the characteristic paired silhouette.
  # Most are glazed by residents. Open ones retain a shadowed rear opening.
  width=w
  z0=self.z0
  bank=self.bank;self.bank+=1
  b=width*.68
  def X(t):return width-t if flip else t
  def patch(x1,y1,x2,y2,z,h,ink,m=0,index=None):
   uv=atlas(index) if index!=None else [(0,z),(abs(x2-x1),z),(abs(x2-x1),z+h),(0,z+h)]
   # The mirrored bank still has an outward normal and a legible UV frame.
   a,b=(X(x1),y1),(X(x2),y2)
   if flip:a,b=b,a
   f.face([(*a,z),(*b,z),(*b,z+h),(*a,z+h)],ink,m,uv)
  first=z0+self.slab
  # The final pass follows the surveyed window line beneath the slabs.
  self.stone(width*.5,first,width,self.top-first,'68655f',5)
  lip=-depth
  corner=-depth+.22
  narrow=-depth*.69
  # Deep party wall, metal flashing and a raised parapet at each join.
  for x,y,size in [(0,lip,.112),(width,narrow,.117)]:
   self.block(X(x),first-.12,size,self.top-first+.65,'87817a',5,y*.5,-y+.172,63)
   self.block(X(x),self.top+.531,size+.072,.068,'565958',19,y*.5,-y+.25)
  self.block(X(b),first,.089,self.h-first+.18,'827f77',5,corner*.5,-corner+.097,63)
  for level in range(1,13):
   z=z0+self.slab*level
   # Broad white edge, shaded underside, and a narrow metal drip line.
   for left,right,ya,yb in [(0,b,lip,lip),(b,width,corner,narrow)]:
    patch(left,ya-.047,right,yb-.047,z-.113,.152,'bfbeb5',5)
    for h,C in [(z-.113,'716e68'),(z+.039,'c7c6ba')]:
     corners=[(X(left),ya-.047,h),(X(right),yb-.047,h),(X(right),.016,h),(X(left),.016,h)]
     if (h<z)!=flip:corners.reverse()
     f.face(corners,C,5)
   if level==12:break
   exposed,short_open,plate,metal,_,patched=av_balcony_look(self.data_key,bank,level+1)
   for j,(left,right,ya,yb) in enumerate([(0,b,lip,lip),(b,width,corner,narrow)]):
    patch(left,ya,right,yb,z+.037,.953,plate,7 if patched else 5)
    patch(left,ya-.015,right,yb-.015,z+.982,.076,'777971',19)
    if not (short_open if j else exposed):
     k=self.r.randrange(32)+(32 if right-left>2.47 else 0)
     patch(left,ya+.026,right,yb+.026,z+1.056,self.slab-1.17,white,12,k)
     patch(left,ya-.009,right,yb-.009,z+1.05,.047,metal)
     if right-left>3.47:
      for t in [.51]:
       x=left+t*(right-left);d=ya+t*(yb-ya)
       patch(x-.031,d-.021,x+.031,d-.021,z+1.075,self.slab-1.191,metal)
     for x,y in [(left+.047,ya),(right-.047,yb)]:
      patch(x-.044,y-.033,x+.044,y-.033,z+1.055,self.slab-1.157,metal)
    else:
     # Open loggia with one narrow glass balcony door on the backing wall.
     span=right-left
     f.panel(X(left+span*.63),-.023,z+.14,span*.31,2.056,white,12,self.r.randrange(32))
     f.panel(X(left+span*.245),-.023,z+.873,span*.398,1.321,white,12,self.r.randrange(32))
     patch(left,ya,right,yb,z+1.126,.053,'615c55')
   # A stepped side cheek between the two parts of the same installation.
   self.block(X(b),z+.048,.074,self.slab-.145,metal,0,(lip+corner)/2,corner-lip+.077)
   if level<4 and self.r.random()<.26:
    # Small condensate drain on the rear wall of open loggias.
    if exposed:f.tube((X(width*.147),-.094,z+.18),(X(width*.147),-.094,z+2.56),.029,'a3a39b',0,5)
  # Services and dark roof-level screening terminate the loggias.
  self.stone(width*.5,self.h+.044,width,self.top-self.h-.042,'9f9075',5,-.035)
  patch(0,lip,b,lip,self.h+.05,.839,'aca394',5)
  patch(b,corner,width,narrow,self.h+.05,.839,'98968c',5)
  for h in (.904,1.38):patch(0,lip,width,narrow,self.h+h,.046,'5e605d')
  for x in [width*.24,width*.481,width*.72]:
   y=lip+(narrow-lip)*x/width
   self.block(X(x),self.h+.838,.046,.59,'585958',0,y,.053)
 def core(self,L):
  """Narrow full casement and short stair light in a warm tiled band."""
  f=self.f
  span=3.286
  u=L*.5-span*.5
  side_count=2 if L>12.6 else 1
  for start in (0,u+span):
   self.regular(start,u,side_count,12,self.white,self.h,[1.504,1.561],air=.050)
  for level in range(1,12):
   z=self.z0+level*self.slab
   for x,extent,width,bottom,height in ((u+.992,1.984,1.407,.796,1.507),
                                        (u+2.635,1.302,.941,1.662,.641)):
    for k,h,w,c in ((z,bottom,extent,x),(z+bottom+height,self.slab-bottom-height,extent,x),
                    (z+bottom,height,.5*(extent-width),x-.25*(extent+width)),
                    (z+bottom,height,.5*(extent-width),x+.25*(extent+width))):
     self.stone(c,k,w,h,'cfc19f',23,u=(u,span))
    # Plain white sash frames without curtains or bars in the staircase.
    a,b=x-width/2,x+width/2
    v,t=z+bottom,z+bottom+height
    f.panel(x,.15,v-.012,width+.02,height+.024,white,12,2+4*(level%7))
    f.face([(a,0,v),(a,.154,v),(a,.154,t),(a,0,t)],'918d80')
    f.face([(b,.154,v),(b,0,v),(b,0,t),(b,.154,t)],'aaa495')
    f.face([(a,0,t),(a,.154,t),(b,.154,t),(b,0,t)],'837f73')
    f.face([(a-.017,-.074,v-.016),(b+.017,-.074,v-.016),
            (b,.157,v),(a,.157,v)],'c0b6a3',19)
    if level<5:self.stone(x,v-.041,width+.034,.034,'9d9480',19,-.074)
  self.stone(L*.5,self.h,L,self.top-self.h,self.gold,23,-.003,u=(0,L/max(1,round(L/3.21))))
  self.panel_seals(L)

 def panel_seals(self,L):
  # Dark vertical expansion seal between adjacent panels. The painted
  # metal clips pick up the staggered joints visible along the court.
  for x in (.056,L-.056):
   self.block(x,self.z0+self.slab,.105,self.h-self.slab-self.z0,'bab6ad',5,-.026,.071,11)
   self.stone(x,self.z0+self.slab,.026,self.h-self.slab-self.z0,'77756d',19,-.065)
  for j in (1,2,3,5):
   self.stone(.148,self.z0+j*self.slab,.287,.046,'77736a',19,-.071)

 def courtyard(self,i,j):
  """Keep every stair bank directly above its surveyed ground-floor door.
  The return walls in the court follow the offsets in the original ring.
  """
  self.rim.extend(self.pts[i:j+1])
  for k in range(i,j):
   L=self.start(k)
   self.sills(L,self.top)
   if k in av_entries[self.data_key]:
    self.core(L)
    self.roofroom(L*.5,3.63,self.top,5.58,4.24,2.37,'bcb6a9')
    for side in (-1,1):
     av_duct(self.f,L*.5+side*6.085,6.832 if side<0 else 5.903,self.top,.57 if side<0 else .82)
    self.f.tube((L*.5,5.673,self.top+.124),(L*.5,8.01,self.top+.124),.043,'777b76',19,5)
   elif L>3:
    n=max(1,round(L/3.26))
    self.regular(0,L,n,12,self.white,self.h,[1.52,1.71,1.507],air=.058)
    self.stone(L*.5,self.h,L,self.top-self.h,self.gold,23,-.003,u=(0,L/n))
   else:
    self.stone(L*.5,self.z0+self.slab,L,self.top-self.z0-self.slab,'d5d1c7',23,u=(0,L))

 def posting_case(self,x,no,depth):
  """Weather hood, backing plate and overlapping anonymous notices."""
  f=self.f
  y=-depth-.071
  z=1.394 if no%2 else 1.357
  f.box(x,y+.037,z,.858,.089,.789,'82614e' if self.data_key==94511646 else '66716e',19,59)
  f.panel(x,y-.012,z+.027,.787,.731,'aca48d',5)
  for sign in (-1,1):
   f.box(x+.352*sign,y+.017,.319,.032,.053,z-.316,'676256',19,11)
  f.box(x,y-.021,z+.788,.922,.118,.036,'797568',19)
  # Thin, sometimes curled, edges and simple print blocks. No legible copy.
  cards=((-.250,.390,.212,.298),(.023,.329,.243,.321),
         (.258,.448,.171,.271),(-.208,.136,.232,.267),
         (.078,.077,.219,.302),(.249,.149,.134,.217))
  ink=('dbd4bd','eee9d8','d4d5cc','e2d0a6','eae4d7','d4d8d1')
  for i,(dx,start,w,h) in enumerate(cards):
   if no%3==i and i<2:continue
   face=y-.019-i*.003
   dx*=1 if no%2 else -1
   angle=.022*((no*7+i*3)%9-4)
   ca,sa=cos(angle),sin(angle)
   def pt(a,b,t=0):return (x+dx+ca*a-sa*b,face-t,z+start+sa*a+ca*b)
   def strip(left,bottom,right,top,c):
    f.face([pt(left,bottom,.001),pt(right,bottom,.001),
            pt(right,top,.001),pt(left,top,.001)],c)
   crease=.17*h
   tint=ink[(no+i)%6]
   f.face([pt(-w*.5,crease),pt(w*.5,crease),pt(w*.5,h),pt(-w*.5,h)],tint)
   curl=.012 if (i+no)%4==1 else .003
   f.face([pt(-w*.5,0,curl),pt(w*.5,0,curl*.4),pt(w*.5,crease),pt(-w*.5,crease)],col(tint,.946))
   strip(-.37*w,.778*h,.37*w,.887*h,('69615a','758296','9c7061')[(i+no)%3])
   for j in range(3):
    low=h*(.318+j*.119)
    strip(-.37*w,low,w*(.175+.087*j),low+.008,'938e83')

 def lobby(self,L,no):
  """Ceramic return walls, metal-faced door, four treads and a deep hood."""
  f=self.f
  x=L*.5
  for left,right in ((0,x+av_post_left[0]),(x+av_post_right[1],L)):
   span=right-left
   n=0 if span<1.45 else 2 if span>4.03 else 1
   self.regular(left,span,n,1,self.white,self.z0+self.slab,[1.52],air=0)
  a,b=av_post_left[0],av_post_right[1]
  self.stone(x+.5*(a+b),self.z0,b-a,self.slab,self.white,23,u=(x+a,b-a))
  for left,right in (av_post_left,av_post_right):
   u=x+.5*(left+right)
   self.block(u,-.297,right-left,3.374,'dddace',23,-av_porch_depth*.5,av_porch_depth,11)
   self.block(u,-.306,right-left+.034,.694,'777264',5,-av_porch_depth*.5,av_porch_depth+.043,27)
  trim=('874d3c','804836','834739','87483a','924836','775045')[no-1]
  for off in (av_post_left[1]-.066,av_post_right[0]+.066):
   self.block(x+off,.338,.191,2.763,trim,19,-av_porch_depth,.173,27)
  # Corner vestibules leave the old threshold and approach centre clear.
  for j in range(av_step_count):
   run=j*av_step_run
   self.block(x,.04+j*.151,2.37-.016*j,.156,'a9a49a',5,-.765+run*.5,1.59-run)
  self.block(x,.65,1.96,2.31,'46423f',0,-.083,.17)
  self.stone(x,.69,1.77,2.12,trim,19,-.19)
  self.stone(x-.249,.69,.025,2.12,'242829',0,-.213)
  self.block(x-.153,1.43,.044,.48,'cccfc8',19,-.26,.102)
  self.block(x+1.04,1.68,.174,.35,'242825',19,-.102,.071)
  for side in (-1,1):
   for y,h in [(-1.429,.232),(-.66,.683)]:f.tube((x+side*1.10,y,h),(x+side*1.10,y,h+.834),.027,'504846',19,6)
   f.tube((x+side*1.10,-1.429,1.07),(x+side*1.10,-.66,1.53),.039,'595351',19,6)
  u=x+.5*(a+b)
  self.block(u,3.041,b-a+.237,.237,'b9b4a8',5,-av_porch_lip*.5,av_porch_lip)
  self.block(u,3.278,b-a+.272,.079,'494a42',19,-av_porch_lip*.5,av_porch_lip+.031)
  self.block(u,3.064,b-a+.291,.302,'a9aaa4',19,-av_porch_lip,.129)
  self.block(x,2.957,.568,.072,'f9e0ac',16,-.54,.196)
  # Use the recorded stair order in the source mesh as well as the overlay.
  y=-av_porch_lip-.078
  if no<=4:f.panel(x,y,3.063,.409,.32,white,11,23+no)
  else:
   self.stone(x,3.063,.408,.320,'234665',0,y)
   for idx,(dx,dz,w,h) in enumerate([(0,0,.094,.023),(0,.084,.094,.023),(0,-.084,.094,.023),(-.043,.044,.019,.087),(.043,-.044,.019,.087),(-.043,-.044,.019,.087)]):
    if idx!=5 or no==6:self.stone(x+dx,3.224+dz-h/2,w,h,'f3ede0',0,y-.012)
  # The small plate belongs on the unobstructed tile above the case.
  u=x+sum(av_post_left)*.5-.071
  self.posting_case(u,no,av_porch_depth)
  self.block(u,2.441,.907,.321,'efeee7',0,-av_porch_depth-.026,.047)
  f.panel(u,-av_porch_depth-.054,2.454,.879,.289,white,11,self.plaque)

 def panel_run(self,i,j,count,depth):
  # Piecewise fit to the mapped wing. Compute three longitudinal panel
  # regions per stair from the min/max projection of the surveyed edge.
  p=self.pts[i];q=self.pts[j]
  L=self.span(p,q)
  dx=(q[0]-p[0])/L;dy=(q[1]-p[1])/L
  chain=self.pts[i:j+1]
  local=[((x-p[0])*dx+(y-p[1])*dy,(y-p[1])*dx-(x-p[0])*dy) for x,y in chain]
  def height(t):
   for (a,y),(b,z) in zip(local,local[1:]):
    if a<=t<=b:return y+(z-y)*(t-a)/(b-a or .001)
   return 0.
  def at(x,y):return [p[0]+dx*x-dy*y,p[1]+dy*x+dx*y]
  def nextspan(a,b):
   if self.rim and math.dist(self.rim[-1],a)>.018:
    self.flank(self.rim[-1],a)
    self.rim.append(a)
   if not self.rim:self.rim.append(a)
   self.rim.append(b)
   return self.span(a,b)
  pitch=L/count
  for k in range(count):
   start=pitch*k
   edge=pitch*.266
   left=height(start+edge*.56);mid=height(start+pitch*.515);right=height(start+pitch-edge*.56)
   y0,y1,y2=round(left,2),round(mid,2),round(right,2)
   # Split staggered blocks into paired mirror-image loggias, interrupted
   # by the central pier of three window stacks and the ochre stripe.
   for ix,(u,v,y) in enumerate([(0,edge,y0),(edge,pitch-edge,y1),(pitch-edge,pitch,y2)]):
    gap=nextspan(at(start+u,y),at(start+v,y))
    self.sills(gap,self.top)
    if ix==1:
     self.panel_bay(gap,3,[1.58,1.48,1.58])
    else:
     z=max(1.05,min(2.10,depth+.38*(y-mid)))
     self.balcony(gap,ix==0,z)
  if math.dist(self.rim[-1],q)>.011:self.flank(self.rim[-1],q)
  self.rim.append(q)
 def end(self,i,j,full=True):
  p=self.pts[i];q=self.pts[j]
  self.flank(p,q,full)
  self.rim.extend([p,q])
 def finish(self):
  v=[]
  for p in self.rim:
   if not v or math.dist(v[-1],p)>.011:v.append(p)
  if math.dist(v[-1],v[0])<.012:v.pop()
  self.roof(v,self.top)
  assert self.bank==12
  # First storey and basement track the original footprint vertex for vertex.
  # This preserves the exact collision envelope underneath the balcony slabs.
  self.suspended=False
  z=self.z0+self.slab
  self.roof(v,z-.017)
  self.roof(self.pts,z-.024)
  if self.address=='49':
   blank={9,19,33,51}
   plates=(9,33)
  else:
   blank={11,31,53,65}
   plates=(31,65)
  for k in range(len(self.pts)):
   L=self.start(k)
   self.sills(L,z)
   n=0 if k in blank or L<2.28 else max(1,round(L/3.26))
   if k in av_entries[self.data_key]:
    self.lobby(L,av_entries[self.data_key].index(k)+1)
   elif self.data_key==94511646 and k==32:
    # The first bay at the northwest corner has a broad ground-floor
    # enclosure. Keep its pale apron over the original dark plinth.
    w=.461*L
    self.regular(w,L-w,1,1,self.white,z,[1.524],air=0)
    self.stone(w*.5,self.z0,w,.862,'e5e2d8',5,-.019)
    self.stone(w*.5,3.468,w,z-3.468,'d2d1c7',23,u=(0,w))
    self.aperture(w*.5,1.956,w,1.512,style=42)
    for x in (.049,w-.049):self.block(x,1.107,.093,2.391,'e6e3da',5,-.017,.173,11)
    self.block(w*.5,1.862,w+.041,.085,'968778',19,-.018,.236)
    self.block(w*.5,3.419,w,.069,'655e54',19,-.014,.114)
    for x in (w/3,w*2/3):self.block(x,1.955,.069,1.515,'6b5d50',19,.082,.074,11)
   else:
    self.regular(0,L,n,1,self.white,z,[1.524,1.492,1.606],air=0)
    # The street plates sit on the blank gables, clear of the glass.
    if k in plates:self.address_plate(L-1.637 if k==plates[0] else 1.625,2.96)
  return self.f

def av_49(data):
 a=av_P44(data)
 # Northern two sections sit closer to the road than the southern four.
 a.courtyard(0,9);a.end(9,10)
 a.panel_run(10,19,2,1.32);a.end(19,20)
 a.panel_run(20,33,4,1.29);a.end(33,34)
 a.courtyard(34,51);a.end(51,0)
 return a.finish()

def av_51(data):
 a=av_P44(data)
 # Four sections on the north wing followed by two stepped sections to
 # the southeast. The exposed end plate is immediately above the bus stop.
 a.courtyard(0,5);a.end(5,6,False)
 a.courtyard(6,11);a.end(11,12)
 a.courtyard(12,31);a.end(31,32)
 a.panel_run(32,53,4,1.41);a.end(53,54)
 a.panel_run(54,59,1,1.31);a.end(59,60,False)
 a.panel_run(60,65,1,1.08);a.end(65,0)
 return a.finish()

def avenue_colliders(data):
 """Extra ground projections for the site layout. No Blender import required.

 The crown and upper-storey overhangs leave the passage beneath them open.
 Each returned ring shares the same local east/north frame as data['outline'].
 """
 import math
 if data['id'] not in (94511643,95867660):return []
 pts=data['outline']
 rings=[]
 def length(k):return math.dist(pts[k],pts[(k+1)%len(pts)])
 def bay(k,x,w,d,bow=False):
  p=pts[k];q=pts[(k+1)%len(pts)];L=length(k)
  dx=(q[0]-p[0])/L;dy=(q[1]-p[1])/L
  def vertex(t,v):
   u=x+(t-.5)*w
   return [round(p[0]+u*dx-v*dy,3),round(p[1]+u*dy+v*dx,3)]
  strip=[vertex(0,.04)]
  for t in ([0,.25,.5,.75,1] if bow else [0,1]):
   strip.append(vertex(t,-d-(2.10*t*(1-t) if bow else 0)))
  strip.append(vertex(1,.04))
  rings.append(strip)
 if data['id']==94511643:
  bay(2,length(2)-2.02,4.04,.91,True)
  bay(6,2.02,4.04,.91,True)
 else:
  L=length(0);w=L*.149;stride=(L-2*w)/3
  bay(0,stride+.5*w,w,.57)
  x=L-stride-.5*w
  bay(0,x,w,.934)
  bay(0,x-.68,1.435,1.836)
  bay(1,length(1)*.5,length(1),.31)
  L=length(2);middle=L*.25;end=(L-middle-L*.316)*.5
  bay(2,L/2,middle,.591,True)
  bay(2,end*.51,7.12,1.259)
  bay(2,end*.51-2.47,1.435,2.138)
 return rings


def av_duct(f,x,y,z,h):
 # Twin exhausts with flashing at the membrane and metal cowls.
 f.box(x,y,z-.005,1.74,1.084,.078,'4b4d4d',19,31)
 f.box(x,y,z+.072,1.385,.828,h*.66,'a19d91',5,31)
 f.box(x,y,z+.073+h*.66,1.311,.747,h*.32,'3d4240',19,31)
 f.box(x,y,z+.075+h*.98,1.487,.953,.097,'858884',19)
 for d in [-1,0,1]:f.box(x+.591*d,y,z+.069+h*.66,.061,.836,h*.33,'818280',19,15)

def av_roofing(f,outline,z):
 """Seams and turned-up edges on the flat bituminous roof.

 Clip narrow longitudinal strips to the actual deck. Both plate shapes
 on the stepped brick corner get their own orientation and parapets.
 """
 edges=list(zip(outline,outline[1:]+[outline[0]]))
 longest=max(edges,key=lambda pair:math.dist(*pair))
 p,q=longest
 L=math.dist(p,q);dx=(q[0]-p[0])/L;dy=(q[1]-p[1])/L
 local=[((x-p[0])*dx+(y-p[1])*dy,(y-p[1])*dx-(x-p[0])*dy) for x,y in outline]
 f.frame(*p,atan2(dy,dx))
 sides=list(zip(local,local[1:]+[local[0]]))
 base=math.floor(min(v for u,v in local));end=math.ceil(max(v for u,v in local))
 for i in range(base,end):
  v=i+.493
  cuts=sorted(a+(b-a)*(v-y)/(Y-y) for (a,y),(b,Y) in sides if (y>v)!=(Y>v))
  for x,X in zip(cuts[::2],cuts[1::2]):
   if X-x<.539:continue
   x+=.121;X-=.121
   h=z+.017
   f.face([(x,v-.019,h),(X,v-.019,h),(X,v+.019,h),(x,v+.019,h)],'565957',19)
   t=x+2.2+(i*3.91)%8.02
   while t<X-.21:
    for low,high in [(v-.431,v-.021),(v+.021,v+.431)]:
     f.face([(t,low,h),(t+.033,low,h),(t+.033,high,h),(t,high,h)],'535556',19)
    t+=9.27
 for k,(a,b) in enumerate(edges):
  L=math.dist(a,b)
  if L<.082:continue
  f.frame(*a,atan2(b[1]-a[1],b[0]-a[0]))
  f.box(L*.5,.096,z-.013,L+.039,.19,.221,'777875',5,15)
  # Turn each adjacent coping sheet over the previous sheet at the corner.
  overlap=.006*(2 if k==len(edges)-1 and not k%2 else k%2)
  f.box(L*.5,.083,z+.192+overlap,L+.064,.259,.056,'94958f',19,31)
  f.box(L*.5,.219,z+.011,L,.088,.079,'525452',19,17)
 f.frame()


def avenue_footprint(ident,face):
 """Clip the walkable recesses at Frunze 45 from the collision volume only.

 The roof, survey ring, terrain grading pad and map labels keep the full
 footprint. Edges 9 and 0 face the avenue and the short return. Coordinates
 share the Blender face frames. The four cuts end at the door or back wall.
 """
 if ident!=99779099:return face
 from math import dist
 from shapely.geometry import Polygon
 points=list(face.exterior.coords)
 assert len(points)==11 and 37.94<dist(points[9],points[0])<38.04
 def recess(k,left,right,inside):
  a,e=points[k:k+2]
  length=dist(a,e)
  dx,dy=(e[0]-a[0])/length,(e[1]-a[1])/length
  return Polygon([(a[0]+x*dx-y*dy,a[1]+x*dy+y*dx)
                  for x,y in ((left,-.5),(right,-.5),(right,inside),(left,inside))])
 for limits in ((9,.476,2.681,2.928),(9,3.295,5.787,.762),
                (9,35.938,37.614,6.204),(0,7.55,9.307,1.482)):
  face=face.difference(recess(*limits))
 assert face.geom_type=='Polygon' and face.is_valid
 return face
