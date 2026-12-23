"""Make the supplied scene a usable Blender project, with no dependencies on external files."""
def preview(stage,coll):
 from mathutils import Vector
 rig=coll('08  Views and lighting')
 def frame(name,x,y,eye,bearing,pitch,lens=20):
  cam=bpy.data.cameras.new(name)
  cam.type='PERSP';cam.lens=lens;cam.clip_start=.08;cam.clip_end=2400
  obj=bpy.data.objects.new(name,cam);rig.objects.link(obj)
  obj.location=(x,y,eye+elevation(x,y))
  a=math.radians(bearing);b=math.radians(pitch)
  obj.rotation_euler=Vector((sin(a)*cos(b),cos(a)*cos(b),sin(b))).to_track_quat('-Z','Y').to_euler()
  return obj
 stage.camera=frame('01 · Frunze Avenue',159.9,-18.2,1.80,351,6,16)
 frame('02 · The northern junction',-35,263,1.72,72,10,18)
 frame('03 · Above the avenue',-56,-182,145,39,-28,24)
 frame('04 · Workshop',96,-14,1.72,280,1,28)
 frame('05 · Garage lane',-210,-74,1.75,58,1,21)
 frame('06 · Lenta',106,-205,1.67,237,4,20)
 frame('07 · PizzaFabrika',120,-63,1.82,271,4,19)
 frame('08 · Apartments',179,159,1.74,105,10,18)
 frame('09 · Ilyinskaya court',301,-65,1.79,332,6,19)
 frame('10 · The Dunayka crossing',379,-153.94,1.79,111,-5,19)
 frame('11 · Yaroslavskaya Street',462,-234.50,1.79,321,6,19)
 frame('12 · Workshop bay',447.65,-236.1,1.78,12,4,24)
 frame('13 · Above the river',415,-196,78,318,-36,24)
 key=bpy.data.lights.new('Afternoon light','SUN')
 key.energy=2.38;key.color=(1.,.942,.819);key.angle=math.radians(1.12)
 obj=bpy.data.objects.new('Afternoon light',key);rig.objects.link(obj)
 obj.location=(0,0,111)
 obj.rotation_euler=Vector((.71,.49,-.855)).to_track_quat('-Z','Y').to_euler()
 sky=bpy.data.worlds.new('Kloofendal · partly cloudy · Poly Haven')
 sky.use_nodes=True;stage.world=sky
 n=sky.node_tree.nodes;links=sky.node_tree.links
 bg=n.get('Background')
 skytex=n.new('ShaderNodeTexEnvironment')
 skytex.image=bpy.data.images.load(str(AS/'sky.jpg'),check_existing=False);skytex.image.pack()
 skytex.location=(-410,0)
 links.new(skytex.outputs['Color'],bg.inputs['Color'])
 bg.inputs['Strength'].default_value=1.18
 stage.render.engine='CYCLES';stage.cycles.samples=48;stage.cycles.use_denoising=True
 stage.cycles.max_bounces=5;stage.cycles.transparent_max_bounces=12
 stage.render.resolution_x=1920;stage.render.resolution_y=1080;stage.render.resolution_percentage=100
 stage.render.image_settings.file_format='PNG'
 stage.render.filepath='//Frunze-view.png'
 # Retain useful provenance within the .blend itself.
 stage['notes']='Exteriors and public spaces. Camera 01 is the game spawn. Select any camera in Views and lighting to explore another angle.'
 stage['editing']='Use tools/export_edits.py to repack architectural and prototype changes. Preserve the asset keys, Finish attribute and UVs.'
 skytex.image.filepath='//Frunze/assets/sky.jpg'


def layer_nodes(mat,k,shader):
 """Packed shared map layers make material preview useful away from the editor's machine."""
 spec={1:('asphalt_02',.11,.63,.34),2:('concrete_pavement',.274,.49,.40),
       3:('leafy_grass',.261,.51,.48),4:('gravelly_sand',.23,.66,.48),
       5:('grey_plaster_02',.318,.11,.19),6:('grey_plaster_02',.337,.09,.13),
       7:('rusty_painted_metal',.35,.069,.28),8:('bark_willow',.7,.5,.54),
       9:('concrete_floor_02',.22,.14,.24),15:('bark_willow',.86,.26,.37),
       19:('grey_plaster_02',.27,.056,.12),22:('rusty_painted_metal',.36,.064,.33),
       23:('grey_plaster_02',.26,.105,.14)}
 if k not in spec:return
 name,factor,balance,level=spec[k]
 n=mat.node_tree.nodes;links=mat.node_tree.links
 def new(key,x,y):
  v=n.new('ShaderNode'+key);v.location=(x,y);return v
 mapping=new('VectorMath',-934,-418);mapping.operation='SCALE';mapping.inputs['Scale'].default_value=factor
 uvmap=new('TexCoord',-1174,-418)
 links.new(uvmap.outputs['UV'],mapping.inputs[0])
 def layer(suffix,y):
  image=new('TexImage',-706,y)
  filename=name+suffix
  if filename not in texture_cache:
   data=bpy.data.images.load(str(AS/filename),check_existing=False)
   if suffix.endswith('.jpg'):data.colorspace_settings.name='Non-Color'
   data.pack();data.filepath='//Frunze/assets/'+filename
   texture_cache[filename]=data
  image.image=texture_cache[filename]
  links.new(mapping.outputs[0],image.inputs[0])
  return image
 paint=layer('.webp',-195)
 bump=layer('_normal.jpg',-528)
 normal=new('NormalMap',-345,-534)
 normal.inputs['Strength'].default_value=level
 links.new(bump.outputs[0],normal.inputs['Color']);links.new(normal.outputs[0],shader.inputs['Normal'])
 mix=new('MixRGB',-138,-75);mix.blend_type='MIX'
 mix.inputs[0].default_value=balance
 original=shader.inputs[0].links[0].from_socket
 links.new(original,mix.inputs[1])
 links.new(paint.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],shader.inputs[0])
texture_cache={}

