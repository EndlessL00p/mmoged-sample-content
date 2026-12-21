"""Validate the actual Blender exports and regenerate the kit manifest."""
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / 'Kits/CleanCity'
WALL = (-2, 0, -.3, 2, 3, .1)
RULES = {
    'WallPlain': ('Wall', 40, WALL),
    'WallWindow': ('Wall', 300, WALL),
    'Door': ('Wall', 500, (*WALL[:-1], 1.5)),
    'Corner': ('Corner', 40, (-.3, 0, -.3, .02, 3, .02)),
    'RoofDeck': ('RoofDeck', 12, (-2, 0, -2, 2, 0, 2)),
    'RoofEdge': ('RoofEdge', 60, (-2, 0, -.3, 2, 1, 0)),
    'RoofCorner': ('RoofCorner', 60, (-.3, 0, -.3, .02, 1, .02)),
}
for piece, limit in {
    'WallSeam':80, 'WallWindowWide':300, 'WallWindowTall':300, 'CurtainWall':250,
    'CurtainWallSpandrel':250, 'Balcony':600, 'Louvre':400, 'Shopfront':600,
    'ShopfrontRecessed':600, 'Garage':500,
}.items():
    reach = 1.2 if piece == 'Balcony' else 1.5 if piece.startswith('Shopfront') else .1
    RULES[piece] = ('Wall',limit,(*WALL[:-1],reach))
for piece in ('Vent','AirHandler','SolarPanel','Antenna','WaterTank','Skylight'):
    RULES[piece] = ('RoofProp',500,(-1.5,0,-1.5,1.5,2.5,1.5))
for piece in ('Road','Grass','Paving','YardPaving'):
    r = 2 if piece == 'Paving' else 4
    RULES[piece] = ('Ground',2,(-r,0,-r,r,0,r))
for piece in ('Lamp','Bench','Planter','Bollard'):
    RULES[piece] = ('Street',400,None)
MATERIALS = ['Panel','Trim','Glass','Concrete','Metal','Lens','Asphalt','Paving','YardPaving','Grass']


def check(name, kit=KIT, rules=RULES, materials=MATERIALS, panel='Panel'):
    kind, budget, envelope = rules[name]
    data = json.loads((kit / (name + '.gltf')).read_text())
    node, = data['nodes']
    mesh, = data['meshes']
    assert node['mesh'] == 0 and not node.keys() & {'translation','rotation','scale','matrix'}
    assert data['buffers'][0]['uri'] == name + '.bin'
    blob = (kit / (name + '.bin')).read_bytes()
    assert len(data['buffers']) == 1
    assert len(data['images']) == 3 * len(data['materials']) + sum('emissiveTexture' in m for m in data['materials'])
    for image in data['images']:
        assert 'bufferView' not in image
        assert image['uri'].startswith('../../Materials/') and (kit / image['uri']).is_file()

    def read(index):
        acc = data['accessors'][index]
        view = data['bufferViews'][acc['bufferView']]
        fmt = '<' + {'SCALAR':'', 'VEC3':'3', 'VEC2':'2', 'VEC4':'4'}[acc['type']] + {
            5126:'f', 5123:'H', 5125:'I', 5121:'B'}[acc['componentType']]
        start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        stride = view.get('byteStride', struct.calcsize(fmt))
        return [struct.unpack_from(fmt, blob, start+i*stride) for i in range(acc['count'])]

    names = [m['name'] for m in data['materials']]
    assert 1 <= len(names) <= 3 and set(names) <= set(materials)
    points = []
    triangles = 0
    for prim in mesh['primitives']:
        attrs = prim['attributes']
        assert set(attrs) == {'POSITION','NORMAL','TANGENT','TEXCOORD_0'}
        assert prim.get('mode', 4) == 4
        positions = read(attrs['POSITION'])
        assert all(len(read(i)) == len(positions) for i in attrs.values())
        uvs = read(attrs['TEXCOORD_0'])
        assert all(abs(v) <= 8 for uv in uvs for v in uv)
        points.extend(positions)
        indices = read(prim['indices'])
        assert all(i < len(positions) for i, in indices)
        assert len(indices) % 3 == 0
        for i in range(0,len(indices),3):
            (a,b),(c,d),(e,f) = [uvs[j] for j, in indices[i:i+3]]
            assert abs((c-a)*(f-b)-(e-a)*(d-b)) > 1e-10, (name,'collapsed UVs',i)
        triangles += len(indices)//3
        if kind == 'Wall':
            for x,y,z in positions:
                d = min(2-abs(x), y, 3-y)
                if d < .169 and not (name in ('Porch','Arcade') and z > .3):
                    assert names[prim['material']] == panel
                    assert abs(z - min(0, d-.02)) <= .001
            if names[prim['material']] in (panel,'Glass'):
                assert any(n[2] > .99 for n in read(attrs['NORMAL']))
    assert 0 < triangles <= budget and len(points) < 65536
    if kind == 'Wall':
        for x in (-2, 2):
            for y in (0, 3):
                assert any(abs(px-x)<.001 and abs(py-y)<.001 and abs(pz+.02)<.001
                           for px,py,pz in points)
    bounds = [round(f(axis), 5) for f in (min,max) for axis in zip(*points)]
    extra = ''
    if kind in ('RoofProp','Street'):
        assert abs(bounds[1]) < .001
    if kind == 'Ground':
        span = int(envelope[3]/2)
        extra = f', Span: [{span}, {span}]'
    if name == 'Lamp':
        assert bounds[4:] == [6,1.5]
        assert 'emissiveTexture' in data['materials'][names.index('Lens')]
        extra = ', LightAt: [0.0, 5.75, 1.16]'
    for i,(actual,limit) in enumerate(zip(bounds,envelope or ())):
        if kind == 'RoofProp' or (kind == 'Wall' and i in (2,5)):
            assert actual >= limit-.001 if i < 3 else actual <= limit+.001
        else:
            assert abs(actual-limit) <= .001
    print(name, triangles, len(points), names, bounds)
    return (f'  - {{Name: {name}, File: {name}.gltf, Kind: {kind}, Triangles: {triangles}, '
            f'Vertices: {len(points)}, Bounds: {bounds}, Materials: [{", ".join(names)}]{extra}}}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O to enable checks')
    assert {p.stem for p in KIT.glob('*.gltf')} == set(RULES)
    lines = ['Kit: CleanCity','Module: 4.0','Storey: 3.0','Pieces:']
    for name in RULES:
        lines.append(check(name))
    lines.append('Materials:')
    for name in MATERIALS:
        tint = ', Tinted: true' if name in ('Panel','Trim') else ''
        lines.append(f'  - {{Name: {name}, Textures: Materials/{name}{tint}}}')
    lines.append('''Palettes:
  - {Name: White, Panel: [0.90, 0.90, 0.88], Trim: [0.55, 0.57, 0.60]}
  - {Name: Graphite, Panel: [0.18, 0.21, 0.25], Trim: [0.66, 0.72, 0.78]}
  - {Name: Sand, Panel: [0.84, 0.72, 0.54], Trim: [0.45, 0.34, 0.25]}
  - {Name: Sage, Panel: [0.54, 0.68, 0.59], Trim: [0.25, 0.36, 0.34]}
  - {Name: Rust, Panel: [0.70, 0.32, 0.19], Trim: [0.28, 0.23, 0.21]}
''')
    (KIT / 'Kit.yaml').write_text('\n'.join(lines))
