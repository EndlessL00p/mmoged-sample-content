"""Render the delivered glTFs in Blender, using linked meshes for the office."""
import bpy
from mathutils import Vector
from math import pi
from pathlib import Path

src = Path(__file__).resolve().parent
out = src / 'Previews'
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 6
scene.cycles.use_denoising = True
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new('Sky')
scene.world.use_nodes = True
nodes = scene.world.node_tree.nodes
links = scene.world.node_tree.links
coords = nodes.new('ShaderNodeTexCoord')
split = nodes.new('ShaderNodeSeparateXYZ')
links.new(coords.outputs['Normal'],split.inputs[0])
gradient = nodes.new('ShaderNodeMapRange')
gradient.inputs[1].default_value = -.65
gradient.inputs[2].default_value = .35
links.new(split.outputs['Z'],gradient.inputs[0])
sky = nodes.new('ShaderNodeValToRGB')
sky.color_ramp.elements[0].color = (1.35,1.7,2.1,1)
sky.color_ramp.elements[1].color = (.18,.22,.26,1)
sky.color_ramp.elements.new(.59).color = (.86,1.03,1.12,1)
links.new(gradient.outputs[0],sky.inputs[0])
mix = nodes.new('ShaderNodeMixRGB')
links.new(nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0])
links.new(sky.outputs[0],mix.inputs[1])
mix.inputs[2].default_value = (.084,.113,.15,1)
links.new(mix.outputs[0],nodes['Background'].inputs[0])
bpy.ops.object.light_add(type='SUN', rotation=(.62,-.48,-.23))
bpy.context.object.data.energy = 3
bpy.context.object.data.angle = .12
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.type = 'ORTHO'


def render(name,target,view,size,width=480):
    cam.location = Vector(target)+Vector(view).normalized()*45
    cam.rotation_euler = (-Vector(view)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = size
    scene.render.resolution_x = width
    scene.render.resolution_y = int(width*.8)
    scene.render.filepath = str(out / (name+'.png'))
    bpy.ops.render.render(write_still=True)


pieces = {}
for path in sorted((src.parents[1] / 'Kits/CleanCity').glob('*.gltf')):
    bpy.ops.import_scene.gltf(filepath=str(path))
    obj, = bpy.context.selected_objects
    name = path.stem
    pieces[name] = obj.data
    centre = sum(map(Vector,obj.bound_box),Vector())/8
    size = max(obj.dimensions)*1.55
    flat = name == 'RoofDeck'
    render(name+'Front',centre,(0,0,1) if flat else (0,-1,0),size)
    render(name+'Angle',centre,(.65,-1,.77 if flat else .36),size)
    bpy.data.objects.remove(obj,do_unlink=True)


def place(name,x,y,z,turn=0):
    obj = bpy.data.objects.new(name,pieces[name])
    scene.collection.objects.link(obj)
    obj.location = x,y,z
    obj.rotation_euler.z = turn*pi/2


for side in range(4):
    for i in range(5 if side%2 == 0 else 3):
        x,y = [(4*i-8,-6),(10,4*i-4),(8-4*i,6),(-10,4-4*i)][side]
        for level in range(3):
            name = 'WallWindow'
            if level == 0 and side == 0:
                name = ['WallWindow','WallPlain','Door','WallPlain','WallWindow'][i]
            place(name,x,y,level*3,side)
        place('RoofEdge',x,y,9,side)
    x,y = [(10,-6),(10,6),(-10,6),(-10,-6)][side]
    for level in range(3):
        place('Corner',x,y,level*3,side)
    place('RoofCorner',x,y,9,side)
for x in range(-8,9,4):
    for y in range(-4,5,4):
        place('RoofDeck',x,y,9)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.005))
render('Office',(0,0,4.6),(.59,-1,.42),29,1100)
