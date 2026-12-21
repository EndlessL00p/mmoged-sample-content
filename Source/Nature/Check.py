"""Check the delivered nature meshes independently of the download cache."""
from pathlib import Path
from struct import iter_unpack
import json
import math
import sys

sys.dont_write_bytecode = True
from Fetch import ASSETS


def validate(path):
    doc = json.loads(path.read_text())
    node, = doc['nodes']
    mesh, = doc['meshes']
    name = path.stem
    tree = 'Tree' in name
    assert node == dict(name=name,mesh=0)
    assert len(doc['buffers']) == 1 and doc['buffers'][0]['uri'] == name+'.bin'
    blob = path.with_suffix('.bin').read_bytes()

    def read(index):
        acc = doc['accessors'][index]
        view = doc['bufferViews'][acc['bufferView']]
        assert 'byteStride' not in view
        start = view.get('byteOffset',0)+acc.get('byteOffset',0)
        fmt = '<'+{'VEC2':'2','VEC3':'3','VEC4':'4','SCALAR':'1'}[acc['type']]
        fmt += {5126:'f',5123:'H',5125:'I'}[acc['componentType']]
        rows = list(iter_unpack(fmt,blob[start:start+view['byteLength']]))
        assert len(rows) == acc['count'] and all(math.isfinite(x) for row in rows for x in row)
        return rows

    for image in doc['images']:
        file = path.parent/image['uri']
        assert file.parent == path.parent and file.is_file()
        with file.open('rb') as stream:
            header = stream.read(26)
        assert header[16:24] == bytes.fromhex('0000080000000800') and header[24] == 8
        masked = 'Leaves' in file.name or 'Shrub' in file.name
        assert header[25] == (6 if masked and '_colour' in file.name else 2)

    points = []
    triangles = 0
    for prim in mesh['primitives']:
        attrs = prim['attributes']
        assert set(attrs) == {'POSITION','NORMAL','TANGENT','TEXCOORD_0'}
        positions = read(attrs['POSITION'])
        assert all(len(read(index)) == len(positions) for index in attrs.values())
        indices = read(prim['indices'])
        assert prim.get('mode',4) == 4 and len(indices)%3 == 0
        assert all(i < len(positions) for i, in indices)
        triangles += len(indices)//3
        points.extend(positions)
        mat = doc['materials'][prim['material']]
        masked = 'Leaves' in mat['name'] or 'Shrub' in mat['name']
        assert mat.get('doubleSided',False) == masked
        assert mat.get('alphaMode','OPAQUE') == ('MASK' if masked else 'OPAQUE')
    bounds = [(min(axis),max(axis)) for axis in zip(*points)]
    assert abs(bounds[1][0]) < .001
    assert 0 < triangles <= (5000 if tree else 1500)
    if tree:
        assert 6 <= bounds[1][1] <= 12
    if 'Rock' in name:
        assert .5 <= max(b-a for a,b in bounds) <= 3
    print(name,triangles,len(points),[round(b-a,2) for a,b in bounds])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O to enable checks')
    for key in ASSETS:
        name = key.title().replace('_','')
        validate(Path(__file__).resolve().parents[2]/'Nature'/name/(name+'.gltf'))
