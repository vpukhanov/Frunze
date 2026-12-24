"""Filter new hard footprints against the recorded driving arcs before baking."""
from math import sin, cos, tan
from pathlib import Path
import re
import numpy as np
import shapely as sh

class Departures:
    def __init__(self,data):
        source=Path(__file__).resolve().parents[2]/'Unity/Frunze/Assets/Frunze/World/Vehicles.cs'
        spec={k:(float(x),float(z))for k,x,z in re.findall(
            r'"(\w+)"\s*=> new\(key,([\d.]+)f,([\d.]+)f,',source.read_text())}
        cars={(g['key'],r['x'],r['y']):r['scale']for g in data['groups']if g['key'] in spec for r in g['items']}
        samples=[]
        for i,r in enumerate(data['departures']):
            key=r['model']
            p=r['origin']
            size=cars[key,p['x'],p['y']]
            a,b=spec[key]
            axle,t=r['axle'],r['angle']
            x=p['x']-axle*cos(t)
            y=p['y']-axle*sin(t)
            limit=tan(.601)/(2*axle)
            for order in r['orders']:
                code=int(order)
                k=(code%5-2)*limit*.5
                length=r['step']*(1 if code<5 else -1)/5.
                delta=length*k
                d=length if k==0 else 2*sin(.5*delta)/k
                for j in range(5):
                    if 95<x<418 and -184<y<252:
                        samples.append((x+axle*cos(t),y+axle*sin(t),t,a*size['x'],b*size['z'],i))
                    x+=d*cos(t+delta*.5)
                    y+=d*sin(t+delta*.5)
                    t+=delta
        x,y,t,a,b,self.indices=np.asarray(samples).T
        z=x+1j*y
        u=np.exp(1j*t)
        hull=np.stack([z+u*(a*k+1j*b*s) for k,s in [(-1,-1),(1,-1),(1,1),(-1,1)]],axis=1)
        self.tree=sh.STRtree(sh.polygons(np.stack([hull.real,hull.imag],axis=-1)))

    def conflicts(self,q,pad=.24):
        hits=self.tree.query(q,predicate='dwithin',distance=pad)
        return set(map(int,self.indices[hits]))


    def trim(self,line):
        # Preserve an open end at a turning car. Include the width of each
        # railing foot and a margin for steering and sampling differences.
        hits=self.tree.query(line,predicate='dwithin',distance=.46)
        if not len(hits):return line
        points=sh.union_all(sh.buffer(self.tree.geometries[hits],.46,quad_segs=4))
        spans=[s for s in sh.get_parts(line.difference(points))if s.length>1.64]
        return max(spans,key=lambda s:s.length) if spans else None
