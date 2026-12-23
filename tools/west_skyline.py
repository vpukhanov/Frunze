"""Skyline west of the garage lanes. See west_references.md for status and observations."""

def west_additions(ways):
 """Rejoin the two phases of the occupied house at 30 Dyadkovskaya.

 The site export contains the open perimeter ways and shared section edges.
 Preserve their surveyed vertices. Use one existing outer way ID per phase.
 """
 result=[]
 for levels,edges in [(14,(86,91,93,89,88,87)),(8,(90,))]:
  pts=[]
  for k in edges:
   edge=list(ways[1467293600+k][0].coords)
   if pts and pts[-1]==edge[-1]:edge.reverse()
   if pts and pts[-1]!=edge[0]:raise ValueError('Disconnected Dyadkovskaya outline')
   pts.extend(edge[1:] if pts else edge)
  if pts[-1]==pts[0]:pts.pop()
  if sum(a[0]*c[1]-a[1]*c[0] for a,c in zip(pts,pts[1:]+pts[:1]))<0:pts.reverse()
  tags={'building':'apartments','building:levels':str(levels),'addr:street':'Дядьковская улица','addr:housenumber':'30'}
  result.append((1467293600+edges[0],[list(q) for q in pts],tags))
 return result


def ws_edge(f,p,i):
 a,b=p[i],p[(i+1)%len(p)]
 f.frame(*a,atan2(b[1]-a[1],b[0]-a[0]))
 return math.dist(a,b)

def ws_cap(f,p,H,unit='a6a29c'):
 """Flat membrane with a raised coping continuous around each roof section."""
 f.frame()
 f.roof(p,H-.281,unit)
 for i in range(len(p)):
  L=ws_edge(f,p,i)
  f.box(.5*L,.034,H-.314,L,.18,.315,'a5a4a0',19,21)
  f.panel(.5*L,-.067,H-.081,L,.097,'61686a')

def ws_plant(f,x,y,h,scale=1):
 # Rooftop service enclosure, cap and two sheet-metal exhausts.
 s=scale
 f.box(x,y,h-.285,s*3.79,s*2.56,s*1.42,'b2aca4',5,31)
 f.box(x,y,h-.285+s*1.42,s*4.02,s*2.78,.13,'585c5a',19,31)
 for offset in (-1.24,1.24):
  f.box(x+s*offset,y,h-.155+s*1.42,.47,.56,.72,'bdb9b0',19,31)
  f.box(x+s*offset,y,h+.565+s*1.42,.64,.69,.104,'525347',19,31)

def ws_win(f,x,z,w=1.53,h=1.46,y=-.093):
 # The atlas already contains the two or three sash frames.
 k=(int(x*21)+int(z*199)+int(x*z*5))%32+(32 if w>1.88 else 0)
 f.panel(x,y,z,w,h,'ffffff',12,k)

def ws_glass(f,x,w,n,H,d=1.07,y=-.065):
 """Smoked floor-to-ceiling loggias with narrow black rails and return glazing."""
 floor=(H-1.074)/n
 base=.398
 black='292f32'
 f.box(x,y-d*.5,base,w,d,n*floor,black,19,59)
 f.box(x,y-d*.5,base+n*floor,w+.071,d+.072,.641,'d9d3c9',19,27)
 bays=max(2,round(w/1.19))
 for i in range(n):
  z=base+floor*i
  for k in range(bays):
   X=x+w*((k+.5)/bays-.5)
   shade=('5d737d','4a5a63','52656c','445158','717879','586068')[(k*9+i*11+int(x)+k*i)%6]
   f.panel(X,y-d-.016,z+.118,w/bays-.042,floor-.169,shade,14)
  f.panel(x,y-d-.031,z+floor*.44,w,.058,black)
  f.panel(x,y-d-.028,z+.188,w,.654,'374554',14)
  for s in (-1,1):
   u=x+s*(w/2+.009)
   f.face([(u,y-.01,z+.12),(u,y-d,z+.12),(u,y-d,z+floor-.09),(u,y-.01,z+floor-.09)],'405058',14)

def ws_balcony(f,x,w,n,H,d=1.15,deep='615f59',bright='d2d0c9',grille=True):
 floor=(H-.962)/n
 f.panel(x,-.051,.39,w,n*floor,deep)
 for k in range(n):
  z=.39+floor*k
  ws_win(f,x,z+.26,w*.53,floor-.61,-.091)
  f.box(x,-.5*d,z,w+.071,d,.186,bright,5,27)
  if not k:continue
  f.panel(x,-d-.022,z+.188,w,.845,'4d5558',14)
  f.panel(x,-d-.035,z+1.025,w,.058,'a1a29d')
  if grille:
   for i in range(5):f.panel(x+w*((i+.5)/5-.5),-d-.034,z+.185,.038,.845,'9fa59e')
 f.box(x,-.5*d,H-.584,w+.093,d,.193,bright,5,27)

def ws_entry(f,x):
 f.box(x,-.236,.12,2.18,.589,2.393,'424746',19,27)
 f.panel(x,-.541,.247,1.526,2.135,'2b353c',14)
 f.panel(x,-.559,.247,.048,2.135,'8a8980')
 f.box(x,-1.283,2.566,3.599,2.724,.419,'d57425',19)
 f.box(x,-1.283,2.97,3.699,2.77,.093,'d6d0c5',19,27)
 for s in (-1,1):f.box(x+1.647*s,-2.468,.078,.092,.096,2.517,'423f3a')
 for k in range(3):f.box(x,-.754-.561*k,.01,2.939,.613,.31-.099*k,'958c80',5,27)

def ws_base(f,L,H,slab='d7d3c8',lower='9c7060',s=5.462):
 f.panel(.5*L,.0,-.524,L,H+.54,slab,19)
 f.panel(.5*L,-.017,.0,L,s,lower,19)
 f.panel(.5*L,-.027,-.234,L,.64,'6d6257',5)
 if L>3:
  f.panel(.5*L,-.032,H-.61,L,.521,slab,19)

def ws_rassvet6(b):
 # 36 Dyadkovskaya. The west leg turns towards the orange entrance canopies.
 f=Form();p=b['outline'];H=21.85;n=8
 ws_cap(f,p,H,'918f8c')
 for i in range(len(p)):
  L=ws_edge(f,p,i)
  ws_base(f,L,H,'e1d9ca','8f6453',5.61)
  if i in (3,9):
   # Large glazed bays separated by the pairs of bedroom windows.
   centers=[L*.17,L*.483,L*.803]
   widths=[L*.215,L*.218,L*.224]
   for x,w in zip(centers,widths):ws_glass(f,x,w,n,H,1.16)
   for j,x in enumerate([L*.032,L*.306,L*.352,L*.624,L*.668,L*.962]):
    for k in range(1 if i==3 and j in (1,4) else 0,n):
     ws_win(f,x,.975+2.59*k,1.36)
   if i==3:
    for x in (L*.316,L*.651,L*.956):ws_entry(f,x)
   else:
    for x in (L*.318,L*.656):
     f.box(x,-.69,.011,2.288,1.549,1.277,'745143',19,31)
  elif i in (5,7):
   ws_glass(f,L*.54,L*.618,n,H,1.21)
   for x in (L*.143,L*.929):
    for k in range(n):ws_win(f,x,.978+2.59*k,1.41)
   if i==5:ws_entry(f,L*.146)
  elif i==4:
   f.panel(L*.449,-.044,.123,3.684,H-.53,'816459',19)
   ws_glass(f,1.633,2.858,n,H,.866)
   for k in range(n):ws_win(f,.768*L,.987+2.59*k,1.438)
  elif i==6:
   ws_glass(f,L*.222,L*.427,n,H,.866)
   for k in range(n):ws_win(f,L*.563,.975+2.59*k,1.497)
  elif i==0:
   for k in range(n):ws_win(f,L-.943,.975+2.59*k,1.367)
 ws_edge(f,p,3)
 for x in (9.336,25.468,42.834):ws_plant(f,x,7.628,H,.812)
 for x in (3.87,17.036,33.799,50.288):f.box(x,7,H-.28,.387,12.343,.31,'ada899',19,31)
 ws_edge(f,p,5);ws_plant(f,10.298,8.002,H,.953)
 return f

def ws_rassvet30(b):
 f=Form();p=b['outline']
 if b['id']==1467293690:
  # The low eastern-return wing was the first section completed.
  H=21.30
  ws_cap(f,p,H)
  for i in range(len(p)):
   L=ws_edge(f,p,i)
   if i==27:continue
   ws_base(f,L,H,'d5d5d0','a27861',5.53)
   if i in (2,6,10):
    ws_glass(f,L/2,L-.092,8,H,.266)
   elif i==26:
    for j in range(3):
     x=L*(j+.5)/3
     ws_glass(f,x-3.907,3.061,8,H,.908)
     ws_glass(f,x+3.907,3.061,8,H,.908)
     f.panel(x,-.051,.41,4.602,H-.711,'b88d71',19)
     for k in range(1,8):ws_win(f,x,.922+2.54*k,1.733)
     ws_entry(f,x)
   elif i==18:ws_glass(f,.5*L,L*.793,8,H,1.07)
   elif L>4:
    for x in [L*.5] if L<8 else [L*.21,L*.72]:
     for k in range(8):ws_win(f,x,.973+2.54*k,1.451)
  ws_edge(f,p,26)
  for x in (7.954,21.271,34.236):ws_plant(f,x,6.707,H,.811)
  return f
 # Main block. The two ten-floor wings flank the fourteen-storey centre.
 mid=[p[j] for j in (0,1,11,12)]
 left=p[1:12];right=p[12:]+p[:1]
 H=38.10;h=27.24
 for ring,cap in ((mid,H),(left,h),(right,h)):ws_cap(f,ring,cap)
 for j,k in ((1,11),(12,0)):
  L=ws_edge(f,[p[j],p[k]],0)
  f.panel(L*.5,.0,h-.24,L,H-h+.241,'d4cec3',19)
  for step in range(4):
   for x in (.22*L,.78*L):ws_win(f,x,h+.813+step*2.643,1.443)
 for i in range(len(p)):
  L=ws_edge(f,p,i)
  hi=i in (0,11)
  n=14 if hi else 10;T=H if hi else h
  if i==8:
   # Visible end of this wing above the adjoining eight-floor section.
   f.panel(L*.5,.028,-1.994,L,h+1.997,'c2b5a6',19)
   f.panel(L*.5,-.012,h-.805,L,.672,'a0715b')
   continue
  ws_base(f,L,T,'dbd9d0','9c735c',10.987)
  if i in (0,11):
   f.panel(L*.5,-.041,.467,7.435,T-.516,'c29d80',19)
   f.panel(L*.5,-.046,T-.965,L,.878,'99664c',19)
   for s in (-1,1):
    x=L*.5+6.266*s
    ws_balcony(f,x,5.066,n,T,1.17,'a09b8e','c4bfb2',False)
    ws_glass(f,L*.5+15.504*s,4.091,n,T,1.075)
    for u in (1.947,10.821,19.369):
     for k in range(1 if i==11 else 0,n):ws_win(f,L*.5+s*u,.95+2.652*k,1.915 if u>10 else 1.387)
    if i==11:ws_entry(f,x)
  elif i in (6,9,16):
   f.panel(L*.5,-.042,.396,L*.234,T-.612,'c4a388',19)
   count=2 if i==9 else 3
   for j in range(count):
    x=(j+.5)*L/count
    if i==9 and j==0:ws_balcony(f,x,4.043,n,T,1.184)
    else:ws_glass(f,x,3.512,n,T,.938)
    for s in (-1,1):
     for k in range(n):ws_win(f,x+s*3.459,.944+2.64*k,1.664)
  elif L>5:
   if L>10:ws_glass(f,L*.209,2.63,n,T,.618)
   if L>8:f.panel(L*.5,-.036,.416,3.12,T-.633,'ad8976',19)
   for x in ([L*.578,L*.831] if L>10 else [.52*L]):
    for k in range(n):ws_win(f,x,.947+2.64*k,1.506)
 ws_edge(f,p,11)
 for x in (14.662,27.618):ws_plant(f,x,6.782,H,1.178)
 for i in (6,16):
  L=ws_edge(f,p,i)
  for x in (8.611,L-8.366):ws_plant(f,x,6.97,h,.849)
 return f


def ws_crane(f,origin,angle,H,length,paint,frame):
 """Simple open lattice tower and jib in the working position."""
 f.frame(*origin,angle)
 f.box(0,0,-.42,6.231,6.231,1.27,'807e76',5,31)
 for s in (-1,1):
  for t in (-1,1):f.box(s*.954,t*.954,.733,.172,.172,H-.733,frame,19,15)
 n=round(H/3.1)
 for k in range(n):
  z=.788+(H-.788)*k/n;v=.788+(H-.788)*(k+1)/n
  a,b=(-.938,.938) if k%2 else (.938,-.938)
  for s in (-.96,.96):
   f.face([(a-.091,s,z),(a+.091,s,z),(b+.091,s,v),(b-.091,s,v)],frame,19)
   f.face([(s,b-.091,z),(s,b+.091,z),(s,a+.091,v),(s,a-.091,v)],frame,19)
   f.panel(0,s,v-.134,1.954,.139,paint,19)
   f.face([(s,-.964,v-.134),(s,.964,v-.134),(s,.964,v),(s,-.964,v)],paint,19)
 for height in (H-8.441,H-4.422,H-.703):
  f.box(0,0,height,3.257,3.257,.198,paint,19,31)
  for s in (-1,1):f.box(0,s*1.494,height+.939,3.041,.096,.081,paint,19)
 f.box(0,0,H-.423,3.476,2.826,.782,paint,19)
 f.box(-5.571,0,H+.094,12.439,2.067,1.222,paint,19)
 for j in range(4):f.box(-10.429-.567*j,0,H-2.026,.54,2.26,3.228,'868683',5,31)
 f.box(.322,-1.36,H+.194,1.947,1.569,2.314,paint,19)
 f.box(.355,-1.372,H+.708,2.053,1.682,1.492,'495764',14)
 f.box(.054,0,H+2.381,2.659,1.948,.573,paint,19)
 # Two thin faces per diagonal are enough for the distant, double-sided renderer.
 for y,z in ((-.748,.46),(.748,.46),(0,2.047)):
  f.box(length*.5,y,H+z,length,.123,.131,paint,19)
 count=round(length/2.9)
 for j in range(count):
  x=length*j/count;v=length*(j+1)/count;u=(x+v)*.5
  for s in (-.748,.748):
   for a in (x,v):
    f.face([(a-.091,s,H+.533),(a+.091,s,H+.533),(u+.091,0,H+2.112),(u-.091,0,H+2.112)],paint,19)
  f.face([(x-.073,-.748,H+.491),(x+.073,-.748,H+.491),(v+.073,.748,H+.491),(v-.073,.748,H+.491)],paint,19)
 x=length*.66
 f.box(x,0,H+.133,1.498,1.739,.321,'625847',19)
 for s in (-1,1):f.tube((x+.153*s,0,H+.182),(x+.097*s,0,H-13.681),.032,'4c4842',19,4)
 f.box(x,0,H-14.456,.452,.427,.789,paint,19)
 f.box(length-.146,0,H+2.175,.275,.272,.212,'d75a3a',16)

def ws_volga1(b):
 # The sixteen residential rows sit above a taller retail storey.
 p=b['outline'];f=Form();H=51.63
 ws_cap(f,p,H,'898887')
 for i in range(4):
  L=ws_edge(f,p,i)
  light='e4e1dc';dark='45484b'
  ws_base(f,L,H,light,'a99161',4.038)
  if i in (0,2):
   windows=(.453,.706,.883) if i==0 else (.117,.294,.547)
   for j,frac in enumerate(windows):
    x=frac*L
    for k in range(16):
     z=4.872+2.858*k
     narrow=(i==0 and j==2) or (i==2 and j==0)
     w=.908 if narrow else 1.791
     if not narrow:f.panel(x+(-1 if (j+k)%2 else 1)*1.154,-.044,z-.042,.495,1.619,'d6bd8e',19)
     f.panel(x,-.071,z-.061,w+.135,1.664,dark)
     ws_win(f,x,z,w,1.525)
   for j in range(4):f.panel(L*(j+.5)/4,-.057,.314,2.008,2.806,'494943',14)
   continue
  # Broken charcoal spandrels group windows over two or three levels.
  # The grey field is offset from the centre when facing the street.
  count=32;step=L/count
  center=19 if i==3 else 13
  f.panel(step*center,-.036,4.036,step*6,H-4.133,'999999',19)
  f.panel(L*.5,-.056,3.938,L,.269,'c8c4b8',19)
  for j in range(count):
   x=step*(j+.5)
   if i==3:
    loggia=j in (0,4,15,19,21,25,29,31)
    thin=j in (8,14,20,24)
   else:
    loggia=j in (2,5,8,11,16,19,24,27,30)
    thin=j in (6,7,21,22)
   w=1.082 if thin else 1.896
   if j%5!=4:
    f.panel(x,-.068,.328,1.922,2.932,'413e3a')
    f.panel(x,-.084,.459,1.714,2.635,'4e5656',14)
   for k in range(16):
    z=4.845+2.858*k
    if loggia:
     f.panel(x,-.074,z-.172,2.355,1.856,'35363a')
     f.panel(x,-.093,z-.103,2.196,1.634,'242429')
     f.panel(x,-.116,z-.191,2.312,.471,'62656a',14)
     f.panel(x,-.132,z+.27,2.327,.064,'a6a3a0')
    else:
     if ((j*29+k//2*13)%5 in (1,3) or thin) and k%2:
      f.panel(x,-.044,z-1.326,w+.147,1.311,'505158',19)
     if (k+2*j)%4==1 or thin:
      f.panel(x+(.5*w+.29)*(-1 if k%3 else 1),-.062,z-.063,.497,1.623,'d2b373',19)
     f.panel(x,-.078,z-.067,w+.157,1.674,'313238',19)
     ws_win(f,x,z,w,1.545,-.101)
    if not thin and not k%4 and j%4==1:
     f.box(x+.417,-.321,z-.555,.913,.526,.615,'62666c',19,27)
  if i==1:
   for x in (.331*L,.817*L):
    f.panel(x,-.141,.056,3.722,3.308,'262d31',14)
    f.box(x,-1.113,3.368,7.927,2.43,.214,'777775',19)
  else:
   # Temporary facade hoist still visible against the central grey band.
   x=L*.535
   for s in (-1,1):f.box(x+.559*s,-.382,.071,.114,.431,H+3.494,'6e4840',19)
   for k in range(40):f.panel(x,-.623,.711+k*1.364,1.229,.082,'7a635b',19)
   f.box(x,-.954,2.272,2.239,1.503,2.69,'906042',19)
 ws_edge(f,p,3)
 for x in (13.72,32.12,61.004,89.29):ws_plant(f,x,8.771,H,.665)
 for j in range(10):f.box(j*10.431+4.5,8.226,H-.295,.335,12.502,.236,'b3afa8',19,31)
 return f

def ws_volga2(b):
 # In the late 2026 photos the window units are mostly installed, the
 # concrete joints are exposed and the last storey is still open.
 p=b['outline'];f=Form();H=51.58
 ws_cap(f,p,H,'95918a')
 for i in range(4):
  L=ws_edge(f,p,i)
  n=9 if i in (0,2) else 5
  ws_base(f,L,H,'bcb8b1','9e9b94',3.93)
  f.panel(L*.5,-.041,46.778,L,2.431,'484747')
  f.panel(.5*L,-.058,49.172,L,2.097,'a5a097',5)
  if i==0:f.panel(L*.5,-.039,.154,L,15.003,'b49f74',5)
  for j in range(n):
   x=L*(j+.5)/n
   width=L/n
   loggia=(n==9 and j in (3,6)) or (i==3 and j==2)
   if loggia:f.panel(x,-.052,3.891,width-.184,42.941,'8c8072',5)
   for k in range(15):
    z=4.489+2.848*k
    ready=(k*7+j*11+i)%23!=0
    if i==3 and j==2:
     f.panel(x,-.102,z-.568,width-.143,2.553,'494446')
     f.panel(x,-.119,z+.331,width-.119,.072,'c4b276')
     continue
    if loggia:
     f.panel(x,-.098,z-.328,width-.552,2.178,'39383a')
     f.panel(x,-.132,z-.386,width-.379,.535,'88817a',5)
    else:
     f.panel(x,-.079,z-.123,1.908,1.851,'474646')
     if ready:ws_win(f,x,z,1.735,1.641,-.098)
   f.panel(x,-.067,.099,2.115,3.47,'373332')
   if j<n-1:
    f.panel(x+width*.5,-.073,3.881,.133,42.831,'887f74')
    f.box(x+width*.5,-.143,46.624,.344,.478,2.723,'a6a097',5,27)
  for k in range(16):f.panel(L/2,-.143,3.664+2.858*k,L,.196,'928c87',5)
  if i==3:
   for s in (-1,1):f.box(L*.5+s*.257,-.454,.024,.093,.268,H+5.017,'713e39',19)
   for j in range(36):f.panel(L*.5,-.593,j*1.556,.611,.114,'814c37',19)
   f.box(L*.5,-.917,28.76,2.481,1.529,2.727,'ce9137',19)
 L=ws_edge(f,p,2)
 origin=f.pos(L*.48,-7.112,0)[:2]
 ws_crane(f,origin,.517,63.272,42.364,'a0b95d','65685d')
 return f

def ws_volga3(b):
 # October–December site shots show fenced earthworks and a pair of cranes.
 p=b['outline'];f=Form()
 f.roof(p,.19,'938572')
 for i in range(len(p)):
  L=ws_edge(f,p,i)
  f.panel(L/2,0,-.719,L,.912,'786a59',5)
  f.box(L/2,-.026,.133,L,.361,.381,'aaa599',5,27)
 # Follow the principal road-aligned axis along the south side of the site.
 a,c=p[18],p[39]
 heading=atan2(c[1]-a[1],c[0]-a[0])
 L=math.dist(a,c)
 f.frame(*a,heading)
 for k in range(13):
  x=2.847+k*(L-5.69)/12
  f.box(x,7.826,.191,.475,14.024,.318,'afa69b',5,27)
  for y in (1.411,8.316,13.903):
   f.box(x,y,.431,.699,.625,.543,'918c80',5,27)
   for dx in (-.211,.211):f.box(x+dx,y,.959,.046,.054,1.076+.098*(k%3),'6b4630',19,15)
 for s in (-1,1):
  y=7.828+s*12.921
  f.box(L*.5,y,-.622,L+7,.197,2.943,'244b41',19,31)
  for j in range(19):f.box(j*(L+7)/18-3.5,y+.14*s,-.372,.129,.128,2.725,'425c56',19,15)
 f.box(-3.5,7.828,-.409,.126,25.762,2.702,'214239',19,31)
 for j in range(6):
  x=3.712+j*3.39
  f.box(x,18.162,.037,3.047,1.783,.605+(j%3)*.194,'827a6a',5,31)
 origins=[f.pos(18.211,-2.72,0)[:2],f.pos(L-17.07,18.679,0)[:2]]
 ws_crane(f,origins[0],heading+.14,55.31,37.652,'cca243','b28835')
 ws_crane(f,origins[1],heading+.74,62.91,40.72,'d59a3a','b1823e')
 return f


def ws_lane(b):
 # Two separate street-edge slabs. Aerial heights and the October courtyard
 # photograph support full-size shells, but occupancy is unconfirmed.
 p=b['outline'];f=Form()
 south=b['id']==1467293679
 n=9;H=26.336 if south else 26.291
 ws_cap(f,p,H,'989690')
 for i in range(len(p)):
  L=ws_edge(f,p,i)
  ws_base(f,L,H,'e1ddd6','b8aba1',.874)
  front=(i==7 if south else i==1)
  back=(i<3 if south else i>=3)
  if front or back:
   count=(4 if front else (2 if i==1 else 1)) if south else (4 if front else (2 if i==4 else 1))
   pitch=L/count
   for j in range(count):
    x=pitch*(j+.5)
    # Open balcony runs with alternating ochre and orange insets.
    f.panel(x,-.053,.537,2.897,H-.847,'d2cdc7',19)
    for k in range(n):
     z=.984+k*2.807
     if k or front:ws_win(f,x,z,1.426,1.576)
     if (j+k)%3==1:
      f.panel(x,-.162,z-.514,1.567,.539,('da8749','e5bd61')[(k+j//2)%2],19)
    for s in (-1,1):
     X=x+s*pitch*.295
     width=pitch*.361
     if not south and ((j%2 and s==1) or (j%2==0 and s==-1)):
      ws_glass(f,X,width-.089,n,H,.768)
     else:
      ws_balcony(f,X,width-.041,n,H,1.003,'a6a19d','d0ccc4',False)
      for k in range(1,n):
       z=.39+k*((H-.962)/n)
       f.panel(X+s*(width*.5-.404),-1.044,z+.257,.617,1.938,('cf7942','e3bb5b','c2b5a4')[(k+j)%3])
    if back:ws_entry(f,x)
  elif L>5.6:
   f.panel(.574*L,-.027,.644,L*.396,H-1.266,'d1c9bd',19)
   for k in range(n):
    ws_win(f,.24*L,.946+2.807*k,1.426,1.576)
    if L>11:ws_win(f,.809*L,.946+2.807*k,1.393,1.576)
 L=ws_edge(f,p,7 if south else 1)
 for j in range(4):
  x=(j+.5)*L/4
  ws_plant(f,x,8.457 if south else 7.061,H,.784)
  f.box(x+2.103,7.444,H-.264,.402,11.712,.282,'bdb8b1',19,31)
 return f

def west_building(b):
 """Only the western construction sites and their occupied neighbours."""
 maker={1389727429:ws_volga1,1389727427:ws_volga2,1389727428:ws_volga3,
         1467293686:ws_rassvet30,1467293690:ws_rassvet30,1467293674:ws_rassvet6,
         1467293679:ws_lane,1467293682:ws_lane}.get(b['id'])
 return maker(b) if maker else None

