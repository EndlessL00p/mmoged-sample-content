"""blender -b --factory-startup --python-exit-code 1 --python Source/CleanCity/Build.py"""
import bpy
import bmesh
import json
import math
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / 'Kits/CleanCity'
WINDOW = (1.2, .8, 1.53, .22)
ENTRY = (1.07, 1.13, 1.405, .13)
P, T, G, C = 'Panel', 'Trim', 'Glass', 'Concrete'
bpy.ops.wm.read_factory_settings(use_empty=True)
for mat in (P,T,G,C):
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
        for loop in poly.loop_indices:
            x,y,z = mesh.vertices[mesh.loops[loop].vertex_index].co
            u,v = [(y,z),(x,z),(x,y+2)][axis]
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
        for mat,d,z in [(P,.095,0),(P,.045,-.045),(P,0,-.16),
                        (T,-.025,-.13),(T,-.08,-.13),(T,-.105,-.17)]:
            ring = join(mat,ring,rect(w+d,h+d,y,z,max(.025,r+d)))
        # Split the pane at the mullion and fold its sides forward.
        top,low = ring[3][1],ring[11][1]
        a = .045 if door else .025
        for sign in (1,-1):
            x = sign*a
            edge = [(x,low,-.17),(x,top,-.17)]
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
            lid = rect(1.52,.068,2.73,0,.05)
            lid = join(T,lid,rect(1.52,.068,2.73,1.08,.05))
            lid = join(T,lid,rect(1.49,.038,2.73,1.11,.02))
            face(P,*lid)
    export(name)

face(C,(-2,0,2),(2,0,2),(2,0,-2),(-2,0,-2))
export('RoofDeck')
profile = [(0,0),(.88,0),(.92,-.025),(.98,-.025),(1,-.3),(0,-.3)]
for (y,z),(v,w),mat in zip(profile,profile[1:],[P,P,T,T,C]):
    face(mat,(-2,y,z),(2,y,z),(2,v,w),(-2,v,w))
export('RoofEdge')
for name,height in [('Corner',3),('RoofCorner',1)]:
    path = [(-.3,0),(-.28,.02),(0,.02),(.02,0),(.02,-.28),(0,-.3)]
    for (x,z),(u,w) in zip(path,path[1:]):
        face(T,(x,0,z),(u,0,w),(u,height,w),(x,height,z))
    if height == 1:
        face(T,*[(x,height,z) for x,z in path],(-.3,height,-.3))
    export(name)
