"""Sweep full-size bodies through the six traffic lanes including docking arcs.

The player has an independent swept-hull check. This also covers traffic
outside the perimeter, where the AI can still enter or leave the district.
Run from the root with python tools/check_transit.py.
"""
import gzip
import json
import math

import numpy as np
import shapely as sh
from shapely.geometry import Point, Polygon, LineString

from fleet import prepare
from drive.generate import RADII


def keepout(world):
    prepare(world)
    named=[('building or parked car',Polygon(p)) for p in world['solids']]
    named.extend(('wall',LineString(line).buffer(.061)) for line in world['walls'])
    named.extend(('tree',Point(x,y).buffer(.019*h)) for x,y,h,*_ in world['trees'] if h>2.9)
    for kind,radius in {**RADII,'Lamp':.16,'Twin light':.19}.items():
        named.extend((kind,Point(x,y).buffer(radius)) for x,y,*_ in world['props'].get(kind,[]))
    return [k for k,_ in named],sh.STRtree([g for _,g in named])


def smooth(t):
    u=np.clip(t,0,1)
    return u*u*(3-2*u),6*u*(1-u)


def between(path,d):
    return sh.get_coordinates(sh.line_interpolate_point(path,np.clip(d,0,path.length)))


def sweep(route,stops,lane):
    # Traffic.Path.Axis and Traffic.Lane use the same chord and smoothstep.
    s=np.linspace(0,route.length,math.ceil(route.length/.125)+1)
    mid=between(route,s)
    f=between(route,s+1.64)-between(route,s-1.64)
    f/=np.linalg.norm(f,axis=1)[:,None]
    r=np.column_stack((f[:,1],-f[:,0]))
    bus=lane==0
    shift=np.full_like(s,3.41*(1-lane))
    if bus:
        for stop,width in stops:
            u,du=smooth((s-stop+28)/26)
            w,dw=smooth((s-stop-2)/22)
            out=.5*width-1.53-3.41
            shift+=out*(u-w)
            f+=r*(out*(du/26-dw/22))[:,None]
        f/=np.linalg.norm(f,axis=1)[:,None]
    center=mid+r*shift[:,None]
    length,width=(5.37,1.25) if bus else (2.37,1.061)
    end=f*length
    side=np.column_stack((f[:,1],-f[:,0]))*width
    corners=np.stack([center+end+side,center+end-side,center-end-side,center-end+side],axis=1)
    return center,sh.polygons(corners)


def run():
    with gzip.open('assets/world.json.gz') as source:
        world=json.load(source)
    names,tree=keepout(world)
    rim=Polygon(world['area'])
    route_list=[LineString(r) for r in world['routes']]
    stops=[[] for _ in route_list]
    for group in ('Leskova stop','Dyadkovo stop'):
        for x,y,*_ in world['props'][group]:
            p=Point(x,y)
            assert rim.contains(p)
            k=min(range(len(route_list)),key=lambda j:p.distance(route_list[j]))
            path=route_list[k]
            s=path.project(p)
            q=path.interpolate(s)
            width=min((r for r in world['roads'] if r[0]>=9),
                      key=lambda r:LineString(r[1]).distance(q))[0]
            stops[k].append((s-1.9,width))
    total=0
    for route,calls in zip(route_list,stops):
        assert len(calls)==2
        for lane in range(3):
            points,bodies=sweep(route,calls,lane)
            (rows,blocks),spacing=tree.query_nearest(bodies,return_distance=True,all_matches=False)
            i=int(np.argmin(spacing))
            p=points[rows[i]]
            distance=spacing[i]
            print('lane',lane,len(rows),'samples. Tightest gap %.3f m at (%.2f, %.2f)'%
                  (distance,*p),names[blocks[i]])
            assert distance>.08,(p,names[blocks[i]],distance)
            total+=len(rows)
    assert total>68000
    print(total,'full vehicle footprints clear on both carriageways.')


if __name__=='__main__':
    run()
