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
