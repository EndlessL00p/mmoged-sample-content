"""Render the delivered glTFs in Blender, using linked meshes for each building."""
import bpy
import sys
from mathutils import Vector
from math import pi
from pathlib import Path

src = Path(__file__).resolve().parent
landscape = 'landscape' in sys.argv
out = (src.parent / 'Nature' if landscape else src) / 'Previews'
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
cam.data.clip_end = 1000


def render(name,target,view,size,width=800):
    cam.location = Vector(target)+Vector(view).normalized()*170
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
    flat = name in ('RoofDeck','Grass','Road','Paving','YardPaving')
    if not {'assemblies','district'}.intersection(sys.argv):
        render(name+'Front',centre,(0,0,1) if flat else (0,-1,0),size)
        render(name+'Angle',centre,(.65,-1,.77 if flat else .36),size)
    bpy.data.objects.remove(obj,do_unlink=True)


def place(name,x,y,z,turn=0):
    obj = bpy.data.objects.new(name,pieces[name])
    scene.collection.objects.link(obj)
    obj.location = x,y,z
    obj.rotation_euler.z = turn*pi/2
    return obj


if 'pieces' in sys.argv:
    sys.exit(0)

# A building is a stack of rectangular footprints. Sizes count modules,
# offsets are in metres. All setbacks leave room for the parapet below.
styles = {
    'Tower': [(7,5,2,0,0),(5,3,9,0,0),(3,1,2,0,0)],
    'Office': [(9,5,3,0,0),(6,3,3,-2,0)],
    'Flats': [(7,5,4,0,0),(4,3,1,2,0)],
    'House': [(5,4,1,0,0),(2,2,1,-2,0)],
}
palettes = {
    'White': ((.90,.90,.88),(.55,.57,.60)),
    'Graphite': ((.18,.21,.25),(.66,.72,.78)),
    'Sand': ((.84,.72,.54),(.45,.34,.25)),
    'Sage': ((.54,.68,.59),(.25,.36,.34)),
    'Rust': ((.70,.32,.19),(.28,.23,.21)),
}
tinted = {}


def clad(piece,x,y,z,side,palette):
    obj = place(piece,x,y,z,side)
    for slot in obj.material_slots:
        kind = slot.material.name.split('.')[0]
        if kind not in ('Panel','Trim'):
            continue
        key = kind,palette
        if key not in tinted:
            mat = slot.material.copy()
            tree = mat.node_tree
            base = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']
            source = base.links[0].from_socket
            blend = tree.nodes.new('ShaderNodeMixRGB')
            blend.blend_type = 'MULTIPLY'
            blend.inputs[0].default_value = 1
            blend.inputs[2].default_value = (*palettes[palette][kind == 'Trim'],1)
            tree.links.new(source,blend.inputs[1])
            tree.links.new(blend.outputs[0],base)
            tinted[key] = mat
        slot.link = 'OBJECT'
        slot.material = tinted[key]


def bay(style,floor,side,i,count):
    if floor == 0:
        if side == 0 and i == count//2:
            return 'Door','White'
        if side == 2 and i == 0:
            return 'Garage','Graphite'
        if style == 'House':
            return ('Garage' if side == 0 and i == count-1 else 'WallWindowWide'),'Sand'
        if style == 'Flats':
            return ('WallWindowTall' if i%2 else 'WallSeam'),'Sage'
        return ('ShopfrontRecessed' if i%2 else 'Shopfront'),'Graphite'
    if style == 'Tower':
        if floor == 12:
            return ('Louvre' if i%2 else 'WallSeam'),'Graphite'
        if i in (0,count-1):
            return 'CurtainWall','White'
        return ('CurtainWallSpandrel' if floor in (1,6,10) else 'CurtainWall'),'Graphite'
    if style == 'Office':
        if i == count-2 and side%2 == 0:
            return 'WallWindowTall','Graphite'
        return ('CurtainWallSpandrel' if floor in (1,4) else 'WallWindowWide'),'White'
    if style == 'Flats':
        if i == count//2:
            return 'WallWindowTall','Rust'
        if (i+floor)%3:
            return 'Balcony','White'
        return 'WallWindow','Sage'
    return ('CurtainWall' if side == 0 else 'WallWindowWide'),'White'


def building(style,cx=0,cy=0):
    floor = 0
    for width,depth,levels,dx,dy in styles[style]:
        a,b = width*2,depth*2
        ox,oy = cx+dx,cy+dy
        roof = (floor+levels)*3
        for side in range(4):
            count = width if side%2 == 0 else depth
            for i in range(count):
                x,y = [(4*i+2-a,-b),(a,4*i+2-b),(a-4*i-2,b),(-a,b-4*i-2)][side]
                for level in range(floor,floor+levels):
                    piece,palette = bay(style,level,side,i,count)
                    clad(piece,ox+x,oy+y,level*3,side,palette)
                place('RoofEdge',ox+x,oy+y,roof,side)
            x,y = [(a,-b),(a,b),(-a,b),(-a,-b)][side]
            for level in range(floor,floor+levels):
                place('Corner',ox+x,oy+y,level*3,side)
            place('RoofCorner',ox+x,oy+y,roof,side)
        for x in range(2-a,a,4):
            for y in range(2-b,b,4):
                place('RoofDeck',ox+x,oy+y,roof)
        floor += levels
        if floor == 1 and style == 'House':
            for x in (4,7.1):
                place('SolarPanel',ox+x,oy,roof)
        if floor in (3,4) and style in ('Office','Flats'):
            for x in range(-a+2,a-1,4):
                place('Planter',ox+x,oy-b+1.5,roof)
    fixtures = {
        'House': [('Skylight',0,0)],
        'Flats': [('WaterTank',4,2),('Vent',1,2),('SolarPanel',-4,-2),('SolarPanel',0,-2)],
        'Office': [('AirHandler',-7,3),('AirHandler',-3,3),('Skylight',3,0),('Skylight',7,0)],
        'Tower': [('Antenna',0,0),('Vent',-4,0),('Vent',4,0)],
    }
    for name,x,y in fixtures[style]:
        place(name,ox+x,oy+y,roof)


def clear():
    for obj in list(scene.objects):
        if obj.type == 'MESH' and obj != ground:
            bpy.data.objects.remove(obj,do_unlink=True)


bpy.ops.mesh.primitive_plane_add(size=900,location=(0,0,-.01))
ground = bpy.context.object
for style,height,size in [] if 'district' in sys.argv else [('Office',9,49),('Flats',8,41),('Tower',19,66),('House',3,30)]:
    building(style)
    render(style,(0,0,height),(.58,-1,.39),size,1400)
    if style == 'House':
        render('Entrance',(0,-8,1.6),(-.44,-1,.18),7.2,1000)
    clear()

for style,x,y in [('Tower',-48,10),('Office',-11,10),('Flats',26,10),('House',54,8)]:
    building(style,x,y)
for x in range(-68,69,8):
    place('Road',x,-8,0)
    place('Grass',x,-16,0)
    for dx in (-2,2):
        place('Paving',x+dx,-2,0)
    if x%16 == 4:
        place('Lamp',x,-3.45,0)
        place('Bench',x+2,-2.7,0)
        place('Planter',x-2,-2.7,0)
    else:
        place('Bollard',x,-3.6,0)
if 'district' not in sys.argv:
    render('Street',(0,0,10),(.48,-1,.48),150,1900)

# Second row, offset to leave a courtyard and a clear view of both crowns.
building('Tower',-20,42)
building('Flats',14,42)
for x in range(-68,69,8):
    place('YardPaving',x,24,0)
    place('YardPaving',x,-24,0)
    for dx in (-2,2):
        place('Bench' if dx == 2 else 'Planter',x+dx,-15,0,2)
if landscape:
    sys.path.insert(0,str(src.parent / 'Nature'))
    sys.dont_write_bytecode = True
    from Landscape import plant
    scene.cycles.transparent_max_bounces = 32
    for path in sorted((src.parents[1]/'Nature').glob('*/*.gltf')):
        bpy.ops.import_scene.gltf(filepath=str(path))
        obj, = bpy.context.selected_objects
        pieces[path.stem] = obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
    plant(place)

cam.data.type = 'PERSP'
cam.data.lens = 34
mix.inputs[2].default_value = (.56,.73,.91,1)
cam.location = (44,-56,18)
cam.rotation_euler = (Vector((-11,6,15))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x = 1800
scene.render.resolution_y = 1050
scene.render.filepath = str(out / 'District.png')
bpy.ops.render.render(write_still=True)

if landscape:
    cam.location = (42,-68,36)
    cam.rotation_euler = (Vector((-8,0,7))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens = 35
    scene.render.filepath = str(out / 'Park.png')
    bpy.ops.render.render(write_still=True)
    cam.location = (16,-10,4.2)
    cam.rotation_euler = (Vector((-13,-6,4.1))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens = 30
    scene.render.filepath = str(out / 'Promenade.png')
    bpy.ops.render.render(write_still=True)
    clear()
    cam.data.type = 'ORTHO'
    for name in sorted(p.stem for p in (src.parents[1]/'Nature').glob('*/*.gltf')):
        obj = place(name,0,0,0)
        centre = sum(map(Vector,obj.bound_box),Vector())/8
        render(name,centre,(.45,-1,.27),max(obj.dimensions)*1.58,640)
        clear()
