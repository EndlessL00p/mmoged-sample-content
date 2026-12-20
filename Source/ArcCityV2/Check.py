"""Run inside Blender to inspect the saved prototypes and all render pairs."""
import bpy
from pathlib import Path
from math import isfinite

src = Path(__file__).resolve().parent
for name in ('House','Residence','Tower','Street'):
    files = [src/'Previews'/(name+suffix+'.png') for suffix in ('Before','After')]
    images = [bpy.data.images.load(str(p)) for p in files]
    assert tuple(images[0].size)==tuple(images[1].size)
    assert files[0].read_bytes()!=files[1].read_bytes()
    if name=='Street':
        continue
    bpy.ops.wm.open_mainfile(filepath=str(src/'Scenes'/(name+'.blend')))
    scene = bpy.context.scene
    assert scene.camera is not None
    assert bpy.data.objects.get('Vision glass')
    for image in bpy.data.images:
        if image.source=='FILE' and image.filepath:
            assert Path(bpy.path.abspath(image.filepath)).is_file(),image.filepath
    for obj in scene.objects:
        if obj.type=='MESH':
            assert all(isfinite(c) for p in obj.bound_box for c in p)
    print(name,len(scene.objects),'objects, images resolved')
