from shapely.geometry import *
from shapely.ops import *
import math,json,gzip
raw=json.load(gzip.open('tools/map.osm.json.gz'))['elements']
lat,lon=57.578,39.913
sx,sy=59826.91,111370.19
def xy(a,b):return (round((b-lon)*sx,3),round((a-lat)*sy,3))
from playable import compile_outline, SURVEY, EXTENSIONS
bounds,area,original=compile_outline(xy)
points={i['id']:xy(i['lat'],i['lon']) for i in raw if i['type']=='node'}
ways={}
nodes={}
for it in raw:
 t=it.get('tags',{})
 i=it['id']
 if it['type']=='node' and t:nodes[i]=(Point(points[i]),t)
 if it['type']=='way':
  n=it['nodes']
  p=[points[k] for k in n if k in points]
  if len(p)<2:continue
  g=Polygon(p).buffer(0) if p[0]==p[-1] and len(p)>3 else LineString(p)
  if not g.is_empty: ways[i]=(g,t)
