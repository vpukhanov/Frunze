"""Additional road cars lofted in longitudinal stations.
All dimensions in metres, front +X, axle contact plane z = 0.
"""
def profile_car(kind,far=False):
 f=Form()
 # width at the belt, half length, roof, half wheelbase, tire, belt height, sill
 W,L,H,A,R,B,S={
 'Liftback':(.906,2.331,1.459,1.371,.317,.892,.161),
 'Estate':(.907,2.343,1.491,1.388,.331,.918,.172),
 'SUV':(.941,2.283,1.708,1.348,.361,1.008,.221),
 'City':(.838,1.981,1.522,1.228,.304,.871,.155)
 }[kind]
 # Normalized X, fraction of cabin rise. Last pillar and rear glass vary by body.
 cabin={
 'Liftback':[(-.825,.02),(-.699,.16),(-.5,.66),(-.37,.876),(-.233,.97),(-.102,1),(.095,.964),(.203,.841),(.337,.462),(.488,.069),(.536,.006)],
 'Estate':[(-.882,.02),(-.841,.55),(-.743,.927),(-.615,.973),(-.484,.984),(-.19,1),(.096,.962),(.21,.81),(.349,.431),(.488,.068),(.534,.006)],
 'SUV':[(-.911,.02),(-.847,.57),(-.767,.852),(-.698,.947),(-.484,.98),(-.103,1),(.127,.965),(.222,.88),(.284,.728),(.447,.15),(.492,.006)],
 'City':[(-.9,.02),(-.816,.6),(-.711,.865),(-.533,.978),(-.24,1),(.035,.968),(.159,.85),(.24,.681),(.469,.105),(.536,.006)]
 }[kind]
 dark='1d2326';tyre='222323';chrome='bfc1bb';glass='33414c'
 sport=kind=='SUV'
 def interp(t):
  for i in range(len(cabin)-1):
   x,a=cabin[i];y,b=cabin[i+1]
   if x<=t<=y:return a+(b-a)*(t-x)/(y-x)
  return .006
 # The actual body side is trimmed around both wheels.
 def stations():
  if far:return [-1,-.93,-.82,-.702,-.414,-.1,.157,.286,.47,.72,.91,1]
  a=[-1,-.985,-.95,-.88,-.55,-.32,-.10,-.07,.0,.25,.53,.771,.88,.951,.985,1]
  a+=[u for u,v in cabin]
  if not far:
   for sx in [-1,1]:
    for i in range(11):
     a.append((sx*A+(R+.041)*cos(i*pi/10))/L)
    for s in [-1,1]:a.append((sx*A+s*(R+.067))/L)
  r=[]
  for t in sorted(a):
   if not r or t>r[-1]+.003:r.append(t)
  return r
 def side(t,s):
  x=t*L
  arch=abs(abs(x)-A)
  bottom=R+.003+sqrt(max(0,(R+.041)**2-arch*arch)) if arch<R+.042 and not far else S
  # Automotive shoulder, rear haunch, door recess and rounded bumpers.
  y=s*(W-.192*abs(t)**18-.032*abs(t)**6-.026*math.exp(-9*t*t))
  belt=B-.196*max(0,t)**3-.072*max(0,-t)**7-.042*t
  h=max(.032,(H-belt)*interp(t))
  top=belt+h
  edge=y-s*(.038+.157*interp(t))
  sidewall=[(x,y*.933,bottom),(x,y*.965,bottom+(belt-bottom)*.145),(x,y*.993,bottom+(belt-bottom)*.32),
   (x,y*.987,bottom+(belt-bottom)*.631),(x,y*1.003,bottom+(belt-bottom)*.834),
   (x,y,belt-.012),(x,y*.966,belt+.006),
   (x,edge+s*.042*interp(t),belt+h*.739),(x,edge,belt+h*.913),(x,edge*.958,belt+h*.975),
   (x,edge*.72,top),(x,0,top+.022)]
  if far:return [sidewall[i] for i in (0,4,6,8,11)]
  return sidewall
 stop=stations()
 for sign in (-1,1):
  path=[side(t,sign) for t in stop]
  for i,(a,b) in enumerate(zip(path,path[1:])):
   t=.5*(stop[i]+stop[i+1])
   pane=interp(t)>.106
   screen=t>.199 or t<(-.382 if kind=='Liftback' else -.762)
   post=(-.101<t<-.065 or (kind in ['SUV','Estate'] and -.55<t<-.484))
   for j in range(1,len(a)):
    color,mode=white,21
    if far:
     if j==3 and pane or j==4 and screen and pane:color,mode=glass,14
    else:
     if j==1:color,mode=('292b2d',0) if sport else ('b7b9b8',21)
     if j in (7,8) and pane:
      color,mode=(dark,0) if post else ((white,21) if screen else (glass,14))
     if j in (10,11) and screen and pane:color,mode=glass,14
     if j==9 and pane:color,mode=(white,21) if screen else ('303439',13)
    f.face([a[j-1],b[j-1],b[j],a[j]],color,mode)
   if not far and -.63<t<.448:
    f.tube(a[6],b[6],.010,chrome if kind!='City' else dark,13,4)
  a=path[0];b=path[-1]
  for end,panel in [(-1,a),(1,b)]:
   for j in range(len(panel)-2):
    u,v=panel[j],panel[j+1]
    f.face([u,v,(v[0],0,v[2]),(u[0],0,u[2])],white if j else dark,21 if j else 0)
   f.face([panel[-2],panel[-1],(panel[-2][0],0,panel[-2][2])],white,21)
  if far:
   for x in [-A,A]:f.tube((x,sign*(W-.19),R),(x,sign*(W+.018),R),R,tyre,0,8,caps=True)
   continue
  for sx in [-1,1]:
   x=sx*A
   def arc(theta,amount,dep):return (x+amount*cos(theta),sign*dep,R+.008+amount*sin(theta))
   def ring(radius,other,y,y2,colr,mode=0,m=22):
    for j in range(m):
     t=2*pi*j/m;q=2*pi*(j+1)/m
     f.face([arc(t,radius,y),arc(q,radius,y),arc(q,other,y2),arc(t,other,y2)],colr,mode)
   # Tread, rolled sidewall, rim, rotor and split spokes.
   ring(R*.985,R*.985,W-.224,W-.063,'191b1c')
   ring(R*.985,R*.925,W-.063,W-.023,tyre)
   ring(R*.925,R*.844,W-.023,W-.012,'2a2c2e')
   ring(R*.844,R*.675,W-.012,W-.023,'232526')
   ring(R*.675,R*.641,W-.023,W-.015,chrome,13)
   ring(R*.641,R*.60,W-.015,W-.048,'808383',13)
   f.tube((x,sign*(W-.062),R+.008),(x,sign*(W-.053),R+.008),R*.618,'32373b',0,20,caps=True)
   f.tube((x,sign*(W-.062),R+.008),(x,sign*(W-.013),R+.008),R*.148,'989d9f',13,10,caps=True)
   for j in range(5 if not sport else 6):
    t=j*2*pi/(5 if not sport else 6)
    for k in [-1,1]:
     f.face([arc(t-.24,.047,W-.016),arc(t+.24,.047,W-.016),arc(t+k*.248+.076,R*.653,W-.019),arc(t+k*.248-.075,R*.653,W-.019)],chrome,13)
   for j in range(12):
    t=j*pi/12;u=t+pi/12
    f.face([arc(t,R+.038,W-.105),arc(u,R+.038,W-.105),arc(u,R+.038,W-.006),arc(t,R+.038,W-.006)],'1d2022')
    f.face([arc(t,R+.038,W-.006),arc(u,R+.038,W-.006),arc(u,R+.068,W-.008),arc(t,R+.068,W-.008)],'3f4244' if sport else 'e7e7e7',0 if sport else 21)
  for t in [-.11,.393]:
   p=side(t,sign)
   for j in range(1,6):f.tube(p[j],p[j+1],.0054,dark,0,4)
  for t in [-.453,-.04]:
   x,y,z=side(t,sign)[4]
   f.box(x,y,z-.034,.181,.045,.032,chrome,13)
  mirror=side(.337,sign)[6]
  x,y,z=mirror
  f.tube((x,y,z+.017),(x-.04,y+sign*.146,z+.097),.027,dark,0,6)
  f.box(x-.068,y+sign*.183,z+.091,.136,.182,.094,white,21)
  f.box(x-.142,y+sign*.182,z+.11,.015,.173,.064,'90a1ab',14)
  if kind in ('SUV','Estate'):
   for j in range(8):
    u=-.614+.088*j;v=u+.088
    f.tube((L*u,sign*.556,side(u,sign)[-2][2]+.047),(L*v,sign*.556,side(v,sign)[-2][2]+.047),.024,'444545',13,6)
 # Dark undertray secured behind the wheel wells.
 f.box(0,0,S,.95*L*2,1.29,.135,'222325')
 for front in (1,-1):
  f.frame(0,0,front*pi*.5)
  z=S+.271
  if far:
   f.box(0,-L-.01,z+.13,1.318,.032,.135,'898e8a' if front>0 else 'a63d32',13,15)
   continue
  if front>0:
   f.box(0,-L-.012,z-.186,1.24,.046,.141,'1f2124')
   for i in range(3):f.box(0,-L-.04,z-.165+i*.042,1.199,.014,.012,'444749')
   f.box(0,-L-.011,z+.017,.865,.037,.171,'25272b')
   for i in range(3):f.box(0,-L-.038,z+.046+i*.061,.854,.014,.011,chrome,13)
   f.tube((0,-L-.039,z+.118),(0,-L-.056,z+.118),.061,chrome,13,9,caps=True)
  else:
   f.box(0,-L-.023,z+.186,1.27,.045,.018,chrome,13)
   f.box(0,-L-.013,z-.178,1.32,.044,.07,'26292b')
  for s in (-1,1):
   h=z+(.112 if front>0 else .208)
   x=s*.424;y=s*.667;u=s*(W-.029)
   paint='cbddd9' if front>0 else '9e2419'
   light='fdf5de' if front>0 else 'e74832'
   f.face([(x,-L-.06,h-.056),(y,-L-.038,h-.044),(u,-L+.134,h+.028),(u,-L+.218,h+.147),(y,-L-.049,h+.083),(x,-L-.061,h+.041)],paint,13)
   f.tube((x,-L-.065,h+.018),(y,-L-.064,h+.062),.014,light,16,5)
   f.tube((y,-L-.057,h+.062),(u,-L+.176,h+.118),.015,light,16,5)
   f.box(.612*s,-L-.043,S+.158,.126,.025,.051,'e6e3d3' if front>0 else 'ad2b25',13)
  f.panel(0,-L-.062,z-.065,.516,.105,white,11,30)
 f.frame()
 return f

