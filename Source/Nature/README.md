# Rebuild the district planting

From the repository root, use Python 3 with Pillow and Blender 5.3.1. Keep the download cache outside this repository. The fetcher needs curl and checks each Poly Haven page and the published file checksums. When refreshing from a new cache, review the licences, authors and triangle counts against Assets.yaml.

```sh
python3 Source/Nature/Fetch.py /tmp/phcity
python3 Source/Nature/Textures.py /tmp/phcity
blender -b --factory-startup --python-exit-code 1 --python Source/Nature/Build.py -- /tmp/phcity
python3 Source/Nature/Check.py
blender -b --factory-startup --python-exit-code 1 --python Source/CleanCity/Preview.py -- district landscape
```

The builder reads the 2K glTF buffers for these eight specific scans. It uses the first mesh of each file, including the highest detail Moon Rock and the first Shrub 02 variant. Shrub 01 contains several plants in one mesh. The builder selects the rightmost one. The before counts refer to the complete selected source mesh before cropping or simplification.

Blender reduces the trunks, shrubs and rocks with their original UVs. Each tree retains the spatial distribution of the source leaves. Its fine branches and foliage are replaced with tapered twigs and 1,450 two-sided cards sampling four sprays of the original leaf artwork. The cards use a flat normal and uniform roughness. Leaf opacity is stored in the colour map's alpha channel.

The landscape mode links these exports into the CleanCity street, retaining its existing camera for District.png. Park.png shows the planting layout and Promenade.png looks along the road. Placement is a Blender preview only.
