"""Run only in a disposable, headless Blender process."""
import bpy, json, sys, struct
from pathlib import Path
from mathutils import Vector

assert bpy.app.background
assert bpy.app.version[:2] == (4, 5), bpy.app.version_string
out = Path(sys.argv[sys.argv.index('--')+1]).resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.mesh.primitive_torus_add(major_radius=.8,minor_radius=.20,major_segments=64,minor_segments=24)
o=bpy.context.object
mat=bpy.data.materials.new('Gunmetal runtime probe')
mat.use_nodes=True
p=mat.node_tree.nodes.get('Principled BSDF')
p.inputs['Base Color'].default_value=(.12,.16,.20,1)
p.inputs['Metallic'].default_value=.8
p.inputs['Roughness'].default_value=.25
o.data.materials.append(mat)
for poly in o.data.polygons: poly.use_smooth=True
bpy.ops.object.camera_add(location=(3,-4,4))
cam=bpy.context.object
cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'; cam.data.ortho_scale=2.8; scene.camera=cam
for loc,energy in [((3,-3,4),800),((-3,1,3),600),((0,3,4),900)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    light=bpy.context.object; light.data.energy=energy; light.data.shape='DISK'; light.data.size=3
    light.rotation_euler=(-light.location).to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES'
scene.cycles.device='CPU'; scene.cycles.samples=16
scene.render.resolution_x=scene.render.resolution_y=384; scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'
scene.render.filepath=str(out/'runtime.png')
assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
data=(out/'runtime.png').read_bytes()
assert data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',data[16:24])==(384,384)
image=bpy.data.images.load(str(out/'runtime.png'),check_existing=False)
pixels=list(image.pixels)
alpha=pixels[3::4]
assert max(alpha)>.9 and min(alpha)<.1
assert max(pixels[0::4])>.02
for obj in bpy.context.selected_objects: obj.select_set(False)
o.select_set(True); bpy.context.view_layer.objects.active=o
assert bpy.ops.export_scene.gltf(filepath=str(out/'runtime.glb'),export_format='GLB',use_selection=True)=={'FINISHED'}
data=(out/'runtime.glb').read_bytes()
assert struct.unpack('<4sII',data[:12])==(b'glTF',2,len(data))
assert bpy.ops.wm.save_as_mainfile(filepath=str(out/'runtime.blend'))=={'FINISHED'}
(out/'result.json').write_text(json.dumps({'status':'passed','blender':bpy.app.version_string,'build_hash':bpy.app.build_hash.decode(),'checks':['CPU Cycles render','PNG size and visible alpha','GLB header','BLEND save']},indent=2))
print('SKELL_RUNTIME_PASS')
