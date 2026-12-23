from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,pi
import random,os
r=random.Random(73);u=r.uniform
# Four spray shapes, assembled at different angles on each of the 3D branching skeletons.
sheet=Image.new('RGBA',(2048,2048))
for j in range(4):
 im=Image.new('RGBA',(1024,1024));d=ImageDraw.Draw(im)
 def twig(x,y,ang,length,n):
  a=ang+u(-.22,.22)
  X=x+length*cos(a);Y=y+length*sin(a)
  d.line((x,y,X,Y),fill=(68,56,40),width=max(2,int(length/27)))
  if n:
   for sign in [-1,0,1]:
    t=u(.51,.99) if sign else 1
    twig(x+(X-x)*t,y+(Y-y)*t,ang+sign*u(.41,1.22),length*u(.5,.78),n-1)
  if n<=1:
   for z in range(10):
    k=u(.05,1.15);b=a+(-1 if z%2 else 1)*u(.38,1.64)
    l=u(17,42) if j!=1 else u(21,45)
    w=l*u(.26,.5) if j!=1 else l*.21
    xx=x+(X-x)*k;yy=y+(Y-y)*k
    px=cos(b);py=sin(b)
    rgb=r.choice([(81,105,42),(119,139,51),(152,162,65),(86,114,47),(118,150,67),(78,106,49),(155,168,81),(63,90,37)])
    c=tuple(int(i*u(.85,1.14)) for i in rgb)
    pts=[(xx+px*l*t-py*w*f,yy+py*l*t+px*w*f) for t,f in [(0,0),(.26,-.76),(.53,-.89),(.78,-.62),(1,0),(.73,.71),(.45,.86),(.2,.5)]]
    d.polygon(pts,c);d.line((xx,yy,xx+px*l*.85,yy+py*l*.85),tuple(int(i*1.14) for i in c),1)
 for k in range(6):
  twig(512+u(-30,30),553+u(-38,38),k*1.047+u(-.3,.3),u(122,179),3)
 if j==1:
  for k in range(8):twig(u(250,774),u(190,600),pi*.5,u(95,145),2)
 sheet.paste(im,(j%2*1024,j//2*1024))
sheet.save('assets/branches.webp',quality=92,method=5)

# 64 variations of frames, curtains, blinds, and the occasional houseplant
s=256
sheet=Image.new('RGB',(2048,2048))
for j in range(64):
 im=Image.new('RGB',(s,s));d=ImageDraw.Draw(im)
 base=r.choice([(41,49,51),(49,53,56),(54,56,55),(47,57,67),(66,63,50),(37,41,43),(74,81,82)])
 def mix(x,a):return tuple(max(0,min(255,int(c*a))) for c in x)
 for y in range(s):d.line((0,y,s,y),fill=mix(base,1.12-.48*y/s))
 tint=r.choice([(146,138,119),(177,163,147),(173,171,155),(132,158,159),(152,153,150),(127,123,116),(157,147,124)])
 if j%7==0:
  for y in range(r.randint(76,227)):d.line((0,y,255,y),fill=mix(tint,1-.31*(y%6)/6))
 elif j%7!=2:
  w=r.randint(12,136)
  for x in range(s):
   if w<x<255-w*.83:continue
   d.line((x,0,x,s),fill=mix(tint,.72+.2*cos(x*.31)+.07*cos(.61*x)))
  if j%3==0:d.rectangle((0,0,255,u(30,115)),fill=mix(base,1.7))
 if j%4==0:
  x=r.randint(31,197);d.rectangle((x,220,x+28,252),fill='#715849')
  for _ in range(17):d.line((x+14,229,x+u(-28,30),233-u(11,55)),fill=r.choice(['#334431','#424934','#323e33']),width=r.randint(2,6))
 frame=r.choice(['#cecac0','#e0dfd7','#dfdfd5','#b9b4a7','#aaa198','#d5d4ce'])
 def trim(x,y,w,h):
  d.rectangle((x-3,y-3,x+w+3,y+h+3),fill='#454743')
  d.rectangle((x,y,x+w,y+h),fill=frame)
  d.line((x,y,x+w,y),fill='#f9f6e6',width=2)
  d.line((x,y,x,y+h),fill='#878982',width=2)
 for x in ([78,172] if j>=32 else [106 if j%2 else 147]):trim(x,1,7 if j>=32 else 12,253)
 if j%4==1:trim(1,56,(147 if j<32 else 255),9)
 for k,c in [(13,'#3f4141'),(10,frame),(3,'#969689')]:d.rectangle((0,0,255,255),outline=c,width=k)
 sheet.paste(im,((j%8)*s,(7-j//8)*s))
sheet.save('assets/windows.jpg',quality=95,subsampling=0)
raw=[
 ('ЛЕНТА','194590','ffffff'),('ЛЕНТА','194590','fbd14b'),('ПиццаФабрика','2b3437','ffb744'),('Пятёрочка','a12725','ffffff'),
 ('АПТЕКА','318563','ffffff'),('ШИНОМОНТАЖ','b93731','fffafb'),('Дядьковская ул.','16487e','ffffff'),('ул. Лескова','16487e','ffffff'),
 ('','1c58a1','ffffff'),('','1b5496','ffffff'),('P','1953a0','ffffff'),('ЯРОСЛАВЛЬ','181b1b','ffb340'),
 ('ФРУНЗЕ  49','264d79','ffffff'),('ФРУНЗЕ  51','264d79','ffffff'),('ФРУНЗЕ  53','264d79','ffffff'),('ФРУНЗЕ  47','264d79','ffffff'),
 ('ЛЕСКОВА  23','264d79','ffffff'),('ЛЕСКОВА  21','264d79','ffffff'),('ДЕТСКИЙ САД  № 99','3e7f9e','ffdf58'),('ШКОЛА  № 21','326187','ffffff'),
 ('ЯРОСЛАВСКИЙ БРОЙЛЕР','b3302c','fff2d8'),('ПРОДУКТЫ','2c7451','fffce2'),('ЦВЕТЫ','923458','fffae8'),('ВХОД   →','194590','ffffff'),
 ('1','234665','f3ede0'),('2','234665','f3ede0'),('3','234665','f3ede0'),('4','234665','f3ede0'),
 ('СУДОСТРОИТЕЛЬ','33657f','ffffff'),('OZON','115ce6','ffffff'),('  С 384 КТ  |  76  ','eae9dd','242629'),('СЕМЕЙНЫЙ РЕСТОРАН','383536','fff8de')]
raw.extend([('ЦВЕТЫ 24 ЧАСА','292833','e95335'),('МИЛЛИОН РОЗ','262729','e93d35'),('ВЕЙДЕНТ','242833','e5eced'),('ОТКРЫТО','22272d','f6dc96'),('Дядьковская','f7ce32','46392f'),('Улица Лескова','f7ce32','46392f'),('СВЕЖИЕ ПРОДУКТЫ','265199','f3ebdf'),('ГИПЕРМАРКЕТ','2b55a2','f8e080'),('ЛЕНТА','284790','ffd646'),('ВЫЕЗД   →','26499b','ffffff'),('ЧЕБУРЕКИ','e7ad59','412c23'),('СЕРВИС','434341','ffce47'),('НАШ ГОРОД','29656f','fff7df'),('ЯРОСЛАВЛЬ','d18c3a','ffffff'),('МАРШРУТЫ','e9e9dc','263439'),('МАРКЕТ','449884','ffffff')])
from retail_signs import RT_SIGNS
assert len(raw)==48 and len(RT_SIGNS)==32
from courtyard_signs import CT_SIGNS
assert len(CT_SIGNS)==16
raw.extend(RT_SIGNS+CT_SIGNS)
# Illustrative local billboard artwork for the six surveyed positions.
raw.extend([('ЯРОСЛАВЛЬ','164869','fff6df'),('СБАВЬ СКОРОСТЬ','be502e','fcf8ea'),('ЛЕТО В ГОРОДЕ','294c43','fbe8b1'),('БЕРЕГИ ПРИРОДУ','31576b','fcf5e8')])
sheet=Image.new('RGB',(2048,6400))
fp=os.environ.get('SIGN_FONT','/System/Library/Fonts/Supplemental/Arial Bold.ttf')
for j,(txt,bg,fg) in enumerate(raw):
 im=Image.new('RGB',(512,256),'#'+bg);d=ImageDraw.Draw(im)
 if j==8:
  d.rectangle((0,0,511,255),outline='#c5e745',width=26)
  d.rectangle((43,24,468,231),outline='white',width=8)
  d.polygon([(256,46),(420,208),(92,208)],'white')
  for k in range(5):d.rectangle([141+48*k,191,170+48*k,198],fill='#21282a')
  d.ellipse((243,86,274,104),'#171e22')
  for p in [[(254,111),(238,136),(286,155),(303,177)],[(236,134),(207,149),(195,175)],[(253,112),(296,123),(312,134)],[(251,110),(214,115),(198,129)]]:d.line(p,'#171e22',11)
 elif j==9:
  d.rectangle((45,26,466,201),fill='#fbfbf6')
  d.rounded_rectangle((114,74,398,155),radius=10,fill='#1b2428')
  for k in range(5):d.rectangle((125+k*53,82,168+k*53,124),fill='white')
  for k in [165,336]:d.ellipse((k-21,143,k+21,164),'#1b2428')
 else:
  if j>=96:
   for i in range(256):
    t=1.25-.58*i/256
    d.line((0,i,512,i),fill=tuple(int(min(255,v*t)) for v in bytes.fromhex(bg)))
   d.ellipse((364,42,467,144),fill='#fcc456')
   if j==97:
    d.polygon([(3,246),(154,136),(404,136),(509,250)],fill='#333d4b')
    for k in range(7):
     u=174+23*k
     d.polygon([(u,150),(u+12,150),(u*1.64-153+16,224),(u*1.64-153,224)],fill='#fff5db')
   else:
    for k in range(13):
     x=k*40
     if j in [96,98]:
      h=122+r.randrange(62)
      d.rectangle((x,h,x+39,256),fill=r.choice(['#172f44','#13394e','#1f4153','#122539']))
      for xi in range(3):
       for yi in range(h+9,255,14):
        if r.random()<.5:d.rectangle((x+5+xi*11,yi,x+9+xi*11,yi+5),fill='#ffc36c')
     else:d.polygon([(x-30,238),(x,104+r.randrange(57)),(x+36,242)],fill='#244737')
  if j in [10,24,25,26,27,90,91]:d.rounded_rectangle((12,7,499,248),radius=12,outline='white',width=12)
  if j in [0,1]:
   for k in range(12):
    x,y=72+28*cos(k*pi/6),132+44*sin(k*pi/6)
    d.ellipse((x-10,y-15,x+10,y+15),fill='#ffc52b')
   d.ellipse((51,100,93,164),fill='#ed852c')
  f=ImageFont.truetype(fp,146)
  (a,b,c,e)=f.getbbox(txt)
  tmp=Image.new('RGB',(c-a+4,e-b+4),'#'+bg)
  ImageDraw.Draw(tmp).text((2-a,2-b),txt,fill='#'+fg,font=f)
  l=132 if j in [0,1] else (162 if j in [10,24,25,26,27,90,91] else 26)
  w=512-l-(l if j in [10,24,25,26,27,90,91] else 26)
  h=143 if j not in [10,24,25,26,27,90,91] else 167
  if j>=96:
   tmp=tmp.resize((313,51),Image.Resampling.LANCZOS)
   import PIL.ImageChops as IC
   mask=IC.difference(tmp,Image.new('RGB',tmp.size,'#'+bg)).convert('L').point(lambda x:min(255,x*2))
   im.paste(tmp,(25,38),mask)
  else:im.paste(tmp.resize((w,h),Image.Resampling.LANCZOS),(l,(256-h)//2))
 sheet.paste(im,((j%4)*512,(24-j//4)*256))
sheet.resize((1280,4000),Image.Resampling.LANCZOS).save('assets/signs.png',optimize=True)

