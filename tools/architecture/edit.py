"""Open the installed meshes as an editable, standalone Blender scene.

Run with Blender in background mode. See README.md. No image providers,
original Blender file, district layout or Unity scene are needed for editing.
"""
import argparse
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
from bake import TARGETS, FOCUS, BORDER, ROOT, kit, mesh_loops, shops, GLASS

SOURCE=ROOT/'Unity/Frunze/Assets/Frunze/Architecture'
# Every envelope is required. The first two releases also have a dedicated
# near layer. Future ways may add trim and/or panes independently.
CATALOGS={'Envelopes':TARGETS,'Joinery':FOCUS|BORDER|shops.WAYS,'Storefronts':GLASS}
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
                  109830384:'ГРП-68',432077750:'Leskova · two-storey outbuilding',
                  95867575:'Leskova 23 · long wing',95867597:'Leskova 23 · short wing',
                  169317900:'Leskova 21',109972592:'Ilyinsky Lane 21',
                  95867627:'Ilyinsky Lane 25',920041902:'Leskova · construction',
                  95867607:'Yaroslavskaya 33А',95867625:'Dunayka · wastewater'})
# Saved inspection views correspond to review/index.html. Absolute eye heights
# in metres from the expanded survey, so opening this file needs no terrain.
VIEWS=[
    ('53 · Avenue',262,-117,-.1964,110,14),
    ('53 · Entrance',268,-125,-.2581,56,5),
    ('53 · Pickup point',288,-150,-.6107,16,5),
    ('51 · Panel block',247,-36,.3038,238,14),
    ('51 к2 · Window returns',295,-28,.3635,53,11),
    ('51 к3 · Courtyard',350,24,-.9755,107,18),
    ('51 · Service buildings',261,-64,.0637,63,2),
    ('53 · Kiosks',234,-112,1.9658,61,-9),
    ('Ilyinskaya 30 · West wall',292.5,-99,10.9669,58,12),
    ('Ilyinskaya 30 · Courtyard',317,-46,34.6633,148,-12),
    ('53 · Lower roof',282,-109,32.752,158,-6),
    ('53 · Stepped roof',330,-120,46.7705,247,-23),
    ('Ilyinskaya 19 · Street',418.5,93.55,-4.1283,197.2,10),
    ('56В · ПиццаФабрика',111,-63,2.2694,282,7),
    ('56В · Inside the window',104,-57,2.626,266,0),
    ('56В · Playground side',95,-75,2.6534,315,3),
    ('56В · Kitchen roof',59,-77,15.9884,50,-20),
    ('56Г · Dental offices',152,-111,0.148,263,15),
    ('56Г · Stair tower',138,-115,1.1848,307,0),
    ('56Г · Миллион роз',133.592,-98.007,1.202,224,2),
    ('56Г · Rear wall',112,-117,1.302,75,12),
    ('56Г · Roof equipment',123,-126,15.1883,2,-15),
    ('51 к4 · Tyre workshop',62,2,1.6323,240,3),
    ('51 к4 · Beneath the awning',60,-10,1.713,300,3),
    ('56И · Service bays',-19,-20,2.2116,321,3),
    ('56И · Service door',-17,5,2.3364,237,5),
    ('56Д · Hypermarket',76,-224,0.306,237,7),
    ('56Д · Лента entrance',45,-244,0.8429,237,7),
    ('56Д · Sliding doors',40.638,-250.956,1.0009,248,-1),
    ('56Д · Roof sign',61,-249,12.1001,276,-5),
    ('56Д · Loading yard',-37,-337,18.6434,34,-15),
    ("Frunze 45 · Arcade",-46.999,293.186,11.88,104.5,-10.28),
    ("Frunze 45 · Doors",-20.181,288.5,2.348,78.48,7.08),
    ("Frunze 45 · Pharmacy",-5.43,254.546,2.728,17.38,8.09),
    ("Frunze 45 · Roof",-29.88,251.87,26.728,46.12,-23.11),
    ("Frunze 47 · Avenue",-5.9,225.5,13.01,45.12,8.5),
    ("Frunze 47 · Loggias",15.366,260.506,1.919,84.43,13.81),
    ("Frunze 47 · Entrance",50.273,267.123,1.639,258.3,3.84),
    ("Frunze 49 · Avenue",7.743,205.031,23.2,101.16,-4.3),
    ("Frunze 49 · Balcony detail",57.672,194.979,4.336,80.59,14.66),
    ("Frunze 49 · Entrance",98.402,191.653,2.056,237.97,8.09),
    ("Frunze 49 к2 · Shop corner",205.244,102.201,-0.415,20.37,3.68),
    ("Frunze 49 к2 · Courtyard",205.907,170.459,-0.515,65.31,15.61),
    ("Frunze 49 к2 · Long wing",211.234,61.166,12.51,10.78,2.86),
    ("Frunze 51 · Courtyard entry",206.53,44.382,0.393,257.59,-0.12),
    ("Frunze 51 · Street corner",116.559,75.216,0.693,115.7,8.5),
    ("Lebedevskaya 26 · Kindergarten 99",130.89,239.72,3.1,72.7,12.5),
    ("Kindergarten 99 · Classroom wing",151.86,232.11,3.111,151.8,15.24),
    ("Kindergarten 99 · Service wing",140.4,217.16,4.622,246.78,-9.65),
    ("Lebedevskaya 24 · Apartments",218.591,294.824,2.79,34.11,8.12),
    ("Lebedevskaya 24 · Door",251.351,301.365,2.39,254.07,4.02),
    ("Lebedevskaya 24 · ГРП-68",223.262,366.594,2.059,86.53,-1.05),
    ("Leskova · ТП-849",76.721,277.079,2.184,74.08,-2.78),
    ("Leskova · Service building",92.003,310.358,3.212,123.55,-2.04),
    ("Leskova · Two-storey outbuilding",125.568,299.317,3.092,40.83,3.64),
    ("Leskova 23 · Eastern wing",89,378,4.662,140.36,12.41),
    ("Leskova 23 · Eastern stairs",101.573,315.545,1.592,315.04,1.36),
    ("Leskova 23 · Western wing",52.323,292.447,4.774,340.62,5.19),
    ("Leskova 23 · Street",26,349,19.1,138.53,-0.9),
    ("Leskova 21 · Tower",165.7,377.1,8.066,49.18,18.45),
    ("Leskova 21 · Entrance",214.515,365.089,1.756,312.93,1.36),
    ("Ilyinsky Lane 21 · Elevation",295.437,377.465,3.908,231.34,12.13),
    ("Ilyinsky Lane 25 · Small building",269.85,419.142,1.382,228.74,1.36),
    ("Leskova · Construction site",-225.74,213.73,20.6,134.2,-9.6),
    ("Leskova · Structure",-196.76,182.588,7.135,137.11,2.32),
    ("Leskova · Upper level",-131.5,159.6,33.896,314.47,-35.02),
    ("Yaroslavskaya 33А · Workshop",448.36,-235.08,-4.5,15.1,2.55),
    ("Yaroslavskaya 33А · Bay",446.891,-230.26,-4.56,47.35,1.72),
    ("Yaroslavskaya 33А · Street",457.647,-239.552,-4.504,352.31,1.21),
    ("Dunayka · Round utility building",391.992,-174.85,-8.702,171.79,-3.12)
]
LAYERS={0:'Solid',5:'Precast',6:'Brick',7:'Ribbed zinc',8:'Timber',11:'Sign',
        12:'Apartment window',13:'Paint',14:'Glazing',16:'Lamp',19:'Metal',
        23:'Panel',33:'Frames',34:'Felt',35:'Entry',36:'Render',37:'Enamel',
        38:'Shutter',39:'Deck AO',40:'Terracotta',41:'Tiled panel',
        42:'Mosaic',43:'Galvanised sheet',**shops.FINISHES}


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
    for i,(title,east,north,z,yaw,pitch) in enumerate(VIEWS,1):
        name=f'{i:02} · {title}'
        data=bpy.data.cameras.new(name)
        data.sensor_fit='VERTICAL'
        data.angle=radians(62)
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
        for data in mesh_loops(folder/(catalog+'.frmesh')):
            if data[0] in keys:raise ValueError(f'Duplicate {catalog} way {data[0]}')
            keys.add(data[0])
            for tag in map(int,np.unique(data[3][:,3])):
                if tag not in materials:materials[tag]=material(tag,folder)
            objects.append(unpack(group,catalog,data,materials))
        if not CATALOGS[catalog]<=keys<=TARGETS:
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
        if not CATALOGS[catalog]<=objects.keys()<=TARGETS:
            raise ValueError(f'Missing or unrecognised OSM keys in {catalog}')
        path=folder/(catalog+'.frmesh')
        stream=io.BytesIO()
        for data in mesh_loops(path):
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
        results[path.name]=stream.getvalue()
    print('Changed packets',changes)
    if out:
        out.mkdir(parents=True)
        for filename,raw in results.items():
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
