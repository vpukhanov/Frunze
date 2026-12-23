"""Re-export edited objects from the saved Blender file, preserving catalog order.

Blender --background ../Frunze.blend --python-exit-code 1 --python tools/export_edits.py -- --check
Use --write to apply edits to assets/city.bin.gz and assets/kit.bin.gz. This
script reads the edited mesh data, not unapplied modifiers. It never saves the
.blend. Keep a copy of manual geometry edits before a procedural rebake.
"""
import io
from pathlib import Path
script = Path(__file__).resolve().parent
exec(compile((script/'model.py').read_text(), 'model.py', 'exec'))

def catalog(data):
    p = 0
    while p < len(data):
        n, vertices, indices = struct.unpack_from('<III', data, p)
        p += 12
        yield data[p:p+n].decode('utf8')
        p += n + 27*vertices + 4*indices
    if p != len(data):
        raise ValueError("Truncated mesh packet")

def saved(group):
    objects = {}
    for collection in bpy.context.scene.collection.children:
        if not collection.name.startswith(group):
            continue
        for obj in collection.objects:
            if obj.type != 'MESH' or 'asset' not in obj:
                continue
            name = str(obj['asset'])
            if name in objects:
                raise ValueError("Duplicate asset key "+name)
            if not (obj.data.uv_layers.active and obj.data.color_attributes.get('Finish') and len(obj.data.polygons)):
                raise ValueError(name+" needs faces, UVs and a Finish color attribute")
            objects[name] = obj
    return objects

def main(write):
    updates = []
    for name, group in [('city',('01 ','02 ')), ('kit',('03 ',))]:
        path = AS/(name+'.bin.gz')
        src = gzip.decompress(path.read_bytes())
        keys, objects = list(catalog(src)), saved(group)
        if set(keys) != set(objects):
            raise ValueError("Catalog mismatch in "+name+": "+str(set(keys).symmetric_difference(objects)))
        dest = io.BytesIO()
        for key in keys:
            export(objects[key],dest)
        data = dest.getvalue()
        assert list(catalog(data)) == keys
        changed = data != src
        print(name,len(keys),'editable meshes', 'changed' if changed else 'identical')
        if changed:
            updates.append((path,gzip.compress(data,compresslevel=3,mtime=0)))
    if write:
        for path, data in updates:
            tmp = path.with_suffix('.tmp')
            tmp.write_bytes(data)
            tmp.replace(path)
        print('Updated',len(updates),'catalogs. Rebuild navigation and sync Unity if necessary.')
    elif updates:
        raise RuntimeError("Catalogs differ. Inspect the edits before using --write.")
    else:
        print('All catalog bytes verified.')
main('--write' in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else False)

