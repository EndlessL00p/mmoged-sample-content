"""Render the delivered glTFs in Blender, using linked meshes for each building."""
import bpy
import sys
from mathutils import Vector
from math import pi
from pathlib import Path

src = Path(__file__).resolve().parent
palace = 'Palace' in sys.argv
style = 'DesertPalace' if palace else 'DesertWestern'
out = src/'Previews'/style
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 3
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
bpy.ops.object.light_add(type='SUN', rotation=(.98,-.69,.04))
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
for path in sorted((src.parents[1] / 'Kits'/style).glob('*.gltf')):
    bpy.ops.import_scene.gltf(filepath=str(path))
    obj, = bpy.context.selected_objects
    name = path.stem
    pieces[name] = obj.data
    if name=='Fountain':
        for slot in obj.material_slots:
            if slot.material.name.split('.')[0]=='Water':
                shader=next(n for n in slot.material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
                shader.inputs['Transmission Weight'].default_value=.58
                shader.inputs['IOR'].default_value=1.33
    centre = sum(map(Vector,obj.bound_box),Vector())/8
    size = max(obj.dimensions)*1.55
    flat = name in ('RoofDeck','Pool','Road','Paving','YardPaving')
    if not {'assemblies','district'}.intersection(sys.argv):
        render(name+'Front',centre,(0,0,1) if flat else (0,-1,0),size,360)
        render(name+'Angle',centre,(.65,-1,.77 if flat else .36),size,360)
    bpy.data.objects.remove(obj,do_unlink=True)


def place(name,x,y,z,turn=0):
    obj = bpy.data.objects.new(name,pieces[name])
    scene.collection.objects.link(obj)
    obj.location = x,y,z
    obj.rotation_euler.z = turn*pi/2
    return obj


if 'pieces' in sys.argv:
    sys.exit(0)
import random, math
random.seed(843)
palettes = [([.89,.52,.31],[.22,.13,.09]),([1,.88,.65],[.23,.14,.11])] if palace else [([.80,.33,.18],[.35,.23,.17]),([.96,.78,.55],[.2,.28,.29])]
tinted = {}
def clad(piece,x,y,z,side,palette):
    obj = place(piece,x,y,z,side)
    for slot in obj.material_slots:
        kind = slot.material.name.split('.')[0]
        if kind not in ('Plaster','Timber'):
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
            blend.inputs[2].default_value = (*palettes[palette][kind == 'Timber'],1)
            tree.links.new(source,blend.inputs[1])
            tree.links.new(blend.outputs[0],base)
            tinted[key] = mat
        slot.link = 'OBJECT'
        slot.material = tinted[key]

    return obj

def block(x,y,w,d,f,p,main=0,sign=False):
    for side in range(4):
        dx,dy=[(0,-1),(1,0),(0,1),(-1,0)][side]
        n,m=(w,d) if side%2==0 else (d,w)
        for i in range(n):
            along=4*i-2*n+2
            a,b=x+dx*2*m-dy*along,y+dy*2*m+dx*along
            for floor in range(f):
                part='WallWindow'
                if floor==0 and side==main:
                    if i==n//2 and n%2:
                        part='Door'
                    else:
                        part='Arcade' if palace else 'Porch'
                elif sign and side==main and floor==f-1 and i==n//2:
                    part='WallSign'
                elif (floor+i+side)%4==0:
                    part='WallPlain'
                if palace and floor==f-1 and f>1 and (i+side)%2==0:
                    part='Gallery'
                if not palace and side==main:
                    if floor==0 and part=='Porch' and (i==0 or x==19):
                        part='Exchange'
                    if floor==1 and y>0 and part!='WallSign' and (i==0 or sign):
                        part='Balcony'
                if palace and x==0 and part=='Door':
                    part='Portal'
                clad(part,a,b,3*floor,side,p)
            clad('RoofEdge',a,b,3*f,side,p)
        a,b=x+dx*2*m-dy*2*n,y+dy*2*m+dx*2*n
        for floor in range(f):
            clad('Corner',a,b,3*floor,side,p)
        clad('RoofCorner',a,b,3*f,side,p)
    for i in range(w):
        for j in range(d):
            clad('RoofDeck',x+4*i-2*w+2,y+4*j-2*d+2,3*f,0,p)

def slab(mat,x,y,h,w,d,t):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,h+t/2))
    obj=bpy.context.object
    obj.dimensions=(w,d,t)
    obj.data.materials.append(mat)
    return obj

def paint(name,c):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1)
    return m

sand=paint('Dune',(.65,.365,.164))
stone=paint('Limestone',(.94,.74,.46))
soil=paint('Soil',(.24,.108,.038))
slab(sand,0,0,-.28,600,600,.2)
# Layered distant sandstone ridges around the review sites.
for r in [68,104,152]:
    vertices=[]
    faces=[]
    for i in range(321):
        a=i*pi/160
        z=(.12+.072*math.sin(7*a+r)+.045*math.cos(18*a)+random.uniform(-.018,.018))*r
        for radius,height in [(r*.65,-1),(r*.94,z*.46),(r,z),(r*1.22,z*.87)]:
            vertices.append((radius*math.cos(a),radius*math.sin(a),height))
        if i:
            for j in range(3):
                k=i*4+j
                faces.append((k-4,k-3,k+1,k))
    mesh=bpy.data.meshes.new('Mesa')
    mesh.from_pydata(vertices,[],faces)
    mesh.materials.append(paint('Ochre'+str(r),(.64,.24+.0016*r,.09+.0016*r)))
    obj=bpy.data.objects.new('Mesa',mesh)
    scene.collection.objects.link(obj)

for n in ('Shrub01','Shrub02','Rock07'):
    bpy.ops.import_scene.gltf(filepath=str(src.parents[1]/'Nature'/n/(n+'.gltf')))
    obj,=bpy.context.selected_objects
    pieces[n]=obj.data
    bpy.data.objects.remove(obj,do_unlink=True)

def scatter(x,y,n,h,s):
    obj=place(n,x,y,h,random.random()*4)
    obj.scale=(s,)*3

for i in range(-6,7):
    for j in range(-6,7):
        place('YardPaving',8*i,8*j,-.04)

if palace:
    for side in [-1,1]:
        block(side*14,0,2,6,1,1,2+side)
        block(side*12,15,1,1,3,0)
        block(side*19,16,2,2,2,1)
    block(0,16,5,2,2,0)
    block(0,23,2,1,4,1)
    for x,y,h in [(0,23,12),(-12,15,9),(12,15,9),(-19,16,6),(19,16,6)]:
        place('Cupola',x,y,h).scale=(1.75,1.75,1.5) if x==0 else (1,1,1.37)
    for side in [-1,1]:
        for y in [-3,4,10]:
            place('Lantern',side*3.62,y,0).scale=(.75,)*3
        for y in [-8,0,8]:
            place('Cupola',side*14,y,3)
        place('Beacon',side*8,17,6)
    for i in range(-2,3):
        for j in range(-3,3):
            pool=i==0 and j in [-3,-2,-1,0,1]
            place('Pool' if pool else 'Paving',4*i,4*j+2,-.019 if pool else 0)
    for side in [-1,1]:
        slab(stone,side*2, -2,0,.22,20.34,.115)
        for j in [-8,0,8]:
            x=side*6.3
            slab(sand,x,j,0,2.75,5.8,.39)
            slab(stone,x,j,.39,2.9,5.91,.095)
            slab(soil,x,j,.485,2.56,5.56,.02)
            palm=clad('Palm',x,j,.5,random.random()*4,0)
            palm.scale=(1,1,random.uniform(.95,1.33))
            for edge in [-1,1]:
                for k in range(8):
                    bush=place('Oleander',x+edge*.94,j-2.23+k*.64,.50,k*.63)
                    bush.scale=(.85,.86,1.16+.28*math.sin(k))
            for k in range(32):
                scatter(x+random.uniform(-.95,.95),j+random.uniform(-2.3,2.3),'Shrub0'+str(k%2+1),.49,random.uniform(.85,1.36))
    for y in [-12,8]:
        slab(stone,0,y,0,4.1,.21,.115)
    for y in [-5,4]:
        clad('Fountain',0,y,-.019,0,1)
    camera=(( -3.34,-11.51,2.1),(.9,7,2.84),24)
else:
    for i in range(-5,6):
        place('Road',8*i,0,0)
    for side in [-1,1]:
        for i in range(-9,10):
            place('Paving',4*i,6*side,.008)
    for x,y,n,f,p,sign in [(-20,12,3,1,1,False),(-6,12,3,2,0,True),(7,12,3,1,1,False),(19,12,2,3,0,False),(29,12,2,1,1,False),(-17,-12,3,2,1,False),(13,-12,3,1,0,False),(25,-12,2,2,1,False)]:
        block(x,y,n,2,f,p,0 if y>0 else 2,sign)
        clad('WaterTower' if f==2 else 'Tank',x-2,y,3*f,0,p)
        clad('Relay' if x in [-6,7,25] else 'WindPump',x+1.5,y-2,3*f,0,p)
        if x in [-6,19,-17,29]:
            place('Beacon',x-2.9,y-2.96,3*f)
        if y>0 and n==3:
            for k in range(3):
                clad('Cargo',x-5.36+(k%2)*1.30,5.89,.01+.92*(k//2),0,p)
        for offset in [3.5] if y>0 else [-3.5,3.5]:
            clad('Rail',x+offset,4.63 if y>0 else -4.63,.01,0,p)
    for x in [-13,.48,13.9,24]:
        clad('SolarMast',x,5.17,.01,0,0)
    # Paired insulated power lines hung from the crossarms.
    for a,b in [((-8.9,9.04,10.36),(16.1,9.04,13.36)),((16.1,9.04,13.36),(26.1,9.04,7.36))]:
        for offset in [-.78,.78]:
            cable=bpy.data.curves.new('Feeder','CURVE')
            cable.dimensions='3D'
            cable.bevel_depth=.027
            path=cable.splines.new('POLY')
            path.points.add(24)
            for k,point in enumerate(path.points):
                t=k/24
                point.co=(*((Vector(a).lerp(Vector(b),t))+Vector((offset,0,-8*t*(1-t)))),1)
            cable.materials.append(soil)
            scene.collection.objects.link(bpy.data.objects.new('Feeder',cable))
    for i in range(95):
        x=random.uniform(-28,30)
        y=random.choice([-1,1])*random.uniform(3.5,4)
        scatter(x,y,'Rock07' if i%4 else 'Shrub02',0,random.uniform(.05,.29))
    camera=((-15.5,-7.6,3.8),(-3,9,2.98),29)

# Raised transit corridor behind the district. The lower deck clears roof equipment.
track_y=39 if palace else 31
height=16 if palace else 12.9
for i in range(-10,11):
    place('Guideway',8*i,track_y,height)
    if i%3==0:
        pier=clad('Pier',8*i,track_y,0,0,1)
        pier.scale.z=height/16
for i in range(3):
    place('Shuttle',(10 if palace else 11)+8*i,track_y,height+1.7)
mix.inputs[2].default_value=(.41,.74,1.17,1)
scene.view_settings.exposure=-.45
scene.view_settings.look='AgX - Medium High Contrast'
scene.cycles.samples=4 if 'draft' in sys.argv else 14
scene.render.resolution_x=800 if 'draft' in sys.argv else 1600
scene.render.resolution_y=scene.render.resolution_x*9//16
cam.data.type='PERSP'
cam.location,target,cam.data.lens=camera
cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath=str(out/'Street.png')
if 'draft' not in sys.argv:
    for img in bpy.data.images:
        if img.source=='FILE' and img.filepath:
            img.filepath=bpy.path.relpath(bpy.path.abspath(img.filepath),start=str(src))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(src/(style+'.blend')),relative_remap=False)
bpy.ops.render.render(write_still=True)
if 'draft' not in sys.argv:
    cam.data.type='ORTHO'
    render('Overview',(0,2,2),(.53,-1,.71),57 if palace else 78,1200)
