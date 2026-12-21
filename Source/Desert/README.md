# Desert kits

[DesertWestern](../../Kits/DesertWestern/Kit.yaml) has the 16 pieces in section 9 of the handover plus a SolarMast. The charging rail and mast share CleanCity's Lens for the luminous readouts. Place the Porch on the ground floor and WallSign above it. Canvas reserves one quarter of its map for the ORBITAL sign.

[DesertPalace](../../Kits/DesertPalace/Kit.yaml) uses the same 4 m grid and 3 m storeys. Its 14 pieces include a paired Arcade, a Palm, a 4 m Pool tile and a Fountain. The arcade projects 1.5 m from a closed facade. The planting beds, pool coping and surrounding mesas are review scenery. Neither scene includes interiors, interactive doors or an engine town generator.

Open [the frontier street](DesertWestern.blend) or [the garden court](DesertPalace.blend) with Git LFS files available. Each scene uses the exported glTF meshes and two tints. Both [western](Previews/DesertWestern/) and [palace](Previews/DesertPalace/) preview folders contain Street.png, Overview.png and two views per piece.

## Build and review

Run from the content root with Blender 5.3.1, Python, Pillow and NumPy.

```sh
python3 Source/Desert/Materials.py
blender -b --factory-startup --python-exit-code 1 --python Source/Desert/Build.py
python3 Source/Desert/Check.py
blender -b --factory-startup --python-exit-code 1 --python Source/Desert/Preview.py -- Western
blender -b --factory-startup --python-exit-code 1 --python Source/Desert/Preview.py -- Palace
blender -b --factory-startup --python-exit-code 1 --python Source/Desert/Verify.py -- link
```

Check.py writes the mesh counts, dimensions, materials, spans and palettes into the two manifests. It uses the common checker with Plaster as the perimeter material. Projecting porch and arcade supports can reach the ground in front of the wall. The wall plane still has its chamfered border. Unweighted wall averages including doors and projecting bays are 257 and 236 triangles respectively. Repeat plain and window bays more often than porches to stay near the 200 triangle target.

All new geometry and textures are original. The review scenes reuse the repository's CC0 shrubs and rock. No source photographs are bundled.
