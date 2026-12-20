"""Generate complete shells. Blender axes, front -Y, footprint centre at ground."""
import bpy
import bmesh
import json
from pathlib import Path
from math import pi,sin,cos

KIT = Path(__file__).resolve().parents[2]/'Kits/ArcCity'
KIT.mkdir(parents=True,exist_ok=True)
P,B,G,W = 'Porcelain','Bronze','Panorama','Cedar'
bpy.ops.wm.read_factory_settings(use_empty=True)
for mat in (P,B,G,W):
    bpy.data.materials.new(mat)
verts,faces,slots = {},[],[]


def face(mat,*points):
    ids = list(dict.fromkeys(verts.setdefault(tuple(round(c,6) for c in p),len(verts)) for p in points))
    if len(ids)>2:
        faces.append(ids)
        slots.append(mat)


def band(mat,a,b):
    for i in range(len(a)):
        face(mat,a[i-1],a[i],b[i],b[i-1])


def box(mat,x,y,z,w,d,h):
    bottom = [(x+i*w/2,y+j*d/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    top = [(u,v,z+h) for u,v,_ in bottom]
    face(mat,*reversed(bottom))
    band(mat,bottom,top)
    face(mat,*top)


def export(name):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(list(verts),[],faces)
    materials = list(dict.fromkeys(slots))
    for mat in materials:
        mesh.materials.append(bpy.data.materials[mat])
    for poly,mat in zip(mesh.polygons,slots):
        poly.material_index = materials.index(mat)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    # Blend adjacent curved facets while retaining sharp trim edges.
    bm.normal_update()
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = e.is_manifold and e.calc_face_angle() < .41
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    uv = mesh.uv_layers.new()
    for poly in mesh.polygons:
        axis = max(range(3),key=lambda i:abs(poly.normal[i]))
        for loop in poly.loop_indices:
            x,y,z = mesh.vertices[mesh.loops[loop].vertex_index].co
            u,v = [(y,z),(x,z),(x,y)][axis]
            if materials[poly.material_index] == G:
                uv.data[loop].uv = (u/4,v/3)
            else:
                uv.data[loop].uv = (u/4,v/4)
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


def ribbon(sign,b,width):
    # The diagonal fascia joins the second floor on the left to the
    # first on the right. Smaller bronze rails mark the recessed glazing.
    def section(x):
        t = min(1,max(0,(x+3.4)/6.8))
        centre = 6-3*t*t*(3-2*t)
        slope = -18*t*(1-t)/6.8
        dz = .31/(1+slope*slope)**.5
        result = []
        for k,depth in [(-1,.135),(-.84,.02),(.84,.02),(1,.135),(1,.225),(-1,.225)]:
            result.append((x-k*dz*slope,sign*(b-depth),centre+k*dz))
        return result if sign>0 else list(reversed(result))
    row = None
    for x in [-width/2+.32]+[i*3.4/12 for i in range(-12,13)]+[width/2-.32]:
        current = section(x)
        if row:
            band(P,row,current)
        else:
            face(P,*reversed(current))
        row = current
    face(P,*row)


def shell(name,width,depth,height,radius,drop=0):
    a,b = width/2,depth/2
    def roof(x):
        # Tangent-continuous transition between two roof heights.
        t = min(1,max(0,(x+2.6)/5.2))
        return height-drop*t*t*(3-2*t)

    def outline(inset,y):
        p = []
        for j,(sx,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            cx = sx*(a-radius)
            cz = roof(cx)-radius if sz==1 else radius
            for step in range(9):
                angle = (j+step/8)*pi/2
                p.append((cx+(radius-inset)*cos(angle),y,cz+(radius-inset)*sin(angle)))
            if drop and j==0:
                for k in range(17):
                    x = 2.6-k*5.2/16
                    p.append((x,y,roof(x)-inset))
        return p

    # The outside is a single sweep around the roof, corners and underside.
    rear,front = outline(0,b-.065),outline(0,-b+.065)
    for i in range(len(rear)):
        if abs(rear[i][0]-rear[i-1][0]) < .00001:
            continue
        face(P,rear[i-1],rear[i],front[i],front[i-1])
    for sign in (-1,1):
        loop = front if sign<0 else list(reversed(rear))
        for mat,inset,setback in [(P,.065,0),(P,.285,0),(P,.34,.05),
                                  (P,.34,.255),(B,.395,.285),(B,.435,.295)]:
            inner = outline(inset,sign*(b-setback))
            if sign>0:
                inner.reverse()
            band(mat,loop,inner)
            loop = inner
        face(G,*loop)
        # Recessed vertical glazing rails, with a projecting floor edge.
        for i in range(1,width//2):
            x = -a+i*2
            box(B,x,sign*(b-.23),.435,.069,.13,roof(x)-.87)
        if name == 'Wave':
            ribbon(sign,b,width)
        if name == 'Lobby':
            for x in (-1.04,1.04):
                box(B,x,sign*(b-.17),.32,.18,.21,2.3)
            for x in (-.14,.14):
                box(P,x,sign*(b-.145),.98,.046,.21,.69)
            box(B,0,sign*(b-.165),2.42,2.15,.21,.16)
            box(B,0,sign*(b-.16),.35,2.15,.22,.14)
        for z in range(3,height,3):
            right = a-.435 if z<height-drop else 2.08
            left = -a+.435
            if name == 'Wave':
                box(B,0,sign*(b-.26),z-.06,2*right,.065,.12)
                continue
            for mat,y,t,h in [(B,.205,.18,.29),(P,.115,.075,.155)]:
                box(mat,(left+right)/2,sign*(b-y),z-h/2,right-left,t,h)
        # On the flanks, a structural pier separates two glazed bays.
        x = sign*a
        lo,hi = radius,roof(x)-radius
        end = b-.065
        for left,right in [(-end,-b+.89),(-.44,.44),(b-.89,end)]:
            box(P,x-sign*.09,(left+right)/2,lo,.18,right-left,hi-lo)
        for left,right in [(-b+.89,-.44),(.44,b-.89)]:
            box(G,x-sign*.167,(left+right)/2,lo,.024,right-left,hi-lo)
            for y in (left,(left+right)/2,right):
                box(B,x-sign*.079,y,lo,.15,.055,hi-lo)
            for z in range(3,int(hi),3):
                box(P,x-sign*.076,(left+right)/2,z-.14,.15,right-left,.28)
            for z in (lo,hi-.09):
                box(B,x-sign*.08,(left+right)/2,z,.16,right-left,.09)
    export(name)


for args in [('Living',8,8,3,.84),('Lobby',4,4,3,.61),('Loft',8,8,6,1.14),
             ('Cascade',16,8,6,1.02,3),('Gallery',16,12,9,1.45),('Wave',16,12,9,1.45),
             ('Spire',8,12,15,1.68),('Crown',20,12,9,1.45,3)]:
    shell(*args)

box(B,0,0,0,7.82,3.86,.17)
box(W,0,0,.17,8,4,.07)
export('Deck')
for x in (-1.91,1.91):
    for y in (-1.91,1.91):
        box(W,x,y,0,.18,.18,2.7)
    box(W,x,0,2.7,.18,4,.14)
for i in range(17):
    box(W,0,-1.94+3.88*i/16,2.84,4,.12,.16)
export('Pergola')
box(P,0,0,0,8,4,.14)
for y in (-1.92,1.92):
    box(B,0,y,.95,8,.06,.05)
    for x in range(-4,5):
        box(B,x*.99,y,.14,.036,.045,.81)
    for z in (.32,.53,.74):
        box(B,0,y,z,7.92,.025,.025)
export('Terrace')
