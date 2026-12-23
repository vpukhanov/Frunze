"""Dunayka, below the resolution of the 1 arc-second DEM.

Store a centreline and paired bank samples. The general terrain stays on
its 8 m grid. Only the narrow cut is replaced by this fitted cross-section.
The river stage, width and bank profile are reconstruction estimates.
"""
import math
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import linemerge
from scipy.ndimage import gaussian_filter1d

def outline(sections, outer=True):
    i=0 if outer else 1
    return Polygon([r[i] for r in sections]+[r[3-i] for r in sections[::-1]])

def watercourse(ways):
    head=ways[99779133][0]
    main=ways[45983338][0]
    line=linemerge([head,LineString(list(main.coords)[:10])])
    if line.coords[0]!=head.coords[0]:
        line=LineString(list(line.coords)[::-1])
    # Mitered joins keep sharp bends closed at the original OSM nodes.
    points=np.asarray(line.coords)
    diff=np.diff(points,axis=0)
    dist=np.linalg.norm(diff,axis=1)
    unit=diff/dist[:,None]
    normals=np.stack((-unit[:,1],unit[:,0]),axis=1)
    mid=normals[:-1]+normals[1:]
    mid=2*mid/(mid*mid).sum(axis=1)[:,None]
    normals=np.vstack([normals[0],mid,normals[-1]])
    rows=[]
    start=0
    for i,d in enumerate(dist):
        n=math.ceil(d/1.15)
        for j in range(n+int(i==len(dist)-1)):
            t=j/n
            p=points[i]+t*diff[i]
            v=normals[i]*(1-t)+normals[i+1]*t
            s=start+t*d
            w=1.86+.19*math.sin(s*.258)+.13*math.sin(s*1.22)
            edge=4.01+.14*math.sin(s*.345)+.1*math.sin(s*.96)
            rows.append([[round(float(z),3) for z in p+v*u] for u in (edge,w,-w,-edge)])
        start+=d
    assert outline(rows).is_valid and outline(rows,False).is_valid
    return rows

def fit_channel(world,ground):
    rows=world.get('river',[])
    if not rows:return
    samples=np.array(rows)
    centers=samples[:,1:3].mean(axis=1)
    lengths=np.linalg.norm(np.diff(centers,axis=0),axis=1)
    s=np.r_[0,np.cumsum(lengths)]
    # Minimum of bank and centre heights protects the lower bank. Remove
    # reverse gradients caused by the smoothed DEM under dense tree cover.
    limits=np.array([min(ground(*p) for p in row) for row in rows])-.74
    level=np.minimum.accumulate(limits+.0013*s)-.0013*s
    level=gaussian_filter1d(level,5,mode='nearest')
    world['stage']=[round(float(x),4) for x in level]
    assert (np.diff(level)<=0).all() and min(limits+.74-level)>.48

def edge_steps(a,b,step):
    yield 0.
    values=set()
    for x,y in zip((*a,a[0]-a[1]),(*b,b[0]-b[1])):
        if x==y:continue
        for i in range(math.floor(min(x,y)/step)+1,math.ceil(max(x,y)/step)):
            values.add((i*step-x)/(y-x))
    yield from sorted(values)
    yield 1.

def add_channel(g,world):
    rows=world.get('river',[])
    if not rows:return
    heights=world['stage']
    def face(points,colors,tag):
        start=len(g.xyz)
        g.xyz.extend(points)
        g.colors.extend([(*c,tag) for c in colors])
        g.normal.extend([(0,0,1)]*len(points))
        for k in range(1,len(points)-1):
            x,y,_=points[0];u,v,_=points[k];X,Y,_=points[k+1]
            cross=(u-x)*(Y-y)-(v-y)*(X-x)
            if abs(cross)>.00000001:
                g.ids.append((start,start+k,start+k+1) if cross>0 else (start,start+k+1,start+k))
    def blend(p,q,t):
        return tuple(a+t*(b-a) for a,b in zip(p,q))
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        z,w=heights[i:i+2]
        water=[(*a[1],z),(*b[1],w),(*b[2],w),(*a[2],z)]
        face(water,[(50,83,77)]*4,32)
        for j,k in [(0,1),(3,2)]:
            prev=None
            for t in edge_steps(a[j],b[j],g.step):
                edge=blend(a[j],b[j],t)
                high=(*edge,g.at(*edge)+.072)
                wet=blend((*a[k],z-.034),(*b[k],w-.034),t)
                lip=blend(high,wet,.38)
                lip=(*lip[:2],lip[2]+.13)
                toe=blend(high,wet,.86)
                toe=(*toe[:2],toe[2]-.04)
                pts=[high,lip,toe,wet]
                if prev:
                    colors=[(99,110,66),(106,100,69),(74,64,49),(53,52,44)]
                    for r in range(3):
                        face([prev[r],pts[r],pts[r+1],prev[r+1]],
                             [colors[r],colors[r],colors[r+1],colors[r+1]],9)
                prev=pts
    # Vertical earth behind the culvert head and the join to distant water.
    for row,z in [(rows[0],heights[0]),(rows[-1],heights[-1])]:
        for a,b in zip(row,row[1:]):
            g.wall(a,b,.04,(89,84,69),0,-1,low=z-.35)
