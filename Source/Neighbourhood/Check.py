"""Reopen the neighbourhood and validate linked geometry and render outputs."""
from collections import Counter
from pathlib import Path
import bpy

src = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(src/'ArcGardens.blend'))
scene = bpy.context.scene
assert scene.camera.name == 'Neighbourhood'
buildings = Counter(obj.instance_collection.name for obj in scene.objects if obj.instance_collection)
print(buildings)
assert buildings == {'Garden house':5,'Courtyard residences':2,'Park residences':3,'Mews':3,'Exchange':1}
for img in bpy.data.images:
    if img.source=='FILE' and img.filepath:
        assert img.filepath.startswith('//') and Path(bpy.path.abspath(img.filepath)).is_file(),img.filepath
for collection in bpy.data.collections:
    if collection.name in buildings:
        assert any(m.name.startswith('Vision glass') for obj in collection.objects
                   for m in obj.data.materials)
        assert all(len(obj.data.vertices)>0 for obj in collection.objects if obj.type=='MESH')
for name in ('Neighbourhood','Square','Avenue','Living','Lane','Gardens'):
    camera = scene.objects[name]
    image = bpy.data.images.load(str(src/'Previews'/(name+'.png')))
    assert tuple(image.size)==tuple(camera['resolution'])
    print(name,tuple(image.size))
