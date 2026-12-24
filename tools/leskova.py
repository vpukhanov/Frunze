"""The unfinished seven-storey block on Leskova. See the panorama links in SOURCES.md."""
def leskova_lattice(f):
 """Tapered red and off-white silhouette above the south roof.

 Estimates follow the two street elevations and the visible patch on the
 2025 roof. See architecture/leskova_evidence.md for the fit and limits.
 """
 f.frame(-161.76,117.91,.568)
 red,white,dark='a54d3f','d3c9b7','673f38'
 deck,cap=25.91,52.61
 corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
 def half(z):return .631+1.096*(cap-z)/(cap-deck)
 def at(i,z):
  x,y=corners[i%4];r=half(z)
  return (x*r,y*r,z)
 # Four individual feet bear on the existing flat roofing.
 for i in range(4):
  u,v,z=at(i,deck+.275)
  f.box(u,v,deck-.014,.754,.745,.281,'918c80',5)
  f.box(u,v,deck+.267,.452,.452,.064,dark,19)
  for dx in (-.134,.134):
   for dy in (-.134,.134):f.box(u+dx,v+dy,deck+.317,.038,.038,.101,'62564c',19)
 # The intervals narrow on the way up. An alternating diagonal always
 # lands at a horizontal or the next corner of the lattice.
 for j in range(15):
  def level(k):
   t=k/15
   return deck+.316+(cap-deck-.316)*t*(1.37-.37*t)
  a,b=level(j),level(j+1)
  paint=red if j<3 or 6<=j<10 or j>=13 else white
  for i in range(4):
   f.tube(at(i,a),at(i,b),.061 if j<8 else .053,paint,19,6)
   k=(i+j)%2
   f.tube(at(i+k,a),at(i+1-k,b),.029,paint,19,4)
   f.tube(at(i,b),at(i+1,b),.032,paint,19,4)
   if j in (2,5,9,12):
    x,y,_=at(i,b)
    f.box(x,y,b-.071,.157,.157,.151,dark if j in (2,9) else 'a6a197',19)
 # Top outline, overhanging platform and the short diagonal above it.
 for y in (-1.389,-.661,.661,1.389):
  f.box(0,y,cap-.158,3.631,.107,.178,dark,19)
 f.box(0,0,cap,3.87,3.73,.155,'7f4640',19)
 for sign in (-1,1):
  for direction in range(2):
   def pos(x,z):
    return (x,sign*1.831,z) if direction else (sign*1.889,x,z)
   l=1.891 if direction else 1.836
   for k in range(5):
    x=sign*(-l+2*l*k/5) if direction else -sign*(-l+2*l*k/5)
    f.tube(pos(x,cap+.124),pos(x,cap+1.154),.029,red,19,5)
   for z in (.635,1.154):f.tube(pos(-l,cap+z),pos(l,cap+z),.031,red,19,5)
 f.tube((0,0,cap+.155),(0,0,cap+2.991),.062,'a04b41',19,7,.027,True)
 f.tube((0,0,cap+1.049),(1.763,.08,cap+2.494),.052,red,19,5)
 f.tube((0,0,cap+2.458),(1.763,.08,cap+2.494),.041,red,19,5)
 f.frame()

def leskova_fascia(f, span, k):
 """Four daylight openings per exposed wall above the Frunze windows.

 Keep the pale coping separate. The same pieces are retained by the fitted
 Blender overlay, including both jambs and the sill of each through-opening.
 """
 slots=(.21,.383,.681,.807) if k in (5,13) else (.113,.299,.615,.898)
 if k in (5,7):slots=tuple(1-u for u in slots[::-1])
 start,end,mid=25.72,27.358,26.39
 height,width=.457,.308
 def concrete(x0,x1,z,h,mask):
  f.box((x0+x1)*.5,-.107,z,x1-x0,.296,h,'a39d90',5,mask)
 # Stops at the sides of each void rather than overlapping full-width faces.
 concrete(-.024,span+.024,start,mid-start,47)
 concrete(-.024,span+.024,mid+height,end-mid-height,31)
 cursor=-.024
 for ratio in slots:
  x=span*ratio;left=x-width*.5;right=x+width*.5
  concrete(cursor,left,mid,height,15)
  f.face([(left,-.255,mid),(right,-.255,mid),(right,.041,mid),(left,.041,mid)],
         'a39d90',5)
  f.face([(left,.041,mid+height),(right,.041,mid+height),
          (right,-.255,mid+height),(left,-.255,mid+height)],'a39d90',5)
  f.box(x,-.267,mid-.062,.386,.061,.063,'756d61',19,63)
  cursor=right
 concrete(cursor,span+.024,mid,height,15)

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
  if j in (5,7,11,13):leskova_fascia(f,w,j)
  else:f.box(w/2,-.064,H-.08,w+.03,.17,1.5,ash,5,27)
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
   for x in (() if j in (7,11) else np.arange(1.,w-.52,3.35)):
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
 leskova_lattice(f)
 return f
