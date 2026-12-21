"""Run in Blender to check both saved streets and their relative links."""
import bpy
import sys
from pathlib import Path
src = Path(__file__).resolve().parent
for style in ['DesertWestern','DesertPalace']:
    bpy.ops.wm.open_mainfile(filepath=str(src/(style+'.blend')))
    scene = bpy.context.scene
    assert scene.camera and scene.camera.data.type == 'PERSP'
    assert scene.render.resolution_x == 1600
    assert len(scene.objects) > 250
    expected = (-15.5,-7.6,3.8,29) if style=='DesertWestern' else (-3.34,-11.51,2.1,24)
    assert all(abs(a-b)<.0001 for a,b in zip((*scene.camera.location,scene.camera.data.lens),expected))
    assert sum(o.name.startswith('Guideway') for o in scene.objects)==21
    assert sum(o.name.startswith('Shuttle') for o in scene.objects)==3
    for img in bpy.data.images:
        if img.source == 'FILE':
            assert img.filepath.startswith('//') and Path(bpy.path.abspath(img.filepath)).is_file(), img.filepath
    if 'link' in sys.argv:
        # glTF import packs all textures by default. Keep one copy per material.
        for img in bpy.data.images:
            if img.packed_file:
                img.unpack(method='REMOVE')
        bpy.context.preferences.filepaths.save_version=0
        scene.render.filepath='//Previews/'+style+'/Street.png'
        bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
    views=src/'Previews'/style
    for name in ['Street','Overview']:
        view=bpy.data.images.load(str(views/(name+'.png')))
        assert view.size[0] == (1600 if name=='Street' else 1200)
        baseline='Before.png' if name=='Street' else 'BeforeOverview.png'
        original=bpy.data.images.load(str(views/baseline))
        assert tuple(view.size)==tuple(original.size)
        bpy.data.images.remove(original)
        # Catch occluded views, including a camera inside a facade.
        pixels = view.pixels[:]
        assert max(pixels[::4*113]) > .22, view.filepath
        bpy.data.images.remove(view)
    for model in (src.parents[1]/'Kits'/style).glob('*.gltf'):
        for suffix in ['Front','Angle']:
            assert (views/(model.stem+suffix+'.png')).is_file()
    print(style,len(scene.objects),'objects,',len(bpy.data.images),'images')
