"""Unity parking and pedestrian layers for the procedural Frunze survey.

Keep the offline environmental walk self-contained. Its baked car occlusion
and static barriers are replaced by movable Unity objects at run time.
"""
import gzip
import json
import math
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Polygon, LineString, Point
from shapely.strtree import STRtree
from shapely.ops import unary_union

from architecture.schools import EXTRA_SOLIDS

MODELS = ('Wagon','Saloon','Crossover','Courier','Compact','City','SUV','Estate','Liftback')


def offset(x,y,a,u,v):
    return [round(x+u*math.cos(a)-v*math.sin(a),3),round(y+v*math.cos(a)+u*math.sin(a),3)]


def rect(x,y,a,length=4.55,width=1.83):
    return [offset(x,y,a,u*length*.5,v*width*.5) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]


def service_yard(world):
    """Replace the survey's 2025 rack and door, leaving the offline walk intact.

    The steel leaf opens inward within the non-enterable footprint.
    Reassign the three old obstacles to the rack, boards and narrow ramp
    matching tools/architecture/services.py. All rises are above grade.
    """
    workshop=next(b for b in world['buildings'] if b['id']==95867607)
    a,b=workshop['outline'][2:4]
    yaw=math.atan2(b[1]-a[1],b[0]-a[0])
    def xy(u,v):return offset(*a,yaw,u,v)
    moves=[((2.73,-1.68),rect(*xy(-.472,-1.371),yaw,1.547,.945),2.471),
           ((9,-.84),rect(*xy(2.850,-.935),yaw,4.174,1.814),.181),
           ((7.17,-.582),rect(*xy(5.669,-.533),yaw,.922,1.183),.208)]
    index=range(len(world['solids']))
    for old,p,height in moves:
        target=Point(xy(*old))
        ids=[i for i in index if Polygon(world['solids'][i]).centroid.distance(target)<.013]
        if len(ids)!=1:raise ValueError(f'Expected one 2025 yard obstacle at {target}')
        world['solids'][ids[0]]=p
        world['limits'][ids[0]]=height


# Bent parking row by Камелия. Heights, vehicle models and colours come
# from the existing fleet. Keep two vacancies between the front and end.
FLOWER_BAYS=[
    (-32.04,313.69,-.37),(-31.06,316.52,2.76),(-29.96,319.43,-.41),
    (-28.74,322.39,2.72),(-27.47,325.35,-.41),
    (-23.67,332.49,-1.014),(-21.12,334.13,2.131),
    (-15.46,337.71,-1.010),(-12.78,339.48,-1.013)
]


def prepare(world):
    """Keep every vehicle inside the walkable area and clear of street objects.
    Reuse empty painted slots at Lenta for stranded vehicles near the rim.
    """
    service_yard(world)
    for flight in EXTRA_SOLIDS:
        world['solids'].append(flight['p'])
        world['limits'].append(flight['height'])
    ring=Polygon(world['area'])
    solids=[Polygon(p) for p in world['solids']]
    valid=[int(k) for k,p in enumerate(solids) if len(p.exterior.coords)==5 and abs(p.area-4.55*1.83)<.012]
    bays={tuple(round(z,2) for z in p.centroid.coords[0]):i for i in valid for p in (solids[i],)}
    positions=[]
    for key in MODELS:
        for car in world['props'].get(key,[]):
            x,y=car[:2]
            k=bays.get((round(x,2),round(y,2)))
            if k is None:
                k=min(valid,key=lambda i:solids[i].centroid.distance(Point(x,y)))
            if solids[k].centroid.distance(Point(x,y))>.003:
                raise ValueError(f'Missing parking footprint at {x}, {y}')
            positions.append((k,car))
    vehicle_ids={i for i,car in positions}
    assert len(vehicle_ids)==len(positions)
    original=[solids[i] for i,car in positions]
    # A parallel space generated against the Ilyinskaya driveway overlaps
    # the ends of two perpendicular rows. Park nose out, between those cars.
    # Preserve the original outlines above to remove the baked contact shadows.
    for i,car in positions:
        if math.hypot(car[0]-327.921,car[1]+91.457)>.1:continue
        flank=[q for j,q in positions if j!=i and math.dist(q[:2],car[:2])<4.7]
        if len(flank)!=2:continue
        left,right=sorted(flank,key=lambda q:q[0])
        x,y=[round((a+b)/2,3) for a,b in zip(left[:2],right[:2])]
        a=round(math.atan2(right[1]-left[1],right[0]-left[0])-math.pi/2,5)
        trial=Polygon(rect(x,y,a))
        if any(trial.distance(solids[j])<.25 for j,_ in positions if j!=i):continue
        car[:3]=x,y,a
        world['solids'][i]=rect(x,y,a)
        solids[i]=trial
    fixed=[p for i,p in enumerate(solids) if i not in vehicle_ids]
    fixed.extend(LineString(line).buffer(.061) for line in world['walls'])
    fixed.extend(Polygon(p) for p in world['channels'])
    fixed.extend(Point(x,y).buffer(.019*h) for x,y,h,*_ in world['trees'] if h>2.9)
    for key,r in {'Signal':.19,'Crossing':.08,'Stop sign':.11,'Bin':.24,
                  'Flag':.09,'Parking':.08,'Dumpster':.72,'Lot light':.15}.items():
        fixed.extend(Point(x,y).buffer(r) for x,y,*_ in world['props'].get(key,[]))
    obstacles=STRtree(fixed)
    safe=ring.buffer(-.35)
    blocked=[]
    for i,car in positions:
        stall=solids[i]
        if not safe.contains(stall) or len(obstacles.query(stall.buffer(.13),predicate='intersects')):
            blocked.append((i,car))
    occupied=STRtree(fixed+[solids[i] for i,_ in positions])
    parking=unary_union([Polygon(p[0],p[1:]) for p in world['parking']])
    parking=parking.buffer(.15)
    slots=[]
    angle=.568
    for row in (16.5,22,30,35.5,44,59,64.5,73,78.5,87,92.5,101):
        for side in (-1,1):
            for index in range(14):
                x,y=offset(37,-249,angle,row,side*(4.48+index*2.71))
                a=round(angle+(math.pi if row in (16.5,30,44,59,73,87,101) else 0),5)
                q=Polygon(rect(x,y,a))
                if not (parking.contains(q) and safe.contains(q)):continue
                # Keep a straight way out and protect the pedestrian spine.
                sweep=Polygon(rect(*offset(x,y,a,1.45,0),a,7.55,2.53))
                if len(occupied.query(sweep,predicate='intersects')):continue
                if not safe.contains(sweep):continue
                slots.append((x,y,a,q))
    # Use displaced cars first so the identities and counts stay stable.
    # Prefer the light and dark finishes in the summer street photographs.
    near=[item for item in blocked if item[1][4] in
          ('edece9','e4e0d6','e5e7e2','d9e1e1','31373f','48535e','474744','252d39')]
    if len(near)<len(FLOWER_BAYS): raise ValueError('Missing cars at the flower shop')
    stays=[]
    for pos,(x,y,a) in zip(near,FLOWER_BAYS):
        i,car=pos
        q=Polygon(rect(x,y,a))
        if not safe.contains(q) or len(occupied.query(q.buffer(.29),predicate='intersects')):
            raise ValueError(f'Obstructed flower shop bay at {x}, {y}')
        if any(q.distance(p)<.48 for p in stays):raise ValueError('Tight flower shop bay')
        stays.append(q)
        blocked.remove(pos)
        world['solids'][i]=rect(x,y,a)
        car[:3]=x,y,a
    changed=len(stays)
    for i,car in blocked:
        x,y,a=car[:3]
        if not slots:raise ValueError('No more clear parking bays')
        def score(slot):
            u,v,heading,_=slot
            return math.hypot(x-u,y-v)
        slot=min(slots,key=score)
        slots.remove(slot)
        x,y,a,q=slot
        world['solids'][i]=rect(x,y,a)
        car[:3]=x,y,a
        changed+=1
    print(f'Parking: {len(positions)} vehicles, {changed} moved to available bays')
    return vehicle_ids,original


def footpaths(root,world,vehicle_ids):
    """The base cost grid excludes parked cars. FootpathAtlas adds their
    current positions and releases the space as each car pulls away.
    """
    static=dict(world)
    for field in ('limits','solids'):
        static[field]=[v for i,v in enumerate(world[field]) if i not in vehicle_ids]
    graph=subprocess.check_output(['node','tools/grid.mjs','--pipe'],cwd=root,
                                   input=json.dumps(static,separators=(',',':')).encode())
    return gzip.decompress(graph)


def remove_contacts(field,original):
    """Undo the two static car-only factors from layout.py. Preserve the
    original trees, buildings, kerbs and every non-lighting channel exactly.
    """
    size=field.width
    assert size==field.height==3072
    def factor(radius,sigma,strength):
        mask=Image.new('L',(size,size))
        draw=ImageDraw.Draw(mask)
        for shape in original:
            p=shape.buffer(radius) if radius else shape
            draw.polygon([(round(size*(x/1120+.5)),round(size*(.5-y/1120))) for x,y in p.exterior.coords],255)
        return 1-strength*np.asarray(mask.filter(ImageFilter.GaussianBlur(sigma)),dtype='f')/255
    old=np.asarray(field.getchannel('R'),dtype='f')
    light=(old+.499)/factor(0,2.6,.64)/factor(1,5,.25)
    channels=list(field.split())
    channels[0]=Image.fromarray(np.clip(light,0,255).astype('uint8'))
    return Image.merge('RGBA',channels)
