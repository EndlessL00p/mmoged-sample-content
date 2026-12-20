"""Render the delivered glTFs in Blender, using linked meshes for each building."""
import bpy
from mathutils import Vector
from math import pi, sin
from pathlib import Path

src = Path(__file__).resolve().parent
out = src / 'Previews'
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 8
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
mix.inputs[2].default_value = (.65,.81,1.05,1)
links.new(mix.outputs[0],nodes['Background'].inputs[0])
bpy.ops.object.light_add(type='SUN', rotation=(.87,-.57,-.28))
bpy.context.object.data.energy = 6
bpy.context.object.data.angle = .12
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.type = 'ORTHO'
cam.data.clip_end = 1000


root = src.parents[1]
pieces = {}
scene.cycles.transparent_max_bounces = 22
for path in sorted((root/'Kits/ArcCity').glob('*.gltf')) + [
        root/'Kits/CleanCity'/f'{n}.gltf' for n in ('Paving','Grass','SolarPanel','Planter','Bench','Road')] + [
        root/'Nature'/n/f'{n}.gltf' for n in ('IslandTree01','IslandTree02','Shrub02','Rock09')]:
    bpy.ops.import_scene.gltf(filepath=str(path))
    obj, = bpy.context.selected_objects
    pieces[path.stem] = obj.data
    bpy.data.objects.remove(obj,do_unlink=True)


def put(name,x,y,z=0,scale=1,angle=0):
    obj = bpy.data.objects.new(name,pieces[name])
    scene.collection.objects.link(obj)
    obj.location = (x,y,z)
    obj.rotation_euler.z = angle
    obj.scale = (scale,)*3 if isinstance(scale,float) or isinstance(scale,int) else scale


def garden(x,y,z):
    put('Planter',x,y,z)
    for j in range(-3,4):
        put('Shrub02',x+j*.25,y,z+.8,.62+.15*(j%3),j*1.73)


def shot(name,eye,target,lens,w,h):
    cam.data.type = 'PERSP'
    cam.location = eye
    cam.rotation_euler = (Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens = lens
    scene.render.resolution_x,scene.render.resolution_y = w,h
    scene.render.filepath = str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)


def grounds():
    bpy.ops.mesh.primitive_plane_add(size=1200,location=(0,0,-.04))
    for x in range(-60,65,8):
        for y in range(-44,77,8):
            put('Grass',x,y,-.025)
    for i in range(24):
        put('IslandTree01',-56+i*5,24+i%4*3,0,1+(i%5)*.15,i*1.81)
    for sign in (-1,1):
        for i in range(9):
            put('IslandTree02',sign*(19+i%3*3),-24+6*i,0,1+.08*(i%3),i*1.09)


def house(upper=False):
    base = 3 if upper else 0
    put('Living',-8,-2.7)
    put('Lobby',-2,-5)
    put('Cascade',4,1,base)
    put('Deck',4,-5)
    put('Deck',-2,-7.46,0,(.5,.23,.92))
    put('Deck',-2,-7.22,.22,(.5,.11,.80))
    put('Deck',10,-5,0,(.5,1,1))
    put('Pergola',10,-5,base+.24)
    put('Bench',7,-4,base+.24)
    put('Bench',5,-5,base+.24,1,pi/2)
    if upper:
        put('Living',0,1)
        put('Living',8,1)
        put('Deck',4,-5,3)
        put('Deck',10,-5,3,(.5,1,1))
        put('Pergola',10,-5,.24,(1,1,.92))
        put('Terrace',4,-5,3.24)
        put('Loft',-8,5.3)
    for x in (-8,8.8):
        z = 3 if x < 0 else base+3
        put('Terrace',x,-.05,z,(.68,1,1))
        for dx in (-1.1,1.1):
            garden(x+dx,.2,z+.14)
    for y in (-.37,2.24):
        put('SolarPanel',-.72,y,base+6)
    for y in (-10,-14,-18,-22):
        put('Paving',-2,y)
    for n in range(75):
        x = -15+n*.41
        if -4.4<x<.35:
            continue
        y = -8.3+sin(n*.45)*.55
        put('Shrub02',x,y,0,.54+.24*sin(n*.87),n*.56)
        if n%8 == 0:
            put('Rock09',x,y-.55,0,.93,n)


def tower():
    # A split podium, vertical residential wings, recessed gardens and crown.
    for x in (-8,8):
        put('Gallery',x,0)
    for i in range(7):
        put('Wave' if i%2==0 else 'Gallery',0,0,9+i*9,1,pi if i%4==2 else 0)
    for sign,levels in [(-1,4),(1,3)]:
        for j in range(levels):
            put('Spire',sign*12,1,9+j*15)
        for x in (-14,-6,2,10):
            put('Paving',x,sign*8,0)
            put('Paving',x+4,sign*8,0)
        for x in (-14,-10):
            garden(-sign*x,0,9+levels*15)
    for i in (1,3,5):
        z = 9+i*9
        for side in (-1,1):
            for x in (-4,4):
                put('Terrace',x,side*8,z)
                for dx in (-2,0,2):
                    garden(x+dx,side*8.9,z+.14)
    put('Crown',0,0,72)
    for x in (-6.4,-3.45):
        put('SolarPanel',x,0,81)
    put('Lobby',0,-8,0)
    for x in range(-18,19,4):
        for y in (-12,-16):
            put('Paving',x,y)
        if x%8 == 2:
            garden(x,-13,0)
    for x in range(-44,49,8):
        put('Road',x,-22,0)


def reset():
    for obj in list(scene.objects):
        if obj.type == 'MESH':
            bpy.data.objects.remove(obj,do_unlink=True)
    grounds()


if __name__ == '__main__':
    reset()
    house()
    shot('House',(12,-38,9),(0,-1,2.5),48,1512,900)
    reset()
    house(upper=True)
    shot('Duplex',(-16,-38,12),(0,-1,3.7),48,1512,900)
    reset()
    tower()
    # Low-rise context gives the tower a human scale.
    for x in (-44,44):
        for y in (-8,12,32):
            put('Gallery',x,y)
            put('Cascade',x,y,9)
    for x in range(-72,89,16):
        for i in range(2+abs(x//16)%3):
            put('Gallery',x,65,i*9)
        put('Cascade',x,65,(i+1)*9)
    shot('Tower',(59,-115,53),(0,0,39),46,1100,1500)
    shot('Skyline',(-26,-67,6),(0,0,35),32,1160,1624)
