# Arc Gardens

Open [ArcGardens.blend](ArcGardens.blend) with the repository's LFS files available. The scene has six cameras, five linked building collections and a planted public square. Each camera stores its intended pixel dimensions in the custom property `resolution`. The street-facing rooms are shallow furnished sets. The buildings have no gameplay, pedestrian routing or collision model.

## Kit and layout

[Modules.yaml](../../Kits/ArcCity/Modules.yaml) lists the original eleven pieces and fifteen additions. [Assemblies.json](../../Kits/ArcCity/Assemblies.json) combines five new shells with two reusable furnished bays, balcony furnishings, stairs, planters, solar collectors and nature models. Furniture and rooms use a shared palette, including a transparent glass material. The Blender scene has more room variation, higher detail bicycles and additional planting, custom signs, pavement and plaza dressing. [Kit.png](Previews/Kit.png) shows the exported assemblies reimported independently of that scene.

[Neighbourhood.json](../../Kits/ArcCity/Neighbourhood.json) records the fourteen building placements and road footprints. This prototype layout does not register a generator with the engine. To assemble a building, look up its name under Buildings in Assemblies.json. For each instance, load File relative to the content root. Apply Scale, rotate about +Y by Yaw in radians, then add Position and the building's site position. Units are metres. Road sizes are X and Z spans. The Parts anchor records the centring offset already applied to the instance positions. Do not apply it again.

## Regenerate

Use Blender 5.3.1 and Python with NumPy from the content repository root. The kit command writes the GardenPalette texture set, glTFs and recipes. The scene command can take individual view names in place of All.

```sh
blender -b --factory-startup --python-exit-code 1 --python Source/Neighbourhood/Build.py -- Kit
python3 Source/ArcCity/Check.py
blender -b --factory-startup --python-exit-code 1 --python Source/Neighbourhood/Review.py
blender -b --factory-startup --python-exit-code 1 --python Source/Neighbourhood/Build.py -- All Save
blender -b --factory-startup --python-exit-code 1 --python Source/Neighbourhood/Check.py
```
