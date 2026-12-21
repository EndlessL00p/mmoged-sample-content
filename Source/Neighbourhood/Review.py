"""Reimport the kit and assemble its five building recipes in a fresh scene."""
from pathlib import Path
import json
import bpy
import sys
from mathutils import Vector

src = Path(__file__).resolve().parent
root = src.parents[1]
kit = root/'Kits/ArcCity'
recipes = json.loads((kit/'Assemblies.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 4
scene.cycles.use_denoising = True
scene.world = bpy.data.worlds.new('Review')
scene.world.color = (.64,.73,.82)
models = {}


def place(file,pos,scale=(1,1,1),angle=0):
    if file not in models:
        bpy.ops.import_scene.gltf(filepath=str(root/file))
        obj, = bpy.context.selected_objects
        models[file] = obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
    obj = bpy.data.objects.new(Path(file).stem,models[file])
    scene.collection.objects.link(obj)
    obj.location = pos
    obj.scale = scale
    obj.rotation_euler.z = angle


for name in recipes['Parts']:
    place('Kits/ArcCity/'+name+'.gltf',(0,0,0))
for obj in list(scene.objects):
    bpy.data.objects.remove(obj,do_unlink=True)
for name,u in [('GardenHouse',-75),('Mews',-40),('Courtyard',0),('ParkResidence',40),('Exchange',80)]:
    for part in recipes['Buildings'][name]:
        x,y,z = part['Position']
        sx,sy,sz = part['Scale']
        place(part['File'],(x+u,-z,y),(sx,sz,sy),part['Yaw'])
for x in range(-86,97,13):
    for obj,dx in [('GardenTrough',-3),('FlowerCluster',-3),('Bicycle',.6),('BannerLamp',2.7),('CafeSet',5.4)]:
        place(f'Kits/ArcCity/{obj}.gltf',(x+dx,-18,.38 if obj=='FlowerCluster' else 0))
bpy.ops.mesh.primitive_plane_add(size=800,location=(0,0,-.03))
bpy.ops.object.light_add(type='SUN',rotation=(.67,-.41,-.4))
bpy.context.object.data.energy = 3.5
bpy.ops.object.camera_add(location=(67,-258,104))
cam = scene.camera = bpy.context.object
cam.rotation_euler = (Vector((3,0,33))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 204
cam.data.clip_end = 800
scene.render.resolution_percentage = 100
scene.render.resolution_x = 2000
scene.render.resolution_y = 1120
scene.render.filepath = str(src/'Previews/Kit.png')
bpy.ops.render.render(write_still=True)
