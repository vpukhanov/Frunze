"""Cut surface polygons, kerbs and markings along the same planes as GEDTM relief.
No long road triangle bridges a slope, including on the jetpack approach.
"""
import gzip,math,struct,json
from pathlib import Path
from math import floor,hypot
import numpy as np
from heightfield import sampler,create_relief
def section(poly,f,cut):
 a,b=[],[]
 p=poly[-1]
 s=f(p)-cut
 for q in poly:
  t=f(q)-cut
  if s*t<0:
   k=s/(s-t)
   v=(p[0]+k*(q[0]-p[0]),p[1]+k*(q[1]-p[1]))
   a.append(v);b.append(v)
  if t<=0:a.append(q)
  if t>=0:b.append(q)
  s=t;p=q
 return a,b
def strips(poly,f,step):
 if len(poly)<3:return
 A=min(map(f,poly));B=max(map(f,poly))
 cut=(floor((A+.00001)/step)+1)*step
 while cut<B-.00001:
  left,poly=section(poly,f,cut)
  if len(left)>=3:yield left
  if len(poly)<3:return
  cut+=step
 yield poly
def cut(a,step):
 for r in strips(a,lambda p:p[0],step):
  for q in strips(r,lambda p:p[1],step):
   yield from strips(q,lambda p:p[0]-p[1],step)
class Collection:
 def __init__(self,height,step):
  self.at=height
  self.step=step
  self.lookup={};self.xyz=[];self.colors=[];self.normal=[];self.ids=[]
 def material(self,k,rgb,z):
  self.z=z;self.color=tuple(rgb)+(k,)
 def point(self,p):
  x=round(p[0],4);y=round(p[1],4)
  key=(x,y,self.color,self.z)
  if key in self.lookup:return self.lookup[key]
  i=len(self.xyz)
  self.lookup[key]=i
  self.xyz.append((x,y,round(self.at(x,y)+self.z,5)))
  self.colors.append(self.color)
  self.normal.append((0,0,1))
  return i
 def add(self,ring):
  for p in cut(ring,self.step):
   a=self.point(p[0]);b=self.point(p[1])
   for v in p[2:]:
    c=self.point(v)
    x,y,_=self.xyz[a];X,Y,_=self.xyz[b];u,v,_=self.xyz[c]
    cross=(X-x)*(v-y)-(Y-y)*(u-x)
    if abs(cross)>1.e-8:self.ids.append((a,b,c) if cross>0 else (a,c,b))
    b=c
 def wall(self,a,b,h,col,nx,ny,extra=0,low=None):
  o=len(self.xyz)
  for x,y,z in [(*a,-.08),(*b,-.08),(*b,h+extra),(*a,h+extra)]:
   self.xyz.append((x,y,low if low is not None and z<0 else self.at(x,y)+z))
   self.colors.append((*col,5))
   self.normal.append((nx,ny,0))
  self.ids.extend([(o,o+1,o+2),(o,o+2,o+3)])
 def finish(self,out,name):
  xyz=np.array(self.xyz,dtype='<f4')
  norms=np.array(self.normal,dtype='f')
  ids=np.array(self.ids,dtype='<u4')
  # Smooth only upward faces. The kerbs keep hard normals.
  pts=xyz[ids]
  normals=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
  sums=np.zeros_like(xyz)
  for j in range(3):np.add.at(sums,ids[:,j],normals)
  upward=(norms[:,2]>.5)&(sums[:,2]>.000001)
  norms[upward]=sums[upward]/np.linalg.norm(sums[upward],axis=1)[:,None]
  out.write(struct.pack('<III',len(name),len(xyz),ids.size));out.write(name.encode())
  out.write(xyz.tobytes());out.write(xyz[:,:2].tobytes())
  out.write(np.asarray(self.colors,dtype='u1').tobytes())
  out.write(np.rint(norms*127).astype('i1').tobytes());out.write(ids.tobytes())
  print(name,len(xyz),'vertices and',len(ids),'triangles')
def batches(pts,loops,ids):
 # Local triangulation avoids a fan of kilometre-long slivers in the grass layer.
 if len(pts)<7 and max(max(p[k] for p in pts)-min(p[k] for p in pts) for k in (0,1))<60:
  for i in range(0,len(ids),3):yield [pts[j] for j in ids[i:i+3]]
  return
 import mapbox_earcut
 from shapely.geometry import Polygon
 from shapely.ops import clip_by_rect
 def pieces(g):
  if g.is_empty:return
  if g.geom_type=='Polygon':yield g
  elif hasattr(g,'geoms'):
   for u in g.geoms:yield from pieces(u)
 k=0;rings=[]
 for n in loops:rings.append(pts[k:k+n]);k+=n
 poly=Polygon(rings[0],rings[1:]).buffer(0)
 if poly.is_empty:return
 x0,y0,x1,y1=poly.bounds
 size=32
 for a in range(floor(x0/size),math.ceil(x1/size)):
  l=a*size
  column=clip_by_rect(poly,l,y0-1,l+size,y1+1)
  if column.is_empty:continue
  for b in range(floor(y0/size),math.ceil(y1/size)):
   v=b*size
   for chunk in pieces(clip_by_rect(column,l-1,v,l+size+1,v+size)):
    if chunk.area<.000005:continue
    rings=[list(r.coords)[:-1] for r in [chunk.exterior,*chunk.interiors]]
    local=[p for r in rings for p in r]
    if len(local)==4 and abs(chunk.area-size**2)<.00001:
     yield local
     continue
    idx=mapbox_earcut.triangulate_float64(np.asarray(local,dtype='d'),np.cumsum(list(map(len,rings)),dtype='u4'))
    for i in range(0,len(idx),3):yield [local[j] for j in idx[i:i+3]]
def ground_mesh(world):
 at=sampler(world['relief']);step=world['relief']['step']
 g=Collection(at,step)
 palette=[(3,[255]*3,.072),(1,[255]*3,0),(2,[255]*3,.128),(4,[255]*3,.069),(9,[163,88,65],.082),(32,[56,88,86],.019)]
 from PIL import Image
 field=np.array(Image.open('assets/field.png'))
 n=field.shape[0]
 def road(x,y):
  r=int((.5-y/1120)*n);c=int((.5+x/1120)*n)
  return 0<=r<n and 0<=c<n and field[r,c,2]<55
 for k,s in enumerate(world['surface']):
  kind,rgb,z=palette[k]
  for pts,ids,loops in s:
   g.material(kind,rgb,z)
   for tri in batches(pts,loops,ids):g.add(tri)
   if not k in (0,2,4):continue
   start=0
   for length in loops:
    for j in range(length):
     p=pts[start+j];q=pts[start+(j+1)%length]
     x,y=p;X,Y=q;d=hypot(x-X,y-Y)
     if d<.001:continue
     nx=(Y-y)/d;ny=(x-X)/d
     if max(abs(x),abs(y))>962:continue
     # Only carriageways get stone edging. No artificial curb around forest trails.
     edged=k==2 or (k==0 and road((x+X)*.5+nx*.6,(y+Y)*.5+ny*.6))
     count=max(1,math.ceil(d/3.8))
     for m in range(count):
      b=(x+(X-x)*(m+1)/count,y+(Y-y)*(m+1)/count)
      g.wall(p,b,z,(153,149,139),nx,ny,.013 if edged else 0)
      if edged and d>.06:
       a=(p[0]-nx*.105,p[1]-ny*.105);c=(b[0]-nx*.105,b[1]-ny*.105)
       g.material(19,(157,155,145),z+.013);g.add((p,b,c,a))
       g.wall(c,a,z,(155,152,139),-nx,-ny,.013)
      p=b
    start+=length
 from river import add_channel
 add_channel(g,world)
 with gzip.open('assets/land.bin.gz','wb',compresslevel=6) as out:
  g.finish(out,'Surfaces')
  g=Collection(at,step)
  for (x,y),(X,Y),w,h in world['paint']:
   d=hypot(X-x,Y-y);u=(Y-y)/d*w*.5;v=(x-X)/d*w*.5
   g.material(20,bytes.fromhex(h),.007)
   g.add([(x+u,y+v),(X+u,Y+v),(X-u,Y-v),(x-u,y-v)])
  g.finish(out,'Markings')
if __name__=='__main__':
 world=json.load(gzip.open('assets/world.json.gz'))
 create_relief(world)
 ground_mesh(world)
 with gzip.open('assets/world.json.gz','wt',encoding='utf8',compresslevel=8) as dest:json.dump(world,dest,separators=(',',':'),ensure_ascii=False)
