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
sky.color_ramp.elements[0].color = (.78,1.02,1.32,1)
sky.color_ramp.elements[1].color = (.18,.22,.26,1)
sky.color_ramp.elements.new(.59).color = (.54,.65,.71,1)
links.new(gradient.outputs[0],sky.inputs[0])
mix = nodes.new('ShaderNodeMixRGB')
links.new(nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0])
links.new(sky.outputs[0],mix.inputs[1])
mix.inputs[2].default_value = (.084,.113,.15,1)
links.new(mix.outputs[0],nodes['Background'].inputs[0])
bpy.ops.object.light_add(type='SUN', rotation=(.62,-.48,-.23))
bpy.context.object.data.energy = 5
bpy.context.object.data.angle = .12
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.type = 'ORTHO'


def render(name,target,view,size,width=800):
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


def tier(width,depth,levels,base,entrance=False):
    # Keep each setback on full deck modules.
    for side in range(4):
        for i in range(width if side%2 == 0 else depth):
            a,b = 2*width,2*depth
            x,y = [(4*i+2-a,-b),(a,4*i+2-b),(a-4*i-2,b),(-a,b-4*i-2)][side]
            for level in range(levels):
                name = 'WallWindow'
                if entrance and level == 0 and side == 0:
                    if i == width//2:
                        name = 'Door'
                    elif abs(i-width//2) == 1:
                        name = 'WallPlain'
                place(name,x,y,base+level*3,side)
            place('RoofEdge',x,y,base+levels*3,side)
        x,y = [(a,-b),(a,b),(-a,b),(-a,-b)][side]
        for level in range(levels):
            place('Corner',x,y,base+level*3,side)
        place('RoofCorner',x,y,base+levels*3,side)
    for x in range(2-a,a,4):
        for y in range(2-b,b,4):
            place('RoofDeck',x,y,base+levels*3)


bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.005))
ground = bpy.context.object
tier(5,3,3,0,True)
render('Office',(0,0,4.6),(.59,-1,.42),29,1500)
render('Entrance',(0,-6,1.77),(-.44,-1,.18),7.2,1100)
for obj in list(scene.objects):
    if obj.type == 'MESH' and obj != ground:
        bpy.data.objects.remove(obj,do_unlink=True)
tier(9,7,1,0,True)
tier(7,5,2,3)
tier(5,3,3,9)
render('Terraces',(0,0,8),(.52,-1,.32),50,1600)
