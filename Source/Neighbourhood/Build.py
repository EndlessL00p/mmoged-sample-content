"""Build the ArcCity garden district in Blender 5.3."""
from pathlib import Path
from math import pi,cos,sin
from random import Random
from mathutils import Vector
import bpy
import sys
import json

src = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(src.parent/'ArcCityV2'))
import Preview as arc

scene = arc.scene
v1 = arc.v1
box,slab,rod,put,mesh,finish = arc.box,arc.slab,arc.rod,arc.put,arc.mesh,arc.finish
oak,wood,stone,white,black,brass,light = arc.oak,arc.wood,arc.stone,arc.shell,arc.frame,arc.gold,arc.lamp
random = Random(418)
sky = finish('Lagoon',(.035,.36,.41),.19,.26)
teal = finish('Transit teal',(.019,.173,.192),.34,.29)
clay = finish('Terracotta',(.68,.20,.07))
asphalt = finish('Roadway',(.095,.115,.13))
path = finish('Sand pavers',(.67,.59,.48))
leaves = arc.foliage+[finish('Sage',(.26,.39,.20)),finish('Emerald',(.043,.26,.116))]
blooms = [finish('Lavender',(.54,.31,.66)),finish('Buttercup',(.96,.59,.074)),finish('Coral',(.89,.17,.086))]
for name in ('Shrub01','IslandTree03','Rock07'):
    bpy.ops.import_scene.gltf(filepath=str(v1.root/'Nature'/name/(name+'.gltf')))
    obj, = bpy.context.selected_objects
    v1.pieces[name] = obj.data
    bpy.data.objects.remove(obj,do_unlink=True)


def cylinder(mat,x,y,z,r,h,n=16):
    rod(mat,(x,y,z),(x,y,z+h),r,n)


def plant(x,y,z,h,potted=False):
    if potted:
        cylinder(clay,x,y,z,h*.175,h*.31)
        z += h*.31
    for j in range(14):
        a = j*2.4
        r = h*random.uniform(.17,.4)
        tip = Vector((x+cos(a)*r,y+sin(a)*r,z+h*random.uniform(.38,1)))
        base = Vector((x,y,z))
        mid = (tip+base)*.5+Vector((0,0,h*.18))
        side = Vector((-sin(a),cos(a),0))*h*.077
        mesh(random.choice(leaves),[base,mid+side,tip,mid-side,mid+Vector((0,0,.05*h))],
             [(0,1,4),(1,2,4),(2,3,4),(3,0,4)])


def flowers(x,y,z,w,depth):
    colour = random.choice(blooms)
    for j in range(int(w*3)):
        u = x-w/2+(j+.5)/3
        v = y+random.uniform(-.33,.33)*depth
        plant(u,v,z,random.uniform(.36,.82))
        if j%4==0:
            put('Shrub01',u,v,z,.94,j)
        for k in range(3):
            a,b = u+random.uniform(-.12,.12),v+random.uniform(-.12,.12)
            h = random.uniform(.35,.68)
            cylinder(leaves[2],a,b,z,.009,h,4)
            for m in range(5):
                angle = m*2*pi/5
                tip = (a+.066*cos(angle),b+.066*sin(angle),z+h+.056)
                rod(colour,(a,b,z+h),tip,.023,4)
            cylinder(blooms[1],a,b,z+h+.02,.021,.026,6)


def bed(x,y,z,w,trees=False):
    slab(stone,x,y,z,w,.88,.38,.17)
    slab(leaves[2],x,y,z+.38,w-.09,.77,.08,.14)
    flowers(x,y,z+.45,w,.76)
    if trees:
        for i in range(int(w/5)):
            put('IslandTree02',x-w/2+2.5+5*i,y,z+.42,.33,i)


def couch(x,y,z):
    mat = random.choice(arc.seats)
    slab(wood,x,y,z,2.01,.83,.17,.1)
    slab(mat,x,y+.33,z+.16,2.02,.21,.69,.095)
    for s in (-1,1):
        slab(mat,x+s*.458,y-.06,z+.18,.897,.69,.27,.1)
        slab(mat,x+s*.965,y,z+.17,.16,.81,.44,.07)
        box(random.choice(arc.seats),x+s*.69,y+.095,z+.45,.34,.19,.32,s*.22)


original_room = arc.room
def room(x,y,z,w,h=3,door=False):
    sofas_before = len(arc.batches.get(wood,([],[]))[0])
    original_room(x,y,z,w,h,door)
    table = any(abs(p[2]-z-.44)<.001 for p in arc.batches[wood][0][sofas_before:])
    # Warm task light, layered rug, indoor planting and a walnut credenza.
    slab(random.choice(arc.seats),x,y+1.85,z+.095,w*.75,2.32,.014,.17)
    for i in range(4):
        box(arc.linen,x,y+.79+i*.065,z+.11,w*.7,.019,.008)
    plant(x+w*.374,y+.73,z+.11,random.uniform(.68,1.16),True)
    cylinder(brass,x-w*.36,y+2.12,z+.11,.026,1.41)
    cylinder(light,x-w*.36,y+2.12,z+1.41,.175,.23)
    box(wood,x,y+3.02,z+.115,w*.78,.47,.58)
    for i in range(4):
        box(oak,x+w*(i-1.5)*.19,y+2.772,z+.18,w*.18,.035,.47)
    for j in range(6):
        box(random.choice(arc.seats),x-.84+j*.078,y+2.98,z+.7,.07,.18,.19+.1*random.random())
    cylinder(teal,x+.53,y+2.95,z+.7,.093,.27)
    for i in range(5):
        box(white,x-w*.4+i*.175,y+3.19,z+h*.58,.028,.07,.42+i*.07)
    if z<1 and h<4 and table:
        for j,material in enumerate((teal,arc.linen,clay)):
            box(material,x-.27,y+1.31,z+.445+.029*j,.34,.22,.027,.08*j)
        cylinder(white,x+.3,y+1.29,z+.445,.087,.12)
        cylinder(wood,x+.3,y+1.29,z+.565,.074,.005)
        if int(x+z)%3:
            box(wood,x-.99,y+3.31,z+1.02,.81,.055,1.18)
            box(arc.linen,x-.99,y+3.27,z+1.06,.73,.04,1.10)
            rod(clay,(x-1,y+3.24,z+1.76),(x-1,y+3.215,z+1.76),.235,32)
            box(teal,x-1,y+3.2,z+1.21,.56,.024,.22)
    if z<7:
        box(light,x,y+3.03,z+h-.24,w*.84,.08,.05)
        for i in range(7):
            box(wood,x-w*.45+i*.062,y+3.24,z+.78,.034,.1,h-1.12)


def label(text,x,y,z,size,mat=light):
    data = bpy.data.curves.new(text,'FONT')
    data.body = text
    data.align_x = 'CENTER'
    data.align_y = 'CENTER'
    data.size = size
    data.extrude = .012
    data.materials.append(mat)
    obj = bpy.data.objects.new(text,data)
    scene.collection.objects.link(obj)
    obj.location = x,y,z
    obj.rotation_euler.x = pi/2


def cafe(x,y,colour):
    cylinder(black,x,y,.02,.05,2.48)
    cylinder(oak,x,y,.75,.68,.09)
    for j in range(4):
        a = j*pi/2
        u,v = x+cos(a)*.96,y+sin(a)*.96
        cylinder(black,u,v,0,.055,.43)
        cylinder(colour,u,v,.43,.3,.085)
        box(colour,u+cos(a)*.26,v+sin(a)*.26,.48,.08,.51,.42,a)
        cylinder(white,x+.41*cos(a),y+.41*sin(a),.84,.068,.124)
    for i in range(12):
        pts = [(x+1.71*cos(k*pi/6),y+1.71*sin(k*pi/6),2.36) for k in (i,i+1)]
        mesh(colour if i%2 else white,[(x,y,2.83),*pts]+[(u,v,z-.16) for u,v,z in pts],
             [(0,1,2),(1,3,4,2)])
    cylinder(brass,x,y,2.4,.05,.48)


def bike(x,y,colour,compact=False):
    for cx in (x-.56,x+.56):
        if compact:
            points,faces = [],[]
            for i in range(16):
                a = i*pi/8
                for j in range(4):
                    r = .335+.032*cos(j*pi/2)
                    points.append((cx+r*cos(a),y+.032*sin(j*pi/2),.36+r*sin(a)))
                    k,l = i*4+j,i*4+(j+1)%4
                    faces.append((k,l,(l+4)%64,(k+4)%64))
            mesh(black,points,faces)
            continue
        for i in range(20):
            points = [(cx+.335*cos(j*pi/10),y,.36+.335*sin(j*pi/10)) for j in (i,i+1)]
            rod(black,*points,.027,6)
            if i%2==0:
                rod(stone,(cx,y,.36),points[0],.008,4)
    a,b,c,d,e = [(x+u,y,z) for u,z in [(-.56,.36),(-.12,.32),(-.25,.89),(.39,.87),(.56,.36)]]
    for start,end in [(a,b),(a,c),(b,c),(b,d),(c,d),(d,e)]:
        rod(colour,start,end,.035,4 if compact else 8)
    box(black,x-.25,y,.9,.31,.16,.07)
    rod(black,d,(x+.36,y,1.09),.026,4 if compact else 8)
    box(black,x+.36,y,1.07,.055,.48,.045)


def streetlight(x,y):
    cylinder(black,x,y,0,.083,5.12)
    cylinder(brass,x,y,.07,.12,.43)
    box(black,x,y-.54,5.09,.24,1.41,.14)
    box(light,x,y-.84,5.04,.21,.76,.05)
    box(teal,x+.43,y,3.04,.74,.065,1.63)
    label('A',x+.43,y-.045,3.96,.56)
    label(f'{int((y+64)//44)+1:02d}',x+.43,y-.045,3.49,.21)


def avenue(y):
    box(asphalt,0,y,-.08,152,8,.08)
    for sign in (-1,1):
        box(stone,0,y+sign*6,-.08,152,4,.139)
        box(white,0,y+sign*3.8,.002,152,.09,.008)
        for i in range(-74,75,4):
            box(path,i,y+sign*6,.06,3.97,3.85,.014)
    for x in range(-70,71,5):
        if abs(x)>5:
            box(white,x,y,.002,2,.118,.009)
    for x in (-62,0,62):
        for j in range(10):
            box(white,x,y-3.42+j*.76,.004,3.3,.395,.012)
        for s in (-1,1):
            for t in (-1,1):
                cylinder(black,x+2*s,y+t*4.37,.068,.105,.79)
                cylinder(light,x+2*s,y+t*4.37,.86,.097,.07)
    for x in range(-70,73,16):
        streetlight(x,y+4.71)
        put('Bench',x+2.3,y+5,.08)
        bed(x-2.85,y+5,.08,3.65)


def square():
    slab(path,0,10,-.05,41,30,.11,3)
    slab(white,0,12,.06,11.5,17,.43,5.6)
    slab(sky,0,12,.49,10.66,16.23,.022,5.32)
    for i in range(13):
        a = i*2*pi/13
        h = .87+.27*sin(a*3)
        cylinder(sky,2*cos(a),12+2*sin(a),.5,.049,h)
    # A pair of crossed bronze ellipses above the water.
    for turn in (.27,2.37):
        for i in range(64):
            pts = [(2.36*cos(a)*cos(turn),12+2.36*cos(a)*sin(turn),3.79+3.45*sin(a))
                   for a in [i*pi/32,(i+1)*pi/32]]
            rod(brass,*pts,.164,12)
    for s in (-1,1):
        for i in range(3):
            x,y = s*10,4+i*7
            slab(white,x,y,.05,4.06,5.6,.48,1.83)
            slab(leaves[2],x,y,.53,3.62,5.2,.08,1.74)
            put('IslandTree01',x,y,.6,.78,i*2+s)
            flowers(x,y,.61,3.46,4.1)
            put('Bench',s*7.35,y,.06,1,-s*pi/2)
        for j in range(4):
            cafe(s*16.5,1+j*6,teal if s>0 else clay)
        for i in range(3):
            bike(s*7,-1+i*.81,(teal,clay,black)[i])
        bed(s*14,-3.13,.06,8.65)
        streetlight(s*4.65,1)
    label('A R C   /   G A R D E N S',0,3.48,.29,.35,black)


def produce(name,model):
    # Keep only the building and its private landscaping inside the instance.
    # District streets and pavements are continuous across plot boundaries.
    existing = set(scene.objects)
    model()
    if name=='Exchange':
        for item in set(scene.objects)-existing:
            if item.data == v1.pieces['IslandTree01'] and item.location.y < -10:
                item.location.x *= 1.25
                item.scale *= .69
        for x,title in [(-10.7,'M O S S   /   C A F E'),(10.7,'F O L I O   B O O K S')]:
            box(teal,x,-5.93,3.48,10.24,.12,.69)
            label(title,x,-6,3.82,.41)
        label('A R C   0 1',0,-9.39,4.59,.24,black)
    arc.flush()
    group = bpy.data.collections.new(name)
    for obj in set(scene.objects)-existing:
        if obj.data in (v1.pieces['Paving'],v1.pieces['Road']):
            bpy.data.objects.remove(obj,do_unlink=True)
        else:
            group.objects.link(obj)
            scene.collection.objects.unlink(obj)
    return group


def place(group,x,y,scale=1):
    obj = bpy.data.objects.new(group.name,None)
    obj.instance_type = 'COLLECTION'
    obj.instance_collection = group
    obj.location = (x,y,0)
    obj.scale = (1,1,scale)
    scene.collection.objects.link(obj)


def block(levels):
    arc.residence(levels)
    for side in (-1,1):
        for floor in range(levels-1):
            for y in (-3.3,1.75):
                x = 16.17*side
                z = floor*3+.67
                box(black,x,y,z,.105,4.3,1.92)
                box(teal,x+.059*side,y,z+.07,.04,4.16,1.78)
                for dy in (-1.08,0,1.08):
                    box(brass,x+.09*side,y+dy,z,.042,.069,1.92)
                box(white,x+.11*side,y,z-.04,.36,4.45,.1)


# Both the Blender scene and the exported district use this site plan.
sites = [('GardenHouse',x,-34+(i%2)*2) for i,x in enumerate((-56,-28,0,28,56))]
for x in (-43,43):
    sites.extend([('Mews' if x<0 else 'Courtyard',x,7),
                  ('Courtyard' if x<0 else 'ParkResidence',x,51)])
sites.append(('Exchange',0,54))
sites.extend(('ParkResidence' if x<0 else 'Mews',x,99) for x in (-60,-20,20,60))
avenues = (-56,-12,32,76)

if 'Kit' in sys.argv:
    sys.path.insert(0,str(src))
    import Export
    Export.build(sys.modules[__name__])
    plan = {'Buildings':[dict(Name=name,Position=[x,0,-y]) for name,x,y in sites],
            'Roads':[dict(Position=[0,0,-y],Size=[152,8]) for y in avenues]+
                    [dict(Position=[x,0,-10],Size=[8,164]) for x in (-80,80)]}
    (v1.root/'Kits/ArcCity/Neighbourhood.json').write_text(json.dumps(plan,indent=2)+'\n')
    sys.exit(0)

arc.room,arc.sofa,arc.bed = room,couch,bed
home = produce('Garden house',arc.house)
flats = produce('Courtyard residences',lambda:block(6))
low = produce('Mews',lambda:block(4))
high = produce('Park residences',lambda:block(9))
tower = produce('Exchange',arc.tower)
groups = dict(GardenHouse=home,Mews=low,Courtyard=flats,ParkResidence=high,Exchange=tower)
for name,x,y in sites:
    place(groups[name],x,y)
for y in avenues:
    avenue(y)
for x in (-80,80):
    box(asphalt,x,10,-.04,8,164,.043)
    for y in range(-72,93,5):
        if min(abs(y-j) for j in (-56,-12,32,76))>5:
            box(white,x,y,.005,.14,2,.01)
for x in range(-84,85,8):
    for y in range(-68,117,8):
        put('Grass',x,y,-.094)
bpy.ops.mesh.primitive_plane_add(size=1800,location=(0,0,-1.48))
slab(stone,0,24,-1.49,176,192,1.39,.7)
for s in (-1,1):
    for y in (-34,9,54,96):
        put('IslandTree03',s*70,y-1,-.09,.71,y)
        put('Rock07',s*68,y-1,-.12,1.04,y)
    for y in (-65,111):
        for x in range(4,80,8):
            put('IslandTree01',x*s,y,-.09,.72,x)
for i,x in enumerate((-56,-28,0,28,56)):
    y = -34+(i%2)*2
    box(path,x-2,(y-5.3-48)/2,-.095,3.48,y+42.72,.1)
    for s in (-1,1):
        put('IslandTree02',x+11*s,y-11,-.09,.59,i+s)
        put('IslandTree01',x+8*s,y+8,-.09,.92,i+s)
for x in (-43,43):
    box(stone,x,2,-.096,34,18,.112)
    for i in (-13,-5,5,13):
        put('Bench',x+i,-2,.02)
    box(stone,x,46,-.096,34,18,.112)
    for y in (7,51):
        for s in (-1,1):
            for j in (-5,4,14):
                put('IslandTree01',x+s*19,y+j,-.09,.8,s*j)
box(stone,0,48,-.096,34,18,.111)
for s in (-1,1):
    for j in range(3):
        bike(s*17,41+j*.82,(black,teal,clay)[j])
    for j in range(2):
        cafe(s*(9+4*j),44,teal)
    for y in range(-45,77,9):
        put('IslandTree01',s*70,y,-.09,1.05,y)
for x in range(-65,66,13):
    if x:
        put('IslandTree02',x,23,-.09,.78,x)
    put('IslandTree01',x,68,-.09,.92,x)
for x in (-60,-20,20,60):
    box(stone,x,94,-.096,34,18,.112)
square()
arc.flush()
scene.cycles.samples = 5
scene.cycles.transparent_max_bounces = 13
v1.out = src/'Previews'
views = {
    'Gardens':((26,-72,31),(0,14,10),39,1776,1100),
    'Neighbourhood':((106,-228,147),(0,19,15),38,2000,1510),
    'Square':((.4,-13,5.9),(0,12,4.1),28,1550,932),
    'Avenue':((-13,32,2.7),(-6,48,3.3),28,1550,932),
    'Living':((-36.49,-38.03,1.84),(-37.76,-35.99,1.38),21,1400,870),
    'Lane':((-6,-57,3.4),(-26,-36,2.5),37,1550,932),
}
for name,view in views.items():
    if 'All' in sys.argv or name in sys.argv:
        v1.shot(name,*view)


def save():
    # Keep bookmarked cameras with the scene. All textures already live in the repo.
    for name,(eye,target,lens,w,h) in views.items():
        data = bpy.data.cameras.new(name)
        data.lens = lens
        data.clip_end = 1100
        camera = bpy.data.objects.new(name,data)
        camera.location = eye
        camera.rotation_euler = (Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        scene.collection.objects.link(camera)
        camera['resolution'] = (w,h)
        if name=='Neighbourhood':
            scene.camera = camera
            scene.render.resolution_x,scene.render.resolution_y = w,h
    bpy.data.objects.remove(v1.cam,do_unlink=True)
    bpy.context.preferences.filepaths.save_version = 0
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective = 'CAMERA'
            area.spaces.active.overlay.show_overlays = False
    for image in bpy.data.images:
        if image.source=='FILE' and image.filepath:
            path = bpy.path.abspath(image.filepath)
            assert Path(path).is_file()
            if image.packed_file:
                image.unpack(method='REMOVE')
            image.filepath = bpy.path.relpath(path,start=str(src))
    scene.render.filepath = '//Previews/Neighbourhood.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(src/'ArcGardens.blend'),compress=True,relative_remap=False)


if 'Save' in sys.argv:
    save()
