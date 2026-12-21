"""Render matched ArcCity comparisons in Blender. Pass -- Before or -- After."""
from pathlib import Path
import sys
import importlib.util
from math import pi, sin, cos
from random import Random
import bpy
from mathutils import Vector

src = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('baseline',src.parent/'ArcCity/Preview.py')
v1 = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(v1)
v1.out = src/'Previews'
v1.out.mkdir(exist_ok=True)
put,scene = v1.put,v1.scene
before = 'Before' in sys.argv
version = 'Before' if before else 'After'
scene.cycles.samples = 7
scene.cycles.transparent_max_bounces = 18
scene.cycles.max_bounces = 5
scene.view_settings.look = 'AgX - Medium High Contrast'
v1.mix.inputs[2].default_value = (.72,1,1.34,1)
for obj in scene.objects:
    if obj.type == 'LIGHT':
        obj.data.color = (1,.87,.71)
        obj.data.angle = .16


def baseline_flats():
    for x in (-8,8):
        for z in (0,9):
            put('Gallery',x,0,z)
        for z in (3,9,15):
            put('Terrace',x,-8,z)
            for dx in (-2,0,2):
                v1.garden(x+dx,-8.9,z+.14)
    put('Lobby',0,-8)
    for x in range(-18,19,4):
        put('Paving',x,-12)


def context():
    for x in (-44,44):
        for y in (-8,12,32):
            put('Gallery',x,y)
            put('Cascade',x,y,9)
    for x in range(-72,89,16):
        for i in range(2+abs(x//16)%3):
            put('Gallery',x,65,i*9)
        put('Cascade',x,65,(i+1)*9)


def run():
    targets = {'House':(v1.house,((12,-38,9),(0,-1,2.5),48,1512,900)),
               'Residence':(baseline_flats,((25,-53,21),(0,-1,8),46,1520,1024)),
               'Tower':(v1.tower,((59,-115,53),(0,0,39),46,1100,1500))}
    for name,(original,view) in targets.items():
        if 'Only' in sys.argv and name not in sys.argv:
            continue
        v1.reset()
        if name == 'Tower':
            context()
        if before:
            original()
        else:
            build(name)
        v1.shot(name+version,*view)
        if not before:
            folder = src/'Scenes'
            folder.mkdir(exist_ok=True)
            bpy.context.preferences.filepaths.save_version = 0
            for area in bpy.context.screen.areas:
                if area.type == 'VIEW_3D':
                    area.spaces.active.region_3d.view_perspective = 'CAMERA'
                    area.spaces.active.overlay.show_overlays = False
            for image in bpy.data.images:
                if image.source == 'FILE' and image.filepath:
                    path = bpy.path.abspath(image.filepath)
                    assert Path(path).is_file()
                    if image.packed_file:
                        image.unpack(method='REMOVE')
                    image.filepath = bpy.path.relpath(path,start=str(folder))
            scene.render.filepath = '//../Previews/'+name+'After.png'
            bpy.ops.wm.save_as_mainfile(filepath=str(folder/(name+'.blend')),compress=True,relative_remap=False)
        if name == 'Tower':
            v1.shot('Street'+version,(-26,-67,6),(0,0,35),32,1160,1624)


def finish(name,colour,rough=.48,metal=0,glow=0,opacity=1):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colour,1)
    mat.use_nodes = True
    bs = mat.node_tree.nodes.get('Principled BSDF')
    for key,val in [('Base Color',(*colour,1)),('Roughness',rough),('Metallic',metal),
                    ('Alpha',opacity),('Emission Color',(*colour,1)),('Emission Strength',glow)]:
        bs.inputs[key].default_value = val
    return mat


shell = finish('Ivory ceramic',(.86,.836,.77),.29,.09)
stone = finish('Limestone',(.51,.48,.425))
dark = finish('Recess',(.049,.057,.063))
frame = finish('Blackened bronze',(.092,.073,.052),.26,.58)
gold = finish('Brass',(.53,.316,.139),.31,.54)
glass = finish('Vision glass',(.049,.136,.167),.12,.56,0,.45)
rail = finish('Balustrade',(.15,.29,.30),.16,.5,0,.23)
oak = finish('Honey oak',(.455,.228,.104),.46,0,.12)
wood = finish('Walnut',(.20,.094,.04))
linen = finish('Curtains',(.724,.629,.492),.76,0,.15)
lamp = finish('Warm light',(1,.60,.25),.4,0,5)
seats = [finish('Textile'+str(i),c,.8,0,.24) for i,c in enumerate(
    [(.81,.65,.42),(.45,.54,.48),(.74,.31,.14),(.77,.72,.63)])]
foliage = [finish('Leaf'+str(i),c,.8) for i,c in enumerate(
    [(.14,.24,.049),(.24,.36,.073),(.078,.167,.055),(.28,.34,.115)])]
walls = [finish('Room'+str(i),(.72,.51,.31),.67,0,k) for i,k in enumerate((.14,.32,.54,.95))]
batches = {}
rng = Random(18)


def mesh(mat,points,faces):
    vertices,polys = batches.setdefault(mat,([],[]))
    n = len(vertices)
    vertices.extend(points)
    polys.extend(tuple(n+i for i in f) for f in faces)


def flush():
    for mat,(vertices,faces) in batches.items():
        data = bpy.data.meshes.new(mat.name)
        data.from_pydata(vertices,[],faces)
        data.update()
        if data.validate():
            raise ValueError(mat.name)
        data.materials.append(mat)
        obj = bpy.data.objects.new(mat.name,data)
        scene.collection.objects.link(obj)
    batches.clear()


def prism(mat,plan,z,h):
    n = len(plan)
    pts = [(x,y,t) for t in (z,z+h) for x,y in plan]
    mesh(mat,pts,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[
        (i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])


def box(mat,x,y,z,w,d,h,angle=0):
    a,b = cos(angle),sin(angle)
    prism(mat,[(x+a*i-b*j,y+b*i+a*j) for i,j in
          [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]],z,h)


def slab(mat,x,y,z,w,d,h,r=.7):
    plan = []
    for j,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for i in range(9):
            a = (j+i/8)*pi/2
            plan.append((x+sx*(w/2-r)+r*cos(a),y+sy*(d/2-r)+r*sin(a)))
    prism(mat,plan,z,h)


def rod(mat,a,b,r,n=8):
    axis = (Vector(b)-Vector(a)).normalized()
    u = axis.orthogonal().normalized()*r
    v = axis.cross(u)
    points = [Vector(c)+u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for c in (a,b) for i in range(n)]
    mesh(mat,points,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+
         [tuple(reversed(range(n))),tuple(range(n,2*n))])


def sweep(path,front,back,thick,mat=shell):
    # Extrude a constant-width section normal to the roof centreline.
    pts,faces = [],[]
    for i,(x,z) in enumerate(path):
        a,b = path[max(0,i-1)],path[min(i+1,len(path)-1)]
        normal = Vector((a[1]-b[1],b[0]-a[0])).normalized()*thick/2
        pts.extend((x+normal.x*s,y,z+normal.y*s) for s,y in
                   [(1,front),(-1,front),(-1,back),(1,back)])
        if i:
            k = 4*i
            for j in range(4):
                l = (j+1)%4
                faces.append((k-4+j,k-4+l,k+l,k+j))
    mesh(mat,pts,faces+[(0,3,2,1),(k,k+1,k+2,k+3)])


def arc(x,z,r,a,b):
    return [(x+r*cos(i*pi/180),z+r*sin(i*pi/180)) for i in
            [a+(b-a)*j/16 for j in range(17)]]


def ramp(x,z,delta,span):
    return [(x+span*i/32,z+delta*(.5-.5*cos(pi*i/32))) for i in range(33)]


def arch(left,right,base,top,front,back,r,drop=0,centre=0,span=5,t=.38):
    path = [(left,base)]+arc(left+r,top-r,r,180,90)
    if drop:
        path += ramp(centre-span/2,top,-drop,span)
    path += arc(right-r,top-drop-r,r,90,0)+[(right,base)]
    sweep(path,front,back,t)
    sweep(path,front-.012,front,.024,stone)


def room(x,y,z,w,h=3,door=False):
    # Front is -Y. Doorways have overlapping sliding leaves and twin pulls.
    tint = rng.choice(walls)
    box(tint,x,y+3.4,z,w,.12,h)
    box(wood,x-w/2,y+1.75,z,.10,3.4,h)
    box(oak,x,y+1.75,z,w,3.5,.09)
    box(stone,x,y+1.75,z+h-.15,w,3.5,.15)
    box(glass,x,y,z+.08,w,.024,h-.2)
    for u in (-.5,0,.5):
        box(frame,x+w*u,y-.036,z,.066,.105,h)
    for v in (.065,h-.15):
        box(frame,x,y-.045,z+v,w,.12,.076)
    if door:
        for u in (-.115,.115):
            box(gold,x+u,y-.134,z+.78,.04,.074,.71)
    else:
        blind = rng.choice([.16,.31,.83,1.32])
        box(linen,x,y+.12,z+h-.16-blind,w-.1,.052,blind)
    for i in range(rng.randint(3,9)):
        box(linen,x-w*.48+.073*i,y+.24+i%2*.046,z+.13,.07,.084,h-.32)
    decor = rng.choice(seats)
    if int(x+z)%3:
        box(wood,x+.27,y+3.31,z+h*.44,1.12,.064,.83)
        box(decor,x+.27,y+3.26,z+h*.44+.065,.96,.05,.69)
    else:
        for j in range(5):
            box(wood,x,y+3.19,z+.28+j*.44,w*.77,.31,.055)
            for k in range(6):
                box(decor,x-.7+k*.13,y+3.13,z+.34+j*.44,.1,.22,.23+.05*(k%3))
    if rng.random()<.67:
        sofa(x+.15,y+2.38,z+.1)
        box(wood,x,y+1.32,z+.1,1.22,.58,.34)
    else:
        box(oak,x,y+2,z+.76,w*.57,.82,.1)
        for u in (-.65,.65):
            box(wood,x+u,y+2,z,.095,.48,.76)
            box(rng.choice(seats),x+u,y+1.36,z+.12,.46,.4,.52)
    box(lamp,x,y+1.6,z+h-.18,1.3,.19,.032)
    rod(frame,(x+.78,y+2.18,z+h-.17),(x+.78,y+2.18,z+2.05),.012)
    rod(lamp,(x+.78,y+2.18,z+1.89),(x+.78,y+2.18,z+2.06),.16,14)


def sofa(x,y,z):
    cloth = rng.choice(seats)
    box(wood,x,y,z,1.95,.75,.21)
    box(cloth,x,y,z+.21,1.95,.76,.26)
    box(cloth,x,y+.29,z+.46,1.95,.18,.34)
    for dx in (-.9,.9):
        box(cloth,x+dx,y,z+.36,.15,.77,.29)


def facade(left,right,y,z,h=3,doors=False):
    n = max(1,round((right-left)/4))
    w = (right-left)/n
    for i in range(n):
        room(left+w*(i+.5),y,z,w,h,doors or i%3==1)


def sides(a,y,back,z,h):
    for sign in (-1,1):
        box(dark,a*sign,(back+y)/2,z,.16,back-y,h)
        for i in range(int((back-y)/2)):
            box(glass,sign*(a+.1),y+1+i*2,z+.18,.04,1.91,h-.39)
            box(frame,sign*(a+.13),y+.06+i*2,z,.12,.08,h)
    box(stone,0,back,z,a*2,.16,h)


def balustrade(left,right,y,depth,z):
    for start,end in [((left,y+depth),(left,y)),((left,y),(right,y)),((right,y),(right,y+depth))]:
        dx,dy = end[0]-start[0],end[1]-start[1]
        n = max(1,round((abs(dx)+abs(dy))/1.55))
        for i in range(n):
            f = (i+.5)/n
            box(rail,start[0]+f*dx,start[1]+f*dy,z,max(.024,abs(dx)/n-.02),max(.024,abs(dy)/n-.02),1.02)
        for level,r in [(0,.045),(1.04,.021)]:
            rod(frame,(*start,z+level),(*end,z+level),r)


def bed(x,y,z,w,trees=False):
    box(stone,x,y,z,w,.79,.36)
    box(foliage[2],x,y,z+.36,w-.12,.69,.12)
    for i in range(int(w*3)):
        u = x-w/2+(i+.5)/3
        put('Shrub02',u,y,z+.45,rng.uniform(.49,.95),i*1.62)
        for j in range(8):
            start = (u,y+rng.uniform(-.27,.27),z+.46)
            end = (u+rng.uniform(-.22,.22),start[1]+rng.uniform(-.18,.18),z+rng.uniform(.58,.95))
            leaf = rng.choice(foliage)
            for k in range(3):
                u = start[0]+k*.07
                v = start[1]+.03*k
                mesh(leaf,[(u,v,start[2]),(end[0]-.035,v,end[2]-.08),
                           (end[0],end[1],end[2]),(end[0]+.035,v,end[2]-.08)],
                     [(0,1,2),(2,3,0)])
    if trees:
        for i in range(int(w/5)):
            put('IslandTree02',x-w/2+2.5+5*i,y,z+.45,.32,i*1.4)


def spiral(x,y,z):
    rod(frame,(x,y,0),(x,y,z+1.06),.085,16)
    prev = None
    for i in range(21):
        a = -pi/2+2*pi*i/20
        if i:
            prism(oak,[(x+r*cos(t),y+r*sin(t)) for r,t in
                       [(.08,a-.32),(1.14,a-.32),(1.14,a),(.08,a)]],i*z/20-.085,.085)
        p = (x+1.09*cos(a),y+1.09*sin(a),i*z/20)
        top = (p[0],p[1],p[2]+1)
        rod(frame,p,top,.02)
        if prev:
            rod(frame,prev,top,.036)
        prev = top


def house():
    # The left room stands ahead of the entrance. Its roof becomes a garden.
    slab(stone,-8,-2.55,.07,8,8.3,.29)
    arch(-11.81,-4.19,.26,3.43,-6.7,1.5,.89)
    facade(-11.56,-4.44,-6.19,.32,2.85,True)
    bed(-8,-4.1,3.64,5.3)
    bed(-8,-5.04,3.64,5.3)
    balustrade(-10.87,-5.13,-5.78,3.94,3.64)
    # One uninterrupted canopy crosses the entrance and folds down to the deck.
    arch(-5.55,10.14,.2,6.39,-3.95,4.5,1.05,3,2.3,5,.43)
    box(stone,2.15,.48,.04,15.6,7.83,.27)
    facade(-4.16,.16,-2.27,.3,3,True)
    facade(.16,9.74,-3.38,.3,2.86,True)
    box(wood,.12,-2.94,.3,.22,1.27,2.86)
    box(oak,-2,-2.96,3.13,4.17,1.95,.19)
    for i in range(12):
        box(wood,-4.04+i*.072,-2.39,.32,.039,.14,2.71)
    box(lamp,-3.41,-2.49,1.53,.055,.05,.72)
    # The clerestory follows the sloped roof, including the tapered last bay.
    box(shell,-2.54,.1,3.16,5.63,8,.19)
    facade(-5.14,-.29,-3.49,3.35,2.78,True)
    for i in range(32):
        u = -.29+(i+.5)*5/32
        h = 2.86-1.5*(1-cos(pi*(i+.5)/32))
        if h>.02:
            box(glass,u,-3.48,3.29,.157,.03,h)
            box(wood,u,-1.66,3.27,.157,.08,h)
            if i%10==0:
                box(frame,u,-3.53,3.29,.069,.105,h)
    for x in (-3.13,-.98):
        put('SolarPanel',x,.25,6.62,.73)
    bed(7.13,-2.43,3.62,3.67)
    balustrade(5.1,9.05,-3.32,3.84,3.61)
    for i in range(28):
        box(oak,5.07,-3.95-i*.136,.18,9.84,.13,.12)
    for i in range(3):
        box(stone,-2,-4.18-i*.42,0,4.1,.43,.30-i*.10)
    for y in (-7.3,-11.3,-15.3,-19.3):
        put('Paving',-2,y)
    put('Pergola',8,-5.7,.30,(1,1,.94))
    sofa(4,-4.24,.31)
    box(wood,4,-5.52,.3,1.65,.76,.45)
    spiral(10.98,-3,3.64)
    box(shell,9.99,-2.96,3.45,2.15,1.06,.19)
    for x in (-8,2.85,8):
        bed(x,-8.52,0,4.9)
    for i in range(26):
        x = rng.uniform(-14,14)
        if abs(x+2)>2.6:
            put('Rock09',x,rng.uniform(-10.8,-9.3),0,rng.uniform(.28,.82),i)


def build(name):
    rng.seed(18)
    {'House':house,'Residence':residence,'Tower':tower}[name]()
    flush()


def balcony(x,y,z,w,d,trees=False):
    slab(shell,x,y-d/2,z-.34,w,d+.26,.34,min(.78,d*.36))
    slab(oak,x,y-d/2,z,w-.26,d-.23,.045,.46)
    balustrade(x-w/2+.37,x+w/2-.37,y-d+.27,d-.34,z+.05)
    for dx in (-w*.33,w*.33):
        sweep([(x+dx-.14,z-1.01),(x+dx+.14,z-.32)],y-d*.63,y,.19,frame)
    if trees:
        bed(x,y-d+.91,z+.05,w-1.38,True)
    else:
        bed(x-w*.28,y-d+.89,z+.05,w*.30)
        sofa(x+w*.18,y-.61,z+.05)


def entrance(z=0):
    # Flanking shops and a double-height central lobby under a deep soffit.
    for x in (-10.7,10.7):
        facade(x-5.1,x+5.1,-5.44,z,5.78,True)
        box(wood,x,-5.62,z+3.57,10.25,.43,.51)
        for i in range(12):
            box(gold,x-4.4+.8*i,-5.85,z+3.61,.075,.05,.39)
        for dx in (-3,3):
            box(stone,x+dx,-8.15,z+.74,1.25,.8,.13)
            rod(frame,(x+dx,-8.15,z),(x+dx,-8.15,z+.75),.1)
            sofa(x+dx,-7.16,z)
    facade(-5.55,5.55,-2.68,z,5.87,True)
    for x in (-5.57,5.57):
        box(wood,x,-4.24,z,.34,3.5,6)
        for i in range(5):
            box(gold,x-.13+.065*i,-6.02,z,.031,.075,5.8)
    slab(shell,0,-6.16,z+4.44,12,6.4,.32,1.16)
    slab(oak,0,-6.14,z+4.35,11.72,6.15,.09,1.1)
    for x in (-4.82,4.82):
        rod(frame,(x,-7.7,z),(x,-7.7,z+4.4),.122)
        box(lamp,x,-6,z+4.31,.09,5.51,.045)
    for x in range(-18,19,4):
        for y in (-4,-8,-12,-16):
            put('Paving',x,y)
    for x in (-13,-6,6,13):
        bed(x,-12,0,4.6)
        put('IslandTree01',x,-12,.42,.51)


def residence(floors=6):
    roof = floors*3
    mid = (floors//2-3)*3
    for i in range(floors):
        z = 3*i
        slab(shell,0,0,z,31.8,12,.25,1.24)
        sides(15.52,-5.75,5.73,z,1.57 if i==floors-1 else 3)
        for sign in (-1,1):
            x = sign*9
            inset = (i+(sign==1))%2
            y = -5.42+inset*1.24
            facade(x-6.16,x+6.16,y,z+.22,2.78,True)
            if i:
                balcony(x,y,z+.24,11.64,2.64+inset*.87,i==floors//2)
            else:
                bed(x,-6.94,.02,9.6)
            for edge in (-1,1):
                box(wood,x+edge*6.16,-5.12,z+.19,.26,2.35,2.79)
        if i==0:
            facade(-2.8,2.8,-3.73,.22,2.78,True)
        else:
            facade(-2.8,2.8,-4.68,z+.22,2.78)
    for x in (-2.76,2.76):
        box(shell,x,-5.48,0,.49,2.49,roof-.03)
        for j in range(5):
            box(oak,x+.155*(j-2),-6.8,0,.08,.23,roof-.25)
    arch(-15.87,15.87,.08,roof+.12,-6.64,6,1.68,t=.55)
    for sign in (-1,1):
        path = [(sign*14.75,mid+12.18)]+ramp(-6,mid+12.18,-3,6) if sign<0 else []
        if not path:
            path = [(0,mid+9.18)]+ramp(.15,mid+9.18,-3,6)+[(14.75,mid+6.18)]
        sweep(path,-7.65,-6.51,.39)
    for x in (-10,-2,6,14):
        for y in (-8,-12,-16):
            put('Paving',x,y)
            put('Paving',x-4,y)
    for x in (-10,10):
        bed(x,-12,.02,7,True)
    slab(shell,0,-5.73,3.03,6.45,5.4,.29,.64)
    for x in (-9,0,9):
        bed(x,-4.63,roof+.41,8.96,True)
    for x in range(-9,11,3):
        put('SolarPanel',x,1,roof+.41)





def tower():
    entrance()
    for x in range(-44,49,8):
        put('Road',x,-22,0)
    sides(15.7,-5.6,6,0,6)
    # A six-storey rhythm with a lower garden wing on either side.
    for i in range(2,24):
        z = 3*i
        left = -15 if i<23 else -8
        right = 15 if i<18 else 8
        garden_floor = i in (6,12,18,24)
        y = -3.05 if garden_floor else -5.53
        w = right-left
        slab(shell,(left+right)/2,.12,z-.24,w+.83,12.26,.31,1.03)
        facade(left+.3,right-.3,y,z+.07,2.93,garden_floor)
        for x,sign in [(left,-1),(right,1)]:
            if (sign==1 and i==17) or (sign==-1 and i==22):
                continue
            box(dark,x,0,z,.22,11.28,3)
            for j in range(6):
                box(glass,x+sign*.13,-4.64+j*1.88,z+.12,.08,1.80,2.65)
                box(gold,x+sign*.17,-5.56+j*1.88,z,.106,.064,3)
        if garden_floor:
            balcony((left+right)/2,y,z+.09,w-.9,5.32,True)
        if i%6==3:
            for x in (-5,5):
                if i<24:
                    balcony(x,-5.53,z+.08,5.26,1.96)
    # Full-height edge piers continue through the recessed loggias.
    for x,top in [(-15.14,67.8),(-7.83,78),(7.83,71),(15.14,52)]:
        for y in (-5.86,5.86):
            slab(shell,x,y,.05,1.14,1.63,top,.43)
            for k in (-1,1):
                box(gold,x+k*.28,y-.818,.1,.067,.083,top-.05)
    for x in (-3.85,.0,3.85):
        for i in range(2,24):
            if i%6:
                box(frame,x,-5.82,i*3,.13,.54,3)
    # The stepped garden roofs fold into the perimeter piers.
    sweep([(-15.14,66.5)]+arc(-13.11,66.97,2.03,180,90)+[(-7.82,69)],-6.62,6.4,.89)
    sweep([(7.82,54)]+arc(13.11,51.97,2.03,90,0)+[(15.14,51.5)],-6.62,6.4,.89)
    for x,z in [(-11,69.47),(11,54.47)]:
        bed(x,-3.5,z,5.62,True)
        bed(x,2,z,5.62,True)
    # Clip the observation lounge to the actual roof, including both radii.
    roof = arc(-4.99,78.16,2.84,180,90)+ramp(-1.95,81,-6,6.7)+arc(4.99,72.16,2.84,90,0)
    sweep([(-7.83,69)]+roof+[(7.83,69)],-6.72,6.38,.94)
    slab(shell,0,0,71.76,15.64,12.24,.39,.85)
    balcony(0,-3.05,72.15,15.1,5.32,True)
    for (x,z),(u,v) in zip(roof,roof[1:]):
        for y,mat in [(-3.05,glass),(5.98,dark)]:
            mesh(mat,[(x,y,72),(u,y,72),(u,y,v),(x,y,z)],[(0,1,2,3)])
        if int(x/1.6)!=int(u/1.6):
            box(frame,x,-3.12,72,.105,.19,z-72)
    for z in (75,78):
        right = 1 if z==78 else 3.1
        box(stone,(-7.58+right)/2,1.4,z,7.58+right,9,.18)
        box(lamp,(-7.58+right)/2,-2.93,z-.07,7.58+right,.09,.06)
    for x in (-6,-3,0,3):
        sofa(x,-1.26,72.16)
    box(wood,-4,4.5,72,6,.35,7.76)
    for j,z in enumerate((18,36,54,72)):
        sign = (-1)**j
        path = [(-7.8,z+3*sign)]+ramp(-4,z+3*sign,-3*sign,8)+[(7.8,z)]
        sweep(path,-6.66,-5.81,.67)
    for x in (-11,11):
        bed(x,-6.85,6.05,6)
    slab(shell,0,0,5.72,32.62,14.49,.44,1.95)





if __name__ == "__main__":
    run()
