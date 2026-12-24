"""Local additions tied to measured treads and the existing activity surfaces."""
from plan import (ENTRIES, Point, LineString, Polygon, plus, dims, rect, polygons,
                  atan2, pi, cos, sin, ceil, floor, hypot, dist, sh, unary_union)

def approach(site,way,index,a,depth,width):
    # One accessible strip per tread. Paint no tiles onto either the road or
    # the bottom stair. LOW entries meet the asphalt directly.
    x,y,_=a
    if width<0 or depth<.31:return
    floor_area=rect(a,width-.055,depth-.14,0,depth*.5+.026).intersection(site.walk.buffer(-.044))
    if floor_area.is_empty:return
    group='Paving %d %d'%(floor(x/60),floor(y/60))
    site.patch(group,floor_area,.128,'floor','736f65',.0035,5)
    modern=way==94511646
    palette=['bfb8a9','b1aba0','b8b3a6','bbb5a9','b9b5af','bdb7ac'] if modern else [
        'a49f91','adab9d','b6ad9b','a8a193','b2afa1','bbb4a4']
    # One 0.19 m stretcher border in slightly darker blocks.
    edge=.18 if modern else .167
    clear=width-.062-2*edge
    n=ceil(clear/(.332 if modern else .46))
    h=.183 if modern else .329
    w=clear/n
    for i in range(ceil(depth/h)+1):
        t=(i+.5)*h+.078
        if t-h/2>depth:break
        for j in range(-1,n+1):
            u=-clear*.5+(j+.5+.5*(i%2))*w
            lo=max(-clear*.5,u-w*.5);hi=min(clear*.5,u+w*.5)
            if hi-lo<.05:continue
            if j==n and i%2==0:continue
            tile=rect(a,hi-lo-.009,h-.009,(lo+hi)/2,t).intersection(floor_area)
            if tile.area<.001:continue
            site.patch(group,tile,.128,'floor',site.r.choice(palette),.007,5)
    for s in [-1,1]:
        for i in range(ceil(depth/.312)):
            tile=rect(a,edge-.008,.303,s*(clear+edge)*.5,.234+i*.312).intersection(floor_area)
            if tile.area<.001:continue
            c=site.r.choice(['827971','807a73','8a8479'] if modern else ['8f897e','979388','8b8679'])
            site.patch(group,tile,.128,'floor',c,.008,5)
    # Older porches have a narrow metal boot scraper on the paved side.
    if not modern and index%2==0:
        p=rect(a,.872,.352,0,.489)
        if floor_area.covers(p):
            site.patch(group,p,.128,'joint','47433c',.011,7)
            for j in range(19):
                site.patch(group,rect(a,.015,.344,.045*(j-9),.489),.128,'joint',
                           '838077' if j%2==0 else '716e66',.016,7)
            for s in [-1,1]:
                site.patch(group,rect(a,.866,.016,0,.489+s*.153),.128,'joint','7f796d',.019,7)

def bed(site,a,way,n,side,width,depth):
    # Low planting follows the usable strip outside the architectural
    # projections, where the approach and parking lane leave room.
    x,y,t=a
    group=site.cell(x,y)
    size=site.r.uniform(2.9,4.79)
    d=min(abs(depth),site.r.uniform(1.28,2.93))
    offset=.19+abs(width)*.5
    A=(*plus(a,side*(offset+size*.5),min(.339,depth*.37)),t)
    if way==94511646:
        # Staggered panel entrances have thin planting lanes between the bays.
        A=(*plus(a,side*(offset+size*.5+.087),.387),t)
        d=1.76
    # A round-cornered soil bed cut back at paved edges, bays, light
    # columns and the measured 51 к3 correction. Avoid hedge dominoes.
    patch=rect(A,size,d).buffer(.123,quad_segs=3).intersection(site.free.buffer(-.099))
    if patch.area<.438:return
    for lot in polygons(patch):
        if lot.area<.427:continue
        site.patch(group,lot,.072,'soil',site.r.choice(['6f624b','77644d','796950','665a44']),.006)
    # Occasional narrow concrete divider and short welded front rails.
    width2=size*.468
    B=(*plus(A,0,d*.5+.059),t)
    left,right=plus(B,-width2),plus(B,width2)
    if way in [94511642,95867655,95867660] and (side<0 or n%2==1):
        if site.free.covers(LineString([left,right])):
            site.rails('Garden rails '+str(way),left,right)
    for side2 in [-1,1]:
        # Low poured-concrete edging does not obstruct feet.
        edge=LineString([plus(A,-size*.492,side2*d*.495),plus(A,size*.492,side2*d*.495)])
        edge=edge.intersection(site.free.buffer(-.141))
        for line in sh.get_parts(edge):
            if line.length<.681:continue
            div=max(1,round(line.length/.904))
            pts=[line.interpolate(i/div,normalized=True).coords[0]for i in range(div+1)]
            site.chunk(group,'edging',pts=[dims((*p,site.at(*p)+.081))for p in pts],style=2)
    # More than one plant species in long borders, small patches of colour
    # only where there is real room. Keep the first 0.36 m at each side clear.
    foliage=site.r.randrange(3)
    blossom=site.r.randrange(3)
    mod=way==94511646
    seeds=[]
    for i in range(10):
        v=site.r.uniform(-size*.465,size*.465)
        p=plus(A,v,site.r.uniform(-d*.36,d*.04))
        if not patch.covers(Point(p)) or any(dist(p,q)<.698 for q in seeds):continue
        if site.occupied.distance(Point(p))<.24 or site.walk.distance(Point(p))<.33:continue
        if min((dist(p,q[:2]) for q in site.trunks if dist((x,y),q[:2])<12),default=9)<.51:continue
        if site.plant('Shrub '+str(foliage),p,site.r.uniform(.613,.913),site.r.uniform(.53,.961)):
            seeds.append(p)
    for i in range(15 if not mod else 8):
        v=site.r.uniform(-size*.469,size*.469)
        p=plus(A,v,site.r.uniform(.117*d,.413*d))
        if not patch.covers(Point(p)) or any(dist(p,q)<.226 for q in seeds):continue
        if site.walk.distance(Point(p))<.194:continue
        key='Flowers '+str(blossom)if (n+side+i)%4 in (1,2) or i%6==0 else 'Sedge'
        if site.plant(key,p,site.r.uniform(.712,1.282)):
            seeds.append(p)

def entrance_gardens(site):
    for way in [94511642,95867660,94511646,95867655,95867646]:
        for j,(x,y,dx,dy,depth,width)in enumerate(ENTRIES[way]):
            A=x,y,atan2(dy,dx)-pi/2
            if depth<=.01:continue
            approach(site,way,j,A,depth,width)
            for s in [-1,1]:
                bed(site,A,way,j,s,width,depth)
    # A row of bushes between the lane and the lawn visible at No. 53.
    # Use only the unoccupied parts, never the marked bays.
    for i in range(20):
        A=(272.37,-122.02,atan2(-.511,-.86)-pi*.5)
        p=plus(A,-2.04-i*.758,site.r.uniform(1.42,2.51))
        if site.walk.distance(Point(p))>.507:
            site.plant('Shrub '+str(i//4%3),p,site.r.uniform(.71,1.221),site.r.uniform(.62,1.24))
    # Compact low planting in the inside corner shown in the 49 к2 courtyard view.
    for i in range(19):
        p=plus((227.84,154.5,atan2(-.514,-.858)-pi/2),2.462+i*.432,site.r.uniform(1.,2.76))
        if site.walk.distance(Point(p))>.55:
            site.plant('Shrub '+str(i%3),p,site.r.uniform(.853,1.26),site.r.uniform(.68,1.3))

def tree_surrounds(site):
    eyes=[site.footprints[way]for way in (94511642,94511646,95867646,95867655,95867660)]
    edges=unary_union([p.buffer(9.1)for p in eyes]+[site.play.buffer(14.2)]+
                      [q.buffer(11.4)for q in polygons(site.rubber)])
    sh.prepare(edges)
    for x,y,h,g in site.trunks:
        if not sh.contains_xy(edges,x,y)or not sh.contains_xy(site.grass,x,y):continue
        a=site.r.random()*pi
        group=site.cell(x,y)
        sz=min(.938,.265+h*.521)
        tall=g!='Tree4' and h>.35
        if tall:
            site.row('Tree foot',(x,y),31,site.r.uniform(-179,179),max(.459,h),min(h,1.),shade=False)
        if tall or site.r.random()>.32:
            # Irregular mulch line cut into the surrounding turf.
            site.stamp(group,(x,y),sz,sz*site.r.uniform(.71,1.),a,'625740',.0076,2)
        for i in range(3 if tall else 1):
            p=plus((x,y,a+i*2.4),sz*site.r.uniform(.67,1.19))
            if not sh.contains_xy(site.plants,*p):continue
            if tall and i==0 and site.walk.distance(Point(p))>.51:
                site.plant('Shrub '+str(i%3),p,site.r.uniform(.63,1.17),site.r.uniform(.43,.853))
            else:site.plant('Sedge',p,site.r.uniform(.831,1.232))
    # The verge north of the gravel is broad enough for a discontinuous
    # row behind the benches, staying out of the two breaks in the rails.
    for anchor,width in [((341.9,-98.8,.56),9),((331.4,-118.45,2.12),4)]:
        for i in range(-width,width+1):
            p=plus(anchor,.791*i,site.r.uniform(2.12,2.967))
            if site.road.distance(Point(p))<.46:continue
            if abs(i)>3 and abs(i)<6:continue
            if site.plant('Shrub '+str(abs(i)//3%3),p,site.r.uniform(.665,1.1),site.r.uniform(.546,1.089)):
                site.stamp(site.cell(*p),p,.55,.431,anchor[2],'615940',.007,2)
            site.plant('Sedge',plus(anchor,.758*i,1.988),.967)

def trail(site,points,width,base,style,group):
    # Follow the worn direction with an irregular centre and two shoulders.
    # Every triangle is cut against the surveyed surface and DEM. No walking
    # cost or height field is changed.
    line=LineString(points)
    if style=='meadow':bounds=site.grass.buffer(-.061).difference(site.blocked.buffer(.32))
    else:bounds=site.dirt.buffer(-.082)
    bounds=bounds.difference(site.rubber.buffer(.1)).difference(site.walk)
    if bounds.is_empty:return
    n=max(3,round(line.length/.73))
    steps=[]
    phase=site.r.uniform(-2.,2.)
    for j in range(n+1):
        s=line.length*j/n
        p=line.interpolate(s)
        u=line.interpolate(max(0.,s-.82));v=line.interpolate(min(line.length,s+.82))
        angle=atan2(v.y-u.y,v.x-u.x)
        center=(p.x,p.y,angle)
        center=(*plus(center,0,.087*sin(s*1.622+phase)+site.r.uniform(-.052,.052)),angle)
        w=width*site.r.uniform(.39,.557)
        edge=[plus(center,0,k*w*site.r.uniform(.883,1.1))for k in (-1.36,-.389,.381,1.36)]
        steps.append(edge)
        if j%3==0:
            for d in [-1,1]:
                q=plus(center,0,d*width*site.r.uniform(.63,.888))
                if sh.contains_xy(site.grass,*q):site.plant('Sedge',q,site.r.uniform(.708,1.16))
    for j,(a,b) in enumerate(zip(steps,steps[1:])):
        for k in range(3):
            q=Polygon([a[k],b[k],b[k+1],a[k+1]]).buffer(0)
            if q.is_empty:continue
            q=q.intersection(bounds)
            if q.is_empty:continue
            site.worn(q,base,style,line,width)
    # Scatter tiny gravel along the sides, away from the asphalt.
    pieces=[]
    for i in range(round(line.length*4.51)):
        e=steps[site.r.randrange(n+1)][site.r.choice([0,1,2,3])]
        p=e[0]+site.r.uniform(-.271,.271),e[1]+site.r.uniform(-.271,.271)
        if bounds.contains(Point(p)):pieces.append(dims([*p,site.at(*p)+base+.0096]))
    if pieces:site.chunk('Details '+group,'grit',pts=pieces,size=.021)

def desire_lines(site):
    # Existing diagonal routes seen in the overhead, mostly within narrow
    # dirt strips. Starting and ending points are in the project's local CRS.
    for i,coords in enumerate([
        [(233.5,23.1),(247.73,47.6),(264,74.93),(264,97.97)],
        [(284.19,-1.31),(284.98,37.02),(273.98,66.01),(266.67,95.57)],
        [(282.7,91.29),(298.35,74.84),(328.63,54.79)],
        [(192.8,-34.4),(199.84,-23.91)],
        [(201.4,-22.71),(213.2,-5.16)],
    ]):
        trail(site,coords,.676,.069,'trail','Cut '+str(i))
    # Add only a thin trodden link between the two existing paved entries.
    # Wear inside the play area follows the side of the slide and the route
    # to the bench. It does not run through either swing arc.
    for i,coords in enumerate([
        [(325.3,-110.62),(327.96,-111.1),(331.54,-115.21),(335.82,-121.34),(335.52,-127.32)],
        [(331.74,-115.45),(336.81,-115.64),(339.55,-112.6),(340.97,-105.1),(341.89,-100.62)],
        [(338.21,-113.9),(343.18,-112.92),(348.24,-110.7),(352.83,-107.75)]
    ]):
        trail(site,coords,.741,.069,'sand','Sand paths '+str(i))
    # Soft connections from garden seats to the nearest existing path.
    # Their exact edges and worn grain are estimated. Retain grass between tracks.
    for i,coords in enumerate([
        [(231.23,82.07),(233.12,83.71),(233.02,85.14)],
        [(247.5,68.18),(252.71,66.88),(257.09,64.08)],
        [(293.28,27.62),(289.1,28.3),(284.82,29.73)],
        [(244.59,42.56),(241.5,46.37),(234.22,52.9),(227.32,60.18)],
        [(284.93,35.17),(295.21,33.23),(300.26,31.87),(312.23,30.36)]
    ]):
        trail(site,coords,.67,.072,'meadow','Traces '+str(i))

def shoulders(site):
    # Use the actual shared grass/dirt edge. A single tint over both materials
    # would leave a hard straight line through the trail, so blend each side
    # toward the other in a short irregular band and add occasional tufts.
    from random import Random
    rng=Random(53049)
    edges=site.dirt.boundary.intersection(site.grass.boundary)
    for side in sh.get_parts(edges):
        if side.geom_type!='LineString' or side.length<1.74:continue
        a,b=side.coords[0],side.coords[-1]
        if min(a[1],b[1])< -40 or max(a[1],b[1])>116 or min(a[0],b[0])<187:continue
        t=atan2(b[1]-a[1],b[0]-a[0])
        length=side.length
        if abs(length-dist(a,b))>.0001:continue
        mid=side.interpolate(.5,normalized=True)
        soil=1 if sh.contains_xy(site.dirt,*plus((mid.x,mid.y,t),0,.018)) else -1
        n=max(2,ceil(length/.63))
        for sign,ground,base,style in [(soil,site.dirt,.069,'dirt edge'),(-soil,site.grass,.072,'grass edge')]:
            prev=None
            for i in range(n+1):
                d=length*i/n
                p=(*plus((*a,t),d,0),t)
                width=rng.uniform(.136,.34) if sign==soil else rng.uniform(.164,.46)
                cur=(p[:2],plus(p,0,width*sign))
                if prev:
                    q=Polygon([prev[0],cur[0],cur[1],prev[1]])
                    if not ground.covers(q):q=ground.intersection(q)
                    site.worn(q,base,style,side,.369)
                prev=cur
                if sign!=soil and rng.random()<.27:
                    v=plus(p,0,sign*rng.uniform(.04,.232))
                    if sh.contains_xy(site.grass,*v) and site.occupied.distance(Point(v))>.127:
                        site.plant('Sedge',v,rng.uniform(.434,.732),clear=False)

def build(site):
    entrance_gardens(site)
    tree_surrounds(site)
    desire_lines(site)
    shoulders(site)
