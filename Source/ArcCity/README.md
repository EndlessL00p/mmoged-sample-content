# ArcCity prototype

ArcCity uses complete glazed shells across multiple bays. The roof and end walls share a rounded profile. Cascade and Crown lower the roof by one storey with a cubic transition that is horizontal at both ends. Wave follows the same idea across the façade. Rotating alternating Wave units by 180 degrees changes the direction of the band.

[Modules.yaml](../../Kits/ArcCity/Modules.yaml) records width, height and depth in engine metres. Each origin is the centre of its footprint at ground level, with +Z facing the street. Shells span multiples of four metres in plan and three metres vertically. A falling roof needs clearance above its lower end. The previews use scaled deck sections for steps and shortened terrace railings where the roof curves away.

The original eleven modules are a visual study. They are independent of the CleanCity wall generator, which expects flat seams on individual 4 m walls. Stacked shells retain their full exteriors. The original modules have no interior, collision or structural model. The opaque glazing uses a surface pattern to suggest curtains. The two house studies and tower use the existing park, street and solar assets for context.

See [Arc Gardens](../Neighbourhood/README.md) for the extended kit, furnished buildings and neighbourhood layouts. Its geometry has a separate generator.

## Rebuild the original modules

Run from the sample content repository root with NumPy, Pillow and Blender 5.3.1. The preview script imports the exported glTFs.

```sh
python3 Source/ArcCity/Surfaces.py
blender -b --factory-startup --python-exit-code 1 --python Source/ArcCity/Build.py
python3 Source/ArcCity/Check.py
blender -b --factory-startup --python-exit-code 1 --python Source/ArcCity/Preview.py
```
