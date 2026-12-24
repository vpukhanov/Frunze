"""Distant OSM blocks as a small number of independently culled Blender meshes.

Runs with model.py and stage_mesh.py. None of these forms enter the navigable
survey, address list, parked-vehicle map or game physics.
"""
def skyline():
    chunks={}
    homes=('house','detached','semidetached_house')
    flats=('apartments','dormitory','residential')
    plaster=('c1bdab','c9c9bc','c2b497','bac3bd','b2b9bc','d9d5c3','ceb285')
    brick=('b3866e','bd8e73','be8668','c4906b','beab8d','b47760')
    slate=('817f79','777978','888a87','655955','785d58','677173')
    for row in world.get('surroundings',[]):
        ring=row['outline']
        levels=row['levels']
        kind=row['kind']
        seed=random.Random(row['id'])
        # The minimum is used only to extend the foundations down the slope.
        terrain=[elevation(x,y) for x,y in ring]
        base=sum(terrain)/len(terrain)
        bottom=min(terrain)-base-1.28
        pairs=list(zip(ring,ring[1:]+ring[:1]))
        area=.5*sum(x*Y-X*y for (x,y),(X,Y) in pairs)
        length=[math.dist(a,b) for a,b in pairs]
        first=length.index(max(length))
        a,b=pairs[first]
        angle=math.atan2(b[1]-a[1],b[0]-a[0])
        def local(p):
            dx,dy=p[0]-a[0],p[1]-a[1]
            return (dx*math.cos(angle)+dy*math.sin(angle),
                    dy*math.cos(angle)-dx*math.sin(angle))
        uv=[local(q) for q in ring]
        left,right=min(x for x,y in uv),max(x for x,y in uv)
        low,high=min(y for x,y in uv),max(y for x,y in uv)
        depth,width=high-low,right-left
        center=(sum(x for x,y in ring)/len(ring),sum(y for x,y in ring)/len(ring))
        chunk=tuple(int((c+971)//391) for c in center)
        name='District beyond '+str(chunk[0])+' '+str(chunk[1])
        f=chunks.setdefault(name,Form())
        f.frame(*a,angle,base)
        house=kind in homes or levels==1 and area<240 and kind=='yes'
        tall=levels>3 or kind in flats
        shed=levels==1 and not house
        floor=2.92 if tall else 3.25 if not shed else min(9.4,2.96+math.sqrt(area)*.067)
        z=floor*levels+.64
        ridge=house and area>.90*width*depth and depth>3.64 and len(ring)==4
        finish=seed.choice(plaster if seed.random()>.33 else brick)
        roof=seed.choice(slate if not tall else ('777778','8b8983','928f85','77767a'))
        corner=seed.choice(('b9a888','ab8773','b79a78','b0ac9e','ad695b'))
        for i,p in enumerate(uv):
            q=uv[(i+1)%len(uv)]
            if length[i]<.002:continue
            # A setback in the real footprint becomes a return with its
            # own narrow window count and a dark plinth at ground level.
            wall=finish if not tall or i%6!=4 else corner
            f.face([(*p,bottom),(*q,bottom),(*q,.39),(*p,.39)],col(wall,.60))
            bays=round(length[i]/(2.97 if tall else 3.46))
            code=101 if bays and (not shed or kind=='retail') and length[i]>2.6 else 0
            f.face([(*p,.39),(*q,.39),(*q,z),(*p,z)],wall,code,
                   [(0,0),(bays,0),(bays,levels),(0,levels)])
        if ridge:
            # A short ridge on the long axis and two hip ends.
            h=min(depth*.32,2.58)
            r1=(left+depth*.27,(low+high)/2,z+h)
            r2=(right-depth*.27,(low+high)/2,z+h)
            for i,p in enumerate(uv):
                q=uv[(i+1)%4]
                r=(r1 if p[0]<(left+right)/2 else r2)
                t=(r1 if q[0]<(left+right)/2 else r2)
                f.face([(*p,z),(*q,z),t]+([r] if r!=t else []),roof,0)
        else:
            f.roof(uv,z,roof)
        # Vary the skyline at mechanical penthouses, keeping them within
        # the longest elevation to avoid bridging deep U-shaped courts.
        if tall and depth>7 and length[first]>10 and area>.56*width*depth:
            count=max(1,round(length[first]/25.5))
            for j in range(count):
                mid=(j+.5)*length[first]/count
                size=4.1 if levels>=9 else 2.19
                h=2.69 if levels>=9 else 1.16
                f.box(mid,3.55,z,size,3.45,h,col(finish,.87),0,31)
                f.box(mid,3.55,z+h,size+.38,3.81,.19,'625e59',0,31)
        if levels>6 and length[first]>9:
            f.panel(length[first]/2,-.025,z-.33,length[first],.33,col(finish,.69),0)
    return dict(sorted(chunks.items()))
