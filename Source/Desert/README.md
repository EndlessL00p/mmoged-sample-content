# Desert kits

[DesertWestern](../../Kits/DesertWestern/Kit.yaml) has 25 pieces including the 16 in section 9 of the handover. Alternate the shaded Exchange and Porch at ground level. Balcony belongs upstairs. Relay and Cargo dress roofs and delivery areas respectively. The charging rail and mast share CleanCity's Lens for the luminous readouts. Place the Porch on the ground floor and WallSign above it. Canvas reserves one quarter of its map for the ORBITAL sign.

[DesertPalace](../../Kits/DesertPalace/Kit.yaml) uses the same 4 m grid and 3 m storeys. Its 23 pieces include a paired Arcade, a Palm, a 4 m Pool tile and a Fountain. The arcade projects 1.5 m from a closed facade. The planting beds, pool coping and surrounding mesas are review scenery. Neither scene includes interiors, interactive doors or an engine town generator.

Open [the frontier street](DesertWestern.blend) or [the garden court](DesertPalace.blend) with Git LFS files available. Each scene uses the exported glTF meshes and two tints. Both [western](Previews/DesertWestern/) and [palace](Previews/DesertPalace/) preview folders contain Street.png, Overview.png and two views per piece.

## Architectural pass

Open [Compare.html](Compare.html) locally to compare the original views from 20e9137 with the new renders. Before.png and BeforeOverview.png are frozen baselines. The preview script regenerates the current views only.

Both kits include four shared designs. Place Guideway spans on 8 m centres parallel to X. Pier is 16 m tall and can be scaled vertically to the underside. Shuttle rests 1.7 m above the span origin. Beacon marks the utility network. The truss, piers, cars and masts are static Street pieces. The power cables are scene dressing.

The palace adds Portal, Gallery, Lantern, Cupola and Oleander. The rear cupola uses a larger instance on its wide tower. The fountain includes four spillways. Blender adds a transmissive water shader for the review. The glTF retains the shared Water maps. Use detailed bays sparingly to control the average geometry cost.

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

Check.py writes the mesh counts, dimensions, materials, spans and palettes into the two manifests. It uses the common checker with Plaster as the perimeter material. Projecting porch and arcade supports can reach the ground in front of the wall. The wall plane still has its chamfered border. Unweighted wall averages including doors and projecting bays are 314 and 347 triangles respectively. Repeat plain and window bays more often than porches to stay near the 200 triangle target.

All new geometry and textures are original. The review scenes reuse the repository's CC0 shrubs and rock. No source photographs are bundled.
