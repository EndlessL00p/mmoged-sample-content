# ArcCity V2

Open [Compare.html](Compare.html) in a browser. The four pairs share lighting, cameras and render settings. The original house and tower use the V1 assembly functions. The six-storey baseline was assembled for this comparison from four V1 Gallery shells, a Lobby and six Terraces.

The three editable Blender files in Scenes link to textures in the repository. Keep the repository layout and fetch Git LFS content before opening them. The main camera is the elevated view for Tower. Street uses the same scene with a second camera placement.

These are exterior design studies. The furnished spaces are shallow sets behind transparent panes. The structure, balcony access, shopfronts and stair are visual models. They have no simulation, structural analysis or code compliance checks. Geometry is grouped by material. The V2 studies have not been converted to engine kit modules.

## Rebuild from the repository root

Run with Blender 5.3.1. Each run writes the selected PNGs and the After run also saves the scenes. To select a single building append `Only House`, `Only Residence` or `Only Tower` after the version.

```sh
blender -b --factory-startup --python-exit-code 1 --python Source/ArcCityV2/Preview.py -- Before
blender -b --factory-startup --python-exit-code 1 --python Source/ArcCityV2/Preview.py -- After
blender -b --factory-startup --python-exit-code 1 --python Source/ArcCityV2/Check.py
```
