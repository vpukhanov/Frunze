"""Rebuild the local courtyard mesh catalogue in background Blender.

Run plan.py first. A .blend file is optional and contains the kit in metres,
the grade-matched landscape cells and the same layer assignments as Unity.
The survey, city library, project settings and scenes are read only.
"""
from pathlib import Path
from math import sin, cos, pi, radians, sqrt, atan2, hypot
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import argparse
import bpy
import gzip
import io
import json
import random
import runpy
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'Unity/Frunze/Assets/Frunze/Courtyards/Resources'
sys.path.insert(0, str(HERE))
base = runpy.run_path(str(HERE.parent / 'model.py'))
Form, col, atlas = [base[k] for k in ('Form','col','atlas')]

# Use the existing district finish indices. None are signal, glass or gait bytes.
names = {0:'Satin', 5:'Concrete', 7:'Brushed metal', 8:'Bark', 9:'Granulate',
         10:'Foliage', 13:'Enamel', 17:'Blade', 19:'Stone or timber'}
def setup():
    mats={}
    for i,name in names.items():
        m = bpy.data.materials.new('Courtyard · '+name)
        m['layer']=i
        n = m.node_tree.nodes
        paint = n.new('ShaderNodeVertexColor')
        paint.layer_name='Finish'
        paint.location=(-440,320)
        shader=n.get('Principled BSDF')
        m.node_tree.links.new(paint.outputs['Color'],shader.inputs['Base Color'])
        shader.inputs['Roughness'].default_value={7:.47,13:.23}.get(i,.82)
        shader.inputs['Metallic'].default_value=.5 if i==7 else 0.
        mats[i]=m
    Form.object.__globals__['palette']=mats

class Mesh(Form):
    """Template dimensions are physical. Darker faces at joints are baked locally."""
    def __init__(self):
        super().__init__()
        self.swatches=[]

    def rail(self,points,r,c,k=7,n=7):
        # One continuous tube. Bisect each elbow to avoid seams and protruding caps.
        points=[Vector(p)for p in points]
        edges=[(q-p).normalized()for p,q in zip(points,points[1:])]
        prior=None
        length=0.
        for i,p in enumerate(points):
            d=(edges[max(0,i-1)]+edges[min(i,len(edges)-1)]).normalized()
            if i==0:
                side=d.cross(Vector((0,0,1) if abs(d.z)<.89 else (1,0,0))).normalized()
            else:
                length+=(p-points[i-1]).length
                side=(side-d*side.dot(d)).normalized()
            across=d.cross(side)
            ring=[p+(side*cos(2*pi*j/n)+across*sin(2*pi*j/n))*r for j in range(n)]
            if prior:
                for j in range(n):
                    a,b=2*pi*r*j/n,2*pi*r*(j+1)/n
                    h=(j+1)%n
                    self.face([prior[j],prior[h],ring[h],ring[j]],c,k,[(a,y),(b,y),(b,length),(a,length)])
            prior=ring
            y=length

    def rim(self,x,y,z,r,t,c,k=7,n=16):
        self.rail([(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z)for i in range(n+1)],t,c,k,5)

    def skin(self,front,back,c,k=19,trim=None):
        # Extrude a convex polygon. front is CCW when seen from outside.
        self.face(front,c,k)
        self.face(back[::-1],col(c,.91),k)
        for j in range(len(front)):
            self.face([front[j-1],back[j-1],back[j],front[j]],trim or col(c,.78),k)

    def strap(self,a,b,w,d,c,k=19,axis=(0,0,1)):
        # Oriented rectangular section, with axis indexing the 'width' direction.
        a,b=Vector(a),Vector(b)
        u=(b-a).normalized()
        up=Vector(axis)
        v=u.cross(up).normalized()*(d*.5)
        h=v.cross(u).normalized()*(w*.5)
        pts=[a+h+v,a+h-v,a-h-v,a-h+v]
        self.skin(pts,[p+b-a for p in pts],c,k)

    def batten(self,x,y,z,w,d,h,c,angle=0,bevel=.008,k=19):
        # Hand-eased board, long axis X. z is the board centre.
        ca,sa=cos(angle),sin(angle)
        def pt(a,b,e):return x+a,y+b*ca-e*sa,z+b*sa+e*ca
        t=bevel
        a,b=d*.5,h*.5
        ring=[(-a+t,-b),(a-t,-b),(a,-b+t),(a,b-t),(a-t,b),(-a+t,b),(-a,b-t),(-a,-b+t)]
        L=[pt(-w*.5,v,f) for v,f in ring]
        R=[pt(w*.5,v,f) for v,f in ring]
        self.face(L[::-1],col(c,.82),k)
        self.face(R,col(c,.87),k)
        for j in range(8):
            shade=(.58,.71,.79,1.,1.,1.17,.97,.72)[j-1]
            length=h if j in (3,7) else d
            self.face([L[j-1],L[j],R[j],R[j-1]],col(c,shade),k,[(0,0),(0,length),(w,length),(w,0)])

    def bolt(self,p,axis,r=.016,c='a2a19a',k=7):
        q=Vector(p);n=Vector(axis)
        self.tube(q-n*r*.26,q+n*r*.22,r*1.36,'494b48',7,7,caps=True)
        self.tube(q+n*r*.19,q+n*r*.63,r,c,k,6,r*.83,True)

    def gradient(self,points,colors,k=9,uv=None):
        self.swatches.extend((len(self.verts)+j,col(c)) for j,c in enumerate(colors))
        self.face(points,colors[0],k,uv)

    def object(self,name,group,asset):
        ob=super().object(name,group,asset)
        if self.swatches:
            c=ob.data.color_attributes['Finish'].data
            for i,rgb in self.swatches:c[i].color_srgb=(*[v/255. for v in rgb],1.)
        return ob

def compile_library(data):
    import furniture, play, planting, surfaces, distance
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup()
    parts={}
    groups={}
    def asset(category,name,build,*args):
        f=Mesh()
        build(f,*args)
        if not f.faces:return
        if category not in groups:
            groups[category]=bpy.data.collections.new(category)
            bpy.context.scene.collection.children.link(groups[category])
        assert name not in parts,name
        ob=f.object(name,groups[category],name)
        ob['triangles']=sum(len(p)-2 for p in f.faces)
        parts[name]=ob
    for i in [0,1]:
        asset('Play','Tower '+str(i),play.tower,i)
        asset('Play','Tower fittings '+str(i),play.tower_details,i)
    asset('Play','Double swing',play.swings)
    asset('Play','Swing fittings',play.swing_details)
    for name,fn in [('Bench',furniture.bench),('Bench grain',furniture.bench_detail),
                    ('Bin',furniture.bin_body),('Bin ribs',furniture.bin_detail),
                    ('Lamp plinth',furniture.mast),('Container',furniture.container),
                    ('Container trim',furniture.container_detail)]:
        asset('Furniture',name,fn)
    for n in range(3):
        asset('Plants','Shrub '+str(n),planting.shrub,n)
        asset('Plants','Flowers '+str(n),planting.flowers,n)
    asset('Plants','Sedge',planting.sedge)
    asset('Plants','Tree foot',planting.roots)
    for name,fn in [('Bench',distance.bench),('Bin',distance.bin_body),('Double swing',distance.swings)]:
        asset('Distant','Distant '+name,fn)
    for i in range(2):
        asset('Distant','Distant Tower '+str(i),distance.tower,i)
    for chunk in data['chunks']:
        asset('Ground',chunk['key'],surfaces.chunk,chunk)
    return parts

def show_library(parts,data):
    # Keep one original, untransformed mesh per part for export. The visible
    # occurrences are linked data at surveyed coordinates, so editing a bench
    # mesh in Edit mode updates all its instances and the source template.
    placed=bpy.data.collections.new('Courtyard placements')
    bpy.context.scene.collection.children.link(placed)
    for c in ['Furniture','Play','Plants','Distant']:
        bpy.data.collections[c].hide_viewport=True
        bpy.data.collections[c].hide_render=True
    for r in data['rows']:
        if r['world'] or r['begin']>0:continue
        source=parts[r['key']]
        ob=bpy.data.objects.new(r['key']+' · site',source.data)
        ob.location=(r['x'],r['y'],r['z'])
        ob.rotation_euler.z=-radians(r['yaw'])
        ob.scale=(r['size'],r['size'],r['tall'])
        placed.objects.link(ob)
    # Show actual material colours when first opening the local library.
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            for v in area.spaces:
                if v.type!='VIEW_3D':continue
                v.shading.color_type='VERTEX'
                v.overlay.show_floor=False
                v.region_3d.view_location=(337,-109,-1)
                v.region_3d.view_distance=24
                v.region_3d.view_perspective='PERSP'
    bpy.context.view_layer.update()

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--plan',required=True, type=Path)
    cli.add_argument('--library',type=Path)
    cli.add_argument('--from-library',type=Path)
    args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    data=json.loads(args.plan.read_text())
    if args.from_library:
        bpy.ops.wm.open_mainfile(filepath=str(args.from_library.resolve()))
        parts={o['asset']:o for o in bpy.data.objects if 'asset' in o}
    else:
        parts=compile_library(data)
    bpy.context.view_layer.update()
    used={r['key'] for r in data['rows']}
    assert not used.difference(parts),used.difference(parts)
    out=io.BytesIO()
    for name,ob in sorted(parts.items()):
        if name not in used:continue
        assert ob.type=='MESH'
        assert not set(m.get('layer',0)for m in ob.data.materials).difference(names)
        base['export'](ob,out)
        print('%-32s %6d triangles' % (name,len(ob.data.loop_triangles)))
    OUT.mkdir(exist_ok=True,parents=True)
    path=OUT/'FrunzeCourtyards.frmesh'
    path.write_bytes(gzip.compress(out.getvalue(),compresslevel=7,mtime=0))
    payload={k:data[k]for k in ('rows','blocks','replaced')}
    (OUT/'FrunzeCourtyardsPlan.json').write_text(json.dumps(payload,separators=(',',':'))+'\n')
    print('Library',len(used),'meshes,',len(payload['rows']),'placements,',len(payload['blocks']),'collision footprints,',path.stat().st_size,'compressed bytes')
    if args.library:
        if not args.from_library:show_library(parts,data)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.library.resolve()),compress=True)

if __name__=='__main__':main()
