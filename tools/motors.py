"""Vehicle bodies with multi-section sills, sloped glazing and return panels."""
def motor(kind):
 f=Form();body=21
 # half length, height, roof rear, roof front, rear window base, bonnet, wheelbase
 L,H,rear,front,boot,hood,axle={
  'Saloon':(2.326,1.435,-1.03,.29,-1.65,1.108,1.375),
  'Wagon':(2.28,1.49,-1.729,.37,-2.016,1.127,1.39),
  'Crossover':(2.235,1.698,-1.477,.378,-1.99,1.203,1.34),
  'Compact':(2.022,1.514,-1.345,.279,-1.814,1.12,1.223),
  'Courier':(2.368,2.088,-2.132,.45,-2.24,1.31,1.45)
 }[kind]
 util=kind=='Courier'
 base=(H-1.425)*(.2 if util else .47)
 w=.915 if kind not in ['Compact','Wagon'] else .866
 # each section follows a horizontal rounded rectangle. Front is positive x.
 def row(x0,x1,y,z,r,b=0,drop=0):
  return [(x0+r,-y,z),(x0+r+(x1-x0-2*r)*.55,-y,z-b),
          (x1-r,-y,z-drop),(x1-.28*r,-y+.28*r,z-drop),(x1-.05*r,-y+.67*r,z-drop),
          (x1,0,z-drop+.014),(x1-.05*r,y-.67*r,z-drop),(x1-.28*r,y-.28*r,z-drop),
          (x1-r,y,z-drop),(x0+r+(x1-x0-2*r)*.55,y,z-b),(x0+r,y,z),
          (x0+.28*r,y-.28*r,z),(x0+.05*r,y-.67*r,z),(x0,0,z+.014),
          (x0+.05*r,-y+.67*r,z),(x0+.28*r,-y+.28*r,z)]
 def join(a,b,c,m):
  for j in range(16):
   f.face([a[j-1],a[j],b[j],b[j-1]],c,m)
 radius=.314+(H-1.4)*.152
 j=base+.889
 shape=[row(-L+.114,L-.142,w-.09,.147+base,.41),row(-L+.032,L-.026,w-.045,.247+base,.34),
  row(-L-.015,L+.01,w-.025,.328+base,.296),row(-L+.012,L+.005,w-.018,.512+base,.288,.017,.035),
  row(-L+.052,L-.039,w,.68+base,.31,.027,.1),row(-L+.098,L-.129,w-.006,.775+base,.36,.03,.082),
  row(-L+.148,L-.272,w-.033,.851+base,.357,.023,.112),row(boot,hood,w-.078,j,.13,.012,.061)]
 f.face(shape[0][::-1],coal)
 for n in range(7):
  join(shape[n],shape[n+1],'323537' if n==0 else white,0 if n==0 else body)
 # Windscreen and trim
 window_top=row(rear,front,w-.219,H-.091,.158,.003,.013)
 upper=row(rear+.057,front-.046,w-.241,H-.041,.162)
 roof=row(rear+.263,front-.218,w-.41,H,.139)
 join(shape[-1],window_top,'34414a',14)
 join(window_top,upper,white,body)
 join(upper,roof,white,body)
 f.face(roof,white,body)
 for s in [-1,1]:
  # door divisions, chrome sill, mirrors, pillars
  def bar(xa,ya,za,xb,yb,zb,r,c,m=0):f.tube((xa,s*ya,za),(xb,s*yb,zb),r,c,m,5)
  bar(boot+.11,w-.071,j+.002,hood-.098,w-.07,j-.057,.021,'aeb5b4')
  bar(rear+.044,w-.175,H-.095,front-.104,w-.187,H-.11,.028,white,body)
  for xa,xb,r,c,m in [(boot+.048,rear+.07,.076,white,body),(-.306,-.38,.04,'202628',0),(hood-.072,front-.103,.049,white,body)]:
   bar(xa,w-.092,j-.026,xb,w-.198,H-.086,r,c,m)
  if kind!='Saloon':bar(-1.23,w-.076,j-.023,-1.19,w-.204,H-.076,.029,coal)
  if util:
   f.face([(boot+.02,s*(w-.07),j-.032),(-.27,s*(w-.04),j-.03),(-.31,s*(w-.192),H-.089),(rear+.05,s*(w-.18),H-.08)],white,body)
  for X in ([.685] if util else [-1.013,-.112]):
   f.box(X,s*(w+.013),j-.159,.203,.031,.036,'c2c3be',13)
  for x in [-.349,.861]:
   bar(x,w-.009,.254+base,x,w+.003,.68+base,.006,coal)
   bar(x,w+.003,.68+base,x-.02,w-.06,j-.06,.006,coal)
  f.box(.781,s*(w+.034),j-.024,.096,.195,.072,coal)
  f.box(.797,s*(w+.108),j+.02,.181,.192,.114,white,body)
  f.box(.7,s*(w+.111),j+.025,.014,.167,.089,'6d7682',14)
  bar(-.96,w-.02,base+.213,.948,w-.019,base+.209,.028,coal)
  if kind in ['Crossover','Wagon']:bar(rear+.21,.527,H+.02,front-.104,.527,H+.021,.026,'565855')
  for x in [-axle,axle]:
   f.tube((x,s*(w-.054),radius+.009),(x,s*(w+.007),radius+.009),radius+.049,'171a1c',0,18,caps=True)
   wheel(f,x,(w+.046)*s,radius)
   for q in range(9):
    alpha=q*pi/9
    def arch(t):return x+cos(t)*(radius+.062),s*(w+.024),radius+.012+sin(t)*(radius+.062)
    f.tube(arch(alpha),arch(alpha+pi/9),.025,'33363a' if kind=='Crossover' else white,0 if kind=='Crossover' else 21,4)
  # wraparound light lenses
  lens='bd281e' if s==-1 else 'e2dfcb'
  f.frame(0,0,s*pi*.5)
  Y=-L-.027
  f.box(0,Y+.064,.254+base,1.36,.128,.133,'24272a',0)
  f.box(0,Y+.084,.376+base,1.53,.115,.064,white,body)
  if s==1:
   f.box(0,Y+.053,.464+base,.87,.088,.212,'181d21')
   for t in range(4):f.panel(0,Y-.014,.499+base+t*.048,.847,.013,'666965')
   f.box(0,Y+.006,.664+base,.88,.046,.022,'c2c2be')
   f.tube((0,Y,.59+base),(0,Y-.022,.59+base),.057,'cfcfc8',13,10,caps=True)
  else:f.box(0,Y+.043,.703+base,1.36,.087,.047,'373735')
  for k in [-1,1]:
   z=(.527 if s==1 else .59)+base
   p=.437*k;q=(w-.136)*k
   f.face([(p,Y,z-.015),(q,Y+.091,z+.014),(k*(w-.073),Y+.195,z+.173),(p,Y+.035,z+.109)],lens,13)
   f.box(.533*k,Y+.04,z+.039,.21,.07,.083,lens,13)
   f.box(.691*k,Y+.078,z+.058,.072,.033,.057,'ffa63e' if s==1 else 'df3224',16)
   f.tube((.632*k,Y+.02,.308+base),(.632*k,Y-.01,.308+base),.04,'b9bcb5' if s==1 else 'a7331c',0,8,caps=True)
  f.panel(0,Y-.028,(.349 if s==1 else .48)+base,.532,.112,white,11,30)
  f.frame()
 return f

def car_model(k,x,y):
 import math
 v=abs(math.floor(x*100+.5)+17*math.floor(y*100+.5))
 if k=='Wagon' and v%5==1:return 'Courier'
 if k=='Saloon':return ['Liftback','Liftback','City','Saloon','Compact','Liftback','Liftback','City','Saloon'][v%9]
 if k=='Wagon' and v%4!=2:return 'Estate'
 if k=='Crossover' and v%5!=3:return 'SUV'
 return k

