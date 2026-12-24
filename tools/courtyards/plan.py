"""Match the original kit to the actual terrain, pavement and obstacle survey.

This step only reads project data. Write an intermediate JSON for Blender.
"""
from pathlib import Path
from math import sin, cos, radians, degrees, pi, sqrt, atan2, hypot, dist, ceil, floor
from random import Random
from collections import Counter, defaultdict
import sys
import argparse
import json
import gzip
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, Point, LineString, box
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
import mapbox_earcut

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent))
from frontages import ENTRIES
from ground import cut
from heightfield import sampler

def coord(p):return p['x'],p['y']
def shape(s):return Polygon(list(map(coord,s['p']))).buffer(0)
def plus(a,x=0.,y=0.):
    u,v,w=a
    return u+x*cos(w)-y*sin(w),v+x*sin(w)+y*cos(w)
def local(a,p):
    x,y,w=a;u,v=p
    return (u-x)*cos(w)+(v-y)*sin(w),(v-y)*cos(w)-(u-x)*sin(w)
def rect(a,w,h,x=0.,y=0.):
    return Polygon([plus(a,x+i*w*.5,y+j*h*.5)for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
def point(p):return dict(x=round(p[0],4),y=round(p[1],4))
def dims(z):return [round(x,4)for x in z]
def polygons(q):
    if q.is_empty:return
    if q.geom_type=='Polygon':
        if q.area>.000003:yield q
    elif hasattr(q,'geoms'):
        for p in q.geoms:yield from polygons(p)
def combine(geom):
    return unary_union([s.buffer(0) for s in geom if not s.is_empty])
def surface(parts):
    pieces=[]
    for vertices,_,sizes in parts:
        n=0;rings=[]
        for lim in sizes:
            rings.append(vertices[n:n+lim]);n+=lim
        pieces.append(Polygon(rings[0],rings[1:]))
    return combine(pieces)

def fold(poly,step):
    # Split clipped polygons at every grid vertex and every SW–NE diagonal,
    # using the very same cutter as the district's baked ground.
    for p in polygons(poly):
        rings=[list(q.coords)[:-1]for q in [p.exterior,*p.interiors]]
        pts=[v for ring in rings for v in ring]
        ids=mapbox_earcut.triangulate_float64(np.asarray(pts,dtype='d'),
                                            np.cumsum(list(map(len,rings)),dtype='u4'))
        for i in range(0,len(ids),3):
            for part in cut([pts[j] for j in ids[i:i+3]],step):
                if len(part)<3:continue
                for j in range(2,len(part)):
                    a,b,c=part[0],part[j-1],part[j]
                    det=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
                    if abs(det)>.000001:yield (a,b,c)if det>0 else (a,c,b)

class Site:
    def __init__(self):
        from traffic import Departures
        self.r=Random(30195153)
        data=ROOT/'Unity/Frunze/Assets/Frunze/Survey'
        self.data=json.load(gzip.open(data/'District.bytes'))
        w=json.load(gzip.open(ROOT/'assets/world.json.gz'))
        if self.data['relief']!=w['relief']:
            raise ValueError('World and Unity terrain disagree. Rebuild the survey first.')
        self.motor=Departures(self.data)
        self.at=sampler(w['relief'])
        self.step=w['relief']['step']
        self.group={g['key']:g['items']for g in self.data['groups']}
        self.footprints={b['id']:shape(b['outline'])for b in self.data['buildings']}
        limits=box(104,-172,406,241)
        self.grass,self.road,self.walk,self.dirt,self.rubber,self.water=[
            surface(p).intersection(limits)for p in w['surface']]
        # Subtract numerical slivers at land cover transitions before decorating.
        self.grass=self.grass.difference(self.rubber).difference(self.walk)
        self.soft=combine([self.dirt,self.grass])
        self.blocked=combine([shape(z) for z in self.data['solids']
            if len(z['p'])>=3 and limits.contains(Point(coord(z['p'][0])))])
        self.walls=unary_union([LineString(list(map(coord,z['p'])))for z in self.data['walls']])
        self.walks=unary_union([LineString(list(map(coord,z['p'])))for z in self.data['walks']])
        self.trunks=[(q['x'],q['y'],q['scale']['y'],g)for g,rows in self.group.items()
                    if g.startswith('Tree') for q in rows if limits.contains(Point(coord(q)))]
        self.trees=combine([Point(x,y).buffer(.23*h+.115,quad_segs=4)
                            for x,y,h,_ in self.trunks])
        self.free=self.grass.difference(self.blocked.buffer(.25))
        self.occupied=combine([self.blocked,self.trees,self.walls.buffer(.13),self.walks.buffer(.59)])
        self.plants=self.grass.buffer(-.17).difference(self.occupied.buffer(.115))
        for p in [self.grass,self.road,self.walk,self.dirt,self.rubber,self.occupied,self.plants,self.free]:
            sh.prepare(p)
        self.rows=[]
        self.replaced=[]
        self.blocks=[]
        self.paths=[]
        self.chunks=defaultdict(list)
        self.planted=[]
        self.registry=json.load(gzip.open(HERE.parent/'map.osm.json.gz'))['elements']
        self.nodes={v['id']:((v['lon']-self.data['lon'])*self.data['scale']['x'],
                             (v['lat']-self.data['lat'])*self.data['scale']['y'])
                    for v in self.registry if v['type']=='node'}
        self.byid={v['id']:v for v in self.registry if v['type']=='way'}
        self.play=Polygon([self.nodes[n] for n in self.byid[109830383]['nodes']])

    def height(self,x,y):
        if sh.contains_xy(self.rubber,x,y):return .082
        if sh.contains_xy(self.walk,x,y):return .128
        if sh.contains_xy(self.road,x,y):return 0.
        if sh.contains_xy(self.dirt,x,y):return .069
        return .072
    def top(self,x,y):return self.at(x,y)+self.height(x,y)

    def row(self,key,p,dist=90,heading=0.,scale=1.,h=None,shade=True,z=None,world=False,begin=0):
        x,y=p
        if z is None:z=self.top(x,y)
        self.rows.append(dict(key=key,x=round(x,4),y=round(y,4),z=round(z,5),yaw=round(heading,5),
                              size=round(scale,4),tall=round(scale if h is None else h,4),
                              range=dist,begin=begin,shade=shade,world=world,wear=key.startswith('Wear ')))
    def block(self,poly,h,source):
        assert poly.is_valid and poly.area>.0004
        if self.motor.conflicts(poly):raise ValueError('Car route conflict '+source)
        if poly.distance(self.walks)<.53:
            raise ValueError('Route conflict '+source)
        self.blocks.append(dict(source=source,p=[point(v)for v in list(poly.exterior.coords)[:-1]],
                                height=round(h,3)))
    def replace(self,group,r,key,detail=None,rdist=32,z=None):
        p=coord(r)
        self.replaced.append(dict(source=group,**point(p),yaw=r['yaw']))
        # Near and distant geometry share a pivot and exactly one transition.
        distance={'Bench':42,'Bin':34,'Double swing':61,'Tower 0':72,'Tower 1':72}.get(key)
        self.row(key,p,distance or 123,r['yaw'],z=z)
        if distance:self.row('Distant '+key,p,237,r['yaw'],z=z,begin=distance,shade=distance>=60)
        if detail:self.row(detail,p,rdist,r['yaw'],shade=False,z=z)

    def chunk(self,group,kind,**kwargs):
        # Consolidate the many small, grade-matched patches into local meshes.
        # Keep rig silhouettes, distant rails and transparent wear separate.
        if group.startswith(('Verge','Paving','Details','Square','Sand edges')):
            p=(kwargs['tri'][0][0] if kind=='patch' else kwargs['pts'][0] if 'pts'in kwargs else kwargs['p'])
            category='Details' if group.startswith('Details') else 'Square' if group.startswith(('Square','Sand edges')) else 'Verge'
            width={'Square':96,'Verge':87,'Details':69}[category]
            group='%s %d %d'%(category,floor((p[0]-18)/width),floor((p[1]-12)/width))
        self.chunks[group].append(dict(kind=kind,**kwargs))
    def patch(self,group,part,base,style,c,level=.005,finish=9):
        if part.is_empty:return
        triangles=[]
        for tri in fold(part,self.step):
            triangles.append([dims((*p,self.at(*p)+base+level))for p in tri])
        if triangles:self.chunk(group,'patch',tri=triangles,c=c,mat=finish,style=style)
    def stamp(self,group,p,a,b,angle,color,level=.007,style=0):
        # Perimeter follows the real soil grade. Reject footprints crossing a kerb.
        x,y=p
        z=self.height(x,y)
        if any(abs(self.height(*plus((x,y,angle),a*cos(i*pi/4),b*sin(i*pi/4)))-z)>.023 for i in range(8)):return
        ring=[]
        for i in range(13):
            t=i*pi*2/13
            s=self.r.uniform(.84,1.14)
            u,v=plus((x,y,angle),s*a*cos(t),s*b*sin(t))
            ring.append(dims([u,v,self.at(u,v)+z+level*.78]))
        group='Wear %d %d'%(floor(x/76),floor(y/76))
        self.chunk(group,'spot',mid=dims([x,y,self.at(x,y)+z+level]),ring=ring,c=color,style=style)
    def worn(self,q,base,style,line,width):
        if q.is_empty:return
        colors={'meadow':'fc77bf','trail':'695039','sand':'6b573e',
                'grass edge':'b280d8','dirt edge':'5c6e50'}
        tone={'meadow':.94,'trail':.86,'sand':.82,'grass edge':.83,'dirt edge':.84}[style]
        border=style.endswith(' edge')
        tri=[]
        for section in fold(q,self.step):
            pts=[]
            for x,y in section:
                v=Point(x,y)
                d=line.distance(v)
                t=line.project(v)
                fade=min(1.,t/.22,(line.length-t)/.22) if border else min(1.,t/.743,(line.length-t)/.74)
                falloff=max(0.,1.-d/(width if border else width*.61))
                mask=min(.97,tone*fade*falloff*(1.1 if border else 1.6))
                pts.append(dims([x,y,self.at(x,y)+base+.005,mask]))
            if max(z[3] for z in pts)>.007:tri.append(pts)
        if tri:
            x,y=q.centroid.coords[0]
            group='Wear %d %d'%(floor(x/76),floor(y/76))
            self.chunk(group,'wear',tri=tri,c=colors[style],breakup=.81 if border else .94)

    def plant(self,key,p,scale=1.,h=None,angle=None,visible=None,clear=True):
        x,y=p
        if clear and not sh.contains_xy(self.plants,x,y):return False
        woody=key.startswith('Shrub')
        angle=self.r.uniform(-180,180)if angle is None else angle
        self.row(key,p,visible or (83 if woody else 29),angle,scale,h,shade=woody)
        self.planted.append(p)
        return True

    def benches(self):
        bykey=self.group['Bin']
        for r in self.group['Bench']:
            x,y=coord(r)
            if not (143<x<369 and -140<y<190):continue
            self.replace('Bench',r,'Bench','Bench grain',19)
            a=(x,y,-radians(r['yaw']))
            binrow=min(bykey,key=lambda q:dist(coord(q),plus(a,1.66,.1)))
            assert dist(coord(binrow),plus(a,1.66,.1))<.004
            self.replace('Bin',binrow,'Bin','Bin ribs',29)
            group=self.cell(x,y)
            # Thin, trampled oval at the feet and two mixed soil contacts.
            if self.height(x,y)>.05:
                self.stamp(group,plus(a,0,-.493),1.113,.395,a[2],'7d705c',.005,1)
                self.stamp(group,coord(binrow),.4,.362,a[2],'6e644f',.006,1)
            for s in [-1,1]:
                for t in [-1,1]:
                    foot=plus(a,s*.817,t*.289)
                    self.stamp(group,foot,.207,.121,a[2],'483d34',.009)
                    # The surveyed seat at 53 straddles a dropped kerb.
                    # Small level bearing blocks keep the feet on both surfaces.
                    if (x,y)==(299.9,-120.):
                        cap=max(self.top(*foot)+.016,self.top(x,y)+.012)
                        self.chunk(group,'foot',p=dims([*foot,cap]),t=a[2])
            self.stamp(group,(x,y),1.24,.569,a[2],'322819',.006,4)
            self.stamp(group,coord(binrow),.36,.361,a[2],'45332b',.008,4)
            # Short banks of shrubs at the back of seats, leaving the approaches open.
            for n in range(8):
                p=plus(a,self.r.uniform(-1.56,1.87),self.r.uniform(.79,1.3))
                if any(dist(p,q)<.63 for q in self.planted[-9:]):continue
                if self.plant('Shrub '+str(n%3),p,self.r.uniform(.51,1.03),self.r.uniform(.65,1.01)):
                    self.stamp(group,p,.443,.402,a[2],'665b41',.004,2)
                if n%3==0:self.plant('Sedge',plus(a,-1.16,.41+n*.07),.93)
        for r in self.group['Dumpster']:
            x,y=coord(r)
            if (153<x<394 and -140<y<140):
                # OSM identifies the disposal node. Its collision radius covers
                # a level concrete wheel pad, including at a road/grass seam.
                contact=max(self.top(x+u,y+v) for u in (-.607,0,.607) for v in (-.467,0,.467))
                z=contact+.015
                self.chunk('Wheel pad '+str(round(x)),'stand',p=dims([x,y,z]))
                self.replace('Dumpster',r,'Container','Container trim',z=z+.012)
                self.stamp(self.cell(x,y),(x,y),.91,.73,0,'4d4c48',.005)
        for r in self.group['Lamp']:
            x,y=coord(r)
            if (142<x<389 and -162<y<204):
                # Lamp source mesh and light source stay in the main street batch.
                self.row('Lamp plinth',(x,y),42,r['yaw'],z=self.at(x,y)+max(0.,self.height(x,y)-.06))
                self.stamp(self.cell(x,y),(x,y),.355,.359,0,'555142',.006)

    @staticmethod
    def cell(x,y):
        return 'Verge %d %d'%(floor(x/48.),floor(y/48.))

    def write(self,path):
        chunks=[]
        for group,ops in sorted(self.chunks.items()):
            chunks.append(dict(key=group,ops=ops))
            if group.startswith(('Verge','Wear')):distance=80
            elif group.startswith('Details'):distance=36
            elif group.startswith('Loops'):distance=48
            elif group.startswith(('Railing','Square')):distance=117
            elif group.startswith('Garden'):distance=74
            elif group.startswith('Wheel pad'):distance=123
            else:distance=174
            # World mesh pivots are recovered by the existing Frunze mesh importer.
            self.row(group,(0.,0.),distance,shade=group.startswith(('Garden','Railing')),z=0.,world=True)
        payload=dict(rows=self.rows,blocks=self.blocks,replaced=self.replaced,chunks=chunks)
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(payload,separators=(',',':')))
        print('Replaced',dict(Counter(r['source']for r in self.replaced)))
        print('Blocks',dict(Counter(r['source']for r in self.blocks)))
        print('Plants',dict(Counter(r['key']for r in self.rows if r['key'].startswith(('Shrub','Sedge','Tree','Flowers')))))
        print('Landscape groups',len(chunks))


    def mat(self,key,a,w,h,mode,base=.082):
        # EPDM tiles with recessed joints. Keep the underlying visual and walk
        # surfaces. The sill around the accessible edges stays below 17 mm.
        x,y,t=a
        u=max(1,round(w/.51))
        v=max(1,round(h/.51))
        if mode=='runout':u=4;v=4
        for i in range(u):
            for j in range(v):
                dx=w/u;dy=h/v
                cx=(i+.5)*dx-w/2
                cy=(j+.5)*dy-h/2
                palette=['a45844','a65c49','99513f','a15342','9c5546']
                if mode=='school':palette=['a66b46','a67253','a86448','a46348']
                if i in (0,u-1) or j in (0,v-1):palette=['5b6564','58605e','536461','575e5e']
                elif mode in ('common','school') and hypot(cx+3,cy)<2.47:
                    palette=['497574','547c78','4c7772']
                elif mode in ('common','school') and abs(cx-4)<2.68 and abs(cy)<2.08:
                    palette=['8d5444','914f40','9d5641']
                elif mode in ('swing','runout') and abs(cx)<2.01 and abs(cy)<1.65:
                    palette=['567270','51766d','607b73']
                p=rect(a,dx-.008,dy-.008,cx,cy)
                if self.walk.intersects(p):p=p.difference(self.walk)
                if not p.is_empty:self.patch(key,p,base,'pad',self.r.choice(palette),.0075,9)
        # Narrow strips in the joints read as charcoal rubber at close range.
        for n in range(2):
            for i in range(1,(u if n==0 else v)):
                p=rect(a,.012,h,i*w/u-w/2,0)if n==0 else rect(a,w,.012,0,i*h/v-h/2)
                self.patch(key,p.difference(self.walk),base,'joint','593e37',.004,9)
        for e in [-1,1]:
            self.patch(key,rect(a,w-.008,.045,0,e*(h/2-.024)).difference(self.walk),base,'tape','3c4948',.0115,9)
            self.patch(key,rect(a,.045,h-.095,e*(w/2-.024),0).difference(self.walk),base,'tape','3d4645',.0115,9)
        # Small exposed granules concentrated at entry points.
        flecks=[]
        for j in range(round(2.45*w*h)):
            p=plus(a,self.r.uniform(-.49,.49)*w,self.r.uniform(-.49,.49)*h)
            flecks.append(dims([*p,self.at(*p)+base+.0099]))
        self.chunk('Details '+key,'grit',pts=flecks,size=.009)

    def rails(self,key,a,b,kind='garden'):
        line=self.motor.trim(LineString([a,b]))
        if line is None:return
        envelope=line.buffer(.084,cap_style='square')
        if self.blocked.distance(line)<.35 or self.trees.distance(line)<.08 or self.walks.distance(line)<.66:return
        if self.walk.distance(line)<.11 or self.road.distance(line)<.23:return
        if self.walls.distance(line)<.63:return
        if any(line.distance(p)<.64 for p in self.paths):return
        if any(line.distance(Point(coord(r)))<1.01 for r in self.group['Bin']):return
        if any(line.distance(Point(coord(r)))<1.12 for r in self.group['Bench']):return
        count=max(1,round(line.length/(1.72 if kind=='garden' else 2.034)))
        pts=[line.interpolate(j/count,normalized=True).coords[0]for j in range(count+1)]
        grade=[dims([*p,self.top(*p)])for p in pts]
        self.chunk(key,'rail',pts=grade,style=kind)
        if kind=='play':self.chunk('Loops '+key.split()[-1],'rail',pts=grade,style='infill')
        self.block(envelope,.61 if kind=='garden' else .795,'low garden rail' if kind=='garden' else 'play rail')

    def play_areas(self):
        for r in self.group['Climbing frame']:
            x,y=coord(r)
            variant=0 if x>324 or x<185 else 1
            a=x,y,-radians(r['yaw'])
            self.replace('Climbing frame',r,'Tower '+str(variant),'Tower fittings '+str(variant),39)
            # The base survey blocks the platform only, including the one
            # at 109830383. Add treads, slide, runout and the actual roof height.
            self.block(rect(a,2.29,2.28),3.76 if variant==0 else 3.49,'canopy')
            self.block(rect(a,1.141,1.029,1.527,0),2.136,'stairs')
            self.block(rect(a,.714,.939,-1.403,0),2.069,'chute head')
            self.block(rect(a,1.034,.852,-2.253,0),1.351,'chute')
            self.block(rect(a,.826,.814,-3.135,0),.645,'runout')
            group='Square '+str(round(x))
            if x>324:
                # Complete the original short mat under the slide.
                self.mat(group,a,5.32,5.08,'tower')
                self.mat(group,(*plus(a,-3.569,0),a[2]),1.82,2.17,'runout',.069)
            else:
                q=min(polygons(self.rubber),key=lambda q:q.distance(Point(x,y)))
                centre=q.centroid.coords[0]
                self.mat(group,(*centre,a[2]),17,11,'school' if x<185 else 'common')
            for s in [-1,1]:
                for j in [-1,1]:
                    self.stamp(group,plus(a,.938*s,.927*j),.206,.203,a[2],'4b3934',.016)
                    self.stamp(group,plus(a,.94*s,.94*j),.146,.137,a[2],'3c2d2b',.018)
                self.stamp(group,plus(a,1.974,s*.429),.166,.127,a[2],'594538',.016)
                self.stamp(group,plus(a,-2.764,.289*s),.181,.132,a[2],'564a3f',.017)
            self.stamp(group,(x,y),1.54,1.42,a[2],'695843',.0127,4)
            self.stamp(group,plus(a,1.614,0),.816,.673,a[2],'675643',.013,4)
            self.stamp(group,plus(a,-1.849,0),1.58,.728,a[2],'6a513b',.014,4)
            self.stamp(group,plus(a,-3.83,0),.46,.564,a[2],'716553',.016,3)
            self.stamp(group,plus(a,2.148,0),.318,.451,a[2],'6f5748',.017,3)
        for r in self.group['Swings']:
            x,y=coord(r)
            a=x,y,-radians(r['yaw'])
            self.replace('Swings',r,'Double swing','Swing fittings',26)
            self.block(rect(a,4.188,2.038),2.867,'swing')
            group='Square '+str(round(x))
            if x>340:self.mat(group,a,6.46,4.71,'swing')
            for s in [-1,1]:
                for t in [-1,1]:
                    self.stamp(group,plus(a,1.99*s,.946*t),.249,.208,a[2],'4e4034',.0185)
                    # Embed circular clamps into the actual graded rubber, not in the air.
                    p=plus(a,1.99*s,.946*t)
                    self.chunk('Details '+group,'flange',p=dims([*p,self.top(*p)+.013]))
                self.stamp(group,plus(a,.956*s,.015*s),.356,.572,a[2],'786859',.015,3)
        for n,p in enumerate(polygons(self.rubber)):
            group='Square '+str(round(p.centroid.x))
            for v,q in zip(p.exterior.coords,list(p.exterior.coords)[1:]):
                # Anchor two-tone perimeter strips across the 8 m diagonals.
                line=LineString([v,q])
                count=ceil(line.length/1.04)
                pts=[line.interpolate(j/count,normalized=True).coords[0] for j in range(count+1)]
                self.chunk(group,'edging',pts=[dims([*r,self.at(*r)+.088])for r in pts],style=0)
        # Use the clear sand side of the play boundary. Keep the two street
        # approaches, bench clearances and the opening to the east bank.
        sand=max(polygons(self.dirt),key=lambda p:p.intersection(self.play).area)
        self.playground=sand
        for i,p in enumerate(sand.exterior.coords[:-1]):
            q=sand.exterior.coords[i+1]
            side=LineString([p,q])
            if side.length<1.66:continue
            n=ceil(side.length/1.13)
            points=[side.interpolate(j/n,normalized=True).coords[0]for j in range(n+1)]
            self.chunk('Sand edges','edging',pts=[dims([*v,self.at(*v)+.086])for v in points],style=1)
            # A patchy strip at the earth edge, inside the sand. No false
            # outlines under the approach paths.
            for j in range(0,n,2):
                v=side.interpolate((j+.5)/n,normalized=True).coords[0]
                angle=atan2(q[1]-p[1],q[0]-p[0])
                for sign in [-1,1]:
                    u=plus((*v,angle),0,sign*.349)
                    if self.grass.contains(Point(u)):
                        self.plant('Sedge',u,self.r.uniform(.83,1.473))
                    elif sand.contains(Point(u)):
                        self.stamp('Sand edges',u,self.r.uniform(.52,1.201),.356,angle,'8c805f',.006,2)
        for a,b in [((327.08,-105.34),(338.97,-97.82)),((344.62,-94.18),(351.57,-89.76)),
                    ((353.83,-93.39),(354.12,-104.82)),((354.15,-108.95),(354.28,-116.87)),
                    ((351.82,-119.07),(345.52,-123.75)),((326.26,-114.01),(329.22,-118.56))]:
            self.rails('Railing 30',a,b,'play')
        # Front and rear openings allow access to the diagonal desire lines.
        for x,y in [(224,65),(320,33)]:
            a=x,y,.56
            for v in [-1,1]:
                u=-1 if v>0 else 1
                self.rails('Railing '+str(x),plus(a,-8.74*u,5.91*v),plus(a,-1.34*u,5.91*v),'play')
                self.rails('Railing '+str(x),plus(a,2.27*u,5.91*v),plus(a,7.96*u,5.91*v),'play')

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    args=cli.parse_args()
    from landscape import build
    site=Site()
    site.benches()
    site.play_areas()
    # Node 10921786729 intersects the recorded departure from bay 203.
    # Keep this drive open until its route and barrier are revised together.
    build(site)
    site.write(args.out)

if __name__=='__main__':main()
