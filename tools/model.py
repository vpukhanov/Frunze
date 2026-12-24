"""Frunze | Architectural and street kit for Blender 5.
Use the Blender MCP entry point described in README.md or run in background Blender.
Creates isolated collections, leaving the current scene and active file alone.
"""
import bpy,os,json,gzip,math,random,struct,time,sys
from pathlib import Path
from math import cos,sin,pi,atan2,sqrt,hypot
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
AS=ROOT/'assets'
world=json.load(gzip.open(AS/'world.json.gz'))
rng=random.Random(228)
pick=rng.choice
uni=rng.uniform
def col(s,fac=1):
 if isinstance(s,str):s=bytes.fromhex(s)
 return tuple(min(255,int(x*fac)) for x in s)
white='ffffff'
steel='7f8581'
coal='303537'
stone='b6afa3'
def atlas(k,w=8,h=8,b=.018):
 if w==4 and h==24:h=25  # sign atlas includes the last row of billboard graphics
 x=k%w;y=k//w
 return [((x+u)/w,(y+v)/h) for u,v in [(b,b),(1-b,b),(1-b,1-b),(b,1-b)]]
class Form:
 def __init__(self):
  self.verts=[];self.faces=[];self.colors=[];self.tags=[];self.uv=[];self.frame()
 def frame(self,x=0,y=0,a=0,z=0):
  self.x=x;self.y=y;self.c=cos(a);self.s=sin(a);self.z=z
 def pos(self,x,y,z):return (self.x+x*self.c-y*self.s,self.y+x*self.s+y*self.c,z+self.z)
 def face(self,vs,c,m=0,uv=None):
  n=len(self.verts)
  self.verts.extend(self.pos(*v) for v in vs)
  self.faces.append(tuple(range(n,n+len(vs))))
  self.colors.append(col(c))
  self.tags.append(m)
  self.uv.extend(uv or [(v[0],v[1]) for v in vs])
 def panel(self,x,y,z,w,h,c,m=0,k=None,reverse=False):
  # x centre, z bottom, faces negative local Y
  a=x-w/2;b=x+w/2
  if reverse:a,b=b,a
  self.face([(a,y,z),(b,y,z),(b,y,z+h),(a,y,z+h)],c,m,(atlas(k,4,24) if m==11 else atlas(k,8)) if k!=None else [(a,z),(b,z),(b,z+h),(a,z+h)])
 def box(self,x,y,z,w,d,h,c,m=0,mask=63):
  # base height z
  a=x-w*.5;b=x+w*.5;l=y-d*.5;r=y+d*.5;t=z+h
  pts=[(a,l),(b,l),(b,r),(a,r)]
  for j in range(4):
   if not mask&(1<<j):continue
   p=pts[j];q=pts[(j+1)%4];f=w if j%2==0 else d
   self.face([(*p,z),(*q,z),(*q,t),(*p,t)],c,m,[(0,z),(f,z),(f,t),(0,t)])
  if mask&16:self.face([(*p,t) for p in pts],c,m)
  if mask&32:self.face([(*p,z) for p in pts[::-1]],col(c,.78),m)
 def tube(self,start,end,r,c,m=0,n=7,r2=None,caps=False):
  a=Vector(start);b=Vector(end);d=(b-a).normalized()
  vx=d.cross(Vector((.0,.0,1)) if abs(d.z)<.92 else Vector((1,0,0))).normalized()
  vy=d.cross(vx)
  ring=[cos(i*2*pi/n)*vx+sin(i*2*pi/n)*vy for i in range(n)]
  A=[a+v*r for v in ring];B=[b+v*(r if r2==None else r2) for v in ring]
  h=(b-a).length
  for i in range(n):
   j=(i+1)%n;u=2*pi*r*i/n;v=2*pi*r*(i+1)/n
   self.face([A[i],A[j],B[j],B[i]],c,m,[(u,0),(v,0),(v,h),(u,h)])
  if caps:self.face(A[::-1],c,m);self.face(B,c,m)
 def roof(self,outline,z,c):
  pts=[Vector((x,y,z)) for x,y in outline]
  for tri in tessellate_polygon([pts]):
   self.face([pts[i] for i in tri],c,5)
 def object(self,name,group,asset):
  me=bpy.data.meshes.new(name)
  me.from_pydata(self.verts,[],self.faces)
  me.update()
  me.uv_layers.new(name='Metres').data.foreach_set('uv',np.array(self.uv,dtype=np.float32).ravel())
  attr=me.color_attributes.new(name='Finish',type='BYTE_COLOR',domain='POINT')
  lens=np.fromiter(map(len,self.faces),dtype=np.int32)
  cols=np.repeat(np.asarray(self.colors,np.float32),lens,axis=0)/255
  attr.data.foreach_set('color_srgb',np.column_stack((cols,np.ones(len(cols),np.float32))).ravel())
  inds=sorted(set(self.tags))
  for k in inds:me.materials.append(palette[k])
  me.polygons.foreach_set('material_index',np.searchsorted(inds,self.tags).astype(np.int32))
  ob=bpy.data.objects.new(name,me)
  ob["asset"]=asset
  group.objects.link(ob)
  return ob
def palette_setup():
 pal={}
 surfaces=['Flat','Asphalt','Pavers','Lawn','Gravel','Precast','Masonry','Zinc','Bark','Dust','Leaves','Lettering','Window','Enamel','Glazing','Birch','Light','Grass','Distant','Metal','Paint','Body','Tinted roof','Precast panels']+['Limb '+str(v) for v in range(8)]+['Water']
 lamps=['Signal red','Signal amber','Signal green','Wait','Walk','Distant windows']
 for i,title in list(enumerate(surfaces))+list(enumerate(lamps,96)):
  mat=bpy.data.materials.new('FR · '+title)
  mat['layer']=i
  mat.use_nodes=True
  n=mat.node_tree.nodes;links=mat.node_tree.links
  shader=n.get('Principled BSDF')
  ink=n.new('ShaderNodeVertexColor');ink.layer_name='Finish';ink.location=(-410,100)
  links.new(ink.outputs[0],shader.inputs[0])
  if i in (11,12,10):
   img=n.new('ShaderNodeTexImage');img.location=(-410,-90)
   img.image=bpy.data.images.load(str(AS/{11:'signs.png',12:'windows.jpg',10:'branches.webp'}[i]),check_existing=False)
   img.image.pack()
   img.image.filepath='//Frunze/assets/'+Path(img.image.filepath).name
   links.new(img.outputs['Color'],shader.inputs[0])
   if i==10:links.new(img.outputs['Alpha'],shader.inputs['Alpha'])
  if i in (10,17,21,22):
   ob=n.new('ShaderNodeObjectInfo');ob.location=(-650,345)
   mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-148,211)
   mix.inputs[0].default_value=1.
   links.new((img if i==10 else ink).outputs[0],mix.inputs[1])
   links.new(ob.outputs['Color'],mix.inputs[2]);links.new(mix.outputs[0],shader.inputs[0])
  if 96<=i<=100:
   # A static green approach for the Blender preview.
   mix=n.new('ShaderNodeMixRGB')
   mix.blend_type='MULTIPLY'
   mix.inputs[0].default_value=1.
   value=1.0 if i in (98,99) else .051
   mix.inputs[2].default_value=(value,value,value,1)
   links.new(ink.outputs[0],mix.inputs[1]);links.new(mix.outputs[0],shader.inputs[0])
  if i in (14,12,13,21,32):shader.inputs['Roughness'].default_value=.19
  if "layer_nodes" in globals():layer_nodes(mat,i,shader)
  pal[i]=mat
 return pal
def export(ob,out):
 """Export the edited mesh, including per-corner normals, UVs, tints, material slots."""
 mesh=ob.data
 mesh.calc_loop_triangles()
 n=len(mesh.loops)
 if not n:return
 def read(collection,key,shape,dtype=np.float32):
  r=np.empty(shape,dtype=dtype);collection.foreach_get(key,r.ravel());return r
 vi=read(mesh.loops,'vertex_index',n,np.int32)
 mi=read(mesh.polygons,'material_index',len(mesh.polygons),np.int32)
 cnt=read(mesh.polygons,'loop_total',len(mesh.polygons),np.int32)
 co=read(mesh.vertices,'co',(len(mesh.vertices),3))[vi]
 no=np.repeat(read(mesh.polygons,'normal',(len(mesh.polygons),3)),cnt,axis=0)
 transform=np.asarray(ob.matrix_world,dtype='f')
 if not np.array_equal(transform,np.eye(4)):
  co=co@transform[:3,:3].T+transform[:3,3]
  no=no@np.linalg.inv(transform[:3,:3])
  no/=np.maximum(np.linalg.norm(no,axis=1)[:,None],.000001)
 mat=np.repeat(np.array([m.get('layer',0) for m in mesh.materials],np.uint8)[mi],cnt)
 uv=read(mesh.uv_layers.active.data,'uv',(n,2))
 cs=read(mesh.color_attributes['Finish'].data,'color_srgb',(len(mesh.vertices),4))[vi]
 cols=np.column_stack([np.rint(cs[:,:3]*255).astype('uint8'),mat])
 indices=read(mesh.loop_triangles,'loops',(len(mesh.loop_triangles),3),np.int32)
 key=ob['asset'].encode()
 out.write(struct.pack('<III',len(key),n,indices.size));out.write(key)
 out.write(co.astype('<f4').tobytes());out.write(uv.astype('<f4').tobytes());out.write(cols.tobytes())
 out.write(np.rint(no*127).astype('int8').tobytes())
 out.write(indices.astype('<u4').tobytes())
def window(f,x,z,w,h,offset=0,large=False,detail=True,empty=False):
 k=rng.randrange(32)+(32 if large else 0)
 if detail:
  f.box(x,-offset-.045,z-.06,w+.14,.12,h+.14,'66665e',5,27)
  f.box(x,-offset-.105,z-.08,w+.23,.25,.083,pick(['c1bdb0','dbdbd1','939189']),0,59)
 if empty:
  f.panel(x,-offset-.120,z,w,h,'211e1d')
 else:
  f.panel(x,-offset-.12,z,w,h,white,12,k)
def entrance(f,x,num):
 f.box(x,-.65,.025,2.7,1.4,.145,'8d8d83',5)
 f.box(x,-.50,.17,2.4,1.16,.15,'a39d93',5)
 f.box(x,-.43,.32,2.2,.85,.13,'a9a598',5)
 f.box(x,-.125,.43,1.66,.27,2.38,'373b3b')
 f.panel(x,-.266,.50,1.42,2.19,pick(['5a4f46','53656b','6c7570','424b50','635551']),19)
 f.box(x-.24,-.31,.47,.032,.06,2.22,'252a2d')
 f.box(x-.02,-.35,1.12,.04,.04,.44,'e0dbce')
 f.box(x+.92,-.2,1.44,.19,.08,.31,'353a3e')
 f.box(x,-.76,2.85,2.87,1.8,.2,'aca699',5)
 f.box(x,-.76,3.04,2.96,1.84,.08,'4b5252')
 f.panel(x,-1.686,2.82,.36,.31,white,11,24+num%4)
 f.box(x,-.23,2.66,.53,.28,.13,'f8ddaf',16)
 for side in (-1,1):f.tube((x+side*1.19,-.1,1.95),(x+side*1.19,-1.4,2.87),.031,coal)

def retail(f,id,L,H,out,door):
 # Shutters, shopfronts, canopy flashings and street-facing signs.
 c={481261831:'f1c33a',894952980:'b56b39',99779099:'af2726',118481774:'e7a338',1495438872:'444c52'}.get(id,'8c5843')
 lenta=id==481261831
 sign={481261831:0,894952980:2,99779099:3,118481774:5,938592047:20,938592048:21,938592049:22}.get(id)
 if L<2:return
 if id==1495438872:
  f.box(L*.5,-.07,.03,L,.18,H,'564b44',6,27)
  if L>2.4 and out:
   n=max(1,round(L/4.95))
   for k in range(n):
    x=L/n*(.5+k);w=L/n-.67
    f.panel(x,-.192,.33,w,H-1.25,'405572',14)
    for z in [1.05,2.75,3.61,5.7,6.73,8.24,9.8]:
     f.box(x,-.23,z,w,.075,.083,'262b30',0,27)
    for j in [-1,1]:f.box(x+j*w*.16,-.235,.2,.064,.097,H-1.18,'303236',0,27)
    for z in [3.65,7.03]:f.panel(x,-.246,z,w,.89,'303d51')
   if L>6:
    f.panel(L/2,-.34,2.93,L*.8,.69,white,11,32 if L>15 else 33)
    f.box(L*.5,-.6,0,2.65,1.21,H+1.88,'4b4342',6)
    f.panel(L/2,-1.24,.08,1.81,H+1.26,'455468',14)
    f.panel(L/2,-1.265,2.92,2.32,.45,white,11,34)
    for z in [2.7,3.7,6,7,9.3,10.6]:f.box(L/2,-1.28,z,1.82,.08,.16,'21282e')
  return
 if lenta:
  f.box(L*.5,-.15,0,L,.37,H,'e6ad2e',7,27)
  f.box(L*.5,-.365,.08,L,.08,4.16,'203d88',0,27)
  if out:
   f.box(L*.5,-.41,H-4.4,L*.65,.19,4.47,'274992',0,27)
   f.panel(L*.5,-.52,H-4.3,L*.17,3.13,'6585a5',14)
   for j in range(-4,5):f.box(L*.5+j*1.77,-.54,H-4.3,.1,.1,3.13,'374353')
   for k in [0,1]:f.panel((.28+.44*k)*L,-.53,H-3.68,L*.16,2.64,white,11,38+k)
   f.box(L*.5,-1.,3.97,L*.39,1.8,.52,'e0ad2c')
   for j in range(-8,9):
    f.panel(L*.5+j*1.51,-.48,.21,1.43,3.7,'314656',14)
    f.box(L*.5+j*1.51+.73,-.516,.08,.07,.12,3.91,'a0a29e')
   for j in [-1,1]:
    f.box(L*.5+j*14,-.24,0,8,.66,4.39,'dfaf30',7)
    f.box(L*.5+j*9,-.3,H,.15,.18,4.25,steel)
   rooftop(f,L*.5,H+.62)
  return
 if id==894952980:
  for x in [.25,L-.25,L*.5]:
   f.box(x,-.51,0,.64,1.16,H+.7,'35373e')
 f.box(L*.5,-.065,H-.35,L,.17,.43,coal,0,27)
 f.box(L*.5,-.105,.01,L,.22,.68,'787774',5,27)
 if out or (not lenta and L>3):
  n=max(1,round(L/(1.65 if not lenta else 2.25)))
  for k in range(n):
   x=(k+.5)*L/n
   if lenta and not .19<x/L<.72:continue
   if id==118481774:
    if k%3==0:f.box(x,-.27,.12,2.9,.52,2.76,'696963',7)
    continue
   w=L/n-.095
   y=-.57 if lenta else -.225
   f.box(x,y,.42,w+.1,.16,3.45 if lenta else 2.46,'444749',0,27)
   isdoor=k in (n//2,n//2-1)
   z=.19 if isdoor else .64
   f.panel(x,y-.09,z,w,(3.79 if lenta else 2.79)-z,'52636a',14)
   f.box(x,y-.13,2.39,w,.094,.08,'a4a69d')
   if isdoor:
    f.box(x+w*.4,y-.23,.93,.045,.06,.7,'dad5c8')
    f.box(x,y-.32,.04,w+.13,.8,.145,'999693',5)
   if id==99779099 and H>6:window(f,x,4.48,w,1.62,.13,True)
  if L>5 and not lenta:
   f.box(L*.5,-.59,2.98,L,1.34,.14,c)
   f.box(L*.5,-.14,3.12,L,.35,1.5 if H>4.7 else .82,coal)
  if sign!=None:
   w=min(L*.8,20 if lenta else (11 if L>10 else 5.4))
   h=min(3.65 if lenta else 1.36,w/(4.7 if lenta else 4.5))
   y=-.66 if lenta else -.386
   z=H-3.85 if lenta else 3.12
   if H<4.4:z=H-h-.13
   f.box(L*.5,y+.12,z-.06,w+.13,.22,h+.12,coal)
   f.panel(L*.5,y-.002,z,w,h,white,11,sign)
   if id==99779099 and L>18:f.panel(L*.16,y,3.12,4.5,.92,white,11,4)
   if id==894952980 and L>15:f.panel(L*.5,y,4.54,6.1,.56,white,11,31)
def building(data):
 f=Form();i=data['id'];rng.seed(i)
 pts=data['outline'];n=data['levels'];adr=data['address'];kind=data['kind'];near=data['near']
 tier=2.91 if n>=5 else 3.15
 H=n*tier+.99
 isshop=i in (481261831,894952980,99779099,118481774,1495438872,364446968,938592047,938592048,938592049)
 H={481261831:10.4,894952980:5.42,99779099:7.95,118481774:4.65,1495438872:11.45,364446968:4.23,938592047:3.65,938592048:3.65,938592049:3.65}.get(i,H)
 abandoned=i==920041902
 concrete=kind=='construction' and not abandoned
 house=kind in ('house','detached')
 block=n>=4
 c=pick(['d5c9b1','d9d0c3','cdc6b8','c0b19c','d7c2a1','e0d4bf'])
 if house:c=pick(['ab9077','9da599','7c9894','aa845d','b6b2a9','aeb9b6'])
 if isshop:c='ddd5c7' if i!=894952980 else '984a31'
 if concrete:c='999893'
 trim=pick(['bd8664','a7775d','d6ad7e','bba78c','a8adab','af8b70'])
 if i in [95867670,94511646,95867575,95867597,94511643]:
  c={94511646:'dedbd1',95867670:'ddd9cc'}.get(i,'d8d2c2');trim='b9afa1'
 if i==95867660:c='ceae76';trim='bc9566'
 if i==95867655:c='e0dcd1';trim='d9bc8b'
 if n>=17:trim=pick(['cc7756','c3cb86','dab557','abaeb1','aac17b']);c='eeeae3'
 panelled=i in [95867670,94511646,95867575,95867597]
 walltype=23 if panelled else (6 if n>=2 and not concrete else 5)
 if panelled:c='e1dfd4';trim='bca369';H+=1.05
 if abandoned:c='ccbca5'
 f.roof(pts,H,'666661')
 angs=[]
 for k,p in enumerate(pts):
  q=pts[(k+1)%len(pts)]
  L=math.dist(p,q)
  a=atan2(q[1]-p[1],q[0]-p[0]);angs.append((L,k,a))
 longest=max(angs)[0];doorstep=-200;distance=0;doorcnt=0
 for L,k,a in angs:
  if L<.02:continue
  p=pts[k];f.frame(*p,a)
  nx,ny=sin(a),-cos(a)
  exterior=nx*.84+ny*.54
  west=exterior<-.5
  if isshop:
   out=exterior>.39 if i==481261831 else True
   if i==1495438872:out=nx>.4 or ny>.6
   f.panel(L*.5,0,-.08,L,H+.08,c,5)
   retail(f,i,L,H,out,False)
   continue
  main=c
  if block and n>=17 and round(p[0])%3!=1:main=trim
  if block and L<3.1:main=col(c,.87)
  f.panel(L*.5,0,-.1,L,H+.1,main,walltype)
  if panelled:
   f.panel(L*.5,-.02,H-1.88,L,1.81,'c0a76e' if abs(exterior)>.6 else 'c6c2b4',5)
   f.panel(L*.5,-.1,.04,L,1.23,'544f4b',5)
  if near:
   f.box(L*.5,-.032,-.035,L,.105,.82 if block else .46,pick(['99928a','999289','8f8a81']),5,27)
   f.box(L*.5,-.04,H-.16,L+.05,.21,.255,'73746f',0,27)
   if block:
    f.box(L*.5,-.04,H-.52,L,.125,.12,trim,0,27)
    if L>4.8:
     f.tube((.21,-.116,.34),(.21,-.116,H-.23),.066,'797f7d',0,6)
     f.tube((.21,-.116,.4),(.21,-.45,.21),.069,'737977',0,6)
  if L<2.38:continue
  if house and L<3:continue
  count=max(1,round(L/(3.02 if n>=3 else 3.35)))
  spacing=L/count
  endwall=block and abs(exterior)<.4 and L<15 and n>=10 and i not in (95867655,95867646,94511642)
  if endwall and L>8 and i in (95867670,94511646,95867597,95867575,94511643):count=0
  entranceSide=(not west if i in [95867670,94511646,94511643] else exterior<.7)
  door=near and not (concrete or abandoned) and L>4.7 and (distance-doorstep>21) and (entranceSide or not block)
  if door:doorstep=distance;doorcnt+=1
  if near and block and L>9 and (L==longest or L>17 or endwall):
   off=pick([2.6,3.1])
   f.box(L*.5,1.98,H,4.3,3.1,off,c,walltype)
   f.box(L*.5,1.98,H+off,4.56,3.48,.18,steel)
   f.panel(L*.5,.425,H+.62,1.7,.64,'535553',7)
  if near and block and L>5:
   plaque={'49':12,'51':13,'53':14,'47':15,'23':16,'21':17}.get(adr)
   if plaque and (door or endwall or L>14):
    f.panel(1.2,-.172,2.72,1.65,.53,white,11,plaque)
   if endwall and L>8 and count==0 and not panelled:
    for u in [1.15,L-1.15]:
     f.panel(u,-.052,1.1,1,H-2.1,trim,6)
    for j in range(1,n):f.panel(L/2,-.018,.53+j*tier,L,.05,'a49d91')
  for j in range(count):
   x=(j+.5)*spacing
   isdoor=door and j==count//2
   bal=block and near and n<17 and not concrete and not endwall and count>1 and not isdoor and (j+(1 if k%2 else 0))%3==0 and spacing>2.46
   if panelled and not endwall:
    bal=(2.5<L<8.6 and (count<=2 or j!=1) or L>=8.6 and (j==0 or j==count-1) and L>13) and not isdoor
    if j==count//2 and not bal:
     for level in range(n):f.panel(x,-.046,.56+tier*level,1.79,.72,trim,5)
   stripe=not panelled and block and (j+k)%4==1 and not endwall and n<17
   if stripe:f.panel(x,-.017,.81,spacing*.984,H-1.04,trim,walltype)
   if near and bal:
    f.box(x,-.27,3.55,spacing*.98,.65,H-3.84,col(c,.71),6,27)
   for level in range(n):
    z=.61+level*tier
    if isdoor and not level:
     entrance(f,x,doorcnt-1)
     if i==95867655:f.panel(x,-.17,3.21,2.72,.72,white,11,29)
     continue
    if bal and level>0:
     w=spacing*.976
     depth=uni(.92,1.06)
     f.box(x,-depth*.5,z-.13,w,depth,.19,'abaab0',5,59)
     f.box(x,-depth*.5,z+.04,w*.983,depth-.02,.95,pick(['dbd9d0','bfbfb9','aeaca0','e0ded3','a39788','e2e4db'] if panelled else [trim,trim,c,c,c,'acada8','cbc8bc','ac9880']),6,27)
     f.box(x,-.46,z+.99,w*.963,.95,1.81,'727573',0,11)
     f.panel(x,-.947,z+1.01,w*.94,1.72,white,12,rng.randrange(32,64))
     for s in [-1,1]:
      y=-.95
      A=x+s*w*.481
      f.face([(A,y,z+1),(A,0,z+1),(A,0,z+2.74),(A,y,z+2.74)],white,12,atlas(rng.randrange(32)))
     f.box(x,-.93,z+.94,w,.19,.08,'d6d6c9',0,25)
    else:
     w=min(spacing*.71,1.56 if (j+level*0)%4!=2 else 2.04)
     ht=1.54
     if isdoor:w=1.14;ht=1.34
     if i==95867655 and not isdoor and j%5 in [2,3]:w=.82;ht=.93
     if endwall:w=1.02
     if not block:w=min(spacing*.68,1.84)
     window(f,x,z+.72,w,ht,0,w>1.78,near and (level<3 or n<10),abandoned and rng.random()<.58 or concrete)
     if near and block and level>0 and not abandoned and not concrete and rng.random()<.107:
      f.box(x+.17,-.25,z+.05,.74,.39,.43,'d2cfc1',0,27)
      f.panel(x+.07,-.451,z+.09,.37,.34,'686966',7)
     if near and not level and block and not isdoor:
      f.panel(x,-.095,.28,.75,.31,'4b4b48',7)
   if near and bal:f.box(x,-.46,H-(1.76 if panelled else .57),spacing,.99,.18,'707374')
  if i==95867595 and L==longest:f.panel(L*.5,-.4,3.2,5.2,.82,white,11,18)
  distance+=L
 if house:
  cx=sum(x for x,y in pts)/len(pts);cy=sum(y for x,y in pts)/len(pts)
  f.frame()
  shingle=pick(['695d56','657b71','76483c','637177'])
  for j,p in enumerate(pts):f.face([(*p,H),(*pts[(j+1)%len(pts)],H),(cx,cy,H+1.98)],shingle,7)
 return f

def rooftop(f,x,z):
 # Channel letters standing above the yellow cladding, local x across the storefront.
 gold='f6c832'
 letters=['0011101001010010100110001','1111110000111101000011111','1000110001111111000110001','1111100100001000010000100','0111010001111111000110001']
 for j,letter in enumerate(letters):
  for row in range(5):
   for k in range(5):
    if letter[row*5+k]=='1':f.box(x-7+j*3.73+k*.65,-.51,z+(.65*(4-row)),.659,.37,.66,gold)
 for k in range(13):
  a=k/13*2*pi
  f.tube((x-9.65+cos(a)*1.29,-.33,z+1.77+sin(a)*1.29),(x-9.65+cos(a)*1.29,-.59,z+1.77+sin(a)*1.29),.36,gold,0,7,caps=True)
 f.tube((x-9.65,-.29,z+1.77),(x-9.65,-.56,z+1.77),1.08,'273d76',0,18,caps=True)

