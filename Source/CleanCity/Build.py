"""blender -b --factory-startup --python-exit-code 1 --python Source/CleanCity/Build.py"""
import bpy
import bmesh
import json
import math
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / 'Kits/CleanCity'
WINDOW = (1.24, .79, 1.53, .29)
ENTRY = (1.07, 1.10, 1.405, .19)
P, T, G, C = 'Panel', 'Trim', 'Glass', 'Concrete'
bpy.ops.wm.read_factory_settings(use_empty=True)
M, L = 'Metal','Lens'
ground = {'Road':'Asphalt','Paving':'Paving','YardPaving':'YardPaving','Grass':'Grass'}
for mat in (P,T,G,C,M,L,*ground.values()):
    bpy.data.materials.new(mat)
verts, faces, slots = {}, [], []


def face(mat, *points):
    ids = list(dict.fromkeys(verts.setdefault((x,-z,y),len(verts)) for x,y,z in points))
    if len(ids) >= 3:
        faces.append(ids)
        slots.append(mat)


def join(mat, outer, inner):
    for i in range(len(inner)):
        face(mat, outer[i-1], outer[i], inner[i], inner[i-1])
    return inner


def rect(w,h,y,z,r=0):
    return [(round(sx*(w-r)+r*math.cos(math.radians(angle+j*30)),6),
             round(y+sy*(h-r)+r*math.sin(math.radians(angle+j*30)),6), z)
            for sx,sy,angle in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]
            for j in range(4)]


def export(name):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(list(verts), [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for poly,mat in zip(bm.faces,slots):
        poly.material_index = list(dict.fromkeys(slots)).index(mat)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    materials = list(dict.fromkeys(slots))
    for mat in materials:
        mesh.materials.append(bpy.data.materials[mat])
    uv = mesh.uv_layers.new()
    for poly in mesh.polygons:
        axis = max(range(3), key=lambda i: abs(poly.normal[i]))
        coords = [mesh.vertices[i].co for i in poly.vertices]
        u_axis,v_axis = [(1,2),(0,2),(0,1)][axis]
        offset = 2 if axis == 2 else 0
        # Reserve the unmarked fourth metre for folded ceramic surfaces.
        if materials[poly.material_index] == P and (
                axis != 1 or any(abs(co.y) > .021 for co in coords)):
            if max(co[v_axis] for co in coords)-min(co[v_axis] for co in coords) > .9:
                u_axis,v_axis = v_axis,u_axis
            offset = 3.04 - min(co[v_axis] for co in coords)
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            u,v = co[u_axis],co[v_axis]+offset
            if name in ground:
                uv.data[loop].uv = ((u+4)/8,(v+2)/8)
            else:
                uv.data[loop].uv = ((u+2)/4,v/4)
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    path = KIT / (name+'.gltf')
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLTF_SEPARATE',
        export_tangents=True, export_animations=False, export_materials='EXPORT')
    bpy.data.objects.remove(obj,do_unlink=True)
    data = json.loads(path.read_text())
    data['images'], data['textures'] = [], []
    data['samplers'] = [dict(wrapS=10497,wrapT=10497)]
    for m in data['materials']:
        n = m['name']
        def texture(suffix):
            index = len(data['images'])
            data['images'].append(dict(uri=f'../../Materials/{n}/{n}_{suffix}.png'))
            data['textures'].append(dict(source=index,sampler=0))
            return dict(index=index)
        colour,normal,orm = map(texture,['colour','n','orm'])
        m.clear()
        m.update(name=n,normalTexture=normal,occlusionTexture=orm,
                 pbrMetallicRoughness=dict(baseColorTexture=colour,metallicRoughnessTexture=orm))
        if n == L:
            m.update(emissiveTexture=texture('e'),emissiveFactor=[1,1,1])
    path.write_text(json.dumps(data,indent=2)+'\n')
    verts.clear()
    faces.clear()
    slots.clear()


for name,opening in [('WallPlain',None),('WallWindow',WINDOW),('Door',ENTRY)]:
    ring = join(P,rect(2,1.5,1.5,-.02),rect(1.98,1.48,1.5,0))
    if not opening:
        face(P,*ring)
    else:
        w,h,y,r = opening
        door = name == 'Door'
        # A flared ceramic shell floats above the dark recessed gasket.
        profile = [
            (P,.54,.19,0), (T,.49,.15,.068), (P,.36,.11,.10),
            (P,.23,.06,.075), (T,.12,.03,-.055), (T,.055,0,-.045),
            (P,.02,-.025,-.12), (T,-.025,-.065,-.26)]
        if door:
            profile = [
                (P,.57,.12,0), (T,.51,.095,.075), (P,.34,.07,.10),
                (P,.23,.055,.06), (T,.15,.025,-.06), (T,.08,0,-.04),
                (P,.035,-.02,-.12), (T,-.02,-.065,-.26)]
        for mat,dx,dy,depth in profile:
            ring = join(mat,ring,rect(w+dx,h+dy,y,depth,r+dy))
        # Split the pane at the mullion and fold its sides forward.
        top,low = ring[3][1],ring[11][1]
        a = .045 if door else .025
        for sign in (1,-1):
            x = sign*a
            edge = [(x,low,-.26),(x,top,-.26)]
            front = [(x,low,-.12),(x,top,-.12)]
            if sign == 1:
                face(G,*ring[12:],*ring[:4],*edge[::-1])
                face(T,*edge,*front[::-1])
            else:
                face(G,*ring[4:12],*edge)
                face(T,*front,*edge[::-1])
        # A pair of folded pull rails grows out of the centre stile.
        if door:
            for left,right in [(-a,-.011),(.011,a)]:
                for bottom,upper in [(low,.84),(1.62,top)]:
                    face(T,(left,bottom,-.12),(right,bottom,-.12),
                         (right,upper,-.12),(left,upper,-.12))
                base = rect((right-left)/2,.39,1.23,-.12)
                pull = [(x+(left+right)/2,v,z) for x,v,z in base]
                pull = join(T,pull,[(x,v,.025) for x,v,z in pull])
                face(T,*pull)
            face(T,(-.011,low,-.12),(.011,low,-.12),(.011,top,-.12),(-.011,top,-.12))
        else:
            face(T,(a,low,-.12),(a,top,-.12),(-a,top,-.12),(-a,low,-.12))
        if door:
            lid = rect(1.74,.094,2.73,0,.08)
            lid = join(T,lid,rect(1.68,.094,2.73,1.14,.08))
            lid = join(P,lid,rect(1.64,.076,2.73,1.27,.06))
            lid = join(P,lid,rect(1.58,.056,2.73,1.30,.04))
            lid = join(T,lid,rect(1.55,.033,2.73,1.28,.03))
            face(T,*lid)
    export(name)

face(C,(-2,0,2),(2,0,2),(2,0,-2),(-2,0,-2))
export('RoofDeck')
profile = [(0,0),(.61,0),(.67,-.07),(.75,-.07),(.79,0),(.91,0),(.965,-.055),(1,-.3),(0,-.3)]
for (y,z),(v,w),mat in zip(profile,profile[1:],[P,T,T,T,P,P,T,C]):
    face(mat,(-2,y,z),(2,y,z),(2,v,w),(-2,v,w))
export('RoofEdge')
for name,height in [('Corner',3),('RoofCorner',1)]:
    path = [(-.3,0),(-.26,.02),(-.18,.02),(-.16,.005),(-.12,.005),(-.10,.02),(0,.02),(.02,0),(.02,-.10),(.005,-.12),(.005,-.16),(.02,-.18),(.02,-.26),(0,-.3)]
    for (x,z),(u,w) in zip(path,path[1:]):
        face(P if x == -.26 or z == -.18 else T,(x,0,z),(u,0,w),(u,height,w),(x,height,z))
    if height == 1:
        face(T,*[(x,height,z) for x,z in path],(-.3,height,-.3))
    export(name)


# Horizontal sections run counterclockwise seen from above. Vary the
# footprint at each height for sloping shoulders and undercut edges.
def section(x,y,z,w,d,cut=0):
    a,b = w/2,d/2
    return [(x+u,y,z+v) for u,v in (
        (-a+cut,b),(a-cut,b),(a,b-cut),(a,-b+cut),
        (a-cut,-b),(-a+cut,-b),(-a,-b+cut),(-a,b-cut))]


def solid(mat,x,y,z,w,h,d,cut=0,top_scale=1):
    base = section(x,y,z,w,d,cut)
    top = section(x,y+h,z,w*top_scale,d*top_scale,cut*top_scale)
    face(mat,*reversed(base))
    join(mat,base,top)
    face(mat,*top)


def rail(mat,x,y,z,w,h,d):
    solid(mat,x,y,z,w,h,d,min(w,d)*.18)


def surround(outer,x,y,w,h,r,depth,pane=G):
    # Project a bright lip in front of a deep metal reveal.
    for mat,inset,z in [(P,0,0),(T,.045,.055),(P,.10,.09),(T,.145,depth)]:
        loop = [(u+x,v,t) for u,v,t in rect(w-inset,h-inset,y,z,max(.035,r-inset))]
        outer = join(mat,outer,loop)
    face(pane,*outer)


def facade():
    return join(P,rect(2,1.5,1.5,-.02),rect(1.98,1.48,1.5,0))


# A wide solid central pier separates two independently framed lights.
facade_border = facade()
for sign in (-1,1):
    half = [(x*.5+sign*.99,y,z) for x,y,z in facade_border]
    surround(half,sign*.89,1.5,.72,1.29,.36,-.2)
export('WallWindowTall')

for name,w,h,y,r,depth,bars in [
        ('WallWindowWide',1.82,.84,1.61,.32,-.18,(-1.04,1.04)),
        ('CurtainWall',1.82,1.32,1.5,.17,-.09,(0,)),
        ('CurtainWallSpandrel',1.82,1.02,1.8,.18,-.12,(-.56,.56)),
        ('Balcony',1.73,1.24,1.51,.32,-.22,(-.68,.68)),
        ('Shopfront',1.81,1.32,1.5,.19,-.12,(-.81,0,.81)),
        ('ShopfrontRecessed',1.81,1.32,1.5,.29,-.30,(-1.04,0,1.04)),
        ('Garage',1.81,1.30,1.49,.25,-.21,()),
        ('Louvre',1.62,1.10,1.51,.27,-.20,())]:
    surround(facade(),0,y,w,h,r,depth,T if name in ('Garage','Louvre') else G)
    for x in bars:
        solid(T,x,y-h+.145,depth/2,.066,2*h-.29,-depth)
    if name == 'CurtainWallSpandrel':
        rail(T,0,.59,.05,3.58,.085,.09)
    if name == 'Balcony':
        rail(T,0,.19,.575,3.58,.085,1.15)
        rail(P,0,.275,.59,3.62,.13,1.18)
        for x in (-1.69,-.57,.57,1.69):
            solid(T,x,.405,1.08,.055,.94,.055)
        for y in (.52,.75,.98,1.21,1.345):
            mat = P if y == 1.345 else T
            rail(mat,0,y,1.13,3.52,.075 if mat == P else .035,.08)
            for x in (-1.72,1.72):
                solid(mat,x,y,.545,.08,.075 if mat == P else .035,1.09)
    if name.startswith('Shopfront'):
        reach = 1.44 if name == 'Shopfront' else .45
        rail(T,0,2.55,reach/2,3.59,.08,reach)
        rail(P,0,2.63,reach/2,3.63,.14,reach)
        for x in (-.085,.085):
            rail(T,x,.94,depth+.055,.038,.64,.11)
        for x in (-1.28,1.28):
            solid(T,x,.34,depth+.035,.49,.17,.07)
    if name == 'Garage':
        for i in range(10):
            solid(P,0,.40+i*.217,-.16,3.21,.188,.10,.04)
        solid(T,0,.43,-.075,.54,.075,.07)
    if name == 'Louvre':
        for i in range(9):
            solid(P,0,.64+i*.20,-.075,2.81,.082,.25,.03,.94)
    export(name)

outer = join(P,facade(),rect(1.81,1.31,1.5,0))
inner = join(T,outer,rect(1.78,1.28,1.5,-.04))
for x in (-.89,.89):
    for y in (.86,2.14):
        tile = [(x+u/2,y+(v-1.5)/2,z) for u,v,z in inner]
        face(P,*join(T,tile,[(x+u,y+v-1.5,0) for u,v,_ in rect(.867,.617,1.5,0)]))
export('WallSeam')

for name,material in ground.items():
    r = 2 if name == 'Paving' else 4
    face(material,(-r,0,r),(r,0,r),(r,0,-r),(-r,0,-r))
    export(name)


def drum(mat,x,y,z,r,h,n=16,taper=1):
    def circle(level,radius):
        return [(x+radius*math.cos(2*math.pi*i/n),level,z-radius*math.sin(2*math.pi*i/n))
                for i in range(n)]
    base,top = circle(y,r),circle(y+h,r*taper)
    face(mat,*reversed(base))
    join(mat,base,top)
    face(mat,*top)


# Low exhaust cowl and baffled equipment cabinet.
solid(T,0,0,0,1.48,.15,1.48,.14)
solid(M,0,.15,0,1.08,.68,1.08,.12)
for i in range(5):
    solid(T,0,.21+.125*i,0,1.30,.058,1.30,.15,.95)
solid(M,0,.83,0,1.46,.17,1.46,.16,.85)
export('Vent')

for x in (-.94,.94):
    solid(T,x,0,0,.24,.19,1.7)
solid(M,0,.19,0,2.68,1.14,1.56,.12)
for x in (-.64,.64):
    drum(T,x,1.33,0,.56,.09)
    drum(M,x,1.42,0,.19,.06,10)
    for i in range(6):
        solid(T,x,.34+.15*i,.82,1.13,.064,.08)
export('AirHandler')

# Tilt the collector towards +Z. Grid bars follow the sloping surface.
for x in (-.96,.96):
    for z in (-.68,.68):
        solid(M,x,0,z,.13,.60-.38*z,.13)
panel_start = len(verts)
solid(T,0,.59,0,2.82,.12,1.92,.06)
for x in (-1.03,-.345,.345,1.03):
    for z in (-.465,.465):
        solid(G,x,.71,z,.65,.025,.89)
verts = {(x,y,z+.38*y if i >= panel_start else z):i
         for (x,y,z),i in verts.items()}
export('SolarPanel')

drum(T,0,0,0,.53,.19,12,.8)
drum(M,0,.19,0,.2,.65,12,.64)
drum(T,0,.84,0,.064,1.65,10,.46)
for y,w in [(1.06,1.85),(1.55,1.4),(2.04,.95)]:
    solid(M,0,y,.08,w,.068,.07)
    for x in (-w/2,w/2):
        solid(M,x,y-.11,.08,.05,.29,.07)
export('Antenna')

drum(T,0,0,0,1.02,.18)
drum(M,0,.18,0,.94,1.73,24)
for y in (.32,1.04,1.76):
    drum(T,0,y,0,.98,.072)
drum(M,0,1.91,0,.94,.22,24,.52)
drum(T,0,2.13,0,.4,.095)
export('WaterTank')

solid(M,0,0,0,2.92,.21,2.36,.16)
solid(T,0,.21,0,2.82,.09,2.26,.14)
solid(G,0,.30,0,2.69,.56,2.14,.13,.73)
rail(M,0,.86,0,2.04,.055,.09)
export('Skylight')

drum(T,0,0,0,.25,.29,12,.82)
drum(M,0,.29,0,.135,5.51,12,.55)
solid(M,0,5.80,.66,.37,.20,1.68,.14,.92)
solid(L,0,5.76,1.16,.29,.04,.57,.07)
export('Lamp')

for x in (-.88,.88):
    solid(M,x,0,0,.18,.42,.65,.06,.8)
    solid(M,x,.42,-.27,.1,.51,.09)
for i in range(4):
    rail(T,0,.42,-.13+i*.145,2.38,.09,.12)
for y in (.62,.79):
    rail(T,0,y,-.18,2.38,.145,.09)
export('Bench')

solid(M,0,0,0,1.78,.13,.8,.12)
solid(C,0,.13,0,1.78,.55,.8,.12,1.13)
solid(M,0,.68,0,2.06,.08,.96,.13)
solid('Grass',0,.76,0,1.88,.065,.78,.10,.95)
export('Planter')

drum(M,0,0,0,.195,.12,12,.85)
drum(T,0,.12,0,.13,.65,12,.85)
drum(M,0,.77,0,.12,.15,12,.85)
export('Bollard')
