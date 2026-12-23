"""Open an isolated MCP stage in a clean *background* session and attach the workspaces.
Usage: blender --background --factory-startup ../Frunze.blend --python tools/finish_scene.py
This is optional. Never run in an interactive document.
"""
from pathlib import Path
import bpy,sys
path=Path(__file__).resolve().parents[2]/'Frunze.blend'
if not bpy.app.background or '--factory-startup' not in sys.argv or Path(bpy.data.filepath).resolve()!=path:
 raise RuntimeError('Open the generated Frunze.blend in a factory startup background Blender session.')
stage=bpy.context.scene
if stage.name!='Frunze | Yaroslavl' or len(bpy.data.scenes)!=1 or len(bpy.data.libraries):
 raise RuntimeError('Expected only the generated local scene.')
cam=next(o for o in stage.objects if o.name.startswith('03 · Above'))
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type!='VIEW_3D':continue
  space=area.spaces.active
  space.clip_end=2500
  space.clip_start=.12
  space.overlay.show_overlays=False
  space.shading.color_type='VERTEX'
  space.shading.light='STUDIO'
  space.shading.show_shadows=True
  space.shading.show_cavity=True
  space.shading.cavity_type='WORLD'
  space.camera=stage.camera
  view=space.region_3d
  view.view_distance=339
  view.view_rotation=cam.rotation_euler.to_quaternion()
  from mathutils import Vector
  view.view_location=cam.location+view.view_rotation@Vector((0,0,-view.view_distance))
  view.view_perspective='PERSP'
  if screen.name=='Layout':
   space.shading.type='MATERIAL'
   space.shading.use_scene_world=True;space.shading.use_scene_lights=True
stage.use_fake_user=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
print('Project:',stage.name,len(stage.objects),'objects',len(bpy.data.images),'textures')

