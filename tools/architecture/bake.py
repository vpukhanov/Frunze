"""Blender background pass. Read only the exported mesh loops and the survey.
Never writes the Blender library, base catalog, district, terrain or scene.
"""
import argparse
import gzip
import hashlib
import io
import math
from pathlib import Path
import runpy
import struct
import sys
import time

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import details
import openings
import roof
import shops
import avenue_north
import leskova_detail
import schools
import services
import pickup
import packets
from survey import buildings, ROOT

# Reuse the project's pure face construction methods, with no rebake of the city.
kit=runpy.run_path(str(HERE.parent/'model.py'))
exec(compile((HERE.parent/'avenue_blocks.py').read_text(),'avenue_blocks.py','exec'),kit)
Form=kit['Form']
FOCUS={94511642,95867619,95867635,95867646,95867660,95867668,938592047,938592048,938592049}
BORDER={94511646,103101946}
MODULES=(avenue_north,leskova_detail,schools,services,pickup)
HANDLERS={k:module.retrofit for module in MODULES for k in module.IDS}
assert len(HANDLERS)==sum(len(m.IDS) for m in MODULES)
FOCUS.update(HANDLERS)
TARGETS=FOCUS|BORDER|shops.WAYS
GLASS=shops.WAYS|{services.TYRE,avenue_north.ROZA,avenue_north.COURT}|pickup.IDS


def mesh_loops(path):
    yield from packets.mesh_loops(path, TARGETS)


def face(f,v,c,k,uv):
    n=len(f.verts)
    f.verts.extend(v)
    f.faces.append(tuple(range(n,n+len(v))))
    f.tags.append(k)
    f.colors.append(c)
    f.uv.extend(uv)


def add_wall(s,v,c,k,uv,small,tri):
    """Break up exceptional long untouched spans for the contact bake."""
    if k in (5,6,23,details.TILED_PANEL,details.MOSAIC) and len(v)==4 and abs(v[0][2]-v[1][2])<.001 and abs(v[0][2]-v[3][2])>1:
        w,h=math.dist(v[0],v[1]),math.dist(v[0],v[3])
        if w*h>7 and np.linalg.norm(v[1]+v[3]-v[0]-v[2])<.002:
            n=math.ceil(w/(2.15 if small else 1.49))
            m=math.ceil(h/(2.05 if small else 1.36))
            def grid(a):
                return a[0]+np.linspace(0,1,n+1)[:,None,None]*(a[1]-a[0])+np.linspace(0,1,m+1)[None,:,None]*(a[3]-a[0])
            g,t=grid(v),grid(uv)
            for i in range(n):
                for j in range(m):
                    def quad(a):return [a[i,j],a[i+1,j],a[i+1,j+1],a[i,j+1]]
                    face(s,quad(g),c,k,quad(t))
            return
    # Keep the exact Blender triangulation, including non-convex loops,
    # roof access hoods and twisted corner details.
    s.triangulation[len(s.faces)]=tri+len(s.verts)
    face(s,v,c,k,uv)


def corner_schedule(b,p,offsets):
    """Remove superseded openings before inserting the two eastern returns.
    Resolve by plane and local extent rather than exported vertex numbers.
    """
    first=offsets[:-1]
    def within(k,frac=1):
        a,e=b['outline'][k:k+2]
        L=math.dist(a,e)
        u=(np.asarray(e)-a)/L
        x,y=((p[:,:2]-a)@np.array([[u[0],-u[1]],[u[1],u[0]]])).T
        on=(x>-.002)&(x<frac*L+.002)&(y>=-.473)&(y<=.166)&(p[:,2]>=.903)&(p[:,2]<=36.817)
        # Keep narrow trims shared with the adjacent facade.
        centre=np.add.reduceat(x,first)/np.diff(offsets)
        return np.logical_and.reduceat(on,first)&(centre>.002)&(centre<frac*L-.002)
    return within(4)|within(5,.362)


def retrofit(b,p,uv,col,norm,offsets,starts,tri):
    key=b['id']
    p=p.astype('d')
    p[:,2]-=b['base']
    shell,d=Form(),Form()
    shell.triangulation={}
    if key in shops.WAYS:return shops.build(shell,d,b)
    cuts,folds={},{}
    if key in (95867619,95867635):return details.utility(shell,d,b)
    if key in (938592047,938592048,938592049):details.pavilion(shell,d,b)
    if key==95867660:
        details.corner53(shell,d,b,kit['av_Facade'],kit['av_word'])
        edit=corner_schedule(b,p,offsets)
        a,e=b['outline'][2:4]
        u=(np.array(e)-a)/math.dist(e,a)
        s=(p[:,:2]-a)@np.array([[u[0],-u[1]],[u[1],u[0]]])
        pickup=(s[:,0]>-.18)&(s[:,0]<7.38)&(p[:,2]>3.216)&(p[:,2]<3.738)
        edit|=np.logical_and.reduceat(pickup&(np.abs(s[:,1]+1.5695)<.002)&(col[:,3]==0),offsets[:-1])
        folds,reshape=openings.splay(b,p,offsets)
    if key==103101946:
        details.ilyinskaya19(shell,d,b)
        # The address plate sits near the eastern edge of the blank end,
        # visible to the left of the north elevation on Ilyinskaya Street.
        a,e=b['outline'][15:17]
        length=math.dist(a,e)
        u=(np.array(e)-a)/length
        x,y=((p[:,:2]-a)@np.array([[u[0],-u[1]],[u[1],u[0]]])).T
        plate=(np.abs(x-(length-1.816))<.86)&(y>-.134)&(y<-.054)
        plate&=(p[:,2]>2.686)&(p[:,2]<3.148)&np.isin(col[:,3],(11,19))
        plate=np.repeat(np.logical_and.reduceat(plate,offsets[:-1]),np.diff(offsets))
        assert plate.sum()==24
        p[plate,:2]+=u*(1.812-(length-1.816))
    if key in (94511642,95867646,95867668,103101946):
        details.courtyard(shell,d,b)
        cuts=openings.cut(shell,p,col,offsets)
        print('  cut',len(cuts),'wall panels',flush=True)
    if key==94511642:
        a,e=b['outline'][2:4]
        u=(np.array(e)-a)/math.dist(e,a)
        # All points of the NW facade, including its projecting loggias.
        court=np.maximum.reduceat((p[:,:2]-a)@np.array([-u[1],u[0]]),offsets[:-1])<.22
    # Use the roof and door planes from the export, not a count of floors.
    for index,(i,j) in enumerate(zip(offsets,offsets[1:])):
        k=int(col[i,3])
        v,t,c=p[i:j],uv[i:j],tuple(col[i,:3])
        if key==95867660 and edit[index]:continue
        if key==95867660 and pickup[i] and k==19 and c==(230,227,220):c=(183,184,181)
        if k==19 and c in ((86,89,87),(83,85,86)) and norm[i,2]>110:
            # Replace hovering seam ribbons with filtered metric joints.
            continue
        if k==5 and norm[i,2]>119 and v[0][2]>1 and c in ((103,104,101),(96,94,91),(102,102,97),(119,117,116)):
            k=details.TAR
            if key==94511646 and v[0,2]<20:k=5
            # Keep one roll direction across adjacent triangles.
            edge=2 if key==95867660 and v[0,2]>34 else 0
            if key==95867646:edge=1
            a,e=b['outline'][edge:edge+2]
            u=(np.array(e)-a)/math.dist(e,a)
            t=(v[:,:2]-a)@np.array([[u[0],-u[1]],[u[1],u[0]]])
        if key==95867660 and k==6:
            if c==(212,160,66):c=(190,167,118)
            if c==(206,203,191):c=(197,195,188)
        if key==95867646 and k==6:
            if c==(170,117,87):c=(183,159,115)
        if key==103101946:
            if k==5 and c==(134,71,58):k=6
            if k==6 and c==(214,171,87):c=(205,173,105)
        if key==94511642:
            if court[index]:
                if k in (7,19) and c==(164,148,119):continue  # superseded sloping cap
                if k==6:
                    c={(216,214,204):(202,177,125),(172,115,94):(195,168,117),
                       (210,172,120):(184,151,97),(206,177,134):(209,187,140)}.get(c,c)
            if k==6 and c==(153,91,91):k=details.TERRACOTTA
        if key==94511646:
            if k==23:k=details.TILED_PANEL
            if k==5 and c==(89,79,71):k,c=details.MOSAIC,(76,73,67)
            if k==5 and c==(198,172,110):k=details.MOSAIC
            if k in (5,7) and abs(v[2,2]-v[0,2]-.953)<.002:
                if k==7 or c in ((153,117,93),(165,154,137),(169,171,169),(204,199,189)):
                    k=details.GALVANISED
        if index in cuts:
            for q,r in openings.rectangles(v,t,cuts[index]):
                add_wall(shell,q,c,k,r,False,np.asarray([(0,1,2),(0,2,3)]))
            continue
        if index in folds:
            for q,r in reshape(index,v,t):
                if k==12 and len(q)==4:
                    a,other=q[:2]
                    d.frame(*a[:2],math.atan2(other[1]-a[1],other[0]-a[0]),a[2])
                    details.trim(d,math.dist(a,other),q[2,2]-a[2],r,a[2])
                face(shell,q,c,k,r)
            continue
        if j-i==4:
            a,other=v[:2]
            w,h=math.dist(a,other),v[2,2]-a[2]
            if h>.1 and abs(other[2]-a[2])<.001 and w>.05:
                d.frame(a[0],a[1],math.atan2(other[1]-a[1],other[0]-a[0]),a[2])
                if k==12 and (key in FOCUS or a[2]<4.) and w>.65:
                    details.trim(d,w,h,t,a[2])
                if k==19 and a[2]<1.05 and abs(h-2.11)<.025 and abs(w-1.615)<.16:
                    d.frame((a[0]+other[0])*.5,(a[1]+other[1])*.5,math.atan2(other[1]-a[1],other[0]-a[0]),a[2])
                    details.entry(d,w,h,w>1.6)
                    k=details.CAST
                    c=(110,117,117) if w>1.6 else (94,103,102)
                if key in FOCUS and k==0 and abs(w-.77)<.016 and abs(h-.485)<.012 and (w>.77 or np.dot(norm[i,:2],a[:2]-(292,-124))>0):
                    details.compressor(d,w,h)
                if k==7 and w>.8 and h>.49 and a[2]>25:
                    for l in range(6):
                        d.box(.5*w,-.041,(l+.5)*h/6,w-.024,.096,.034,'969890',19,31)
        original=tri[starts[index]:starts[index+1]].astype(np.int64)-i
        add_wall(shell,v,c,k,t,key in BORDER,original)
    if key==95867660:
        details.span(d,b,0)
        details.roof_detail(d,17.57,7.8,31.005,5.5,5.31)
        details.span(d,b,2)
        details.roof_detail(d,16.48,9.38,36.815,6,5.27)
    if key==95867646:
        L=details.span(d,b,1)
        for m in (.25,.75):details.roof_detail(d,L*m,2.635,31.24,4.293,4.75)
    if key==94511642:
        L=details.span(d,b,2)
        for m in (.25,.75):details.roof_detail(d,L*m,2.335,32.656,4.423,4.66)
    if key==95867668:
        for index in (0,4,8,14):
            L=details.span(d,b,index)
            dep=4.47 if index==14 else 3.97
            details.roof_detail(d,L*.5,.26+dep*.5,31.27,3.78 if index==14 else 3.38,dep)
    return shell,d


def geometry(f):
    vertices=np.asarray(f.verts,dtype='<f4').reshape(-1,3)
    uv=np.asarray(f.uv,dtype='<f4').reshape(-1,2)
    lengths=np.array(list(map(len,f.faces)),dtype=int)
    first=np.cumsum(lengths)-lengths
    cross=np.cross(vertices[first+1]-vertices[first],vertices[first+2]-vertices[first])
    normals=cross/np.maximum(1e-9,np.linalg.norm(cross,axis=1)[:,None])
    n=np.repeat(normals,lengths,axis=0)
    c=np.repeat(np.column_stack((f.colors,f.tags)).astype('uint8'),lengths,axis=0)
    original=getattr(f,'triangulation',{})
    tri=[]
    for i,p in enumerate(f.faces):
        if i in original:tri.extend(original[i])
        else:tri.extend((p[0],p[j],p[j+1]) for j in range(1,len(p)-1))
    tri=np.asarray(tri,dtype='<u4')
    assert np.isfinite(vertices).all() and np.isfinite(uv).all()
    assert tri.max()<len(vertices) and len(vertices)==len(uv)==len(c)==len(n)
    return vertices,uv,c,n,tri


def check_panes(shell):
    """Probe the centre and all four corners of each new wall opening.
    Only glazing may seal the hole. Return trim is on a separate LOD.
    """
    probes=getattr(shell,'openings',[])
    if not probes:return
    tree=BVHTree.FromPolygons(shell.verts,shell.faces)
    misses=[]
    for a,(u,v),w,h in probes:
        direction=Vector((-v,u,0))
        for s,t in ((.5,.5),(.04,.04),(.96,.04),(.04,.96),(.96,.96)):
            origin=Vector(a)+Vector((u*w*s,v*w*s,h*t))
            _,_,face_index,depth=tree.ray_cast(origin,direction,.21)
            if face_index is None or shell.tags[face_index]!=12 or abs(depth-openings.DEPTH)>.0003:
                misses.append((tuple(origin),depth,shell.tags[face_index] if face_index is not None else -1))
    if misses:
        raise ValueError(f'{len(misses)} failed glazing rays: {misses[:3]}')
    if probes:print(f'  {len(probes)} recessed windows passed {5*len(probes)} ray tests')


def check_glass(shell,panes):
    """Four interior samples and the centre of each shop window must see
    a room, a fixture or a blind within eight metres. Catch blocked bays,
    backwards winding and missing back walls before shipping the meshes.
    """
    tree=BVHTree.FromPolygons(shell.verts,shell.faces)
    misses=[]
    for face in panes.faces:
        a,b,c,d=(Vector(panes.verts[i]) for i in face)
        n=(b-a).cross(d-a).normalized()
        for u,v in ((.5,.5),(.23,.26),(.78,.25),(.25,.78),(.77,.76)):
            origin=a+(b-a)*u+(d-a)*v-n*.012
            _,_,hit,length=tree.ray_cast(origin,-n,8.)
            tag=None if hit is None else shell.tags[hit]
            if tag not in (shops.INK,shops.ROOM,shops.POLYMER,shops.LIGHT) or (u==.5 and length<.071):
                misses.append((tuple(origin),tag,length))
    if misses:
        raise ValueError(f'{len(misses)} failed storefront rays: {misses[:3]}')
    print(f'  {len(panes.faces)} transparent panes passed {len(panes.faces)*5} ray tests')


def contact(f,d,geometry_data,rays):
    """Short-range, distance-weighted cosine hemisphere. Include the hinge
    shadows, metalwork, soffits and returns. No scene or runtime ray casts."""
    p,_,c,n,tri=geometry_data
    tree=BVHTree.FromPolygons([*f.verts,*d.verts], [*f.faces,*(tuple(i+len(p) for i in q) for q in d.faces)])
    if not rays:return tree
    # A small bias towards the face centre avoids cross-edge self hits.
    lengths=np.array(list(map(len,f.faces)),dtype=int)
    centre=np.repeat(np.add.reduceat(p,np.cumsum(lengths)-lengths,axis=0)/lengths[:,None],lengths,axis=0)
    delta=centre-p
    origins=p+delta*np.minimum(.22,.067/np.maximum(.001,np.linalg.norm(delta,axis=1)))[:,None]+.009*n
    directions={}
    def hemisphere(q):
        z=Vector(q)
        a=z.orthogonal().normalized()
        b=z.cross(a)
        for j in range(rays):
            r=math.sqrt((j+.5)/rays)
            phi=j*2.399963
            yield a*(r*math.cos(phi))+b*(r*math.sin(phi))+z*math.sqrt(1-r*r)
    shade=np.ones(len(p))
    for i,(o,no,color) in enumerate(zip(origins.tolist(),n.tolist(),c[:,3].tolist())):
        if color in (11,16) or sum(abs(v) for v in no)<.1:continue
        q=tuple(round(a,3) for a in no)
        if q not in directions:directions[q]=list(hemisphere(q))
        o=Vector(o)
        occ=0.
        for ray in directions[q]:
            distance=tree.ray_cast(o,ray,3.2)[3]
            if distance is not None:occ+=(1-distance/3.2)/(1+.8*distance)
        shade[i]=1-.34*occ/rays
    c[:,:3]=np.rint(c[:,:3]*shade[:,None]).astype('uint8')
    return tree


def write(stream,key,data,base):
    p,uv,col,n,tri=data
    p[:,2]+=base
    name=str(key).encode()
    stream.write(struct.pack('<III',len(name),len(p),tri.size))
    stream.write(name)
    for array in (p,uv,col,np.rint(n*127).astype('int8'),tri):
        stream.write(array.tobytes())


def source_row(key,p,c,uv,tri):
    """Translation-invariant edit guard for the current Unity source mesh.
    Match the importer's XZY basis, lower pivot and byte encoded finishes.
    """
    low,high=p.min(0).astype(float),p.max(0).astype(float)
    pivot=(low+high)*.5
    pivot[2]=low[2]
    w=((np.arange(len(p))*13+7)%67-33)/33.
    shape=((p-pivot)*w[:,None]).sum(0)
    signature=2166136261
    for word in c.view('<u4').ravel().tolist():
        signature=((signature^word)*16777619)&0xffffffff
    layout=2166136261
    # Unity reverses each triangle when swapping the two vertical axes.
    for array in (uv.view('<u4'),tri[:,::-1]):
        for word in array.ravel().tolist():
            layout=((layout^word)*16777619)&0xffffffff
    def vector(a):return ','.join(f'{a[i]:.7f}' for i in (0,2,1))
    return f'{key},{vector(pivot)},{len(p)},{tri.size},{vector(high-low)},{signature},{vector(shape)},{layout}'


def verify_anchors(mesh,path):
    """Check a prepared package before installing it over an existing one."""
    rows=path.read_text().splitlines()[1:]
    recorded={int(row.split(',',1)[0]):row for row in rows}
    actual={key:source_row(key,p,c,uv,tri) for key,p,uv,c,_,_,_,tri in mesh_loops(mesh)}
    changed=[k for k in sorted(TARGETS|recorded.keys()|actual.keys())
             if k not in actual or actual[k]!=recorded.get(k)]
    if changed or len(rows)!=len(recorded):
        raise ValueError(f'Architecture source differs for {changed}. Finish the survey export and rebake.')
    print(f'Verified {len(actual)} source meshes against {path.name}')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--rays',type=int,default=80)
    parser.add_argument('--check-anchors',action='store_true',help='Compare saved anchors with today’s survey and exit')
    opts=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    mesh=ROOT/'Unity/Frunze/Assets/Frunze/Survey/Architecture.frmesh'
    if opts.check_anchors:
        verify_anchors(mesh,opts.out/'Anchors.csv')
        return
    # A parallel layout or base export can otherwise pair old geometry
    # with new placements. Leave any previous output intact in that case.
    inputs=(ROOT/'assets/world.json.gz',ROOT/'assets/city.bin.gz',mesh)
    def snapshot():
        return tuple(hashlib.sha256(p.read_bytes()).digest() for p in inputs)
    before=snapshot()
    opts.out.mkdir(exist_ok=True,parents=True)
    world=buildings()
    anchors={}
    decks=roof.Decks()
    start=time.monotonic()
    body,trim=io.BytesIO(),io.BytesIO()
    panes=io.BytesIO()
    def packed(dest):return gzip.GzipFile(fileobj=dest,mode='wb',mtime=0)
    with packed(body) as sh, packed(trim) as de, packed(panes) as gl:
        for key,p,uv,c,n,offsets,starts,tri in mesh_loops(mesh):
            b=world[key]
            anchors[key]=source_row(key,p,c,uv,tri)
            args=b,p,uv,c,n,offsets,starts,tri
            if key in HANDLERS:shell,d=HANDLERS[key](*args,retrofit,kit)
            else:shell,d=retrofit(*args)
            check_panes(shell)
            geom=geometry(shell)
            tree=contact(shell,d,geom,opts.rays)
            decks.add(key,geom,tree,opts.rays)
            write(sh,key,geom,b['base'])
            extras=0
            if d.faces:
                data=geometry(d)
                extras=len(data[-1])
                write(de,key,data,b['base'])
            if hasattr(shell,'storefront'):
                if key in GLASS:check_glass(shell,shell.storefront)
                glass=geometry(shell.storefront)
                write(gl,key,glass,b['base'])
                print('  storefront',len(glass[-1]),'triangles')
            print(key,'shell',len(geom[-1]),'detail',extras,round(time.monotonic()-start,1),'s',flush=True)
    assert set(anchors)==TARGETS,TARGETS.symmetric_difference(anchors)
    if snapshot()!=before:
        raise RuntimeError('Survey changed during the architecture bake. Wait for the export and rerun.')
    (opts.out/'Envelopes.frmesh').write_bytes(body.getvalue())
    (opts.out/'Joinery.frmesh').write_bytes(trim.getvalue())
    (opts.out/'Storefronts.frmesh').write_bytes(panes.getvalue())
    (opts.out/'Deck.png').write_bytes(decks.finish())
    header='way,east,datum,north,vertices,indices,width,height,depth,finish,shapeX,shapeY,shapeZ,layout'
    (opts.out/'Anchors.csv').write_text('\n'.join([header,*anchors.values()])+'\n')


if __name__=='__main__':main()
