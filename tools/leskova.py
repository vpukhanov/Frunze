"""The unfinished seven-storey block on Leskova. See the panorama links in SOURCES.md."""
def construction_block(b):
 f=Form();rng=random.Random(920041902)
 pts=b['outline'];storey=3.49;floor=1.86;z7=floor+storey*6;H=z7+3.05
 ash='a19c8c';ochre='b99861';dark='362f2b';steel='585750';orange='a65636'
 def glass(x,z,w,h,cols,rows):
  f.box(x,-.124,z,w,.235,h,'303334',0,27)
  for j in range(cols):
   u=x-w*.5+(j+.5)*w/cols
   for i in range(rows):
    v=z+i*h/rows
    c=rng.choice(['6488af','5579a6','7190ad','5b82ad','738da6'])
    if i%3==0:c='8a9eb6'
    f.panel(u,-.257,v+.033,w/cols-.051,h/rows-.059,c,14)
   f.box(u-w*.5/cols,-.277,z,.048,.053,h,'534336',0,27)
  for i in range(rows+1):f.box(x,-.274,z+i*h/rows,w,.047,.044,'504539',0,27)
 def opening(x,z,empty=False):
  f.panel(x,-.095,z,1.37,1.932,'282629')
  if not empty:
   for s in [-1,1]:f.panel(x+.318*s,-.119,z+.056,.572,1.794,'577497',14)
   f.box(x,-.178,z,1.61,.225,.085,'8c7766',0,27)
  else:
   f.panel(x,-.113,z+.036,1.25,1.83,'342f28')
   f.box(x,-.225,z+.02,1.5,.246,.083,ash)
 for j,p in enumerate(pts):
  q=pts[(j+1)%len(pts)]
  w=math.dist(p,q);a=atan2(q[1]-p[1],q[0]-p[0]);f.frame(*p,a)
  end=j in [14,18,0,4,13,5]
  entry=j==16
  is_front=j in [14,18,16]
  f.panel(w/2,.002,-.35,w,H+.35,orange,6)
  f.box(w/2,-.022,1.56,w,.102,.154,ash,0,27)
  f.box(w/2,-.064,H-.08,w+.03,.17,1.5,ash,5,27)
  f.box(w/2,-.06,H+1.39,w+.08,.27,.16,steel,0,27)
  if w<3.62:continue
  n=max(1,round(w/3.12))
  spacing=w/n
  for k in range(n):
   x=(k+.5)*spacing
   f.panel(x,-.021,.53,1.12,.71,'2e2c29')
   if j not in [14,18,0,4,13,5]:
    f.panel(x,-.042,floor,spacing-.024,storey*6,rng.choice(['bb995f','b5925e','af925f','bc9a62','bea16c']),5)
    if rng.random()<.4 and not entry:
     for z in range(rng.randrange(3)):
      f.panel(x+rng.uniform(-.8,.8),-.057,floor+storey*rng.randrange(5)+.2,rng.uniform(.38,1.5),rng.uniform(.56,1.12),orange,6)
   for i in range(7):
    v=floor+storey*i
    if i==6 and not end:continue
    if is_front and end and 2<=i<=5 and .18*w<x<.82*w:continue
    if entry and abs(x-w*.5)<6.55 and i>=3:continue
    opening(x,v+.85,rng.random()<(.035 if is_front else .28))
  for i in range(7):
   z=floor+storey*i
   f.box(w/2,-.041,z-.21,w,.1,.192,ash if end else '958161',5,27)
   if not end:
    for k in [0,.54,2.82]:
     f.panel(w/2,-.077,z+k,w,.064,'715b40')
  if end:
   if is_front:
    glass(w/2,floor+storey*2+.27,w*.593,storey*4-.49,7,12)
    for i in range(2*n):
     X=(i+.5)*w/(2*n)
     if j==14:f.box(X,-.177,floor,.049,.068,H-floor,steel,0,27)
   for X in [.105,w-.105]:f.box(X,-.082,0,.222,.163,H+.53,ash,5,27)
   f.box(w/2,-.25,H-.27,w+.51,.55,.337,ash,5)
  else:
   # Exposed rail edge and partial dark blue cladding on the upper level.
   k=max(1,round(w/1.36));d=w/k
   f.panel(w/2,-.062,z7,w,H-z7,'343333')
   for t in range(k):
    x=(t+.5)*d
    for i in range(3):
     if i==1 and t%3==1:continue
     f.panel(x,-.185,z7+.12+i*.931,d-.05,.908,'68819d',14)
    f.box(x-.47*d,-.188,z7-.18,.044,.07,3.15,steel,0,27)
   for x in np.arange(1.,w-.52,3.35):
    f.panel(x,-.157,H+.45,.244,.398,'3d3b39')
  if entry:
   h=floor+3*storey-.34
   glass(w/2,h,12.4,z7-h,13,9)
   # Four concrete columns carrying the unfinished entrance slab.
   f.box(w/2,-2.19,h-1.15,15.08,4.81,.94,'a8a395',5)
   f.box(w/2,-2.19,h-.21,15.5,5.09,.233,'aaa99c',5)
   f.box(w/2,-2.17,0,14.35,4.66,1.96,'928b7c',5)
   for u in [-5.37,-3.68,3.68,5.37]:
    f.box(w/2+u,-3.64,1.51,.739,.78,h-2.59,'b5aa8a',5)
   for i in range(10):f.box(w/2,-4.53-i*.335,.067,6.6,.345,(10-i)*.184,'9f9989',5)
   f.panel(w/2,-.32,1.94,3.6,2.9,'3d3329')
   for i in [-1,1]:f.box(w/2+i*1.99,-.34,1.94,.26,.63,3.12,ash,5)
   f.box(w/2,-.35,4.9,4.42,.73,.474,ash,5)
  if j==9:
   # Short portico on the avenue. The detailed catalog fits a separate
   # curtain wall over these same datums.
   f.box(w/2,-2.17,-.185,14.35,4.66,2.145,'918779',5)
   for x in (-5.37,-3.68,3.68,5.37):
    f.box(w/2+x,-3.64,1.92,.739,.78,3.28,'b5aa8a',5)
   f.box(w/2,-2.19,5.2,15.5,5.09,1.08,'a8a395',5)
   for i in range(10):
    f.box(w/2,-4.67-i*.335,-.184,6.6,.34,.357+.1787*(9-i),'9f9989',5)
   f.panel(w/2,-.32,1.94,3.6,2.9,'3d3329')
 f.frame();f.roof(pts,H+.06,'555454')
 for x,y,a,d in [(-147,183,.568,7.4),(-213,146,.568,7.5),(-183,99,.568,6.78),(-120,141,.568,6.8),(-134,166,.568,9.34)]:
  f.frame(x,y,a)
  f.box(0,0,H+.035,d,6.5,2.56,'aa5c3b',6)
  f.box(0,0,H+2.6,d+.15,6.64,.16,'737373',5)
  f.panel(.0,-3.29,H+.49,1.51,1.853,dark,7)
 for j in [2,16]:
  p=pts[j];q=pts[j+1];a=atan2(q[1]-p[1],q[0]-p[0])
  f.frame(*p,a)
  for i in range(6):
   x=6+i*10.5
   f.box(x,6,H,1.15,1.04,1.82,'a0674b',6)
   f.box(x,6,H+1.82,1.34,1.19,.11,'c0b8ae')
 return f
