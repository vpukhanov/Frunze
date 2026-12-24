"""Standalone or Blender MCP build entry point."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec(compile((P/'model.py').read_text(),'model.py','exec'))
exec(compile((P/'motors.py').read_text(),'motors.py','exec'))
exec(compile((P/'vehicles.py').read_text(),'vehicles.py','exec'))
exec(compile((P/'studio.py').read_text(),'studio.py','exec'))
exec(compile((P/'stage_mesh.py').read_text(),'stage_mesh.py','exec'))
exec(compile((P/'skyline.py').read_text(),'skyline.py','exec'))
if (P/'people.py').exists():exec(compile((P/'people.py').read_text(),'people.py','exec'))
if (P/'props.py').exists():exec(compile((P/'props.py').read_text(),'props.py','exec'))
exec(compile((P/'washer.py').read_text(),'washer.py','exec'))
exec(compile((P/'leskova.py').read_text(),'leskova.py','exec'))
exec(compile((P/'garages.py').read_text(),'garages.py','exec'))
exec(compile((P/'cooperative.py').read_text(),'cooperative.py','exec'))
exec(compile((P/'industrial.py').read_text(),'industrial.py','exec'))
designers=[]
for file,func in [('house41','house41_building'),('les28','les28_building'),('les43','les43_building'),('les_flower','flower_building'),('lane22','lane_building'),('avenue_blocks','avenue_building'),('flower_backdrop','backdrop_building'),('courtyard_blocks','courtyard_building'),('retail_blocks','retail_building'),('volga54','volga54_building'),('north_skyline','north_building'),('west_skyline','west_building'),('east_skyline','east_building'),('dunayka','dunayka_building')]:
 path=P/(file+'.py')
 if path.exists():
  exec(compile(path.read_text(),path.name,'exec'))
  if func in globals():designers.append(globals()[func])
def designed_building(b):
 if b['id']==920041902:return construction_block(b)
 if b['id']==118481774:return workshop(b)
 for fn in designers:
  f=fn(b)
  if f is not None:return f
 return building(b)
def bake(component='all',write_blend=False):
 global palette
 old={k:set(getattr(bpy.data,k)) for k in ['objects','meshes','scenes','materials','images','collections','cameras','lights','worlds']}
 stage=bpy.data.scenes.new('Frunze | Yaroslavl')
 stage.unit_settings.system='METRIC'
 stage['origin']='57.578000 N, 39.913000 E'
 stage['units']='Local WGS84 tangent plane. X east, Y north, Z up (metres). Z zero is 99 metres EGM2008.'
 stage['terrain']='GEDTM30 v1.2 · Ho and Hengl · CC BY 4.0 · local smoothing and building pads'
 stage['attribution']='© OpenStreetMap contributors · openstreetmap.org/copyright'
 def coll(name):
  g=bpy.data.collections.new(name);stage.collection.children.link(g);return g
 buildings=coll('01  Architecture')
 background=coll('02  Surrounding blocks')
 catalog=coll('03  Prototype library')
 texture_cache.clear()
 palette=palette_setup()
 objs=[];kit={}
 stats={}
 try:
  if component in ('all','city'):
   with gzip.open(AS/'city.bin.gz','wb',compresslevel=3) as out:
    for b in world['buildings']:
     f=designed_building(b)
     base=b['base']
     # Level entire facade and add a continuous foundation just below the plinth.
     f.frame()
     for a,v in zip(b['outline'],b['outline'][1:]+[b['outline'][0]]):
      f.face([(*a,-1.15),(*v,-1.15),(*v,.026),(*a,.026)],'736e68',5)
     f.verts=[(x,y,z+base) for x,y,z in f.verts]
     name=(b['name'] or (b['street']+' '+b['address']).strip() or b['kind'])+' · '+str(b['id'])
     ob=f.object(name,buildings if b['near'] else background,str(b['id']))
     ob['levels']=b['levels'];ob['OSM way']=str(b['id'])
     ob['Ground m EGM2008']=round(99+base,3)
     objs.append(ob);export(ob,out)
  if component in ('all','kit') and 'library' in globals():
   with gzip.open(AS/'kit.bin.gz','wb',compresslevel=3) as out:
    for key,f in library().items():
     ob=f.object(key,catalog,key)
     objs.append(ob);kit[key]=ob;export(ob,out)
  stats=dict(assets=len(objs),triangles=sum(len(o.data.loop_triangles) for o in objs),blender=bpy.app.version_string)
  if write_blend:
   if 'place' in globals():place(stage,coll,kit)
   preview(stage,coll)
   catalog.hide_render=True;catalog.hide_viewport=True
   path=ROOT.parent/'Frunze.blend'
   bpy.data.libraries.write(str(path),{stage},fake_user=True,compress=True)
   stats['file']=str(path);stats['bytes']=path.stat().st_size
  return stats
 finally:
  # Only remove data created in the isolated build, never the open project.
  owned=[o for k in old for o in getattr(bpy.data,k) if o not in old[k]]
  bpy.data.batch_remove(owned)
if __name__=='__main__':
 component=sys.argv[-1] if sys.argv[-1] in ['kit','city'] else 'all'
 print(bake(component,component=='all'))

