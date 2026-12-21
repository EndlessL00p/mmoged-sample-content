"""Extract reusable parts and assembly transforms from the district generators."""
from pathlib import Path
import json
import struct
import zlib
import bpy
import bmesh
from mathutils import Vector

root = Path(__file__).resolve().parents[2]
kit = root/'Kits/ArcCity'
atlas = root/'Materials/GardenPalette'
atlas.mkdir(exist_ok=True,parents=True)


def write_texture(kind,colors):
    # Eight swatches per row, with uniform gutters for smaller mip levels.
    def chunk(label,data):
        return struct.pack('>I',len(data))+label+data+struct.pack('>I',zlib.crc32(label+data))
    pixels = [bytes(max(0,min(255,round(c*255))) for c in rgb) for rgb in colors]
    pixels.extend([bytes(3)]*(64-len(pixels)))
    raw = b''.join((bytes(1)+b''.join(c*256 for c in pixels[i:i+8]))*256 for i in range(0,64,8))
    header = struct.pack('>IIBBBBB',2048,2048,8,2,0,0,0)
    (atlas/f'GardenPalette_{kind}.png').write_bytes(
        b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))


def build(district):
    arc = district.arc
    palette = []
    opaque = bpy.data.materials.new('GardenPalette')
    clear = bpy.data.materials.new('GardenGlass')
    parts,assemblies = {},{}
    children = []

    def export(name,kind):
        points,faces,tiles = [],[],[]
        for mat,(verts,polys) in arc.batches.items():
            if mat not in palette:
                palette.append(mat)
            start = len(points)
            points.extend(verts)
            faces.extend(tuple(start+i for i in poly) for poly in polys)
            tiles.extend([palette.index(mat)]*len(polys))
        arc.batches.clear()
        low = [min(axis) for axis in zip(*points)]
        high = [max(axis) for axis in zip(*points)]
        centre = Vector(((low[0]+high[0])/2,(low[1]+high[1])/2,low[2]))
        data = bpy.data.meshes.new(name)
        data.from_pydata([Vector(p)-centre for p in points],[],faces)
        for poly,index in zip(data.polygons,tiles):
            poly.material_index = index
        # Map the whole face before triangulation so adjacent triangles
        # share vertices. A swatch never crosses its mip-safe gutter.
        data.materials.append(opaque)
        if any(palette[i] in (arc.glass,arc.rail) for i in tiles):
            data.materials.append(clear)
        data.update()
        uv = data.uv_layers.new()
        for poly,tile in zip(data.polygons,tiles):
            poly.material_index = int(palette[tile] in (arc.glass,arc.rail))
            axis = max(range(3),key=lambda i:abs(poly.normal[i]))
            u,v = [(1,2),(0,2),(0,1)][axis]
            coords = [data.vertices[i].co for i in poly.vertices]
            a,b = min(p[u] for p in coords),min(p[v] for p in coords)
            du,dv = max(p[u] for p in coords)-a,max(p[v] for p in coords)-b
            for i,p in zip(poly.loop_indices,coords):
                s,t = .22+.56*(p[u]-a)/du,.22+.56*(p[v]-b)/dv
                uv.data[i].uv = ((tile%8+s)/8,1-(tile//8+t)/8)
        bm = bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
        data.update()
        obj = bpy.data.objects.new(name,data)
        bpy.context.scene.collection.objects.link(obj)
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        path = kit/(name+'.gltf')
        bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,
            export_format='GLTF_SEPARATE',export_tangents=True,export_animations=False)
        bpy.data.objects.remove(obj,do_unlink=True)
        doc = json.loads(path.read_text())
        doc['samplers'] = [dict(wrapS=10497,wrapT=10497)]
        doc['textures'] = [dict(source=i,sampler=0) for i in range(4)]
        doc['images'] = [dict(uri=f'../../Materials/GardenPalette/GardenPalette_{s}.png')
                         for s in ('colour','n','orm','e')]
        doc['meshes'][0]['name'] = name
        for mat in doc['materials']:
            label = mat['name'].split('.')[0]
            mat.clear()
            mat.update(name=label,normalTexture=dict(index=1),occlusionTexture=dict(index=2),
                emissiveTexture=dict(index=3),emissiveFactor=[1,1,1],
                pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)))
            if label=='GardenGlass':
                mat.update(alphaMode='BLEND',doubleSided=True)
                mat['pbrMetallicRoughness']['baseColorFactor']=[1,1,1,.38]
        path.write_text(json.dumps(doc,indent=2)+'\n')
        parts[name] = dict(Kind=kind,Size=[round(high[i]-low[i],6) for i in (0,2,1)],
                           Anchor=[round(c,6) for c in (centre.x,centre.z,-centre.y)])
        print(name,len(data.polygons),flush=True)

    def add(name,x,y,z=0,scale=1,angle=0):
        if name=='Road':
            return  # Roads are laid out once per street.
        if isinstance(scale,(float,int)):
            scale = (scale,)*3
        if name in parts:
            local = 'Kits/ArcCity/'+name+'.gltf'
            dx,dz,neg_y = parts[name]['Anchor']
            offset = Vector((dx*scale[0],-neg_y*scale[1],dz*scale[2]))
            from mathutils import Matrix
            offset = Matrix.Rotation(angle,3,'Z') @ offset
            x,y,z = x+offset.x,y+offset.y,z+offset.z
        elif name in ('Pergola','Deck'):
            local = 'Kits/ArcCity/'+name+'.gltf'
        elif (root/'Nature'/name).is_dir():
            local = f'Nature/{name}/{name}.gltf'
        else:
            local = 'Kits/CleanCity/'+name+'.gltf'
        assert (root/local).is_file(),local
        children.append(dict(File=local,Position=[round(c,6) for c in (x,z,-y)],
                             Scale=[scale[i] for i in (0,2,1)],Yaw=round(angle,6)))

    arc.put = add
    arc.sofa = district.couch
    district.couch(0,0,0)
    export('LoungeSofa','Furniture')
    district.plant(0,0,0,.91,True)
    export('IndoorPlant','Furniture')
    for name,door in [('LoungeBay',True),('ReadingBay',False)]:
        district.room(0,0,0,4,3,door)
        export(name,'Interior')
    district.slab(arc.stone,0,0,0,3.6,.88,.38,.17)
    district.slab(arc.foliage[2],0,0,.38,3.5,.77,.08,.14)
    export('GardenTrough','Street')
    district.flowers(0,0,0,1,.7)
    export('FlowerCluster','Garden')
    district.cafe(0,0,district.teal)
    export('CafeSet','Furniture')
    district.bike(0,0,district.clay,compact=True)
    export('Bicycle','Furniture')
    district.streetlight(0,0)
    export('BannerLamp','Street')
    arc.spiral(0,0,3.64)
    export('HelixStair','Stair')
    children.clear()

    def room(x,y,z,w,h=3,door=False):
        add('LoungeBay' if door else 'ReadingBay',x,y,z,(w/4,1,h/3))

    def bed(x,y,z,w,trees=False):
        district.slab(arc.stone,x,y,z,w,.88,.38,.17)
        district.slab(arc.foliage[2],x,y,z+.38,w-.09,.77,.08,.14)
        for i in range(round(w)):
            add('FlowerCluster',x-w/2+i+.5,y,z+.46)
        if trees:
            for i in range(int(w/5)):
                add('IslandTree02',x-w/2+2.5+5*i,y,z+.45,.32,i*1.4)

    arc.room,arc.bed = room,bed
    arc.sofa = lambda x,y,z:add('LoungeSofa',x,y,z)
    arc.spiral = lambda x,y,z:add('HelixStair',x,y,0,(1,1,z/3.64))
    for name,model in [('GardenHouse',arc.house),('Mews',lambda:district.block(4)),
                       ('Courtyard',lambda:district.block(6)),('ParkResidence',lambda:district.block(9)),
                       ('Exchange',arc.tower)]:
        children.clear()
        model()
        export(name+'Shell','Shell')
        add(name+'Shell',0,0)
        assemblies[name] = list(children)
    assert len(palette)<=64
    def srgb(c):
        return 12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055
    write_texture('colour',[[srgb(c) for c in m.diffuse_color[:3]] for m in palette])
    write_texture('n',[(.5,.5,1)]*64)
    write_texture('orm',[(1,m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value,
                            m.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value) for m in palette])
    write_texture('e',[(1,.78,.52) if m==arc.lamp else (0,0,0) for m in palette])
    (kit/'Assemblies.json').write_text(json.dumps(dict(Parts=parts,Buildings=assemblies),indent=2)+'\n')
