"""Open the installed meshes as an editable, standalone Blender scene.

Run with Blender in background mode. See README.md. No image providers,
original Blender file, district layout or Unity scene are needed for editing.
"""
import argparse
import csv
import re
import gzip
import io
from math import cos, radians, sin
from pathlib import Path
import struct
import sys
import zlib

import bpy
import numpy as np
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from bake import TARGETS, FOCUS, BORDER, ROOT, kit, shops, GLASS
import packets

SOURCE=ROOT/'Unity/Frunze/Assets/Frunze/Architecture'
# Every envelope is required. The first two releases also have a dedicated
# near layer. Future ways may add trim and/or panes independently.
PLATFORM={169317857,95867642,94511645,94687310,837349635}
CATALOGS={'Envelopes':TARGETS,'Joinery':FOCUS|BORDER|shops.WAYS,'Storefronts':GLASS,
          'Platform':PLATFORM}


def catalog_path(folder,name):
    if name=='Platform':return folder.parent/'Survey/Architecture.frmesh'
    return folder/(name+'.frmesh')


def available(name):
    return PLATFORM if name=='Platform' else TARGETS

ADDRESSES={95867660:'Frunze 53',94511646:'Frunze 51',95867646:'Frunze 51 к2',
           95867668:'Frunze 51 к3',94511642:'Ilyinskaya 30',103101946:'Ilyinskaya 19',
           95867619:'ТП 848',95867635:'Service shed',938592047:'Poultry kiosk',
           938592048:'Shuttered kiosk',938592049:'Low stall',
           118481774:'Frunze 51 к4',364446968:'Frunze 56И',481261831:'Лента 56Д',
           894952980:'ПиццаФабрика 56В',1495438872:'Frunze 56Г'}
ADDRESSES.update({99779099:'Frunze 45',94511643:'Frunze 47',95867670:'Frunze 49',
                  95867655:'Frunze 49 к2',95867592:'ТП-849',
                  95867595:'Kindergarten 99',95867617:'Leskova · long service building',
                  95867666:'Lebedevskaya 26 · service wing',95867673:'Lebedevskaya 24',
                  109830384:'ГРП-68',432077750:'Leskova 23A · Wildberries',
                  95867575:'Leskova 23 · long wing',95867597:'Leskova 23 · short wing',
                  169317900:'Leskova 21',109972592:'Ilyinsky Lane 21',
                  95867627:'Ilyinsky Lane 25',920041902:'Leskova · construction',
                  95867607:'Yaroslavskaya 33А',95867625:'Dunayka · wastewater'})
ADDRESSES.update({169317857:'Frunze 43/30 · ТЦ Лес',95867642:'Frunze 45А · Камелия',
                  94511645:'Leskova 28',94687310:'Frunze 41',837349635:'Frunze 54Б'})
# Each position comes from the installed Unity scene. Use the rendered
# gallery order so camera numbers stay aligned with the side-by-side index.
def read_views():
    review=HERE/'review'
    with (review/'poses.csv').open(encoding='utf-8', newline='') as file:
        poses={key:tuple(map(float,values)) for key,*values in list(csv.reader(file))[1:]}
    text=(review/'views.js').read_text(encoding='utf-8')
    entries=re.findall(r'''^\s*\[\s*['"]([a-z0-9]+)['"]\s*,\s*['"]([^'"]+)['"]\s*,''',
                       text,re.MULTILINE)
    if not entries or len(entries)!=len(poses) or {key for key,_ in entries}!=set(poses):
        raise ValueError('Refresh review/poses.csv and views.js from the same camera catalog.')
    if any(len(row)!=6 for row in poses.values()):
        raise ValueError('Incomplete inspection pose')
    return [(title,*poses[key]) for key,title in entries]


VIEWS=read_views()
LAYERS={0:'Solid',5:'Precast',6:'Brick',7:'Ribbed zinc',8:'Timber',11:'Sign',
        12:'Apartment window',13:'Paint',14:'Glazing',16:'Lamp',19:'Metal',
        23:'Panel',33:'Frames',34:'Felt',35:'Entry',36:'Render',37:'Enamel',
        38:'Shutter',39:'Deck AO',40:'Terracotta',41:'Tiled panel',
        42:'Mosaic',43:'Galvanised sheet',60:'Facing brick with dark joints',**shops.FINISHES}


def checksum(raw):
    return f'{len(raw)}-{zlib.crc32(raw):08x}'


def source_packet(key,p,uv,col,n,offsets,starts,tri):
    name=str(key).encode()
    return (struct.pack('<III',len(name),len(p),tri.size)+name+
            b''.join(a.tobytes() for a in (p,uv,col,n,tri)))


def current_packet(ob):
    if ob.modifiers:
        raise ValueError(f'Apply modifiers before exporting {ob.name}')
    if not ob.data.uv_layers.active or 'Finish' not in ob.data.color_attributes:
        raise ValueError(f'Lost Finish attribute or UV layer in {ob.name}')
    if any(not material or material.get('layer') not in range(256) for material in ob.data.materials):
        raise ValueError(f'Unknown material layer in {ob.name}')
    stream=io.BytesIO()
    kit['export'](ob,stream)
    if not stream.tell():
        raise ValueError(f'Empty object {ob.name}')
    return stream.getvalue()


def material(index,folder):
    mat=bpy.data.materials.new(f'{index:02} · {LAYERS.get(index,"District finish")}')
    mat['layer']=index
    if mat.node_tree is None:
        mat.use_nodes=True
    nodes=mat.node_tree.nodes
    attr=nodes.new('ShaderNodeVertexColor')
    attr.layer_name='Finish'
    attr.location=(-440,240)
    principled=nodes.get('Principled BSDF')
    color=attr.outputs[0]
    if index==shops.INK and (folder/'Panels.png').is_file():
        art=nodes.new('ShaderNodeTexImage')
        art.location=(-430,-30)
        art.image=bpy.data.images.load(str((folder/'Panels.png').resolve()))
        art.image.pack()
        art.image.filepath='//Panels.png'
        color=art.outputs['Color']
    if index in (shops.CLEAR,shops.DARK,shops.FROST):
        principled.inputs['Alpha'].default_value={shops.CLEAR:.22,shops.DARK:.39,shops.FROST:.67}[index]
        principled.inputs['Roughness'].default_value=.093 if index!=shops.FROST else .47
    mat.node_tree.links.new(color,principled.inputs['Base Color'])
    return mat


def unpack(parent,catalog,data,materials):
    key,p,uv,col,n,offsets,starts,tri=data
    name=f'{ADDRESSES.get(key,"Survey")} · {key} · {catalog}'
    me=bpy.data.meshes.new(name)
    faces=[list(range(i,j)) for i,j in zip(offsets,offsets[1:])]
    pivot=(p.min(axis=0)+p.max(axis=0))*.5
    pivot[2]=p[:,2].min()
    me.from_pydata((p-pivot).tolist(),[],faces)
    me.update()
    me.uv_layers.new(name='Metres').data.foreach_set('uv',uv.ravel())
    attr=me.color_attributes.new(name='Finish',type='BYTE_COLOR',domain='POINT')
    colors=col.astype('f')/255
    colors[:,3]=1
    attr.data.foreach_set('color_srgb',colors.ravel())
    tags=col[offsets[:-1],3]
    indices=np.unique(tags)
    for value in indices:
        me.materials.append(materials[int(value)])
    me.polygons.foreach_set('material_index',np.searchsorted(indices,tags).astype(np.int32))
    obj=bpy.data.objects.new(name,me)
    obj.location=Vector(pivot)
    obj['asset']=str(key)
    obj['catalog']=catalog
    obj['source_packet']=checksum(source_packet(*data))
    parent.objects.link(obj)
    return obj


def viewpoints(scene):
    cameras=bpy.data.collections.new('Inspection views')
    scene.collection.children.link(cameras)
    scene.render.resolution_x=1440
    scene.render.resolution_y=900
    scene.render.resolution_percentage=100
    for i,(title,east,north,z,yaw,pitch,fov) in enumerate(VIEWS,1):
        name=f'{i:02} · {title}'
        data=bpy.data.cameras.new(name)
        data.sensor_fit='VERTICAL'
        data.angle=radians(fov)
        data.display_size=.3
        data.clip_start=.06
        data.clip_end=1200
        obj=bpy.data.objects.new(name,data)
        obj.location=(east,north,z)
        a,b=radians(yaw),radians(pitch)
        direction=Vector((sin(a)*cos(b),cos(a)*cos(b),sin(b)))
        obj.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
        cameras.objects.link(obj)
        if i==1:scene.camera=obj


def create(folder,path):
    if bpy.data.filepath or path.exists() or path.suffix!='.blend':
        raise ValueError('Use factory startup and a new .blend filename')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='Frunze · Yaroslavl'
    scene['map_credit']='© OpenStreetMap contributors · ODbL 1.0 · openstreetmap.org/copyright'
    scene['export']='See tools/architecture/README.md for editing, export and Unity installation.'
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='METERS'
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.color_type='VERTEX'
    materials={i:material(i,folder) for i in LAYERS}
    objects=[]
    for catalog in CATALOGS:
        group=bpy.data.collections.new(catalog)
        scene.collection.children.link(group)
        keys=set()
        for data in packets.mesh_loops(catalog_path(folder,catalog),available(catalog)):
            if data[0] in keys:raise ValueError(f'Duplicate {catalog} way {data[0]}')
            keys.add(data[0])
            for tag in map(int,np.unique(data[3][:,3])):
                if tag not in materials:materials[tag]=material(tag,folder)
            objects.append(unpack(group,catalog,data,materials))
        if not CATALOGS[catalog]<=keys<=available(catalog):
            raise ValueError(f'Incomplete set of buildings in {catalog}')
    bpy.context.view_layer.update()
    for ob in objects:
        # Keep the untouched source byte-for-byte, even where Blender's
        # default triangulation or matrix roundoff differs from Unity.
        ob['initial_packet']=checksum(current_packet(ob))
    viewpoints(scene)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            space=area.spaces.active
            space.shading.type='SOLID'
            space.shading.color_type='VERTEX'
            space.overlay.show_extras=False
            space.lens=38
            space.region_3d.view_location=(200,-120,11)
            space.region_3d.view_distance=439
            space.region_3d.view_rotation=Vector((.49,.77,-.63)).to_track_quat('-Z','Y')
            space.clip_end=1600
    # This background operation uses a factory-startup session. Suppress
    # thumbnail writes to the user's global cache when baking externally.
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    print(f'Saved {len(objects)} editable objects to {path}')


def check(folder,out):
    if not bpy.data.filepath:
        raise ValueError('Open a copy created with --new')
    if out and out.exists():
        raise ValueError('Export into a new directory to keep existing assets intact')
    changes=[]
    results={}
    for catalog in CATALOGS:
        objects={}
        for obj in bpy.context.scene.objects:
            if obj.type!='MESH' or obj.get('catalog')!=catalog:continue
            key=int(obj['asset'])
            if key in objects:raise ValueError(f'Duplicate {catalog} way {key}')
            objects[key]=obj
        if not CATALOGS[catalog]<=objects.keys()<=available(catalog):
            raise ValueError(f'Missing or unrecognised OSM keys in {catalog}')
        path=catalog_path(folder,catalog)
        stream=io.BytesIO()
        for data in packets.mesh_loops(path):
            # The base city holds all 149 buildings. Pass through the others
            # verbatim even if a platform object has been edited.
            if catalog=='Platform' and data[0] not in PLATFORM:
                stream.write(source_packet(*data))
                continue
            if data[0] not in objects:raise ValueError(f'Missing {catalog} way {data[0]}')
            obj=objects.pop(data[0])
            original=source_packet(*data)
            if obj['source_packet']!=checksum(original):
                raise ValueError(f'Stale source for {obj.name}')
            current=current_packet(obj)
            if obj['initial_packet']==checksum(current):
                stream.write(original)
            else:
                changes.append(obj.name)
                stream.write(current)
        if objects:raise ValueError(f'Missing source ways in {catalog}')
        name=('Survey/'+path.name) if catalog=='Platform' else path.name
        results[name]=stream.getvalue()
        if not changes and results[name]!=gzip.decompress(path.read_bytes()):
            raise ValueError(f'Unchanged packets differ in {path.name}')
    print('Changed packets',changes)
    if out:
        out.mkdir(parents=True)
        for filename,raw in results.items():
            (out/filename).parent.mkdir(parents=True,exist_ok=True)
            with (out/filename).open('xb') as file:
                with gzip.GzipFile(fileobj=file,mode='wb',filename='',mtime=0) as compressed:
                    compressed.write(raw)
        print(f'Wrote {len(results)} catalogs to {out}')
    elif changes:raise ValueError('Saved edits differ from the original packets')


def main():
    if not bpy.app.background:raise ValueError('Run Blender in background mode')
    ap=argparse.ArgumentParser()
    mode=ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--new',type=Path)
    mode.add_argument('--check',action='store_true')
    mode.add_argument('--export',type=Path)
    ap.add_argument('--directory',type=Path,default=SOURCE)
    opts=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    if opts.new:create(opts.directory,opts.new.resolve())
    else: check(opts.directory,opts.export)


if __name__=='__main__':main()
