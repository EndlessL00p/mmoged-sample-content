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
MATERIALS = ['Panel', 'Trim', 'Glass', 'Concrete']


def check(name):
    kind, budget, envelope = RULES[name]
    data = json.loads((KIT / (name + '.gltf')).read_text())
    node, = data['nodes']
    mesh, = data['meshes']
    assert node['mesh'] == 0 and not node.keys() & {'translation','rotation','scale','matrix'}
    assert data['buffers'][0]['uri'] == name + '.bin'
    blob = (KIT / (name + '.bin')).read_bytes()
    assert len(data['buffers']) == 1
    assert len(data['images']) == 3 * len(data['materials'])
    for image in data['images']:
        assert 'bufferView' not in image
        assert image['uri'].startswith('../../Materials/') and (KIT / image['uri']).is_file()

    def read(index):
        acc = data['accessors'][index]
        view = data['bufferViews'][acc['bufferView']]
        fmt = '<' + {'SCALAR':'', 'VEC3':'3', 'VEC2':'2', 'VEC4':'4'}[acc['type']] + {
            5126:'f', 5123:'H', 5125:'I', 5121:'B'}[acc['componentType']]
        start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        stride = view.get('byteStride', struct.calcsize(fmt))
        return [struct.unpack_from(fmt, blob, start+i*stride) for i in range(acc['count'])]

    names = [m['name'] for m in data['materials']]
    assert 1 <= len(names) <= 3 and set(names) <= set(MATERIALS)
    points = []
    triangles = 0
    for prim in mesh['primitives']:
        attrs = prim['attributes']
        assert set(attrs) == {'POSITION','NORMAL','TANGENT','TEXCOORD_0'}
        assert prim.get('mode', 4) == 4
        positions = read(attrs['POSITION'])
        assert all(len(read(i)) == len(positions) for i in attrs.values())
        assert all(abs(v) <= 8 for uv in read(attrs['TEXCOORD_0']) for v in uv)
        points.extend(positions)
        indices = read(prim['indices'])
        assert all(i < len(positions) for i, in indices)
        assert len(indices) % 3 == 0
        triangles += len(indices)//3
        if kind == 'Wall':
            for x,y,z in positions:
                d = min(2-abs(x), y, 3-y)
                if d < .169:
                    assert names[prim['material']] == 'Panel'
                    assert abs(z - min(0, d-.02)) <= .001
            assert any(n[2] > .99 for n in read(attrs['NORMAL']))
    assert 0 < triangles <= budget and len(points) < 65536
    if kind == 'Wall':
        for x in (-2, 2):
            for y in (0, 3):
                assert any(abs(px-x)<.001 and abs(py-y)<.001 and abs(pz+.02)<.001
                           for px,py,pz in points)
    bounds = [round(f(axis), 5) for f in (min,max) for axis in zip(*points)]
    for i,(actual,limit) in enumerate(zip(bounds,envelope)):
        if kind == 'Wall' and i in (2,5):
            assert actual >= limit-.001 if i == 2 else actual <= limit+.001
        else:
            assert abs(actual-limit) <= .001
    print(name, triangles, len(points), names, bounds)
    return (f'  - {{Name: {name}, File: {name}.gltf, Kind: {kind}, Triangles: {triangles}, '
            f'Vertices: {len(points)}, Bounds: {bounds}, Materials: [{", ".join(names)}]}}')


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
