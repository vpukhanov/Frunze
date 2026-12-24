"""Prepare a site-scale terrain from the 1 arc-second GEDTM30 v1.2 bare-earth model.
The original OpenGeoHub window is kept unmodified. Elevations in the scene are
relative to 99 m EGM2008. See SOURCES.md for authors, processing and accuracy.
"""
import math
from pathlib import Path
import numpy as np
import rasterio
from scipy import ndimage as ndi
import shapely
from shapely.geometry import Polygon
from geo import lat,lon,sx,sy
from math import floor
HERE=Path(__file__).resolve().parent
def create_relief(world):
 with rasterio.open(HERE/'GEDTM30-frunze.tif') as ds:
  depth=ds.read(1).astype(np.float64)
  tx=ds.transform
 assert np.isfinite(depth).all() and 65<depth.min() and depth.max()<135
 # Suppress high frequency residual treetop and roof spikes. Use metric kernels,
 # since here an east-west pixel spans just over half of a north-south pixel.
 ax=tx.a*sx; ay=-tx.e*sy
 def smoothed(a,r):return ndi.gaussian_filter(a,sigma=(r/ay,r/ax),mode='nearest')
 med=ndi.median_filter(depth,size=(3,5))
 residual=depth-med
 robust=med+np.clip(residual,-1.5,1.25)
 filtered=smoothed(robust,28.)
 # Grid step is interpolation density only. Keep both source and displayed units metric.
 step,offset,n=8,1000,251
 coords=np.arange(n)*step-offset
 X,Y=np.meshgrid(coords,coords)
 row=((lat+Y/sy)-tx.f)/tx.e-.5; column=((lon+X/sx)-tx.c)/tx.a-.5
 raw=ndi.map_coordinates(filtered,[row,column],order=3,mode='nearest')
 datum=99
 surface=raw-datum
 # Give the main avenue a continuous engineered grade across the carriageways.
 # Its height profile follows the measured low frequency variation along the road.
 S=.541*X-.841*Y
 L=.841*X+.541*Y
 center=93.4
 s=np.arange(-1030,1030,step)
 profile=ndi.map_coordinates(surface,[(-.841*s+.541*center+offset)/step,(.541*s+.841*center+offset)/step],order=3,mode='nearest')
 profile=ndi.gaussian_filter1d(profile,35/step)
 ramp=np.interp(S,s,profile)
 fraction=np.clip((np.abs(L-center)-17)/22,0,1)
 smooth=fraction*fraction*(3-2*fraction)
 surface+=(ramp-surface)*(1-smooth)
 # Use level building pads, feathering back to the reconstructed terrain at street edges.
 # Even on a slope the walls and roof planes are always horizontal.
 base=surface.copy(); accumulated=np.zeros_like(base);weights=np.zeros_like(base)
 for b in world['buildings']:
  shape=Polygon(b.get('gradePad',b['outline']))
  if not shape.is_valid:shape=shape.buffer(0)
  x0,y0,x1,y1=shape.bounds
  spread=24 if b['id']==481261831 else 18 if b['id']==99779099 else 15
  xmin=max(int((x0+offset-spread)/step),0);xmax=min(int((x1+offset+spread)/step)+2,n)
  ymin=max(int((y0+offset-spread)/step),0);ymax=min(int((y1+offset+spread)/step)+2,n)
  block=np.s_[ymin:ymax,xmin:xmax]
  p=shapely.points(X[block],Y[block])
  d=shapely.distance(shape,p)
  if not d.size:
   b['base']=0
   continue
  # Use a robust aggregate over the footprint. Keep supermarket and plaza on one broad bench.
  slab=np.median(base[block][d<=max(d.min()+.01,2.8)])
  # The 51 k3 entrance is at the edge of a steep cell beside the stair.
  # Carry the level landing across the steps before feathering the slope.
  apron={99779099:8.5,95867668:8}.get(b['id'],4)
  w=np.clip((spread-d)/(spread-apron),0,1)
  w=w*w*(3-2*w)
  # Resolve overlapping fillets by giving priority to actual foundations.
  weighted=w/(.01+1-w)
  accumulated[block]+=weighted*slab;weights[block]+=weighted
  b['base']=round(float(slab),3)
 blend=np.minimum(weights/(weights+1)*1.01,1)
 surface=(1-blend)*base+blend*accumulated/np.maximum(weights,.001)
 # Level the well-defined equipment pad inside the mapped play area.
 # The broad slope remains beyond the court, toward the river.
 if world.get('bridge'):
  pad=Polygon([(322.443,-108.274),(353.661,-88.55),(354.451,-117.741),(336.67,-130.949)])
  x0,y0,x1,y1=pad.bounds
  ix0,ix1=np.searchsorted(coords,[x0-10,x1+10])
  iy0,iy1=np.searchsorted(coords,[y0-10,y1+10])
  subset=np.s_[iy0:iy1,ix0:ix1]
  d=shapely.distance(pad,shapely.points(X[subset],Y[subset]))
  t=np.clip((d+1)/10,0,1)
  level=np.median(surface[subset][d==0])
  surface[subset]+=(level-surface[subset])*(1-t*t*(3-2*t))
 # A single, very gently pitched plane under the mapped bridge. Fit it to
 # the end elevations, then taper the approach back into the existing DEM.
 if world.get('bridge'):
  a,b=world['bridge']
  x,y=np.mean((a,b),axis=0)
  dx,dy=np.subtract(b,a)/math.dist(a,b)
  sample=lambda q:float(ndi.map_coordinates(surface,[[(q[1]+offset)/step],[(q[0]+offset)/step]],order=1)[0])
  lo,hi=sample(a),sample(b)
  slope=np.clip((hi-lo)/math.dist(a,b),-.018,.018)
  u=(X-x)*dx+(Y-y)*dy
  v=-(X-x)*dy+(Y-y)*dx
  t=np.clip((np.hypot(u,v)-13.5)/10,0,1)
  surface+=((lo+hi)*.5+u*slope-surface)*(1-t*t*(3-2*t))
  print('Dunayka abutments in source interpolation',round(lo+datum,3),round(hi+datum,3),'m')
 grid=np.rint(surface*1000).astype(int)
 result=dict(n=n,step=step,offset=offset,datum=datum,mm=grid.flatten().tolist())
 # Second pass ties the visible base precisely to the median rendered foundation.
 ht=sampler(result)
 for b in world['buildings']:
  values=[ht(*p) for p in b.get('gradePad',b['outline'])]
  b['base']=round(float(np.median(values)),3)
  b['low']=round(float(min(values)),3)
  b['high']=round(float(max(values)),3)
 world['relief']=result
 corners=[round(datum+ht(*p),2) for p in world['area']]
 keep=shapely.contains_xy(Polygon(world['area']),X,Y)
 from river import fit_channel
 fit_channel(world,ht)
 print('Elevation at boundary vertices',corners,'m EGM2008')
 print('Min, max interpolated elevations within site',round(float(surface[keep].min()+datum),2),round(float(surface[keep].max()+datum),2))
 print('Native grid spacing',round(ax,2),round(ay,2),'m, triangle mesh step',step,'m')
 return result
def sampler(grid):
 """Linear interpolation on the same grid triangles as in the walker's runtime."""
 n,step,offset,data=grid['n'],grid['step'],grid['offset'],grid['mm']
 def at(x,y):
  a=min(n-1.000001,max(0,(x+offset)/step));b=min(n-1.000001,max(0,(y+offset)/step))
  i,j=floor(a),floor(b);u=a-i;v=b-j;k=j*n+i
  if u>v:return (data[k]*(1-u)+data[k+1]*(u-v)+data[k+n+1]*v)*.001
  return (data[k]*(1-v)+data[k+n]*(v-u)+data[k+n+1]*u)*.001
 return at
if __name__=='__main__':
 import gzip,json
 world=json.load(gzip.open('assets/world.json.gz'))
 grid=create_relief(world)
 for b in world['buildings']:
  if b['near'] and b['high']-b['low']>.065:print(b['id'],b['address'],b['base'],b['low'],b['high'])
