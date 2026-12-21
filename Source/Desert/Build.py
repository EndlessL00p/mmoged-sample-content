"""blender -b --factory-startup --python-exit-code 1 --python Source/Desert/Build.py"""
import bpy
import bmesh
import json
import math
from pathlib import Path

from math import sin,cos,pi
P,T,G,M,C,Z,S = 'Plaster','Timber','Glass','Metal','Canvas','Zellij','Stucco'

ground = ['Paving','Road','YardPaving','Pool']
bpy.ops.wm.read_factory_settings(use_empty=True)
for mat in (P,T,G,M,C,Z,S,'Lens','Boardwalk','PackedEarth','Dust','Flagstone','Water'):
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
        u_axis,v_axis = [(1,2),(0,2),(0,1)][axis]
        offset = 2 if axis == 2 else 0
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            u,v = co[u_axis],co[v_axis]+offset
            if materials[poly.material_index]==C and name=='WallSign':
                uv.data[loop].uv = (u/3.4+.5,(v-2.05)/3.4+.875)
            elif name in ground:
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
        if n == 'Lens':
            m.update(emissiveTexture=texture('e'),emissiveFactor=[1,1,1])
        if n == "PalmLeaf":
            m["doubleSided"] = True
    path.write_text(json.dumps(data,indent=2)+'\n')
    verts.clear()
    faces.clear()
    slots.clear()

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

def drum(mat,x,y,z,r,h,n=16,taper=1):
    def circle(level,radius):
        return [(x+radius*math.cos(2*math.pi*i/n),level,z-radius*math.sin(2*math.pi*i/n))
                for i in range(n)]
    base,top = circle(y,r),circle(y+h,r*taper)
    face(mat,*reversed(base))
    join(mat,base,top)
    face(mat,*top)

def wall():
    return join(P,rect(2,1.5,1.5,-.02),rect(1.98,1.48,1.5,0))

def arch(w,b,h,z):
    return [(w*cos(pi*i/11)*(1+.08*sin(pi*i/11)),b+h*(.56+.44*sin(pi*i/11)),z)
            for i in range(12)]+[(-w,b,z),(-w*.5,b,z),(w*.5,b,z),(w,b,z)]

def opening(door):
    ring=wall()
    if palace:
        # Surround the arch with a rectangular field of relief.
        ring=join(P,ring,rect(1.56,1.31,1.5,0))
        ring=join(Z,ring,rect(1.43,1.22,1.5,.04))
        ring=join(P,ring,rect(1.38,1.18,1.5,.07))
        bottom=.34 if door else .76
        outer=arch(1.04,bottom,2.31-bottom+.3,.07)
        # Match radial sectors explicitly so that the spandrels stay planar.
        face(P,ring[0],*ring[1:8],*reversed(outer[:12]))
        face(P,ring[7],ring[8],ring[9],ring[10],ring[11],outer[12],outer[11])
        face(P,ring[11],ring[12],outer[15],outer[12])
        face(P,*ring[12:],ring[0],outer[0],outer[15])
        ring=join(Z,outer,arch(.96,bottom+.04,2.49-bottom,.099))
        ring=join(P,ring,arch(.90,bottom+.05,2.43-bottom,-.23))
        face(T if door else G,*ring[:13],ring[15])
        if door:
            solid(T,0,.37,-.22,.045,2.07,.04)
            for side in [-1,1]:
                for y in [.58,1.66]:
                    solid(Z,side*.45,y,-.19,.83,.065,.055)
                solid(Z,side*.13,1.1,-.15,.07,.28,.08)
        else:
            for x in [-.53,0,.53]:
                solid(P,x,.81,-.18,.058,1.47 if x else 1.66,.08)
            solid(P,0,.72,.03,2.28,.09,.14)
    else:
        h=1.31 if door else .84
        w=1.02 if door else 1.21
        for mat,k,z in [(P,0,0),(P,.07,.05),(T,.15,.08),(T,.19,-.24)]:
            ring=join(mat,ring,rect(w-k,h-k,1.5,z,.25-k))
        face(T if door else G,*ring)
        if door:
            for side in [-1,1]:
                solid(M,side*.045,.4,-.2,.065,2.2,.05)
                for y in [.62,1.22,2.33]:
                    solid(M,side*.47,y,-.185,.68,.065,.075)
                solid(M,side*.18,1.25,-.12,.06,.43,.12)
                for i in range(4):
                    solid(M,side*.47,1.82+i*.083,-.19,.51,.037,.065)
        else:
            for side in [-1,1]:
                solid(T,side*1.49,.73,.034,.49,1.55,.055)
                for i in range(8):
                    x=side*1.49
                    y=.81+i*.18
                    face(T,(x-.22,y,.095),(x+.22,y,.095),(x+.22,y+.13,.064),(x-.22,y+.13,.064))
            solid(T,0,.85,-.16,.07,1.3,.12)
            solid(T,0,.58,.036,2.62,.11,.12)
    export('Door' if door else 'WallWindow')

def structure():
    ring=wall()
    for inset,z in [(.19,0),(.25,.035),(.30,.043)]:
        ring=join(P,ring,rect(2-inset,1.5-inset,1.5,z,.18))
    face(P,*ring)
    export('WallPlain')
    opening(False)
    opening(True)
    face(P,(-2,0,2),(2,0,2),(2,0,-2),(-2,0,-2))
    export('RoofDeck')
    for name,h in [('Corner',3),('RoofCorner',1)]:
        path=[(-.30,0),(-.24,.02),(-.055,.02),(-.015,.012),(.012,-.015),(.02,-.055),(.02,-.24),(0,-.3)]
        for (x,z),(u,w) in zip(path,path[1:]):
            face(P,(x,0,z),(u,0,w),(u,h,w),(x,h,z))
        if h==1:
            face(P,*[(x,h,z) for x,z in path],(-.3,h,-.3))
        export(name)
    if palace:
        profile=[(0,0),(.11,0),(.32,0),(.57,0),(.57,-.3),(0,-.3)]
        for (y,z),(v,w),mat in zip(profile,profile[1:],[P,Z,P,P,P]):
            face(mat,(-2,y,z),(2,y,z),(2,v,w),(-2,v,w))
        for x in [-1.5,-.5,.5,1.5]:
            solid(P,x,.57,-.15,.58,.43,.3,0,.73)
    else:
        path=[(0,0),(.46,0),(.51,-.08),(.61,-.08),(.68,0),(.9,0),(.98,-.04),(1,-.12),(1,-.27),(.93,-.3),(0,-.3)]
        for (y,z),(v,w),mat in zip(path,path[1:],[P,M,T,M,P,P,P,P,P,P]):
            face(mat,(-2,y,z),(2,y,z),(2,v,w),(-2,v,w))
    export('RoofEdge')
    for name,mat in [('Road','PackedEarth'),('Paving','Flagstone' if palace else 'Boardwalk'),('YardPaving','Dust')]+([('Pool','Water')] if palace else []):
        r=2 if name in ('Paving','Pool') else 4
        face(mat,(-r,0,r),(r,0,r),(r,0,-r),(-r,0,-r))
        export(name)

def western():
    face(P,*wall())
    solid(T,0,1.53,.034,3.6,1.05,.066)
    face(C,(-1.7,1.625,.07),(1.7,1.625,.07),(1.7,2.475,.07),(-1.7,2.475,.07))
    for y in [.42,.61,.8,2.65]:
        solid(T,0,y,.04,3.59,.09,.095)
    for x in [-1.68,1.68]:
        solid(T,x,.91,.035,.13,.59,.092)
        solid(T,x,1.41,.041,.23,.09,.096)
    export('WallSign')
    ring=join(P,wall(),rect(1.56,1.03,1.29,0,.14))
    ring=join(T,ring,rect(1.45,.95,1.29,-.24,.09))
    face(T,*ring)
    for x in [-1.7,1.7]:
        solid(T,x,0,1.27,.17,2.35,.17,.025)
        for y in [0,2.08]:
            solid(T,x,y,1.27,.25,.22,.25)
    for x in [-1.37,-.63,0,.63,1.37]:
        solid(T,x,.34,-.14,.07,1.9,.17)
    for x in [-1,1]:
        for i in range(9):
            solid(T,x,.47+i*.19,-.1,.66,.09,.09)
    solid(T,0,2.24,1.29,3.64,.14,.19)
    join(C,rect(1.82,.038,2.76,0),rect(1.82,.038,2.33,1.49))
    solid(T,0,2.25,1.44,3.64,.13,.12)
    export('Porch')
    for x in [-1.18,1.18]:
        solid(M,x,0,0,.21,1.03,.24,.04)
        solid(T,x,0,0,.34,.22,.36)
    solid(T,0,.97,0,2.99,.18,.2,.045)
    for x in [-.84,0,.84]:
        solid(M,x,.72,0,.29,.49,.28,.04)
        solid('Lens',x,1.09,.15,.21,.043,.03)
        for i in range(3):
            solid('Lens',x-.075+i*.075,.89,.15,.036,.1,.03)
        solid(M,x,.39,.067,.15,.14,.13,.03)
        solid(M,x,.45,.045,.078,.33,.09)
    export('Rail')
    # Paired collector wings with an illuminated charging pylon.
    solid(M,0,0,0,.69,.32,.72,.13)
    solid(M,0,.32,0,.48,2.95,.51,.08,.52)
    solid(G,0,.56,.23,.28,1.38,.103,.03)
    for i in range(7):
        solid('Lens',0,.71+i*.078,.29,.20,.041,.025)
    for y in [2.42,2.78,3.12]:
        solid(M,0,y,0,.52,.13,.54,.08)
        solid('Lens',0,y+.13,0,.416,.08,.42,.068)
    solid(M,0,3.35,0,3.37,.14,.23)
    for side in [-1,1]:
        solid(M,side*.94,3.49,0,1.67,.09,1.42,.1)
        for i in range(5):
            x=side*(.31+.315*i)
            face(G,(x-.145,3.584,.655),(x+.145,3.584,.655),(x+.145,3.584,-.655),(x-.145,3.584,-.655))
        solid('Lens',side*.94,3.51,.714,1.41,.048,.012)
    export('SolarMast')
    for tower in [False,True]:
        base=1.04 if tower else .07
        for x in [-.54,.54]:
            for z in [-.54,.54]:
                solid(M,x,0,z,.13,base,.13)
        drum(M,0,base,0,1,.11,16)
        drum(T,0,base+.11,0,.88,1,20)
        for y in [.21,.93,1.1]:
            drum(M,0,base+y,0,.91,.065,20)
        drum(M,0,base+1.165,0,1,.27,20,.16)
        export('WaterTower' if tower else 'Tank')
    for x in [-.38,.38]:
        solid(T,x,0,0,.13,1.79,.21,0,.42)
    for i in range(6):
        solid(M,0,.13+i*.26,0,.76,.046,.09)
    for i in range(12):
        a=i*pi/6
        def pt(r,t,z):
            return (r*cos(a+t),1.76+r*sin(a+t),z)
        points=[pt(.09,0,.23),pt(.72,0,.16),pt(.68,.36,.28),pt(.23,.23,.26)]
        join(M,points,[(x,y,z+.022) for x,y,z in points])
        face(M,*reversed(points))
        face(M,*[(x,y,z+.022) for x,y,z in points])
    solid(M,0,1.66,.14,.23,.2,.43,.04)
    export('WindPump')

def court():
    face(P,*wall())
    solid(Z,0,.18,.019,3.64,.93,.042)
    solid(S,0,1.11,.04,3.64,.075,.091)
    # Twin arcades, cut through the full depth of the fascia.
    for x in [-1.74,0,1.74]:
        drum(P,x,0,1.24,.125,1.75,10,.8)
        for y,r,h in [(0,.19,.16),(.16,.155,.09),(1.53,.13,.09),(1.62,.19,.17)]:
            solid(S,x,y,1.24,2*r,h,2*r)
    for x in [-.87,.87]:
        def curve(z):
            return [(x+.738*cos(i*pi/16),1.77+.86*sin(i*pi/16),z) for i in range(17)]
        a,b=curve(1.44),curve(1.08)
        for i in range(16):
            face(P,a[i],a[i+1],b[i+1],b[i])
        for loop,z in [(a,1.44),(b,1.08)]:
            points=[(x-.87,1.77,z),*reversed(loop),(x+.87,1.77,z),(x+.87,2.87,z),(x-.87,2.87,z)]
            face(S,*(points if loop==a else reversed(points)))
        for side in [-1,1]:
            u=x+side*.87
            if abs(u)<.01: continue
            face(S,(u,1.77,1.44),(u,2.87,1.44),(u,2.87,1.08),(u,1.77,1.08))
    solid(P,0,2.86,.75,3.79,.11,1.5)
    solid(Z,0,2.79,1.45,3.73,.065,.071)
    export('Arcade')
    drum(Z,0,0,0,1.23,.17,12)
    drum(P,0,.17,0,1.13,.055,12)
    drum('Water',0,.225,0,1.015,.015,12)
    drum(P,0,.24,0,.24,.55,12,.47)
    drum(Z,0,.79,0,.16,.22,16,3.6)
    drum('Water',0,1.01,0,.53,.02,16)
    drum(P,0,1.03,0,.063,.21,12)
    export('Fountain')
    for j in range(20):
        drum(T,0,j*.26,0,.207,.26,9,1.22)
    for k in range(21):
        angle=k*2.4
        def leaf(t,w=0,fall=0):
            r=(2.49-.047*k)*t
            return (r*cos(angle)-w*sin(angle),5.12+(2+.12*k)*t-3.08*t*t-fall,r*sin(angle)+w*cos(angle))
        for j in range(14):
            t=j/14
            for side in [-1,1]:
                w=side*(.09+.35*sin(t*pi))
                quad=[leaf(t),leaf(t+.072),leaf(t+.16,w,.34),leaf(t+.11,w,.29)]
                face('PalmLeaf',*quad)
    export('Palm')

for palace in [False,True]:
    KIT=Path(__file__).resolve().parents[2]/'Kits'/('DesertPalace' if palace else 'DesertWestern')
    KIT.mkdir(exist_ok=True)
    structure()
    if palace:
        bpy.data.materials.new('PalmLeaf')
        court()
    else:
        western()
