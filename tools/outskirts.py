"""Visual surroundings for high viewpoints. No gameplay objects or route changes.

Source © OpenStreetMap contributors, ODbL 1.0. See SOURCES.md.
The game contains only the geometry and tags used in this scene. To regenerate
the small extract from the corresponding Overpass JSON response:
python tools/outskirts.py map.json
"""
import gzip
import json
from pathlib import Path
from random import Random

from shapely import contains_xy, prepare
from shapely.geometry import LineString, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

QUERY="""[out:json][timeout:45][bbox:57.5692,39.8967,57.5868,39.9293];(way[building];way[highway];way[landuse~"^(forest|grass|meadow|allotments|orchard|railway|garages)$"];way[natural~"^(water|wood|tree_row|scrub|grassland|wetland)$"];way[railway=rail];way[leisure=park];way[waterway=river];way[amenity=parking];);out body geom;"""
SOURCE=Path(__file__).with_name("horizon.osm.json.gz")


def extract(path):
    data=json.loads(Path(path).read_bytes())
    if "remark" in data:raise ValueError(data["remark"])
    accept="highway surface service lanes building building:levels natural landuse leisure railway amenity waterway".split()
    ways=[[el["id"],{k:el["tags"][k] for k in accept if k in el["tags"]},
           [[q["lat"],q["lon"]] for q in el["geometry"]]] for el in data["elements"]]
    content=dict(credit="© OpenStreetMap contributors · ODbL 1.0 · openstreetmap.org/copyright",
                 snapshot=data["osm3s"]["timestamp_osm_base"],ways=sorted(ways))
    SOURCE.write_bytes(gzip.compress(json.dumps(content,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
    print(len(ways),"surrounding ways")


def plan(xy,playable,region,blocks,road,side,dirt,water,reserved,trees):
    survey=road,side,dirt,water
    data=json.loads(gzip.decompress(SOURCE.read_bytes()))
    outer=box(-965,-965,965,965)
    # The terrain ends at ±970. Blend its far edge to the sky in the shader.
    core=playable.buffer(29)
    inner=playable.buffer(104)
    existing={b['id'] for b in blocks}
    obstacles=unary_union([Polygon(b['outline']).buffer(.8) for b in blocks]+[reserved])
    houses=[]
    shapes=[]
    paths=[]
    roads=[]
    woods=[]
    ponds=[]
    aprons=[]
    for key,t,latlon in data['ways']:
        points=[xy(*p) for p in latlon]
        if len(points)<2:continue
        street=t.get('highway')
        if street and street!='planned' and points[0]!=points[-1]:
            route=LineString(points)
            if inner.contains(route):continue
            main=street in ('primary','secondary','tertiary','unclassified','residential')
            path=street in ('footway','steps','path','track')
            # A street that was already included in layout.py ends at region.
            # Match the centreline there, without changing the detailed block.
            line=route.intersection(outer)
            if line.is_empty:continue
            width={'secondary':10.9 if t.get("lanes")!='4' else 13.7,
                   'tertiary':7.4,'residential':6.5,'unclassified':6,
                   'footway':2.5,'steps':2,'path':1.45,'track':3.3}.get(street,4.35)
            if main:width=max(6,width)
            edge=region if route.distance(playable)<178 else inner
            extension=line.difference(edge.buffer(-2.5))
            if extension.length<.5:continue
            patch=extension.simplify(.42).buffer(width*.5,cap_style=2,join_style=2)
            (paths if path else roads).append(patch)
            if main:
                # Lay in one pavement along each main carriageway.
                paths.append(patch.buffer(2.24,join_style=2))
            continue
        if len(points)<4 or points[0]!=points[-1]:continue
        ring=Polygon(points)
        if ring.area<12 or not ring.is_valid or core.contains(ring):continue
        kind=t.get('building')
        if kind:
            if kind in ('no','roof') or key in existing or ring.intersects(core):continue
            if ring.area<22 or not outer.contains(ring) or ring.distance(playable)>695:continue
            if obstacles.intersection(ring).area>.15*ring.area:continue
            # Simplify only unseen notches on blocks farther from the player.
            gap=ring.distance(playable)
            simple=orient(ring.simplify(.24 if gap<175 else .64))
            levels=t.get('building:levels','')
            known=levels.isdigit() and 1<=int(levels)<=45
            n=int(levels) if known else {'school':3,'kindergarten':2,'apartments':9,
                  'office':3,'commercial':2,'dormitory':5,'construction':3}.get(kind,1)
            houses.append(dict(id=key,kind=kind,levels=n,known=known,
                outline=[[round(x,3),round(y,3)] for x,y in simple.exterior.coords[:-1]]))
            shapes.append(simple)
        elif t.get('natural') in ('wood','scrub') or t.get('landuse')=='forest' or t.get('leisure')=='park':
            woods.append(ring.intersection(outer))
        elif t.get('natural')=='water':
            ponds.append(ring.intersection(outer))
        elif t.get('amenity')=='parking' or t.get('landuse')=='garages':
            aprons.append(ring.intersection(outer))

    buildings=unary_union(shapes)
    bodies=obstacles.union(buildings)
    lakes=unary_union(ponds).difference(inner.union(bodies))
    keep=unary_union([bodies,water,lakes,inner]).buffer(.022)
    extra=unary_union(roads+aprons).difference(keep)
    extra=extra.simplify(.091).buffer(.012,join_style=2).buffer(-.012,join_style=2)
    road=road.union(extra)
    new_walk=unary_union(paths).difference(keep).difference(road)
    side=side.difference(extra).union(new_walk)
    dirt=dirt.difference(extra.union(new_walk))
    water=water.union(lakes.difference(unary_union([road,side,dirt])))

    # Infill distant woodland with the existing low-detail branches. A
    # deterministic jittered grid gives clear breaks at roads and water.
    green=unary_union(woods)
    cover=green.union(buildings.buffer(19)).union(extra.buffer(10))
    free=cover.difference(unary_union([region.buffer(-6),bodies.buffer(3.9),
          road.buffer(2.7),side.buffer(1.55),water.buffer(3.3),dirt.buffer(1.1)]))
    prepare(free)
    prepare(green)
    rng=Random(36821)
    nt=len(trees)
    for x in range(-910,910,10):
        for y in range(-910,910,10):
            a,b=x+rng.uniform(-3.8,3.8),y+rng.uniform(-3.8,3.8)
            if not contains_xy(free,a,b):continue
            woodland=contains_xy(green,a,b)
            if not woodland and rng.random()<.54:continue
            h=rng.uniform(7.2,15.7 if woodland else 12.5)
            trees.append([round(a,2),round(b,2),round(h,2),rng.choice([0,1,1,2,3]),round(rng.uniform(0,6.28),2)])
    print('Horizon',len(houses),'roofs,',sum(b['known'] for b in houses),'level counts,',
          len(trees)-nt,'trees,',round(extra.area),'m² distant paving')
    tiles(extra,new_walk,lakes,buildings,trees[nt:])
    return houses,buildings,*survey


def tiles(paved,walks,lakes,roofs,trees):
    """4 × 768 surface tiles. 12 m padding at each edge for mip filtering.

    Match texture arrays' first scanline at local south. R and G are road
    and sidewalk coverage. The B channel carries soft contact at distant
    foundations and groves. Blue with both other channels set means water.
    """
    from PIL import Image,ImageDraw,ImageFilter
    size=1518*4
    def pixel(x):return int(round((x+1012)*3))
    def cover(shape):
        image=Image.new('L',(size,size))
        draw=ImageDraw.Draw(image)
        def fill(p):
            if p.is_empty:return
            if p.geom_type=='Polygon':
                def ring(r,value):
                    draw.polygon([(pixel(x),pixel(y)) for x,y in r.coords],fill=value)
                ring(p.exterior,255)
                for hole in p.interiors:ring(hole,0)
            elif hasattr(p,'geoms'):
                for part in p.geoms:fill(part)
        fill(shape)
        return image
    def shrink(image):
        return image.resize((1518,1518),Image.Resampling.BOX)
    masks=[shrink(cover(shape)) for shape in (paved,walks)]
    shadow=cover(roofs)
    draw=ImageDraw.Draw(shadow)
    for x,y,h,*_ in trees:
        r=h*.25
        draw.ellipse([pixel(x-r),pixel(y-r),pixel(x+r),pixel(y+r)],fill=180)
    masks.append(shrink(shadow).filter(ImageFilter.GaussianBlur(1.36)))
    data=Image.merge('RGB',masks)
    data.paste((255,255,255),(0,0,1518,1518),shrink(cover(lakes)))
    for i in range(4):
        x,y=750*(i%2),750*(i//2)
        data.crop((x,y,x+768,y+768)).save(f'assets/outskirts{i}.webp',lossless=True,method=5)



if __name__=='__main__':
    import sys
    extract(sys.argv[1])
