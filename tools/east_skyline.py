"""The five apartment buildings immediately east of the walking area.

These façades are viewed from a distance. Broad stacks and roof profiles
have geometry. Small window divisions use the existing glazing atlas.
Refer to east_references.md for image sources and assumptions.
"""

class es_Facade:
 def __init__(self,b,tier,base,crown,stone,skirt,material=6,roof='62615e'):
  self.f=f=Form()
  self.b=b
  self.r=random.Random(b['id']+2557)
  self.p=b['outline']
  self.n=b['levels']
  self.tier=tier
  self.base=base
  self.top=base+tier*self.n+crown
  self.stone=stone
  self.skin=material
  self.skirt=skirt
  f.roof(self.p,self.top,roof)
 def edge(self,k):
  p=self.p[k];q=self.p[(k+1)%len(self.p)]
  self.f.frame(*p,atan2(q[1]-p[1],q[0]-p[0]))
  self.L=math.dist(p,q)
  return self.L
 def shell(self,k,c=None):
  L=self.edge(k);f=self.f;h=self.top
  f.panel(L*.5,0,.02,L,h-.02,c or self.stone,self.skin)
  f.panel(L*.5,-.037,-.23,L,self.base+.241,self.skirt,5)
  f.box(L*.5,.079,h-.12,L+.019,.276,.275,c or self.stone,self.skin,15)
  f.box(L*.5,.07,h+.145+.005*(k%2),L+.064,.328,.079,'817d75',19,31)
  f.panel(L*.5,-.074,h-.202,L,.131,'797970',5)
  return L
 def band(self,x,width,z,h,ink,depth=.036,m=None):
  self.f.panel(x,-depth,z,width,h,ink,self.skin if m is None else m)
 def z(self,j):return self.base+j*self.tier
 def glass(self,x,y,z,w,h,divisions=2):
  self.f.panel(x,y,z,w,h,'ffffff',12,self.r.randrange(32)+(32 if divisions==3 else 0))
 def win(self,x,j,w=1.52,y=-.125,h=1.537,raise_by=.821,sill=False,air=False):
  f=self.f
  z=self.z(j)+raise_by
  f.panel(x,y+.025,z-.058,w+.143,h+.116,'67665f',5)
  self.glass(x,y,z,w,h,3 if w>1.75 else 2)
  if sill:f.box(x,y-.052,z-.072,w+.23,.236,.076,'d7d6cd',0,19)
  if air and j and self.r.random()<.038:
   f.box(x,y-.133,z-.646,.763,.318,.492,'dedad0',5,59)
   f.panel(x-.117,y-.303,z-.611,.374,.37,'80817b',7)
 def rail(self,start,end,z,y=.117):
  f=self.f;n=max(2,round((end-start)/2.31))
  for off in (.209,.447):f.box((start+end)*.5,y,z+off,end-start,.048,.046,'706e63',19,21)
  for i in range(n+1):
   f.panel(start+(end-start)*i/n,y-.023,z,.041,.477,'68685e',19)
 def antenna(self,x,y,h):
  f=self.f;z=self.top
  f.box(x,y,z,.386,.423,.241,'8b8278',5,31)
  f.tube((x,y,z),(x,y,z+h),.035,'696865',19,5)
  for j in range(3):
   f.tube((x-.59-j*.08,y,z+h-.244*j),(x+.59+j*.08,y,z+h-.244*j),.023,'67655c',19,4)
 def entry(self,x,front=0):
  f=self.f
  f.box(x,-front-.571,.009,2.26,1.253,2.784,'777670',5,27)
  f.panel(x,-front-1.218,.134,1.55,2.443,'343b3d',19)
  f.panel(x-.21,-front-1.243,.837,.83,1.51,'62767b',14)
  f.box(x,-front-.92,2.787,3.21,1.94,.182,'484b48',7)
  f.box(x,-front-1.405,-.05,2.3,.861,.229,'878275',5,31)
 def core(self,x,y,w,d,h,c=None):
  f=self.f;z=self.top
  f.box(x,y,z-.014,w,d,h,c or self.stone,5,31)
  f.box(x,y,z+h-.041,w+.339,d+.339,.176,'797876',19,31)
  f.box(x-.571,y,z+h+.129,1.456,1.162,.494,'aca499',5,31)
  f.box(x-.571,y,z+h+.61,1.642,1.249,.085,'8b8a82',19,31)
  for s in (-1,1):
   f.panel(x+w*.229*s,y-d*.5-.028,z+.65,w*.24,.81,'555655',7)
   f.panel(x+w*.229*s,y+d*.5+.028,z+.65,w*.24,.81,'575854',7,reverse=True)
  f.panel(x,y-d*.5-.018,z+.037,1.026,min(2.036,h-.101),'656965',19)
 def vent(self,x,y,w=1.4,d=.946):
  z=self.top
  self.f.box(x,y,z-.012,w,d,.725,'a49b87',5,31)
  self.f.box(x,y,z+.702,w+.171,d+.138,.179,'414749',7,31)
  self.f.box(x,y,z+.864,w+.277,d+.27,.116,'898685',7,31)
 def bay(self,x,w,depth,panes=5,start=0,ink=None,end=None,panel=False,cold=False):
  # Enclosed projecting loggia or long panel-house strip with some open bays.
  f=self.f;c=ink or self.stone
  z0=self.z(start)
  stop=self.n if end==None else end
  top=self.z(stop)+.106
  groups={3:[3],4:[2,2],5:[3,2],6:[3,3],8:[3,2,3]}[panes]
  y=-depth
  f.box(x,y*.5,z0-.084,w,depth,top-z0+.083,c,self.skin,58)
  for j in range(start,stop):
   z=self.z(j);t=self.tier
   solid=c
   if panel:
    common=['bbbab1','bbb9b1','a4a39b','c9c7bc','aaa39b','b7bcbe']
    solid=self.r.choice(['a0b6b6','8faba9','a7bcb9']+common[:1] if cold else common)
   f.panel(x,y,z,w,1.153,solid,self.skin)
   f.panel(x,y-.028,z-.032,w+.017,.098,'97958b',5)
   f.panel(x,y-.026,z+1.127,w,.082,'cecac0',5)
   f.panel(x,y+.033,z+1.187,w,t-1.187,'393a34',5)
   if not panel or self.r.random()>.188:
    a=x-w*.5+.052
    for g in groups:
     width=(w-.104)*g/panes
     self.glass(a+.5*width,y-.012,z+1.186,width-.023,t-1.26,g)
     a+=width
   else:
    self.glass(x+.23,y+.011,z+1.22,1.275,1.204)
    f.panel(x,y-.053,z+1.215,w,.048,'77776c',19)
  f.panel(x,y,top-.178,w,.19,'c4c3bc',5)
  f.box(x,y*.5,top-.014,w+.054,depth+.138,.089,'85847e',19,31)
  for s in (-1,1):f.panel(x+s*(w*.5-.039),y-.051,z0,.083,top-z0,c,self.skin)

def es_15(b):
 # The narrow apartment house across the drive from the courtyard at 19.
 a=es_Facade(b,2.937,.647,1.16,'d7b477','7f7060')
 f=a.f;red='bc7e6c';cream='e5d6b7'
 for k in range(4):
  L=a.shell(k)
  a.band(L/2,L,a.base,a.tier,red)
  a.band(L/2,L,a.z(7),a.top-a.z(7)-.384,red)
  for j in range(1,9):a.band(L/2,L,a.z(j)-.125,.205,cream,.067)
  a.band(L/2,L,a.top-.414,.253,cream,.071)
  if k in (0,2):
   # North gable has three double sash stacks with brickwork around the corner.
   for i in range(3):
    for j in range(8):a.win((.187+.223*i)*L,j,1.44,sill=True,air=True)
   for x in (.315,L-.315):f.box(x,-.092,.7,.124,.156,a.top-.703,'796e61',7,27)
   if k==2:
    # Sloped concrete cover below the last of the three window stacks.
    u=L*.595;v=L*.882
    f.face([(u,-.842,1.433),(v,-.842,.236),(v,-.121,.236),(u,-.121,1.433)],'918d80',5)
    f.face([(u,-.842,-.12),(v,-.842,-.12),(v,-.842,.236),(u,-.842,1.433)],'87827c',5)
    f.box(u,-.475,-.12,.082,.772,1.575,'918d80',5,27)
    for x in [u+.813,u+1.494,u+2.185]:f.panel(x,-.875,.184,.193,.154,'4b4843',7)
  else:
   for u in (.091,.909):
    x=L*u
    a.bay(x,L*.164,.719,5,ink=red)
    for j in range(2,8,2):a.band(x,L*.164-.183,a.z(j)+.072,1.025,'cab487',.763)
    # Glazing wraps around the short outer return at the end of the block.
    sign=-1 if u<.5 else 1
    side=x+sign*(L*.082+.016)
    for j in range(8):
     z=a.z(j)+1.19
     y,Y=(-.701,-.036) if sign>0 else (-.036,-.701)
     f.face([(side,y,z),(side,Y,z),(side,Y,z+1.681),(side,y,z+1.681)],'ffffff',12,atlas(a.r.randrange(32)))
     f.panel(x,-.778,a.z(j)+.073,L*.164,.042,'646b60',19)
   for u in (.231,.334,.444,.556,.666,.769):
    for j in range(8):
     if j==0 and k==1 and u==.444:continue
     a.win(u*L,j,1.574,sill=True,air=True)
   if k==1:
    a.entry(L*.45)
    a.core(L*.494,4.007,6.4,5.529,2.3,'c3b69c')
    for u in (.215,.755):
     a.vent(u*L,8.26,3.49,2.67)
     a.vent(u*L,11.36,2.71,1.416)
   for u in (.187,.813):f.box(u*L,-.121,.103,.109,.154,a.top-.163,'887a66',19,27)
 return f

def es_10(b):
 # Берёзки 2. The two broad blank crown sections sit above the yellow brick.
 a=es_Facade(b,2.865,1.512,.465,'d1b36f','754f41')
 f=a.f;cap='e0ded4'
 for k in range(4):
  L=a.shell(k)
  a.band(L/2,L,1.07,.529,'bd9a63')
  a.band(L/2,L,2.008,.115,'d79f36',.083,19)
  if k in (0,2):
   for u in (.178,.285,.653,.765,.871):
    for j in range(10):a.win(u*L,j,1.531,sill=True,air=True)
   for u in (.396,.508):a.bay(u*L,L*.108,.457,4)
   for u,rise in ((.218,2.134),(.776,2.194)):
    f.box(u*L,.204,a.top-.283,L*.358,.547,rise,cap,5,31)
    f.box(u*L,.204,a.top+rise-.296,L*.361,.657,.103,'99998e',19,31)
    a.rail(L*(u-.173),L*(u+.173),a.top+rise-.215,.169)
  else:
   for u in (.259,.741):
    for j in range(10):a.win(u*L,j,1.578,sill=True,air=True)
   for u in (.098,.902):a.bay(u*L,L*.188,.65,6)
   for u in (.399,.601):a.bay(u*L,L*.137,.511,4)
   for j in range(1,10):a.win(L*.5,j,1.115,h=1.23,raise_by=.419)
   if k==3:a.entry(L*.5)
   else:a.win(L*.5,0,1.337)
   for u in (.27,.73):
    f.box(u*L,.14,a.top-.28,L*.177,.44,2.238,cap,5,31)
    f.box(u*L,.14,a.top+1.949,L*.181,.589,.097,'878882',19,31)
  if k==0:
   a.core(.539*L,14.682,8.914,6.811,2.935,cap)
   for u in (.383,.689):a.vent(u*L,10.051,2.86,1.516)
  if k==2:
   for u in (.305,.745):a.vent(u*L,3.251)
 return f


def es_bow(a,x,width,first,count,bulge,open_levels):
 # Baltiyskaya's loggias use a rolled concrete slab projecting beyond the
 # angled wall. The broad stack has two breaks in its continuous glazing.
 f=a.f
 steps=6 if width>5 else 4
 def pos(i):
  u=2*i/steps-1
  return x+u*width*.5,-.18-bulge*(1-u*u)
 for j in range(first,first+count):
  z=a.z(j);h=a.tier
  open_bay=j in open_levels
  if open_bay:a.win(x,j,1.541,h=2.04,raise_by=.296)
  for i in range(steps):
   u,y=pos(i);v,Y=pos(i+1)
   def strip(z0,z1,tint,m=5,front=0,uv=None):
    f.face([(u,y-front,z+z0),(v,Y-front,z+z0),(v,Y-front,z+z1),(u,y-front,z+z1)],tint,m,uv)
   for t,rev in [(0,True),(.133,False)]:
    pts=[(u,y,z+t),(v,Y,z+t),(v,.016,z+t),(u,.016,z+t)]
    f.face(pts[::-1] if rev else pts,'a79f90' if rev else 'd4c8af',5)
   strip(0,.136,'d6c5ab',5)
   if open_bay:
    strip(.136,.56,'d4b27e',6,uv=[(u,0),(v,0),(v,.425),(u,.425)])
    strip(1.075,1.132,'4f514d',19)
    for t in [0,.3333,.6667]:
     f.panel(u+(v-u)*t,y+(Y-y)*t-.017,z+.546,.043,.576,'4d4b42',19)
   else:
    strip(.136,h,'ffffff',12,uv=atlas(a.r.randrange(32)))
    strip(.912,.966,'e0d7c7',19,.018)
    strip(.13,.213,'dfd9c7',19,.023)
    f.panel(u+.028,y-.034,z+.163,.066,h-.18,'e9e4db',19)
   if j==first+count-1:
    strip(h,h+.127,'b8a688',5)
    f.face([(u,y,z+h+.127),(v,Y,z+h+.127),(v,.004,z+h+.127),(u,.004,z+h+.127)],'948e81',19)
 for s in (-1,1):
  f.box(x+s*width*.5,-.136,a.z(first),.11,.289,a.tier*count+.105,'bf9b74',6,27)

def es_baltic(b):
 # Tall tower. Two service floors carry small openings under the apartments.
 a=es_Facade(b,2.965,.459,.879,'d5ac74','785b51',roof='bcb3a4')
 f=a.f;red='c7836e';milk='deb984'
 for k in range(5):
  L=a.shell(k)
  a.band(L/2,L,a.base,2*a.tier,red)
  a.band(L/2,L,a.z(17),a.top-a.z(17)-.161,red)
  for j in range(2,19):
   a.band(L/2,L,a.z(j)-.18,.263,'bb7c68',.053)
  if k in (0,1):
   for j in [0,1]:
    for i in range(6 if k==0 else 4):
     if k==1 and j==0 and i==2:continue
     a.win((i+.5)*(L/(6 if k==0 else 4)),j,.766,h=1.317,raise_by=.782)
  if k==1:
   # Bowed glass across the chamfer. Open guardrails below, amid and above it.
   for u in (.146,.854):
    for j in range(2,19):a.win(u*L,j,1.943,air=True)
   es_bow(a,L*.5,.469*L,2,17,1.936,{7,8,17,18})
   f.panel(.652*L,-.141,.269,2.16,2.439,'47433d',7)
   f.box(.652*L,-.453,2.633,2.86,1.175,.142,'686b69',7,31)
  elif k==0:
   for u in (.128,.516,.698,.94):
    for j in range(2,19):a.win(u*L,j,1.803,air=True)
   for u in (.22,.611):
    a.band(u*L,.078*L,a.z(2),a.tier*15,red,.081)
   a.bay(.333*L,.19*L,.682,6,2,ink=milk)
   es_bow(a,.832*L,L*.122,2,17,.958,{3,6,9,12,15,18})
   for j in range(2,19):a.band(L*.333,L*.189,a.z(j)+.122,.902,red if j%2==0 else milk,.747)
   a.core(.836*L,9.269,6.762,6.305,3.433,'c8ab8b')
   a.vent(.261*L,5.236,1.661,1.178)
   for u in (.687,.972):a.vent(u*L,7.307,1.746,1.329)
  elif k==3:
   for u in (.115,.208,.386,.549,.713,.902):
    for j in range(19):
     if j==0 and u==.549:continue
     a.win(L*u,j,1.52 if j>1 else .83,air=True)
   for u in (.306,.626,.812):
    a.bay(L*u,.101*L,.598,5,2,ink=milk)
   a.band(L*.468,L*.071,a.z(2),a.tier*17,red,.064)
   for j in range(2,19):a.win(L*.468,j,1.286,h=1.292)
   a.entry(L*.549)
   for u in (.343,.766):a.vent(u*L,4.239,1.839,1.113)
  elif k==4:
   for u in (.201,.446,.735):
    for j in range(2,19):a.win(L*u,j,1.628)
   a.band(.326*L,.068*L,a.z(2),15*a.tier,red,.069)
  # The narrow southeast wall at k=2 is blank.
 return f

def es_corner_cafe(a,L):
 # Low blue café under the stair stack at the chamfer.
 f=a.f
 mid=L*.565
 f.box(L*.515,-.485,.018,L*.912,1.149,3.418,'41709a',5,31)
 f.box(L*.515,-.559,3.351,L*.942,1.489,.287,'534138',7,31)
 f.panel(L*.515,-1.329,3.319,L*.936,.134,'ce7439')
 for u,w in ((.271,.327),(.781,.18)):
  x=u*L
  f.panel(x,-1.092,1.199,w*L,1.56,'c8c6b5',5)
  f.panel(x,-1.122,1.274,w*L-.161,1.411,'526166',14)
  for j in range(8):f.panel(x+w*L*((j+.5)/8-.5),-1.155,1.263,.061,1.453,'d2cab2',19)
 f.box(mid,-1.475,.279,2.776,1.99,2.684,'955541',6,27)
 f.panel(mid,-2.499,.521,2.166,2.485,'343537',7)
 f.box(mid,-1.973,2.978,4.31,2.114,.24,'403b35',7)
 f.box(mid,-2.85,3.199,3.941,.311,.886,'d67536',19,31)
 f.panel(mid,-3.025,3.272,2.436,.682,'e3daca',5)
 # Plain lettering fitted to the orange fascia.
 letters=[
  [(0,0,0,1),(0,.5,.75,1),(0,.5,.75,0)],
  [(0,0,.4,1),(.4,1,.81,0),(.18,.4,.65,.4)],
  [(.4,0,.4,1),(0,.73,.4,.85),(.4,.85,.81,.73),(.81,.73,.81,.27),(.81,.27,.4,.15),(.4,.15,0,.27),(0,.27,0,.73)],
  [(0,0,0,1),(0,1,.75,1),(0,.53,.66,.53),(0,0,.75,0)]]
 for m,letter in enumerate(letters):
  for x,y,X,Y in letter:
   dx=(X-x)*.395;dz=(Y-y)*.533
   v=.036/hypot(dx,dz)
   u=mid+(m-1.5)*.494+(x-.38)*.395;z=3.346+y*.533
   f.face([(u-v*dz,-3.049,z+v*dx),(u+v*dz,-3.049,z-v*dx),(u+dx+v*dz,-3.049,z+dz-v*dx),(u+dx-v*dz,-3.049,z+dz+v*dx)],'433d39')
 # Curved crest and the handrails either side of four external steps.
 for i in range(12):
  def crest(j):
   t=pi*(1-j/12)
   return mid+1.321*cos(t),4.069+1.122*sin(t)
  p,h=crest(i);q,H=crest(i+1)
  f.face([(p,-3.012,4.024),(q,-3.012,4.024),(q,-3.012,H),(p,-3.012,h)],'c76931')
  f.face([(p,-3.021,h-.091),(q,-3.021,H-.091),(q,-3.021,H),(p,-3.021,h)],'dccba8')
 for i in range(4):f.box(mid,-3.615+.32*i,.147*i,3.348,.424,.153,'91877a',5,31)
 for sign in (-1,1):
  x=mid+1.511*sign
  f.tube((x,-3.591,1.098),(x,-2.618,1.581),.043,'4d4944',7,5)
  for i in [0,3]:f.box(x,-3.591+i*.324,.147*i,.067,.067,1.109,'50514c',7,27)


def es_panel(b):
 short=b['id']==88435988
 # 55 and 33 abut at the corner. Match their parapets despite the slight
 # difference in mean terrain elevation at the two ends of the block.
 a=es_Facade(b,2.804,1.024+(.42 if short else 0),.81,'aaa08a','858177',23)
 f=a.f
 def seam(x,w,deep=.068):
  f.panel(x,-deep,a.base,w,a.top-a.base,'d1cec0',5)
 def stacked(x,w,front=False,cols=6):
  # Window bays on the street face are framed by light precast seams.
  for j in range(9):
   for i in range(cols):
    u=x+(i+.5)*w/cols
    a.win(u,j,1.985 if i==0 or i==cols-1 else 1.439,air=True)
   if front:
    f.panel(x+w/2,-.057,a.z(j),w,.112,'d6d3c4' if j<5 else 'bcb6a8',5)
  if front:
   for i in range(cols+1):seam(x+i*w/cols,.123)
 def broad(x,w,parts,cold=False):
  for j in range(parts):
   a.bay(x+(j+.5)*w/parts,w/parts-.043,.452 if not cold else .623,
         5 if w/parts>4.32 else 4,panel=True,cold=cold)
  for side in [-1,1]:
   f.box(x+w*.5+side*(w*.5-.086),-.198,a.base,.164,.813,a.top-a.base,'a49b85',23,27)
 for k in range(len(a.p)):
  if k==0:continue
  L=a.shell(k)
  if not short and k==3:
   a.rail(.12,L-.12,a.top+.194)
   for u in [.173,.71]:a.antenna(u*L,4.411,2.204 if u<.5 else 1.818)
   # Five bands of enclosed loggias alternating with six plain windows.
   group=.0914*L
   span=(L-group*5)/4
   for i in range(5):
    x=i*(group+span)
    broad(x,group,3)
    if i<4:stacked(x+group,span,True)
  elif short and k==2:
   a.rail(.12,L-.12,a.top+.194)
   a.antenna(.684*L,4.983,2.593)
   group=L*.234
   span=(L-2*group)*.5
   broad(0,group*.5,1,True)
   stacked(group*.5,span,True,4)
   broad(L*.5-group*.5,group,2,True)
   stacked(L*.5+group*.5,span,True,4)
   broad(L-group*.5,group*.5,1,True)
  elif (short and k==4) or (not short and k==1):
   stairs=2 if short else 4
   step=L/stairs
   for j in range(stairs):
    lo=j*step
    x=lo+step*.5
    for s in (-1,1):
     stacks=2 if short else 3
     for m in range(stacks):
      u=x+s*(.09+(.252/(stacks-1))*m)*step
      for level in range(9):a.win(u,level,1.541,air=True)
     a.bay(x+s*step*.425,step*.14,.61,3 if short else 4,start=1,panel=True)
    for level in range(1,9):a.win(x,level,1.364,h=1.366,raise_by=.269)
    a.entry(x)
    a.core(x,6.886,5.339 if short else 6.171,4.001,2.093,'a19884')
    a.vent(x-step*.314,6.056)
    a.vent(x+step*.284,5.327)
  elif short and k==1:
   # Distinct pale blue return with a stack of individual open balconies.
   a.band(L/2,L,a.base,a.top-a.base,'afbdc3',.068,5)
   for i in range(1,9):
    for u in (.249,.749):a.win(u*L,i,1.937)
    a.win(.5*L,i,1.579,h=1.714,raise_by=.673)
    if 2<=i<=7:
     z=a.z(i)
     f.box(.5*L,-.618,z,3.744,1.32,.168,'908d86',5,59)
     f.box(.5*L,-1.217,z+.167,3.676,.154,.896,'86a7ac',5,27)
     f.box(.5*L,-1.214,z+1.059,3.69,.172,.079,'536b6d',19,27)
     for s in (-1,1):f.box(.5*L+s*1.779,-.67,z+.161,.126,1.094,.871,'8ba7ac',5,27)
     if i in [6,7]:
      a.glass(.5*L,-1.194,z+1.139,3.642,1.671,3)
   es_corner_cafe(a,L)
   for x in [.147,L-.147]:f.box(x,-.19,.085,.194,.203,a.top-.27,'747d7f',19,27)
  else:
   # End plate facing the low houses carries two regular window columns.
   for start in (1,5):
    a.band(L/2,L,a.z(start),a.tier*3,'aeaead',.068,23)
   for i in range(9):
    for u in (.366,.598):a.win(u*L,i,1.556)
 return f

def east_building(b):
 """Claim only the five exterior blocks. Courtyard models own No. 19."""
 key=b['id']
 if key==103101982:return es_15(b)
 if key==1148487682:return es_10(b)
 if key==88435932:return es_baltic(b)
 if key in (88435988,601207668):return es_panel(b)
 return None

