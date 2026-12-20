"""Blender background build. Pass -- CACHE after the script name."""
import sys
import json
from pathlib import Path
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Quaternion

sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from Fetch import ASSETS

cache = Path(sys.argv[-1])
nature = Path(__file__).resolve().parents[2]/'Nature'
sizes = [10.2,8.3,6.5,.68,1.28,1.8,1.1,2.35]


def read(index):
    a = source['accessors'][index]
    view = source['bufferViews'][a['bufferView']]
    n = {'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']]
    dtype = {5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]
    start = view.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(buffer,dtype,a['count']*n,start).reshape(-1,n)


def blender_axes(points):
    return points[:,[0,2,1]] * [1,-1,1]


def obj_from(name,points,faces,uv,material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points,[],faces)
    mesh.materials.append(material)
    layer = mesh.uv_layers.new()
    layer.data.foreach_set('uv',np.asarray(uv,dtype='f').ravel())
    mesh.update()
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    return obj


def canopy(points,wood,native_height):
    # Sample the scanned crown, including the wind-blown asymmetry. Grow
    # tapered supporting twigs to the centres of local leaf clusters.
    rng = np.random.default_rng(86)
    centres = points[rng.choice(len(points),1450,replace=False)]
    seeds = centres[:68].copy()
    for _ in range(5):
        labels = np.argmin(((centres[:,None]-seeds)**2).sum(2),axis=1)
        for i in range(len(seeds)):
            if (labels==i).any():
                seeds[i] = centres[labels==i].mean(0)
    bark = np.array([v.co[:] for v in wood.data.vertices])
    verts,faces,uv = [],[],[]
    for seed in seeds:
        start = bark[np.argmin(((bark-seed)**2).sum(1))]
        axis = Vector(seed-start).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        first = len(verts)
        for centre,r in [(start,.029),(seed,.009)]:
            for offset in (u,-.5*u+.866*v,-.5*u-.866*v):
                verts.append(Vector(centre)+offset*r)
        for j in range(3):
            a,b = first+j,first+(j+1)%3
            faces.append((a,b,b+3,a+3))
            uv.extend(((.3,.3),(.34,.3),(.34,.65),(.3,.65)))
    obj_from('Twigs',verts,faces,uv,wood.data.materials[0])
    verts,faces,uv = [],[],[]
    for centre in centres:
        up = Vector(rng.normal(size=3))
        up.z = abs(up.z)+.35
        up.normalize()
        side = up.cross(Vector(rng.normal(size=3))).normalized()
        radius = rng.uniform(.081,.129)*native_height
        first = len(verts)
        tile = rng.integers(4)
        for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)):
            verts.append(Vector(centre)+(side*x+up*y)*radius)
            uv.append(((tile%2+.5+x*.496)/2,(tile//2+.5+y*.496)/2))
        faces.append(tuple(range(first,first+4)))
    obj_from('Crown',verts,faces,uv,bpy.data.materials.new(name+'Leaves'))


for key,size in zip(ASSETS,sizes):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name = key.title().replace('_','')
    tree,shrub = 'tree' in key,'shrub' in key
    source = json.loads((cache/key/(key+'.gltf')).read_text())
    buffer = (cache/key/(key+'.bin')).read_bytes()
    node = source['nodes'][0]
    parts = source['meshes'][node['mesh']]['primitives']
    before = sum(source['accessors'][p['indices']]['count']//3 for p in parts)
    part = parts[0]
    positions = read(part['attributes']['POSITION'])
    if 'rotation' in node:
        x,y,z,w = node['rotation']
        positions = positions @ np.array(Quaternion((w,x,y,z)).to_matrix()).T
    points = blender_axes(positions)
    indices = read(part['indices']).reshape(-1,3)
    if key == 'shrub_01':
        # The source is a row of exemplars. Keep the rightmost whole plant.
        indices = indices[(points[indices,0] > -.17).all(1)]
    used,remap = np.unique(indices.ravel(),return_inverse=True)
    points = points[used]
    tex = read(part['attributes']['TEXCOORD_0'])[indices.ravel()].copy()
    tex[:,1] = 1-tex[:,1]
    obj = obj_from(name,points.tolist(),remap.reshape(-1,3).tolist(),tex,bpy.data.materials.new(name))
    bpy.context.view_layer.objects.active = obj
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
    bm.to_mesh(obj.data)
    bm.free()
    limit = 1500 if tree else 1450 if shrub else 1420
    dec = obj.modifiers.new('Reduce','DECIMATE')
    dec.ratio = min(1,limit/len(obj.data.polygons))
    bpy.ops.object.modifier_apply(modifier=dec.name)
    # Edge collapse can leave coincident faces at a branch junction.
    obj.data.validate()
    assert not obj.data.validate()
    if tree:
        trunk = np.array([v.co[:] for v in obj.data.vertices])
        foot = trunk[:,2].min()
        leaves = blender_axes(read(parts[1]['attributes']['POSITION']))
        # Keep enlarged cards clear of the ground and expose the root flare.
        height = leaves[:,2].max()-foot
        leaves[:,2] = np.maximum(leaves[:,2],foot+height*.206)
        canopy(leaves,obj,height)
        bpy.ops.object.join()
    coords = np.array([v.co[:] for v in obj.data.vertices])
    low,high = coords.min(0),coords.max(0)
    centre = (low+high)/2
    centre[2] = low[2]
    if tree:
        assert abs(low[2]-foot) < .001
        centre[:2] = trunk[trunk[:,2]<foot+.035,:2].mean(0)
    factor = size / ((high-low)[2] if tree or shrub else max(high-low))
    obj.data.vertices.foreach_set('co',np.asarray((coords-centre)*factor,dtype='f').ravel())
    obj.data.update()
    for poly in obj.data.polygons:
        poly.use_smooth = poly.material_index == 0
    path = nature/name/(name+'.gltf')
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLTF_SEPARATE',
        export_tangents=True,export_animations=False,export_materials='EXPORT')
    data = json.loads(path.read_text())
    data.update(images=[],textures=[],samplers=[dict(wrapS=10497,wrapT=10497)])
    for mat in data['materials']:
        label = mat['name']
        def texture(suffix):
            i = len(data['images'])
            data['images'].append(dict(uri=label+'_'+suffix+'.png'))
            data['textures'].append(dict(source=i,sampler=0))
            return dict(index=i)
        colour,normal,orm = map(texture,['colour','n','orm'])
        mat.clear()
        mat.update(name=label,normalTexture=normal,occlusionTexture=orm,
                   pbrMetallicRoughness=dict(baseColorTexture=colour,metallicRoughnessTexture=orm))
        if shrub or label.endswith('Leaves'):
            mat.update(alphaMode='MASK',alphaCutoff=.5,doubleSided=True)
    path.write_text(json.dumps(data,indent=2)+'\n')
    count = sum(data['accessors'][p['indices']]['count']//3 for p in data['meshes'][0]['primitives'])
    print('Result',key,before,count,flush=True)
