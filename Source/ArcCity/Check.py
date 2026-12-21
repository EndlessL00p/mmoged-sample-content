"""Validate ArcCity prototype modules in engine axes. Requires NumPy."""
import json
from pathlib import Path
import numpy as np

kit = Path(__file__).resolve().parents[2]/'Kits/ArcCity'
modules = dict(Living=(8,8,3), Lobby=(4,4,3), Loft=(8,8,6), Cascade=(16,8,6),
               Gallery=(16,12,9), Wave=(16,12,9), Spire=(8,12,15), Crown=(20,12,9), Deck=(8,4,.24),
               Pergola=(4,4,3), Terrace=(8,4,1))
assembly = json.loads((kit/'Assemblies.json').read_text())
district = json.loads((kit/'Neighbourhood.json').read_text())
assert set(x['Name'] for x in district['Buildings'])==set(assembly['Buildings'])
assert len(set(tuple(x['Position']) for x in district['Buildings']))==14
for name,part in assembly['Parts'].items():
    w,h,d = part['Size']
    modules[name] = (w,d,h)
for building,items in assembly['Buildings'].items():
    assert sum(x['File'].endswith('Shell.gltf') for x in items)==1
    for item in items:
        assert (kit.parents[1]/item['File']).is_file()
        assert min(item['Scale'])>0 and len(item['Position'])==3
if not __debug__:
    raise RuntimeError('Enable assertions')
assert set(modules) == {p.stem for p in kit.glob('*.gltf')}
catalog = ['Style: ArcCity','Module: 4','Storey: 3','Modules:']
for name,(w,d,h) in modules.items():
    data = json.loads((kit/(name+'.gltf')).read_text())
    node, = data['nodes']
    mesh, = data['meshes']
    assert node == dict(name=name,mesh=0)
    assert len(data['materials']) <= 3
    for image in data['images']:
        assert (kit/image['uri']).is_file()
    raw = (kit/(name+'.bin')).read_bytes()
    def read(index):
        acc = data['accessors'][index]
        view = data['bufferViews'][acc['bufferView']]
        cols = dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[acc['type']]
        dtype = {5126:'<f4',5123:'<u2',5125:'<u4'}[acc['componentType']]
        return np.frombuffer(raw,dtype,acc['count']*cols,
                             acc.get('byteOffset',0)+view.get('byteOffset',0)).reshape(-1,cols)
    points = []
    count = 0
    for part in mesh['primitives']:
        attrs = {k:read(i) for k,i in part['attributes'].items()}
        assert set(attrs)=={'POSITION','NORMAL','TANGENT','TEXCOORD_0'}
        assert all(np.isfinite(a).all() for a in attrs.values())
        ix = read(part['indices']).reshape(-1,3)
        p = attrs['POSITION'][ix].astype(float)
        uv = attrs['TEXCOORD_0'][ix].astype(float)
        assert np.all(abs(np.linalg.det(uv[:,1:]-uv[:,:1]))>1e-10),name
        assert np.all(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-8),name
        points.extend(attrs['POSITION'])
        count += len(ix)
    assert len(points)<65536,name
    if name in assembly['Parts']:
        assert all(m['name'] in ('GardenPalette','GardenGlass') for m in data['materials'])
        for m in data['materials']:
            if m['name']=='GardenGlass':
                assert m['alphaMode']=='BLEND'
        if name in ('Bicycle','GardenTrough','BannerLamp'):
            assert count<=400
    assert np.allclose(np.min(points,0),[-w/2,0,-d/2],atol=.0009),name
    assert np.allclose(np.max(points,0),[w/2,h,d/2],atol=.0009),name
    print(name,count,len(points))

    catalog.append(f'  - {{Name: {name}, File: {name}.gltf, Size: [{w}, {h}, {d}], Triangles: {count}}}')
(kit/'Modules.yaml').write_text('\n'.join(catalog)+'\n')
