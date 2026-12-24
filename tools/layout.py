"""Generate a local east/north site plan. Run from the Frunze directory."""
from geo import *
from playable import ROAD_LINKS
# Keep seeded placements inside their original margins. Both road links
# lie inside the 156 m survey margin. Extend paths explicitly below.
playable_bounds,playable_area=bounds,area
_,area,_=compile_outline(xy,road_links=False)
assert area.buffer(156).contains(playable_area)
import ilyinsky
from lane22 import replace_lane_blocks, lane_yard
from avenue_blocks import avenue_colliders,avenue_footprint,av_contacts
from retail_blocks import retail_colliders
from courtyard_blocks import courtyard_colliders
from west_skyline import west_additions
from motors import car_model
from lenta import Market
from washer import WASHER_POSE,WASHER_HULL,WASHER_TOP
from bondarny import LOT,Forecourt
from shapely.geometry.polygon import orient
from shapely.affinity import rotate,translate
from shapely import contains_xy,prepare
import random,math,gzip,os
import numpy as np
import mapbox_earcut as ear
from collections import defaultdict
from PIL import Image,ImageDraw,ImageFilter
from math import sin,cos,pi,atan2,hypot
R=random.Random(61303)
rand=R.uniform
choice=R.choice
def v(p):return [round(x,3) for x in p]
def coords(line):return list(map(v,line.coords))
def polys(s):
 if s.is_empty:return
 if s.geom_type=='Polygon':yield orient(s,1)
 elif hasattr(s,'geoms'):
  for g in s.geoms:yield from polys(g)
def lines(s):
 if s.is_empty:return
 if s.geom_type in ('LineString','LinearRing'):yield s
 elif s.geom_type=='Polygon':yield s.exterior
 elif hasattr(s,'geoms'):
  for g in s.geoms:yield from lines(g)
def parallel(l,d):return l.offset_curve(d,quad_segs=3,join_style=2,mitre_limit=2)
def frames(l,step,start=None,end=0):
 for x in lines(l):
  for s in np.arange(start if start!=None else step/2,x.length-end,step):
   p=x.interpolate(s)
   a=x.interpolate(max(0,s-0.25))
   b=x.interpolate(s+0.25)
   yield p.x,p.y,atan2(b.y-a.y,b.x-a.x)
def orientbox(x,y,a,w,h):
 return translate(rotate(box(-w/2,-h/2,w/2,h/2),a,use_radians=True),x,y)
def pack(s,minarea=.05):
 return [[coords(g.exterior)[:-1]]+[coords(r)[:-1] for r in g.interiors if abs(Polygon(r).area)>.02] for g in polys(s.simplify(.04)) if g.area>minarea]
def multi(s):return unary_union(s).buffer(0)
def strip(l,w):return l.buffer(w/2,quad_segs=4)
def shift(x,y,a,u,w):return x+cos(a)*u-sin(a)*w,y+sin(a)*u+cos(a)*w
def pt(x,y,a,u,w):return v(shift(x,y,a,u,w))
# Preserve the distant skyline and add coverage behind newly open streets.
region=original.buffer(260).union(area.buffer(156))
apron=area.buffer(70)
# All map-space geometry is in metres. Local +Y is north, +X is east.
props=defaultdict(list)
solids=[]; barriers=[];bodies=[];blocks=[];routes=[];patch=[];lots=[];forests=[];garages=[];trees=[];paint=[];plazas=[]
def prop(name,x,y,a=0,size=1,tint='ffffff'):
 props[name].append([*v((x,y)),round(a,5),round(size,3),tint])
def wall(g):
 for l in lines(g):
  if l.length>.1:barriers.append(coords(l))
limits=[]
def solid(g,cap=1.25,minarea=.05):
 for p in pack(g,minarea):
  solids.append(p[0]);limits.append(cap)
# Some housings use multiple perimeter ways instead of a single stored ring.
for key,pts,tags in west_additions(ways):ways[key]=(Polygon(pts),tags)
ilyinsky.replace_house(ways)
# Resolve the tyre workshop address from the two street panoramas.
ways[118481774][1].update({'addr:housenumber':'51 к4','name':'Шиномонтаж'})
# Restore the multipolygon school and court from the two original untagged rings.
ways[46769507]=(ways[46769507][0].difference(ways[88573002][0]),dict(building='school',name='Школа № 21',**{'building:levels':'3'}))
# Correct the off-centre restaurant tag against the observed roof and the door panorama.
# The old single polygon was displaced towards the secondary parking lot.
ways[894952980]=(Polygon([(67,-68),(101,-68),(101,-51),(67,-51)]),ways[894952980][1])
# The Lenta parking polygon extends into the edge of its access road.
# Keep the two planted strips separate and the driveway between them open.
lenta_origin=(37,-249,.568)
access_width=5.7
lenta_drive=strip(ways[118481768][0],access_width)
lenta_verges=multi([orientbox(*shift(*lenta_origin,(a+b)*.5,31.862),.568,b-a-1.38,1.69).buffer(.69,quad_segs=4)
                     for a,b in ((54,105),(116,136))]).difference(lenta_drive)
lenta_boundary,lot_tags=ways[535573527]
ways[535573527]=(lenta_boundary.difference(lenta_verges),lot_tags)
for i,(g,t) in ways.items():
 if not g.intersects(region):continue
 if t.get('amenity')=='parking' and g.area:lots.append(g)
 if t.get('natural')=='wood' and g.area:forests.append(g)
 if t.get('building','no')=='no' and i!=894952980:continue
 if g.area<4:continue
 n=3 if i==1495438872 else int(t.get('building:levels',1))
 if n<3 and g.distance(original)>140 and g.distance(area)>70:continue
 for f in polys(g):
  if f.area<4:continue
  if i==481261831:
   # Keep the OSM perimeter for its plaza. Recess the loading yard
   # in the building, contact mask and the player's collision ring.
   market=Market(coords(f.exterior)[:-1])
   f=Polygon(market.p)
  bodies.append(f)
  if f.intersects(apron):solid(avenue_footprint(i,f),1.18 if i==938592049 else 'b'+str(i))
  blocks.append(dict(id=i,outline=coords(f.exterior)[:-1],holes=[coords(w)[:-1] for w in f.interiors],levels=n,kind=t.get('building','retail'),address=t.get('addr:housenumber',''),street=t.get('addr:street',''),name=t.get('name',''),near=f.distance(area)<32))
  if f.intersects(apron):
   block=blocks[-1]
   # Keep the loading lane and building on the original levelled slab.
   if i==481261831:block['gradePad']=market.p[1:5]
   # Ground steps are already in retail_colliders. Keep the unusually
   # high pharmacy landing out of the independent roof / awning index.
   if i==99779099:block['walkDeck']=2.358
   if i==432077750:
    # The Leskova 23A stair and landing have explicit tread solids.
    block.update(name='Wildberries · Лескова, 23А',address='23А',street='улица Лескова',
                 kind='retail',walkDeck=3.374)
   for footprint in avenue_colliders(block):solid(Polygon(footprint),'b'+str(i))
   for loop,cap in retail_colliders(block):solid(Polygon(loop),cap,.01 if i==118481774 else .05)
   for loop,cap in courtyard_colliders(block):solid(Polygon(loop),cap)
   if i==920041902:
    # The spoke facing Frunze has a shorter column line and meets a
    # lower pad. The opposite entrance retains its own landing and rise.
    for edge in (16,9):
     p,q=block['outline'][edge:edge+2]
     L=math.dist(p,q);a=atan2(q[1]-p[1],q[0]-p[0])
     solid(orientbox(*shift(*p,a,L*.5,-2.17),a,14.35,4.66),1.96)
     for u in [-5.37,-3.68,3.68,5.37]:
      solid(orientbox(*shift(*p,a,L*.5+u,-3.64),a,.739,.78),5.20 if edge==9 else 12.04)
     for j in range(10):
      y,depth,top=(-4.67,.340,.173+(9-j)*.1787) if edge==9 else (-4.53,.345,.067+(10-j)*.184)
      solid(orientbox(*shift(*p,a,L*.5,y-j*.335),a,6.6,depth),top)
B=multi(bodies)
roads=[];walks=[];paths=[];main=[];crosses=[];roadmap=[];secondary=[];service=[];alley=[];segments=[]
for i,(g,t) in ways.items():
 h=t.get('highway')
 if not h or h=='planned' or not isinstance(g,LineString) or g.distance(area)>180:continue
 sub=t.get('service')
 isdirt=t.get('surface') in ('unpaved','ground','dirt','grass','fine_gravel','compacted')
 w={'secondary':10.9 if t.get('lanes')!='4' else 13.7,'tertiary':7.4,'residential':6.5,'unclassified':6,'footway':2.5,'path':1.45,'steps':2,'track':3.3}.get(h,4.35 if sub!='parking_aisle' else 4.8)
 if t.get('name')=='улица Лескова':w=7.8
 if i in [118481749,118481754,938690541]:crosses.append(g);w=4.2
 if i in [966148593,118481761]:w=6.15
 if i==118481768:w=access_width
 if i in (95867643,95867612,95867648):w=2.84
 if i==45737556:w=7.1
 if sub=='parking_aisle' and g.centroid.y<50 and ways[77467155][0].intersects(g):
  alley.append(g);isdirt=True;w=5.35
 for l in lines(g.intersection(region)):
  if l.length<.15:continue
  if h in ['footway','path','steps']:
   (paths if isdirt or (h=='path' and not t.get('surface')) else walks).append(strip(l,w))
  else:
   if h=='secondary':
    secondary.append(l);main.append(strip(l,w))
    # Footpaths are incomplete on this part of the avenue. Bridge gaps along the verges.
    for m in lines(parallel(l,-10.15)):walks.append(strip(m,2.65))
   elif h in ('residential','tertiary','unclassified'):
    main.append(strip(l,w))
    for side in [-1,1]:
     if i in [920041899,528205336] and side>0:continue
     for m in lines(parallel(l,side*6.3)):walks.append(strip(m,2.1))
   elif not isdirt:service.append(l)
   if isdirt:paths.append(strip(l,w))
   else:roads.append(strip(l,w))
  if h not in ('footway','path','steps') or not isdirt:roadmap.append([w,coords(l.simplify(.4)),t.get('name','')])
  segments.append((i,l,h,w))
def walk(a,w=2.0,earth=False):
 l=LineString(a)
 (paths if earth else walks).append(strip(l,w))
 if not earth:roadmap.append([w,coords(l),''])
def stop_alignment(x,y):
 # Place each shelter at a consistent setback, facing the carriageway.
 l=min(secondary,key=lambda s:s.distance(Point(x,y)))
 d=l.project(Point(x,y))
 n=l.interpolate(d)
 A=l.interpolate(max(0,d-1));D=l.interpolate(min(l.length,d+1))
 a=atan2(D.y-A.y,D.x-A.x)+pi
 return (*shift(n.x,n.y,a,0,10.65),a)
# The paving in front of No. 51 extends to the kerb along the entire stop.
stop51=stop_alignment(154,-6)
platform51=orientbox(*shift(*stop51,0,.61),stop51[2],34,10.64)
plazas.append(platform51)
walk([shift(*stop51,10.14,d) for d in (4.8,14.24)],2.64)
# School track, connecting paths, Dunayka path and the restaurant court.
for k in [88572994,88573004]:
 track=ways[k][0]
 paths.append(strip(track,2.77));roadmap.append([2.77,coords(track),''])
walk([(288,102),(289,123),(375,123),(375,179),(383,179)],2.9)
walk([(337,126),(338,160),(377,160)],1.7)
# A worn trail on the open eastern slope follows the edge of the canopy.
walk([(409,-170),(424,-155),(440,-142),(460,-128),(492,-108)],1.3,True)
plazas.append(Polygon([(99,-78),(124,-78),(124,-62),(101,-61)]))
walk([(102,-62),(123,-65),(139,-71)],3.8)
# Court paths, the diagonal shortcuts beside the supermarket, and cross-avenue connections
for a in [[(-82,272),(-42,293),(-24,304)],[(-61,256),(-25,278),(-6,287)],[(135,-71),(192,-36),(216,-23)],[(139,-93),(122,-99),(94,-65),(65,-46)],[(81,-21),(58,-55),(12,-84)],[(-49,218),(-8,183),(20,222),(87,227)],[(16,268),(7,251),(64,165),(83,142),(114,98),(132,77),(159,40),(202,-26),(250,-97)],[(81,142),(109,158),(144,183),(181,118),(163,98)],[(131,81),(164,104),(198,59),(255,-13),(278,-41),(306,-87)],[(159,40),(175,54),(202,72),(269,103)],[(219,-85),(244,-68),(259,-58),(279,-49)],[(234,-58),(249,-69),(266,-79)],[(39,-247),(122,-194),(150,-160)],[(70,-290),(137,-248),(184,-217)],[(10,-205),(68,-296)],[(-138,-436),(-71,-332),(-14,-361)],[(141,219),(96,287),(66,259)],[(254,209),(195,168),(152,129)]]:walk(a)
for a in [[(191,-37),(232,21),(264,75),(264,98)],[(266,99),(274,66),(285,37),(284,-5)],[(127,119),(193,66)],[(67,-284),(76,-324),(147,-340),(196,-276)],[(21,61),(-95,127),(-105,208)],[(-60,-323),(-135,-364),(-161,-397)],[(-67,-308),(-126,-301),(-178,-332)],[(-346,-10),(-406,44),(-382,74)]]:walk(a,1.35,True)
# Connect the entrance sides of 51/2, 51/3, 53 and Ilyinskaya 30
# to their own access lanes, avoiding the grass islands visible from above.
for path,width in [
 ([(329,-146),(330,-139),(310,-105),(299,-112),(282,-86)],1.72),
 ([(294,-173),(315,-160),(325,-153)],1.86),
 ([(256,-109),(292,-167)],1.9),
 ([(282,-83),(304,-69),(334,-51)],1.86),
 ([(308,-103),(352,-75)],1.53),
 ([(281,-18),(293,-37),(341,-7)],1.75),
 ([(275,-68),(302,-50),(352,-18)],1.97),
 ([(328,64),(355,11),(366,-6)],1.86),
 ([(269,-56),(270,-47),(277,-40),(284,-45)],1.76),
 ([(240,-77),(257,-63),(275,-75)],1.63),
 ([(318,-111),(330,-110),(342,-101),(351,-95)],1.42),
 ([(328,-137),(337,-124),(347,-115)],1.6),
 ([(374,-25),(380,-27),(401,-14)],1.55)
]:walk(path,width)
# Asphalt apron and service access at the river end of Yaroslavskaya.
lots.extend([Polygon([(437,-234),(454,-242),(470,-223),(461,-216),(446,-226)]),
             Polygon([(277,-83),(280,-93),(294,-116),(311,-110),(356,-81),(353,-75),(302,-105),(295,-106),(285,-87)]).buffer(0),
             Polygon([(300,-49),(323,-35),(346,-20),(351,-12),(329,-26),(298,-45)]),
             Polygon([(368,-11),(377,-22),(397,-14),(403,-17),(387,-32),(374,-28)])])
for i in [481261831,894952980,99779099,118481774,1495438872,364446968]:
 plazas.append(ways[i][0].buffer(5 if i!=481261831 else 8,join_style=2))
for f in bodies:
 if f.intersects(apron):plazas.append(f.buffer(1.05,join_style=2))
for i in [118481775,535573527,405601796]:
 if not any(g.equals(ways[i][0]) for g in lots):lots.append(ways[i][0])
lots.extend([Polygon(p) for p in [[(51,-62),(65,-22),(98,-30),(100,-48),(62,-55)],[(59,6),(0,-23),(-18,14),(36,39)]]])
# East and south workshop aprons. Leave the triangular grass island at the road bend.
ind_lot=Polygon([(26,-5),(52,23),(64,24),(79,3),(80,-12),(78,-25),(61,-39),(43,-33)])
lots.append(ind_lot)
walk([(93,-4),(76,23),(53,62)],1.95)
# Old fenced hardstanding on the eastern slope. The open strip north
# of it remains grass. The two parallel mapped paths stay distinct.
court=ways[95867616][0]
court_surface=orientbox(465.5,-179.25,.893,51,40.5).intersection(court.buffer(-2.15))
lots.append(court_surface)
road=multi(roads+lots).difference(B).simplify(.075)
pizza=Polygon([(100,-78),(124,-78),(124,-62),(101,-61)]).union(strip(LineString([(102,-62),(123,-65),(139,-71)]),3.8))
road=road.difference(pizza.difference(lenta_drive))
plazas.append(pizza)
artery=multi(main)
side=multi(walks+plazas).difference(road).difference(B).simplify(.06)
dirt=multi(paths).difference(road.union(side)).difference(B).simplify(.075)
# Plan garages in the co-operative from mapped aisle alignments, keeping every aisle open.
coop=ways[77467155][0].buffer(-1)
entry=ways[95867606][0]
p0,p1=list(entry.coords)[:2]
access_angle=atan2(p1[1]-p0[1],p1[0]-p0[0])
gx,gy=shift(*p0,access_angle,5.64,0)
gate_angle=access_angle-pi/2
prop('Co-op gate',gx,gy,gate_angle)
for s in [-1,1]:
 wall(LineString([shift(gx,gy,gate_angle,u*s,d) for u,d in [(6.2,0),(3.5,0),(4.15,2.83)]]))
 solid(orientbox(*shift(gx,gy,gate_angle,s*3.1,3.46),gate_angle,.26,.31),1.42)
apron_gate=orientbox(gx,gy,access_angle,15.5,13.4)
available=coop.difference(multi(paths+walks+roads+lots).buffer(.32)).difference(B.buffer(1)).difference(apron_gate)
garages_gaps=[]
co_rng=random.Random(98249)
def garage_tiles():
 placed=[]
 from shapely.strtree import STRtree
 for l in sorted(alley,key=lambda g:-g.length):
  for sign in [1,-1]:
   for x,y,a in frames(l,3.39,1.7,1.3):
    a+=pi if sign<0 else 0
    for deep in [6.0,5.15,4.35]:
     gx,gy=shift(x,y,a,0,3.36+deep/2)
     test=orientbox(gx,gy,a,3.29,deep-.08)
     if available.contains(test):
      placed.append((test,gx,gy,a,deep))
      break
 index=STRtree([p[0] for p in placed]);ok=set()
 for j,(test,x,y,a,h) in enumerate(placed):
  if any(k in ok and placed[k][0].intersection(test).area>.36 for k in index.query(test)):continue
  ok.add(j)
  # Rows have occasional empty bays, replanted gaps and clusters of faded metal.
  if co_rng.random()<(.19 if y< -155 else .108)+.068*sin(x*.081+y*.036):
   garages_gaps.append((x,y,a));continue
  garages.append(test)
  tint=co_rng.choice(['8d493a','845047','a55740','70403a','9a5545','6f3d35','914838','704d43','984631','a29f92','817f74','52636d','5a6657','776b63','695350'])
  variant=co_rng.choices(range(6),weights=(30,25,17,12,10,6))[0]
  prop('Garage'+str(round(h*10))+'_'+str(variant),x,y,a,1,tint)
  solid(test,[2.63,2.535,2.65,2.675,2.6,2.56][variant])
garage_tiles()
G=multi(garages)
# Keep the narrow timber poles on the soft edge of the driveways.
co_wires=[]
for l in sorted(alley,key=lambda p:-p.length):
 prev_pole=None
 if l.length<53:continue
 for x,y,a in frames(l,36,8.8,3):
  for sign in [1,-1]:
   xp,yp=shift(x,y,a,0,sign*2.94)
   p=Point(xp,yp)
   if not p.within(coop) or p.distance(G)<.19 or p.distance(B)<1.7 or p.within(apron_gate) or p.within(dirt):continue
   if any(p.distance(Point(u,v))<17 for u,v,*_ in props['Timber pole']):continue
   prop('Timber pole',xp,yp,a if sign==1 else a+pi)
   solid(p.buffer(.139,quad_segs=3),7.56)
   if prev_pole and math.dist(prev_pole,(xp,yp))<43:
    co_wires.append([prev_pole,v((xp,yp)),6.289])
    co_wires.append([prev_pole,v((xp,yp)),5.923])
   prev_pole=v((xp,yp));break
building_obstacles=multi([Polygon(r) for r,c in zip(solids,limits) if isinstance(c,str) or (c<2.54 and c!=1.42)])
# Grouping softens near-duplicate tile boundaries in the inset map.
hard=multi([road,side,dirt,B,G])
# Stop lines, zebra stripes and asphalt markings
def stripe(a,b,w=.13,c='e9e8da'):
 if math.dist(a,b)>.035:paint.append([v(a),v(b),w,c])
for i,l,h,w in segments:
 if h not in ('secondary','tertiary','residential','unclassified'):continue
 ways_count=(4 if w>12 else 3) if h=='secondary' else 2
 for j in range(ways_count+1):
  if j in (0,ways_count) and h!='secondary':continue
  o=(j/ways_count-.5)*(w-.65)
  length=3.6 if j in (0,ways_count) else 3.1
  for x,y,a in frames(parallel(l,o),3.6 if j in (0,ways_count) else 8.5,length/2):
   if any(hypot(x-X,y-Y)<10 for X,Y in [(-57,260),(-36,272),(-67,275),(-47,289),(-78,267),(-454,30),(150,-62),(169,-48)]):continue
   stripe(pt(x,y,a,-length/2,0),pt(x,y,a,length/2,0),.13)
for x,y,a,n in [(150,-62,.564,12),(169,-48,.564,14),(-57,260,.564,12),(-36,272,.564,12),(-78,267,-1.0,8),(-42,293,.564,12),(-449,21,.56,8)]:
 for j in range(n):
  u=(j-n/2+.5)*.9
  stripe(pt(x,y,a,u,-2.15),pt(x,y,a,u,2.15),.46,'eeeee4')
  if j<n-1:stripe(pt(x,y,a,u+.45,-2.15),pt(x,y,a,u+.45,2.15),.4,'f7c34b')
 for sign in [-1,1]:
  xp,yp=shift(x,y,a,sign*(n*.45+.9),sign*2.9)
  prop('Crossing',xp,yp,a if sign==1 else a+pi)
  if x!=-449:prop('Signal',*shift(x,y,a,sign*(n*.45+.8),-sign*2.7),a+pi if sign==1 else a)

# Parked vehicles and parking-bay markings. Vehicles use local +X as forward.
cars=[];carboxes=[]
colors=['e4e0d6','eeebe4','d9e1e1','a8b3bc','b3b2ae','646c74','48535e','31373f','222830','23292f','323539','6f858e','864137','a42627','233951','bbc0c3','bbbcb8','e5e7e2','252d39','3f515d','474744']
# The recycling cabinets in the April 2025 panorama had been cleared by
# June. Keep the approach open, including during parking allocation.
clear_apron=orientbox(70.42,-14.29,1.416,13.47,1.903)
for x,y in [(62.3,-5.93),(66.7,-22.51)]:
 prop('Timber pole',x,y,-1.12)
 solid(Point(x,y).buffer(.15,quad_segs=2),7.53)
co_wires.append([[62.3,-5.93],[66.7,-22.51],6.3])
for i,(p,t) in nodes.items():
 if not p.intersects(apron):continue
 if t.get('man_made')=='mast':
  prop('Mast',p.x,p.y)
  solid(orientbox(p.x,p.y,0,1.65,1.65),24.62)
 elif t.get('advertising')=='billboard':
  prop('Billboard'+str(i%4),p.x,p.y,.563)
  solid(p.buffer(.194,quad_segs=3),6.58)
private_court=Polygon([(63,-79),(118,-80),(124,-57),(94,-48),(61,-51)])
mall_center=LineString([shift(37,-249,.568,a,0) for a in (0,106)])
# Reserve bays for cart shelters, lights and wayfinding before filling the car park.
returns=[shift(37,-249,.568,u,d) for u,d in [(44,-7.19),(73,15.32),(30,-26.16)]]
lot_lights=[shift(37,-249,.568,u,d) for u,d in [(30,-21),(31,22),(81,21),(81,-23),(59,31.862),(59,-30)]]
lot_posts=[shift(37,-249,.568,30,d) for d in [-12,12]]
reserved=multi([clear_apron.buffer(.68),Point(62.3,-5.93).buffer(.63),Point(66.7,-22.51).buffer(.63)]+[orientbox(x,y,.568,4.9,2.4) for x,y in returns]+[Point(x,y).buffer(.54) for x,y in lot_lights+lot_posts])
projecting=building_obstacles
# Keep the view past the shelter open across the service road. The driveway
# and the marked parking aisles are circulation space, including the bends.
stop_view=orientbox(*shift(*stop51,7.6,8.1),stop51[2],49.8,25.6)
def avenue_point(u,d):
 # Inverse of the along-avenue and median-offset coordinates in heightfield.py.
 n=.541**2+.841**2
 return (.541*u+.841*(d+93.4))/n,(-.841*u+.541*(d+93.4))/n
spruces=[(*avenue_point(u,d),h) for u,d,h in ((252,54.67,4.62),(258,56.29,5.31),(269,54.06,3.98))]
lenta_lanes=multi([lenta_drive]+[strip(ways[k][0],4.35) for k in (920041895,920041896,920041897)])
frontage_clear=multi([stop_view,lenta_verges,lenta_lanes.buffer(.28)]+[Point(x,y).buffer(h*.37) for x,y,h in spruces])
bridge=ways[95867648][0]
bridge_a,bridge_b=list(bridge.coords)
axis=atan2(bridge_b[1]-bridge_a[1],bridge_b[0]-bridge_a[0])
deck=(*bridge.centroid.coords[0],axis)
# Keep the entire approach open, including the last metre at the lane.
bridge_walk=linemerge([ways[i][0] for i in (95867643,95867648,95867612)])
fresh=multi([bridge_walk.buffer(1.94),ways[109830383][0],Point(301,-65).buffer(2.3),
             Point(311,-157).buffer(2),Point(285,-99).buffer(1.5)])
frontage_clear=frontage_clear.union(fresh)
prepare(frontage_clear)
def car(x,y,a):
 q=orientbox(x,y,a,4.55,1.83)
 if q.distance(B)<.3 or q.distance(G)<.15 or any(hypot(x-X,y-Y)<5.3 and q.intersects(k) for X,Y,k in carboxes):return
 if q.intersects(reserved) or q.distance(projecting)<.34:return
 if q.intersects(artery) or q.intersects(private_court) or q.distance(mall_center)<2.6:return
 k=car_model(choice(['Saloon','Wagon','Saloon','Crossover']),*v((x,y)))
 size=rand(.965,1.025);tint=choice(colors)
 if frontage_clear.intersects(q):return
 carboxes.append((x,y,q))
 prop(k,x,y,a,size,tint if k!='Courier' else 'edece9')
 top={'Liftback':1.46,'City':1.53,'Estate':1.53,'SUV':1.76,'Courier':2.09,'Compact':1.52,'Wagon':1.53,'Crossover':1.75}.get(k,1.44)
 solid(q,round(top*size,3))
a=.568
# Double banks of perpendicular spaces separated by the pedestrian spine.
for u in [16.5,22,30,35.5,44,59,64.5,73,78.5,87,92.5,101]:
 for sign in [-1,1]:
  for j in range(14):
   x,y=shift(37,-249,a,u,sign*(4.48+j*2.71))
   if not lenta_boundary.buffer(-2.2).contains(Point(x,y)) or any(p.distance(Point(x,y))<2.6 for p in service):continue
   if not frontage_clear.intersects(orientbox(x,y,a,5.16,2.808)):
    for p in [-1.35,1.35]:stripe(pt(x,y,a,-2.52,p),pt(x,y,a,2.52,p),.094,'dddcd3')
   if R.random()<.37:car(x,y,a+choice([0,pi])+rand(-.041,.041))
for s in [-1,1]:
 for u in (14,56,96):
  end={14:48,56:94,96:104}[u]
  divider=LineString([pt(*lenta_origin,t,s*2.27) for t in (u,end)])
  for segment in lines(divider.difference(frontage_clear)):
   stripe(segment.coords[0],segment.coords[-1],.105)
 prop('Parking',*shift(37,-249,a,30,12*s),a+pi*.5)
for u in [8,51.5]:
 for j in range(-4,5):
  x,y=shift(37,-249,a,u+j*.88,0)
  stripe(pt(x,y,a,0,-2),pt(x,y,a,0,2),.43)
for i,l,h,w in segments:
 if not (h=='service' and l.intersects(apron) and l not in alley and l.length>18 and not l.intersects(ways[535573527][0])):continue
 if i not in [55894090,993208203,993208204,302730584,302730587,302730588,95867596,95867590,432077748,109830382,111294965,95867650,95867594,118481768,332249158,364446967,95867581,95867584,109972599,95867581,302730586,432077746,967909081,837349641,432077749,111294965,920041898]:continue
 for x,y,a in frames(l,6.1,5,4):
  if R.random()>.69:continue
  sign=choice([-1,1]) if i!=55894090 else 1
  xx,yy=shift(x,y,a,0,sign*2.98)
  if any(g!=l and g.distance(Point(xx,yy))<3.8 for g in service):continue
  if any(g.distance(Point(xx,yy))<4 for g in crosses):continue
  car(xx,yy,a+choice([0,pi])+rand(-.06,.06))
for j in range(8):
 x,y=shift(56,-8,.515,6.53,j*2.76)
 if Point(x,y).within(ind_lot) and j not in (2,5):car(x,y,.526+choice([0,pi])+rand(-.06,.06))
for i in [118481775,118481772,405601796]:
 g=ways[i][0]
 for a in range(-11,12):
  for b in range(-2,3):
   x,y=shift(g.centroid.x,g.centroid.y,.56,a*2.7,b*11)
   if Point(x,y).within(g.buffer(-2.5)) and R.random()<.74:car(x,y,choice([-.99,pi-.99]))
# Shinko yard, apron and three parking positions visible in the street view.
shop_a=(445.932,-223.03,-.704)
for u,vv,d,e,cap in [(2.73,-1.68,3.63,1.53,1.49),(9,-.84,2.18,.845,2.081),(7.17,-.582,.124,1.22,2.43)]:
 solid(orientbox(*shift(*shop_a,u,vv),shop_a[2],d,e),cap)
for x,y,a in [(445.3,-229.8,1.17),(452.7,-235.3,1.064),(461.3,-229.38,2.32)]:
 car(x,y,a)
# A few perpendicular bays on the fronts of Nos. 30 and 51/2.
parking_rng=random.Random(528)
for x,y,a,count in [(316.3,-99.4,.566,14),(304.2,-44.9,.566,10)]:
 for j in range(count):
  p=shift(x,y,a,j*2.63,0)
  if j not in [2,3,8,12] and parking_rng.random()<.73:
   car(*p,a+pi*.5+parking_rng.choice([0,pi])+parking_rng.uniform(-.049,.049))
  for side_sign in [-1,1]:
   p1=pt(*p,a,1.315*side_sign,-2.29);p2=pt(*p,a,1.315*side_sign,2.29)
   if LineString([p1,p2]).within(road):stripe(p1,p2,.084,'d0ccb9')
# Preserve the remnant parallel markings in the disused asphalt court.
for j in range(-7,8):
 line=LineString([shift(465.5,-179.25,.898,u,j*2.54) for u in [-22,22]])
 for fragment in lines(line.intersection(court_surface.buffer(-1.2))):
  for u in np.arange(0,fragment.length-1,3.85):
   if parking_rng.random()<.69:
    stripe(fragment.interpolate(u).coords[0],fragment.interpolate(u+parking_rng.uniform(1.24,3.71)).coords[0],.073,'8b897e')
C=multi([c for x,y,c in carboxes])
road=road.union(C.buffer(.46,join_style=2)).simplify(.05).union(lenta_drive).difference(lenta_verges)
side=side.difference(road)
dirt=dirt.difference(road)
def fence(l,kind='Rail',gap=3.05):
 for e in lines(l):
  for a,b in zip(e.coords,list(e.coords)[1:]):
   dist=math.dist(a,b)
   if dist<.2:continue
   count=max(1,round(dist/gap))
   for k in range(count):
    p=(k+.5)/count
    x,y=a[0]*(1-p)+b[0]*p,a[1]*(1-p)+b[1]*p
    props[kind].append([round(x,3),round(y,3),round(atan2(b[1]-a[1],b[0]-a[0]),5),[round(dist/count/gap,5),1,1],'ffffff'])
   wall(LineString([a,b]))
bondarny=Forecourt(ways[LOT][0])
for i in [967909080,114076042,46769505,95867628,118481772,LOT]:
 g=ways[i][0]
 q=g.exterior if g.area else g
 if i==LOT:q=bondarny.fence(q)
 fence(q.intersection(apron).difference(multi(walks+roads).buffer(.3)), 'Rail' if not g.area else 'Fence')
# OSM 95867616, keep openings onto both pedestrian routes.
fence(court.exterior.difference(multi([Point(445,-197).buffer(3.47),Point(486,-150).buffer(3.7)])),'Park fence')
# Cross-braced guard rails at the Dyadkovskaya crossing
for l in secondary:
 for m in lines(parallel(l,-5.98)):
  q=m.intersection(Point(158,-54).buffer(63)).difference(multi([p.buffer(3.65) for p in crosses+[LineString([(137,-70),(189,-36)])]]+[platform51.buffer(1.96)]))
  fence(q,'Cross rail')
# Metal construction hoarding with an access opening
works=ways[467638778][0].exterior
openings=multi(roads+walks+[Point(-116,192).buffer(10)])
# The long Frunze run is blue profiled steel. The return is pale zinc.
front=LineString(works.coords[3:5])
fence(works.difference(front).difference(openings),'Hoard')
fence(front.difference(openings),'Blue works fence')
lamps=[]
for i,(p,t) in nodes.items():
 if t.get('highway')=='street_lamp':
  lamps.append(tuple(p.coords[0]))
  prop('Twin light',p.x,p.y,.571)
for j in [-1,-2,-3,1,2,3,4]:
 x,y=shift(*((233,-172) if j>0 else (-53,271)),-1.001,j*39,0)
 lamps.append((x,y));prop('Twin light',x,y,.571)
for i,l,h,w in segments:
 if (h in ['residential','tertiary'] or (h=='service' and l not in alley and l.length>40)) and l.intersects(apron):
  for x,y,a in frames(l,39):
   X,Y=shift(x,y,a,0,w/2+1.1)
   if min(hypot(X-u,Y-b) for u,b in lamps)<21 or min(B.distance(Point(X,Y)),C.distance(Point(X,Y)))<1.4 or road.contains(Point(X,Y)):continue
   prop('Lamp',X,Y,a-1.57)
   lamps.append((X,Y))
# The crossing and approaches are mapped as lit.
for x,y,a in [(348.6,-150.42,1.48),(381.5,-152.44,-1.84),(399.73,-165.5,1.1),(422.4,-180.79,-2.25),(449.86,-203.45,-2.24)]:
 if not bridge_walk.buffer(1.66).contains(Point(x,y)):
  prop('Lamp',x,y,a)
  lamps.append((x,y))
for x,y in lamps:solid(Point(x,y).buffer(.14,quad_segs=2),10.7)
prop('Dunayka footbridge',*deck)
for sign in (-1,1):
 solid(orientbox(*shift(*deck,0,1.36*sign),axis,bridge.length+.48,.095),1.23)
# Low culvert mouth with a continuous headwall to close the upstream cut.
prop('River culvert',359.566,-310.756,-.0435)
solid(orientbox(359.566,-310.756,-.0435,8.22,.6),.82)
# Seed the existing vegetation from its original unplanted verge. Apply
# the new platform after the random passes so the local change does not
# reshuffle tree species, car liveries and distant courtyard plantings.
legacy_verge=orientbox(*stop_alignment(-6,209),18,5.7).difference(road)
for x,y,k in [(154,-6,0),(183,-143,0),(-50,222,1),(-70.330,348.632,1)]:
 X,Y,a=stop_alignment(x,y)
 centre=k and x< -65
 if centre:X,Y=shift(X,Y,a,2.0,2.5)
 prop('Leskova stop' if k else 'Dyadkovo stop',X,Y,a)
 wall(LineString([pt(X,Y,a,s,r) for s,r in [(-2.6,-.8),(-2.6,.8),(2.6,.8),(2.6,-.8)]]))
 solid(orientbox(X,Y,a,3.5,.7),2.85)
 prop('Stop sign',*shift(X,Y,a,20.3 if centre else -3.6,-5.72 if centre else -1),a+pi/2)
 prop('Bin',*shift(X,Y,a,-3.94 if centre else 3.63,-.34 if centre else .49),a)
 if centre:leskova_centre=(X,Y,a)
 elif x!=154:side=side.union(orientbox(X,Y,a,18,5.7).difference(road))
for x,y,a in [(-15,21,.54),(28,253,-1),(266,-86,.55),(322,-16,.55),(66,-27,-1.0)]:
 prop('Parking',x,y,a)
for x,y,a in [(36,220,.55),(54,185,-1),(65,170,-1),(149,61,-1),(119,86,-1),(94,131,2.15),(184,15,-1),(208,-20,-1),(255,-68,.56),(215,94,.55),(230,82,.55),(247,69,.55),(294,28,-1),(341.9,-98.8,.56),(331.4,-118.45,2.12),(299.9,-120,.41),(315.6,-40,.56),(352,-17,-1),(92,253,.54),(207,291,-1),(192,280,-1),(124,202,2.1),(255,176,-1),(63,-51,1.6)]:
 if min(Point(x,y).distance(B),Point(x,y).distance(C))<2:continue
 prop('Bench',x,y,a)
 solid(orientbox(x,y,a,2,.56))
 prop('Bin',*shift(x,y,a,1.66,.1),a)
# The observed pale playground surface fills the mapped quadrilateral.
# Use fine gravel around two compact safety mats rather than red paving
# across the neighbouring paths.
playground=ways[109830383][0]
sand=playground.buffer(-1.1).difference(road.union(B))
side=side.difference(sand)
dirt=dirt.union(sand)
play=[orientbox(333.9,-111.4,.56,5.32,5.08),orientbox(346.2,-105,.56,6.46,4.71)]
prop('Climbing frame',333.9,-111.4,.56)
prop('Swings',346.2,-105,.56+pi)
solid(orientbox(333.9,-111.4,.56,2.4,2.4),2.77)
solid(orientbox(346.2,-105,.56,4.17,1.87),2.45)
for x,y,a in [(224,65,.56),(154,160,.56),(129,252,.56),(177,193,.56),(320,33,.56)]:
 q=orientbox(x,y,a,17,11)
 if q.distance(B)<1 or q.intersects(C):continue
 play.append(q)
 prop('Climbing frame',*shift(x,y,a,-3,0),a)
 prop('Swings',*shift(x,y,a,4,0),a+pi)
 solid(orientbox(*shift(x,y,a,-3,0),a,2.4,2.4),2.77)
for x,y in returns:
 a=.568
 prop('Trolley return',x,y,a)
 solid(orientbox(x,y,a,4.6,2.1),2.33)
for i,(p,t) in nodes.items():
 if t.get('amenity')=='waste_disposal' and p.intersects(apron):prop('Dumpster',p.x,p.y,0)
solid(orientbox(135.85,-104.1,0,1.48,2.32),1.77)
for x,y,a in [(106,-69,.0),(111,-69,.0),(116,-69,.0),(120.5,-72,0)]:
 prop('Parasol',x,y,a)
 solid(orientbox(x,y,a,3.0,3.41),3.08)
# The café photographs show two rows of thuja inside the grass verge.
# Keep the front paving and the diagonal Lenta access lane free of trunks.
for x,y in [(107.1,-59.75),(109,-59.31),(110.9,-58.87),(112.8,-58.43),(114.7,-57.99),(116.6,-57.55),
            (107.7,-54.85),(109.7,-54.38),(111.7,-53.91),(113.7,-53.44)]:
 prop('Cypress',x,y,rand(0,6.28),rand(.85,1.18))
 solid(Point(x,y).buffer(.27,quad_segs=2),2.3)
for x,y in lot_lights:
 prop('Lot light',x,y,0)
for u in (137.5,141,144.5,151.6,155.2):
 prop('Flag',*shift(*lenta_origin,u,-2.2),.55)
# Service covers and drainage grates
for i,l,h,w in segments:
 if h=='secondary' or h=='service' and l not in alley and l.length>35:
  for x,y,a in frames(l,56,24,5):
   X,Y=shift(x,y,a,0,w*.28)
   if Point(X,Y).within(road) and Point(X,Y).distance(C)>1.4:prop('Manhole',X,Y,a)
   if h=='secondary':prop('Drain',*shift(x,y,a,0,-w*.5+.37),a)
# Refine woodland densities with mapped stands plus roadside tree rows.
forests += [Polygon(p) for p in [[(-70,67),(-47,89),(-17,35),(-62,-3),(-95,35)],[(88,250),(161,317),(215,312),(228,279),(142,184),(113,200)],[(69,-302),(-70,-369),(-33,-445),(211,-473),(226,-310)],[(324,-184),(333,-156),(346,-142),(357,-108),(361,-61),(406,-19),(481,-55),(407,-123),(396,-175),(410,-201),(425,-228),(397,-252)],[(-348,-15),(-194,-318),(-245,-301),(-412,-62)]]]
# Woodland at the south and east boundaries and the wooded Dunayka banks.
from river import watercourse,outline
river=watercourse(ways)
channel=outline(river)
river_surface=outline(river,False)
backwater=LineString(list(ways[45983338][0].coords)[9:]).buffer(2.38,cap_style=2)
water=multi([ways[45836573][0],ways[98590888][0],backwater,ways[102132195][0].buffer(1.32)]).intersection(box(-930,-930,930,930)).difference(multi([road,side,dirt,B,channel]))
deck_area=orientbox(*deck,bridge.length+2.1,2.83)
# These banks prohibit walking and jetpack landings. The deck is the only
# gap through the river. Segment the banks for efficient spatial queries.
no_land=channel.difference(deck_area)
channels=[]
# Clipping into short sections bounds the work per collision query.
for j in range(-320,0,16):
 for p in polys(no_land.intersection(box(335,j,565,j+16))):
  if p.area>.0001:channels.append(coords(p.exterior)[:-1])
forests+=[ways[45983338][0].buffer(39),ways[99779133][0].buffer(42),Polygon([(-567,-73),(-495,-8),(-401,-83),(-266,-354),(-477,-383),(-620,-268)]),Polygon([(-742,118),(-553,38),(-620,-140),(-772,-264)]),Polygon([(-374,127),(-198,235),(-108,249),(-122,291),(-319,180)])]
clearing=Polygon([(396,-173),(407,-157),(413,-128),(431,-111),(478,-82),(517,-68),(551,-106),(534,-179),(464,-220),(438,-211),(414,-185)])
F=multi(forests).intersection(region).difference(multi([water,channel,clearing]))
unsafe=multi([side.union(legacy_verge),dirt,road,B.buffer(2.35),projecting.buffer(.65),G.buffer(.4),multi(play),water,channel,playground,bridge_walk.buffer(1.96)]).buffer(.74)
# Keep the two open shop forecourts and the central pedestrian crossings unobstructed.
sightlines=multi([Polygon(p) for p in [[(-43,263),(-7,242),(18,274),(-8,303)],[(93,-80),(124,-82),(135,-61),(95,-48)],[(-221,193),(-162,188),(-183,158),(-218,163)]]]+[Point(x,y).buffer(4.1) for x,y in [(159.9,-18.2),(179,159),(-210,-74),(106,-205),(-89,-347),(301,-65),(250,-150)]])
# Broad clearing and the parallel surfaced walks are visible on the aerial.
sightlines=sightlines.union(multi([clearing.buffer(-8),Point(379,-154).buffer(2),
                                  Point(421,-182).buffer(3),Point(465,-220).buffer(3),
                                  Polygon([(266,12),(326,50),(310,88),(264,89),(253,39)])]))
# Keep the west path at Ilyinsky Lane 21 free of low shrubs even though
# the rear wall has windows, with no projecting stair to reserve this space.
sightlines=sightlines.union(Point(257.73,351.62).buffer(2.27))
R.seed(7739)
prepare(unsafe);prepare(F);prepare(region);prepare(apron)
occupied={}
def tree(x,y,h,var=None,observed=False):
 if not contains_xy(region,x,y) or contains_xy(unsafe,x,y):return
 if contains_xy(sightlines,x,y) and not (observed and contains_xy(clearing,x,y)):return
 # The storefront and the shelter have open grass in the street views.
 u=.541*x-.841*y;d=.841*x+.541*y-93.4
 if var!=6 and h>2.9 and ((223<u<290 and 26<d<60) or (79<u<120 and 30<d<46) or contains_xy(lenta_verges,x,y)):return
 key=(int(x//5),int(y//5))
 for i in [-1,0,1]:
  for j in [-1,0,1]:
   if any(math.hypot(x-X,y-Y)<max(1.7,min(4.5,(H+h)*.16)) for X,Y,H in occupied.get((key[0]+i,key[1]+j),[])):return
 occupied.setdefault(key,[]).append((x,y,h))
 if var==None:
  var=choice([0,1,1,1,1,1,2,3] if x< -140 or (y< -295 and x<100) else [0,0,0,1,1,2,3,3])
 trees.append([round(x,2),round(y,2),round(h,2),var,round(rand(0,6.283),2)])
 return True
for x,y,h in spruces:tree(x,y,h,6)
for i,(g,t) in nodes.items():
 if t.get('natural')=='tree':
  poplar=t.get('genus')=='Populus'
  tree(g.x,g.y,rand(4.71,6.54) if poplar else rand(7.5,12.65),5 if poplar else 1 if t.get('genus')=='Betula' else None)
for l in secondary:
 for s in [-13.5,-16.7]:
  for x,y,a in frames(parallel(l,s),rand(7,11),5,5):
   if R.random()<(.6 if s==-7.7 else .8) and not any(hypot(x-X,y-Y)<13 for X,Y in [(150,-62),(-57,260),(156,-6),(187,-140),(-50,222)]):
    tree(x+rand(-.5,.5),y+rand(-.5,.5),rand(6.2,11.6),choice([0,1,1,1,1,3]))
for x,y in lamps:
 for of in [7,17,28]:
  X,Y=shift(x,y,-1.0,of,rand(-.8,.8))
  if min(hypot(X-u,Y-v) for u,v in [(160,-55),(-47,268),(267,-213)])>15 and -275<Y<375:
   tree(X,Y,rand(5.5,7.1),5)
# The park edge has a legible avenue of young deciduous trees. Leave
# gaps where the parallel footways meet and around the workshop entrance.
for x,y,a in frames(parallel(ways[95867578][0],-3.6),7.52,5,4):
 tree(x,y,rand(4.7,7.5),5)
for x in range(-697,700,6):
 for y in range(-700,700,6):
  X,Y=x+rand(-3,3),y+rand(-3,3)
  if contains_xy(F,X,Y):
   if not contains_xy(apron,X,Y) and R.random()<.48:continue
   tree(X,Y,rand(8,16.5))
  elif R.random()<(.12 if contains_xy(apron,X,Y) else .052) and not coop.contains(Point(X,Y)) and not ways[467638778][0].contains(Point(X,Y)) and not ways[46769505][0].contains(Point(X,Y)):
   tree(X,Y,rand(4.7,13))
for x,y,a in garages_gaps:
 n=co_rng.random()
 if n<.27:tree(x,y,co_rng.uniform(5.7,12),1)
 elif n<.78:tree(x,y,co_rng.uniform(1.16,2.68),4)
 if n<.51:tree(*shift(x,y,a,0,2.1),co_rng.uniform(.88,2.09),4)
# Hedges and bushes at apartment foundations.
for b in blocks:
 if not b['near'] or b['levels']<5 or b['id']==920041902:continue
 mask=Polygon(b['outline']).buffer(3.82,join_style=2)
 for x,y,a in frames(mask.exterior,2.15):
  if .45*sin(x*.4+y*.07)+.54*cos(x*.138-y*.34)>co_rng.uniform(.12,.48):
   tree(x,y,co_rng.uniform(.92,1.97),4)
for j in range(1800):
 x,y,h,var,a=choice(trees)
 if h>5 and contains_xy(apron,x,y):tree(x+rand(-6,6),y+rand(-6,6),rand(1,2.8),4)

# Keep the clearing open and increase understory near the river. Run last
# so woodland edits cannot reshuffle the existing courtyard or distant LODs.
R.seed(284)
for i,row in enumerate(river):
 for j in (0,3):
  a=row[j];p=row[1 if j==0 else 2]
  scale=rand(.66,1.63)/math.dist(a,p)
  x=a[0]+(a[0]-p[0])*scale
  y=a[1]+(a[1]-p[1])*scale
  if i%9==2:tree(x,y,rand(7.42,13.8),choice([0,1,1,3]))
  elif sin(i*.272+j*7.4)+rand(-1,1)>-.44:tree(x,y,rand(1.25,2.82),4)
for i in range(0,len(river)-1,40):
 x,y=river[i][1]
 prop('Dunayka plants '+str(i),x,y)
# Roadside trees in the street panoramas either side of Baltiyskaya.
for x,y,h,variant in [(503,-205,10.8,1),(506,-202,8.7,0),(514,-199,11.4,0),
                       (516,-195,9.3,1),(517,-194,7.2,1),(508,-212,2.6,4),
                       (524,-181,12.4,0),(533,-177,9.7,3),(541,-173,8.65,1),
                       (527,-185,7.4,1),(527,-180,10.71,0),(518,-177,6.4,1),
                       (484,-215,9.51,1),(476,-228,9.18,1),(447,-217,9.7,1),
                       (461,-209,5.7,1),(480,-195,6.13,1)]:
 tree(x,y,h,variant)
# The broad procedural clearing clipped even the trees visible along the
# two footways. Restore those rows and the uneven growth along the old lot.
# Search only the grass beside each candidate. Never plant on asphalt, the
# road, the bridge approach, the marked clearings or a comparison camera.
planting=random.Random(5791)
cameras=[(489,-204.5),(462,-234.5),(467.5,-228.1),(447,-251),(379,-153.94)]
def plant(x,y,h,variant,reach=2):
 for j in range(25):
  r=reach*math.sqrt(j/24)
  u=x+cos(j*2.4)*r;w=y+sin(j*2.4)*r
  if min(math.hypot(u-i,w-k) for i,k in cameras)<3.45:continue
  if tree(u,w,h,variant,True):return
# A row of young crowns in the strip between the paths. The large meadow
# up the slope to the river stays open.
for j,(x,y,a) in enumerate(frames(parallel(ways[95867578][0],3.15),7.24,6,3)):
 if j in [2,11]:continue
 plant(x,y,planting.uniform(4.35,7.8),5,1.5)
for j,(x,y,a) in enumerate(frames(ways[95867578][0],9.4,4,6)):
 if j in [3,4,9]:continue
 u,w=shift(x,y,a,0,-planting.uniform(5.55,6.8))
 plant(u,w,planting.uniform(3.2,9.2),planting.choice([1,0,5]))
# Regrowth around the rusted chain link, with clear openings at the paths.
for x,y,a in frames(court.exterior,1.45):
 if min(hypot(x-445,y+197),hypot(x-486,y+150))<4.1:continue
 if planting.random()<.46:continue
 u,w=shift(x,y,a,0,planting.choice([-1,1])*planting.uniform(.52,2.65))
 plant(u,w,planting.uniform(.58,2.58),4,1.32)
for x,y,h,t in [(466,-213,6.9,0),(463,-209,8.1,1),(459,-207,5.9,1),
                (474,-204,4.7,3),(439,-188,4.3,0),(487,-160,6.7,0),
                (492,-165,4.6,1),(493,-177,7.64,1),(488,-184,6.27,0),
                (504,-203,8.2,1),(510,-203,10.2,0),(516,-202,8.8,1),
                (526,-194,11.8,0),(530,-190,7.5,0),(536,-184,9.73,1),
                (544,-182,12.4,1),(539,-206,8.6,0),(550,-180,9.8,0),
                (525,-157,10.62,1),(535,-136,11.42,0),(514,-153,6.27,0),
                (505,-171,7.98,1),(512,-161,5.57,0),(501,-174,8.75,1),
                (454,-215,7.22,0),(479,-196,4.68,0),(472,-207,3.5,1),
                (491,-186,7.9,0),(475,-211,5.7,1),(500,-190,9.27,1)]:
 plant(x,y,h,t,4.15)
# The workshop approach is a compacted and patchy apron in the 2025 views.
# Preserve the carriageway and walk around it, plus all mapped model pads.
yard=Polygon([(436,-234),(442,-240),(454,-244),(466,-231),(468,-225),(463,-222),(455,-228),(445,-222),(438,-225)]).buffer(.54)
yard=yard.intersection(road).difference(multi([artery,B,bridge_walk.buffer(1.65)]))
road=road.difference(yard)
dirt=dirt.union(yard)
# The 2023 panorama and 2025 aerial view both show an open verge facing
# the kiosk forecourt. Trim the procedural rows here after all random draws.
verge=LineString([(214,-93),(227,-112)]).buffer(4.1)
trees[:]=[t for t in trees if not contains_xy(verge,t[0],t[1])]
# Surfaces are triangulated once. The web runtime never has to run the GIS pipeline.
playmat=multi(play).difference(road.union(B))
from frontages import access, clear_landings
ilyinsky.parking(car)
import forecourt
road,side,dirt=forecourt.restaurant(road,side,dirt,B,carboxes,prop,solid,stripe,orientbox)
C=clear_landings(props,carboxes,solids)
C=bondarny.fit(props,carboxes,solids,prop,solid,orientbox)
# Small washer-fluid dispenser between the workshop and the timber pole.
# The front moulding projects into the narrow gap by the parked liftback.
wx,wy,wa=WASHER_POSE
prop('Washer kiosk',wx,wy,wa)
solid(Polygon([shift(wx,wy,wa,*q) for q in WASHER_HULL]),WASHER_TOP)
road=road.union(C.buffer(.46,join_style=2))
road,side,dirt=access(road,side,dirt,B,playmat,trees,unsafe,roadmap,props)
road,side,dirt=ilyinsky.locale(ways,B,C,road,side,dirt,props,trees,prop,fence,solid,roadmap,co_wires)
B=replace_lane_blocks(ways,blocks,solids,limits,trees,area,B)
road,side,dirt=forecourt.edges(road,side,dirt,B,trees,blocks,C)
import school_courts
road,side,dirt=school_courts.approach(blocks,road,side,dirt,B,C,trees,props,barriers,prop,solid,fence)
from works import placement as place_works
dirt,storage,work_tracks=place_works(ways[467638778][0],blocks,prop,solid,trees,road,side,dirt,orientbox)
side=side.difference(playmat).buffer(0)
side=lane_yard(side,road,dirt,B,area,trees)
dirt=dirt.difference(side.union(playmat))
# The 56И approach is open all the way to the left pair of shutters.
# A short grass island survives opposite the right pair. The pale yard
# wraps around the end to a clearing behind the adjoining lower store.
def service_yard():
 a,b=next(item['outline'] for item in blocks if item['id']==364446968)[:2]
 ang=atan2(b[1]-a[1],b[0]-a[0])
 def pad(*uv):return Polygon([shift(*a,ang,u,v) for u,v in uv])
 skirt=pad((-5.4,-4),(-5.4,15.6),(27.73,15.6),(27.73,-5.43))
 fore=pad((-4,-2),(-3,-16.21),(7.5,-16.2),(10.58,-13.9),(10.74,-12),
          (10.49,-9.63),(11.67,-7.58),(13.35,-7.26),(18.53,-7.97),
          (20.16,-11.33),(22.7,-6.37),(22.53,1.24),(-.27,1.24))
 rear=pad((-4.32,-2.76),(-4.52,5.16),(-4.18,10.63),(-.29,11.4),
          (-.51,16.43),(4.78,17.14),(8.26,20.73),(12.75,21.21),
          (19.18,20.75),(22.44,20.01),(24.88,17.01),(25.41,14.42),
          (27.7,11.97),(28.12,7.61),(26.01,3.91),(25.16,2.51),
          (24.71,-2.36),(7.36,-1.79))
 # Shift the three crowns interrupting the rear lane to its wooded edge.
 edge=[shift(*a,ang,u,v) for u,v in ((1.18,17.93),(7.16,22.49),(19.72,23.23))]
 for t in trees:
  if edge and contains_xy(rear,t[0],t[1]):
   q=min(edge,key=lambda p:math.dist(t[:2],p))
   edge.remove(q)
   t[:2]=v(q)
 newroad=road.union(fore.difference(B))
 walk=side.difference(skirt)
 grit=dirt.union(rear.difference(B)).difference(newroad.union(walk))
 return newroad,walk,grit
road,side,dirt=service_yard()
# Fit only the ground at Leskova after the seeded district passes.
from leskova_stop import northern_avenue, thresholds, vestibule
road,side,dirt,B=northern_avenue(leskova_centre,ways,road,side,dirt,B,blocks,trees,
                                props,paint,roadmap,prop,fence,solid,stripe,orientbox)
# Update the detail margin only after seeded parking and vegetation have
# been located. A chase camera can extend beyond the surveyed boundary.
for b in blocks:
 if b['near']:continue
 footprint=Polygon(b['outline'],b['holes'])
 if footprint.distance(playable_area)>=32:continue
 b['near']=True
 tag='b'+str(b['id'])
 if tag not in limits:solid(footprint,tag)
vestibule(blocks,solids,limits,solid)
# Link the paid lot to the real lane with a continuous paved apron.
driveway=bondarny.pad(36.08,-2.6,7.75,8.52)
road=road.union(driveway)
side=side.difference(driveway)
dirt=dirt.difference(driveway)
# The truck apron reaches the returned wall and the service road across
# the back. Preserve the traffic, parking and promenade survey above.
truck_pad=Polygon([market.xy(x,y) for x,y in ((.18,81.2),(96.47,81.2),(96.47,101.84),
                  (87,102.2),(73,103.25),(64,102.6),(51,106.18),(9,106.2),(.18,104.1))])
truck_pad=truck_pad.difference(B)
road=road.union(truck_pad)
side=side.difference(truck_pad)
dirt=dirt.difference(truck_pad)
from outskirts import plan as beyond
surroundings,far_mask,road,side,dirt,water=beyond(
  xy,playable_area,region,blocks,road,side,dirt,water,multi([G,channel,playmat]),trees)
paved=multi([side,road,dirt,playmat,water,channel])
ground=box(-970,-970,970,970).difference(paved)
def surfaces(g):
 data=[]
 for a in pack(g):
  flat=[p for r in a for p in r]
  ids=ear.triangulate_float64(np.array(flat,dtype=float),np.cumsum([len(r) for r in a],dtype=np.uint32))
  data.append([flat,ids.tolist(),[len(r) for r in a]])
 return data
# Surface contact, grass setback and road-edge fields. The blue channel is the walker's height mask.
def raster(g,size=3072,span=1120):
 m=Image.new('L',(size,size))
 draw=ImageDraw.Draw(m)
 def ring(l):return [(round(size*(x/span+.5)),round(size*(.5-y/span))) for x,y in l.coords]
 for p in sorted(polys(g),key=lambda p:-p.area):
  draw.polygon(ring(p.exterior),255)
  for r in p.interiors:draw.polygon(ring(r),0)
 return m
import scipy.ndimage as ndi
def dist(g):
 return ndi.distance_transform_edt(np.asarray(raster(g))<128).astype('float32')*(1120/3072)
def blur(g,f):return np.array(raster(g).filter(ImageFilter.GaussianBlur(f)),dtype='f')/255
occlusion=(1-.56*np.exp(-dist(B.union(G).union(storage).union(far_mask))*.62))*(1-.64*blur(C,2.6))*(1-.25*blur(C.buffer(1),5))
mask=Image.new('L',(3072,3072))
d=ImageDraw.Draw(mask)
for x,y,h,*_ in trees:
 u=(x/1120+.5)*3072;v0=(.5-y/1120)*3072;r=h*.23*3072/1120
 d.ellipse([u-r,v0-r,u+r,v0+r],255)
occlusion*=1-.38*np.array(mask.filter(ImageFilter.GaussianBlur(6)),dtype='f')/255
md=dist(ground)
occlusion*=1-.21*np.exp(-md*1.47)*(md>.02)
def arr(k):return Image.fromarray(np.uint8(np.clip(k*255,0,255)))
red=arr(occlusion);green=arr(np.minimum(dist(paved.union(B).union(G).union(storage)),16)/16)
blue=arr((np.asarray(raster(road))<128)*.55+(np.asarray(raster(side))>0)*.45)
# Paired tire ruts on the unpaved lanes. Leave the alpha nonzero so that
# colour channels survive premultiplied-alpha decoding in the browser.
lanes=multi([strip(parallel(l,sign*.825),.366) for l in alley for sign in [-1,1]])
lanes=lanes.union(work_tracks)
lanes=lanes.union(multi([strip(LineString([(440,-238+u),(444,-234+u),(450,-231+u),(455,-239+u)]),.39) for u in [-.86,.86]]))
# A lower alpha than any wheel rut identifies the old parking slabs for
# the mottled road shader. The blue kerb channel is unchanged.
tracks=arr(np.minimum(1-.74*blur(lanes,.62),1-.89*blur(court_surface.buffer(.34),.39)))
Image.merge('RGBA',[red,green,blue,tracks]).save('assets/field.png',compress_level=8)
# Map for visual audits, never used as a 3D background
def audit():
 size=1824
 im=Image.new('RGB',(size,size),'#c8cfaa')
 for geom,col in [(F,'#81a469'),(dirt,'#a89078'),(side,'#f9f2dd'),(road,'#85857e'),(playmat,'#cc8569'),(water.union(river_surface),'#3d8195'),(deck_area,'#b5ada4'),(B,'#424447'),(G,'#8f5445'),(C,'#254353')]:im.paste(col,mask=raster(geom,size,1140))
 draw=ImageDraw.Draw(im,'RGBA')
 def xy(x,y):return (x/1140+.5)*size,(.5-y/1140)*size
 for x,y,h,*_ in trees:
  u,v0=xy(x,y);r=h*.39
  draw.ellipse((u-r,v0-r,u+r,v0+r),(36,92,58,142))
 for x,y,a,*_ in props['Dyadkovo stop']+props['Leskova stop']:
  u,v0=xy(x,y);draw.ellipse([u-4,v0-4,u+4,v0+4],'blue')
 for k in barriers:draw.line([xy(*p) for p in k],'#9f2722',2)
 draw.line([xy(*p) for p in playable_area.exterior.coords],'#f37b20',4)
 draw.rectangle([8,size-34,340,size-8],fill='#1f2527')
 draw.text((17,size-27),'© OpenStreetMap contributors    openstreetmap.org/copyright',fill='white')
 im.save('tools/plan.png')
audit()
routes=[coords(linemerge([ways[i][0] for i in [1192602497,60117747]]).simplify(.18))] + [coords(linemerge([ways[i][0] for i in [1192602491,1192602492,142592857,1192602493]]).simplify(.18))]
# Straight walking segments with clear turning space for the local pedestrians
blocked=multi([Polygon(p) for p in solids]+[LineString(p).buffer(.1) for p in barriers]+[Point(x,y).buffer(.29) for x,y,h,*_ in trees if h>2.9]+[Point(x,y).buffer(.29) for k in ('Bin','Signal','Crossing','Stop sign','Parking','Flag') for x,y,*_ in props[k]])
free=side.buffer(-.28).difference(blocked.buffer(.39)).intersection(apron.union(playable_area))
promenades=[]
def add_track(l):
 for e in lines(l.intersection(free)):
  if e.length<18:continue
  p=e.simplify(.29)
  for a,b in zip(p.coords,list(p.coords)[1:]):
   if math.dist(a,b)>18 and LineString([a,b]).within(free.buffer(.01)):promenades.append([v(a),v(b)])
for l in secondary:add_track(parallel(l,-10.15))
for w0,path,nm in roadmap:
 if w0<=2.65:add_track(LineString(path))
 if nm=='улица Лескова':
  for off in [-6.3,6.3]:add_track(parallel(LineString(path),off))
print('Walk cycles',len(promenades))
# Southbound shelters have the dark sign band. The overlay reuses their
# precise transforms without creating another stop, barrier or boarding point.
for stem in ('Dyadkovo','Leskova'):
 for row in props[stem+' stop']:
  if cos(row[2])<0:props[stem+' LED'].append(row.copy())
wires=list(co_wires)
for k in ['Twin light','Lamp']:
 coords_light=sorted([tuple(v[:2]) for v in props[k]],key=lambda p:-p[1])
 if k=='Twin light':
  for a,b in zip(coords_light,coords_light[1:]):
   if math.dist(a,b)<51:wires.append([a,b,9.23])
 else:
  for a in coords_light:
   candidates=[b for b in coords_light if b[1]<a[1] and 29<math.dist(a,b)<44 and abs(.84*(b[0]-a[0])+.54*(b[1]-a[1]))<6]
   if candidates:
    b=min(candidates,key=lambda q:math.dist(a,q))
    if LineString([a,b]).distance(B)>1.5:wires.append([a,b,6.06])
out=dict(coop=coords(ways[77467155][0].exterior)[:-1],limits=limits,promenades=promenades,wires=wires,area=coords(playable_area.exterior)[:-1],bounds=playable_bounds,origin=[lat,lon],scale=[sx,sy],survey=[list(reversed(k)) for k in SURVEY],extensions=EXTENSIONS,connections=ROAD_LINKS,bridge=coords(bridge),river=river,channels=channels,water=pack(water.union(river_surface)),surface=[surfaces(q) for q in [ground,road.difference(channel),side.difference(channel),dirt.difference(channel),playmat,water]],buildings=blocks,solids=solids,walls=barriers,trees=trees,props=props,roads=roadmap,paint=paint,routes=routes,forest=pack(F),parking=pack(multi(lots)),garagePlots=pack(G.buffer(.35).buffer(-.35)))
def save(d,p):
 with gzip.open(p,'wt',encoding='utf8',compresslevel=8) as f:json.dump(d,f,separators=(',',':'),ensure_ascii=False)
from heightfield import create_relief,sampler
from ground import ground_mesh
out['surroundings']=surroundings
create_relief(out)
# Frunze 49 and 51 have level thresholds across a gently sloping court.
# Resolve tread, rail and pier heights after the building datums are fitted.
sample_ground=sampler(out['relief'])
for block in blocks:
 for shape,cap in thresholds(block,sample_ground):solid(shape,cap,.01)
 for loop,cap in av_contacts(block,sample_ground):solid(Polygon(loop),cap)
ground_mesh(out)
save(out,'assets/world.json.gz')
print('Buildings',len(blocks),'Garage bays',len(garages),'Trees and shrubs',len(trees),'Parked cars',len(carboxes),'Crossings',len(crosses))
print('Road area',round(road.area),'Ground triangles',sum(len(t[1])//3 for s in out['surface'] for t in s))

