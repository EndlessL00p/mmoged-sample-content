# Handover: making the kits and gathering the assets

For the agent who makes this repository's content. Written on 19 December 2026 by the session that planned the engine's Phase 4. You need nothing but this repository: the engine is described here only as far as it shapes an asset.

Read [README.md](README.md) and [Sources.md](Sources.md) first. Their rules hold: CC0 only, every asset in `Assets.yaml` in the commit that adds it, Git LFS for binaries, PascalCase names.

## 1. What this is for

The engine generates towns from **kits**: sets of building pieces that fit a grid. A generator stacks pieces into buildings, hundreds of buildings into a town, and the engine's benchmark flies a camera over it. The first town has about 870 buildings and 155,000 placed pieces, from a few dozen meshes. Later the same kits build the towns of a large sample world, the Habitat.

So every piece is drawn tens of thousands of times, beside every other piece, by a program that never looks at the result. Three things follow, and they matter more than any single piece looking good:

1. **Pieces fit exactly.** Sizes, origins and directions are the contract of [section 4](#4-the-contract-for-a-building-piece). A piece 2 cm out is a crack in every wall of the town.
2. **Pieces are cheap.** The triangle budgets of [section 6](#6-triangle-budgets) are limits, not targets.
3. **Pieces share materials.** A piece names its materials from a short fixed list ([section 5](#5-materials)), so the whole town draws from a few dozen textures.

**The look,** from the owner: clean, futuristic cities, drawn realistically, not stylised. Flat panels, glass, crisp edges, good proportions. A second kit is a science-fiction western for a desert town.

## 2. What you need, and what to do if you lack it

| Need | For | If it is missing |
| --- | --- | --- |
| Blender 4.2 or later, run without its window (`blender -b --python Script.py`) | Making and exporting every piece, and rendering previews | Stop and say so. Do not model by writing glTF by hand |
| Python 3 with Pillow and NumPy | Packing and resizing textures, the checks | Install them |
| Git LFS (`git lfs install`) | Textures and `.bin` files | Stop: a binary committed without LFS is in the history for good |
| The web, to polyhaven.com and ambientcg.com | The library materials and nature models | Do stages that need no library first, and say which hosts were refused |
| Push access to this repository | Delivering | Say so, and leave the work in a branch's commits locally |

Say in your first report which of these you have, with Blender's version.

## 3. Stages

Work in this order. Each stage ends pushed, with its previews, so the owner can look before the next begins.

| Stage | Makes | Why then |
| --- | --- | --- |
| 1 | The build and check scripts; the materials its pieces use; the seven pieces of a first building: `WallPlain`, `WallWindow`, `Door`, `Corner`, `RoofDeck`, `RoofEdge`, `RoofCorner`; `Kit.yaml`; previews of each piece and of one assembled building | The engine's generator is tested on these first. **Stop here and show the owner the previews** before making more: the look is settled on seven pieces, not forty |
| 2 | The rest of `Kits/CleanCity/`: walls, roof props, ground, street furniture, palettes ([section 7](#7-the-cleancity-kit)) | Completes the benchmark's town |
| 3 | Nature and park things from Poly Haven, cut down to budget ([section 8](#8-nature-and-park-things)) | The town's parks |
| 4 | `Kits/DesertWestern/` ([section 9](#9-the-desertwestern-kit)) | The second flavour; proves a kit is only data to the generator |
| 5 | `Kits/ArcCity/` described as whole buildings, then made lighter ([section 15](#15-whole-buildings-the-arccity-kit)) | The engine will stand each as one building on a lot |
| Later | [Section 10](#10-later-not-to-be-started): listed so that choices now leave room. Not to be started | |

## 4. The contract for a building piece

The engine's axes are right-handed, **Y up**, metres. glTF's are the same, so what follows is what a piece's glTF file must hold. Blender is Z up: its exporter turns Blender's X, Y, Z into glTF's X, Z, −Y. So the engine's +Z is Blender's −Y, and the engine's +Y is Blender's +Z. The check script ([section 11](#11-scripts-checks-and-previews)) reads the exported file, so a piece built facing the wrong way is caught there.

**The grid.** A module is **4.0 m** along a wall. A storey is **3.0 m** high. A building's footprint is a whole number of modules each way; its walls stand on the footprint's edges.

| Piece | Its origin | Its envelope, in the engine's axes |
| --- | --- | --- |
| A wall, door or shopfront | On the wall's line, at the middle of its module, at its foot | X from −2.0 to 2.0; Y from 0 to 3.0; the outside faces **+Z**; nothing is further back than Z = −0.30, which is as deep as a window's recess may go |
| A corner | On the footprint's corner, at its foot | A storey high; its two outsides face +X and +Z; it reaches 0.30 m back along each wall |
| A roof's deck | The middle of its module, at its top | X and Z from −2.0 to 2.0; its top is at Y = 0 |
| A roof's edge | As a wall's, at roof level | X from −2.0 to 2.0; Y from 0 to 1.0, a parapet; outside +Z; 0.30 m thick, with its inside face and its top, which are seen from the roof |
| A roof's corner | As a corner's, at roof level | 1.0 m high |
| A roof prop | The middle of its base | Within 3.0 by 3.0 m, at most 2.5 m high; its front faces +Z |
| A ground piece | Its middle, at its top | A flat square of its span; its top is at Y = 0 |
| A lamp, bench or other street thing | Where it stands | Its front faces +Z |

Rules that make any two pieces meet:

1. **A border of plain panel.** Every wall piece has, round all four edges of its 4.0 by 3.0 m face, a border at least **0.15 m** wide that lies exactly on the wall's line (Z = 0) and is of the `Panel` material. Windows, doors and glass are inside the border. So any piece meets any other along a flat strip.
2. **A reveal at the edges.** The border's outer edge is chamfered back 0.02 m, so a thin shadow line runs between neighbouring pieces. It hides the join, and it hides that each piece's texture starts afresh.
3. **Nothing outside the envelope** in X or Y, ever. In front of the wall's line (Z above 0): frames and sills up to 0.10 m; a balcony up to 1.20 m; an awning, on ground-storey pieces only, up to 1.50 m.
4. **Open where it cannot be seen.** No faces on a wall piece's two ends, its top, its foot or its back: its neighbours cover them, and a face lying in a neighbour's face flickers. Buildings have no insides.
5. **Windows are closed.** Glass is a face of the `Glass` material with nothing behind it.
6. **A corner hides the seam** where two walls' ends meet: an L of two faces, each 0.30 m wide, 0.02 m proud of the walls' lines.
7. **One mesh in one file,** at the origin, its transforms applied, one piece to a file.

## 5. Materials

**A piece names its materials; it does not own them.** The engine makes one shared material for each name in a kit and draws every piece with those. So the names are the contract, and they must be spelt the same in every piece.

`Kits/CleanCity/`'s names, and no others:

| Name | Is | On |
| --- | --- | --- |
| `Panel` | Composite cladding, near white, matt | Walls, borders, parapets. **Tinted by a palette** |
| `Trim` | Anodised or brushed metal | Frames, mullions, copings, railings. **Tinted by a palette** |
| `Glass` | Dark, smooth, opaque glazing | Windows, curtain wall, shopfronts |
| `Concrete` | Smooth cast concrete | Roof decks, plinths, the insides of parapets |
| `Metal` | Galvanised or painted steel | Roof props, lamp poles, furniture |
| `Lens` | A lamp's lit face: emissive | Lamps |
| `Asphalt`, `Paving`, `YardPaving`, `Grass` | Ground | Ground pieces, one each |

- **At most three materials on a piece,** and two where two will do. Each material on a piece is a separate thing to draw.
- **Palettes tint, they do not repaint.** A palette is a colour for `Panel` and a colour for `Trim`, multiplied with the texture. So `Panel`'s and `Trim`'s colour textures are light and neutral, near white and mid grey, with their character in the normal and mask maps. Five palettes to start: `White`, `Graphite`, `Sand`, `Sage` and `Rust`. Give each as two linear RGB colours in `Kit.yaml`.

**Textures,** for each material, in `Materials/<Name>/`:

| File | Holds | Format |
| --- | --- | --- |
| `<Name>_colour.png` | Base colour, sRGB | 2048 × 2048, 8-bit RGB |
| `<Name>_n.png` | Tangent-space normal, **OpenGL** convention (green up) | 2048 × 2048, 8-bit RGB |
| `<Name>_orm.png` | Occlusion in red, roughness in green, metallic in blue | 2048 × 2048, 8-bit RGB |
| `<Name>_e.png` | Emission, only where a material has it | 2048 × 2048, 8-bit RGB |

- **The file names matter:** the engine reads a texture's kind from `_n` and `_orm`.
- **From the libraries:** Poly Haven's `nor_gl` and `arm` maps are already these. ambientCG gives `NormalGL`, and occlusion, roughness and metalness apart: pack them. Never the DirectX normal map.
- **Sizes:** scale library textures down to 2048 with a good filter. Keep the originals out of the repository.
- **Texel density:** on buildings a texture tiles once every **4 m**, so 512 texels a metre. On the ground, once every 8 m.
- **Texture coordinates** are the piece's own: U runs 0 to 1 across the module's 4 m, and V in the same scale, so a storey's 3 m is 0 to 0.75. One set only. Keep them within about −8 to 8: the engine stores them in 16 bits.
- **Thirty sets of textures at most** for stages 1 to 3 together. The budget is the GPU's memory, not this number, but thirty is where it lands.

## 6. Triangle budgets

Limits for the mesh as exported: the engine makes the coarser levels of detail itself, by simplifying this one. Count triangles, not faces.

| Piece | At most | Piece | At most |
| --- | --- | --- | --- |
| `WallPlain` | 40 | `Corner` | 40 |
| A wall with a seam or a recess | 80 | `RoofDeck` | 12 |
| A wall with a window | 300 | `RoofEdge`, `RoofCorner` | 60 |
| Curtain wall | 250 | A roof prop | 500 |
| `Door`, a service door | 500 | A ground piece | 2 |
| A shopfront | 600 | A lamp | 400 |
| A balcony | 600 | A bench, planter or bollard | 500 |
| A louvre | 400 | A tree | 5,000 |
| | | A shrub, a rock | 1,500 |

- **The measure that matters is the average.** Walls are three quarters of a building's pieces. Across the wall pieces a style uses, aim for **200 triangles** on average. At these budgets the first town is about 22 million triangles at full detail, before the engine culls and simplifies.
- **Spend on the silhouette:** a chamfer where an edge catches the light, the depth of a window's reveal. Put surface detail in the normal map.
- **Make pieces that simplify well:** one welded mesh, no small loose parts, no detail thinner than 2 cm, no faces hidden inside others.
- **Under 65,536 vertices a mesh,** which any piece here is by far.

## 7. The CleanCity kit

Stage 1's seven are marked. Names are what the generator's rules call a piece by, so they are part of the contract.

| Piece | What it is | Stage |
| --- | --- | --- |
| `WallPlain` | A plain panel | 1 |
| `WallWindow` | A panel with one window, about 2.4 by 1.6 m | 1 |
| `Door` | A ground-storey entrance: glazed double doors under a shallow canopy | 1 |
| `Corner` | The corner trim | 1 |
| `RoofDeck` | A flat roof module | 1 |
| `RoofEdge` | A parapet with a coping | 1 |
| `RoofCorner` | The parapet's corner | 1 |
| `WallSeam` | A panel split by seams into smaller panels | 2 |
| `WallWindowWide` | A ribbon window, border to border | 2 |
| `WallWindowTall` | Two tall narrow windows | 2 |
| `CurtainWall` | Glass in a frame, floor to ceiling | 2 |
| `CurtainWallSpandrel` | Glass above a solid band | 2 |
| `Balcony` | A window with a balcony and a railing | 2 |
| `Louvre` | A plant-room wall of slats | 2 |
| `Shopfront` | Ground storey: glass with a door, under an awning | 2 |
| `ShopfrontRecessed` | Ground storey: a shopfront set back under the storey above | 2 |
| `Garage` | Ground storey: a wide service door | 2 |
| `Vent`, `AirHandler`, `SolarPanel`, `Antenna`, `WaterTank`, `Skylight` | Roof props | 2 |
| `Road`, `YardPaving`, `Grass` | Ground, 8.0 by 8.0 m | 2 |
| `Paving` | Ground, 4.0 by 4.0 m | 2 |
| `Lamp` | A street lamp: 6.0 m high, its arm reaching 1.5 m toward +Z | 2 |
| `Bench`, `Planter`, `Bollard` | Street furniture | 2 |

- **Ground pieces are flat,** all at one height, with no kerbs and no road markings: the generator tiles them without knowing which way a street runs. Kerbs and markings come later, with streets the engine lays along curves.
- **The lamp's light** is the engine's, not the mesh's. Record in `Kit.yaml` where it shines from, a point under the lens in the piece's own axes.
- **Four styles of building** will be made from these by the engine's side: towers of 10 to 22 storeys, mostly curtain wall; offices of 5 to 10; flats of 3 to 6, with balconies; houses of 1 to 3. Look at your pieces assembled as each ([section 11](#11-scripts-checks-and-previews)).

## 8. Nature and park things

From Poly Haven, whose models are scans and far too heavy as they come.

- **A dozen to start:** three trees of 6 to 12 m, two shrubs, three rocks from 0.5 to 3 m, and from stage 2 the bench and planter.
- **Cut down to budget** in Blender, keeping texture coordinates so the scan's own maps still fit. Record the triangles before and after in `Assets.yaml`'s `Changes`.
- **Origin** at the middle of the base, on the ground, Y up. A tree's trunk stands on its origin.
- **Leaves** are cards with a masked material: glTF's alpha mode `MASK`, double-sided. Everything else is opaque and single-sided.
- **Textures** to 2048, named as in [section 5](#5-materials), each model's in its own folder under `Nature/`.
- **Read each model's licence on its own page** and enter it. Poly Haven is CC0 throughout, and the entry still records that you looked.

## 9. The DesertWestern kit

The same contract, the same grid, other shapes. It is what shows that a town's flavour is only a kit.

| Piece | What it is |
| --- | --- |
| `WallPlain`, `WallWindow`, `Door`, `Corner`, `RoofDeck`, `RoofEdge`, `RoofCorner` | The same seven, as thick rounded walls of rammed earth or printed adobe; the window shuttered, the door a swing door |
| `Porch` | Ground storey: a deep porch on posts, within the 1.50 m allowed in front |
| `WallSign` | A false front's signboard, for the top storey |
| `WaterTower`, `WindPump`, `Tank` | Roof props, and things that stand alone |
| `Rail` | A hitching rail turned charging rail |
| `Road`, `Paving`, `YardPaving` | Packed earth, boardwalk and dust |

Its material names: `Plaster` and `Timber`, tinted by its palettes, with `Glass`, `Metal`, `Canvas`, and its grounds. Budgets as [section 6](#6-triangle-budgets); rounded walls may take up to 120 triangles for `WallPlain`.

## 10. Later, not to be started

Listed so that nothing done now closes a door: a kit for each of the Habitat's other biomes' towns; trees, plants and ground for forest, farmland, shore, hills, mountain, rainforest and swamp; pieces for a spaceship dock, pillars and lifts; hero buildings made by hand; floor plans and insides. A kit's pieces may one day be wider than one module, and buildings may step back as they rise.

## 11. Scripts, checks and previews

Everything is made by scripts in `Source/`, so a kit is made again by running them and changed by changing a number.

| Script | Does |
| --- | --- |
| `Source/<Kit>/Build.py` | Run by Blender. Makes every piece from parameters at its top, and exports each to `Kits/<Kit>/<Piece>.gltf` with its `.bin` |
| `Source/Materials.py` | Fetches, resizes and packs library textures into `Materials/`, from a list that names each one's page |
| `Source/Check.py` | Reads every exported file and fails on anything outside the contract |
| `Source/<Kit>/Preview.py` | Run by Blender. Renders each piece, and buildings assembled from them, to `Source/<Kit>/Previews/` |

**Exporting.** glTF 2.0 as `.gltf` with a `.bin`, not `.glb`: an image inside a file becomes a texture of that file's own in the engine, and forty pieces would hold forty copies. Export positions, normals, **tangents** and one set of texture coordinates. No vertex colours: the engine multiplies by them. No Draco or meshopt compression, no sparse accessors, no cameras, lights or animations: the engine's importer refuses or ignores them. Triangles only.

**Materials in the file.** Export meshes with their materials by name only, then have the build script write each file's `materials`, `textures`, `images` and `samplers` itself, from one table: the standard metallic-roughness model, the `_orm` image for both occlusion and metallic-roughness, images by relative path into `Materials/`, repeat wrapping. Every piece's `Panel` is then the same JSON. The engine's side has confirmed, with a test, that a `.gltf` may name a texture in another folder, and that it is then that folder's own texture, shared and not copied. Texture transforms and a second set of texture coordinates are not read by the engine. Emission of 1 is 1,000 nits there, times `KHR_materials_emissive_strength`.

**`Check.py` fails a piece** that: is outside its envelope by more than 1 mm; is over its triangle budget; names a material not in its kit's list, or more than three; lacks normals, tangents or texture coordinates; has vertex colours; has an image inside it; has more than one mesh or a node that is not at the origin; has a wall's border off the wall's line. It prints a table of every piece's triangles, vertices, materials and bounds, and writes it to `Kits/<Kit>/Kit.yaml`.

**`Kit.yaml`** is the kit described as plain data, for the engine's side to make its own assets from. A piece's `Kind` is one of `Wall`, `Corner`, `RoofDeck`, `RoofEdge`, `RoofCorner`, `RoofProp`, `Ground` and `Street`:

```yaml
Kit: CleanCity
Module: 4.0
Storey: 3.0
Pieces:
  - {Name: WallWindow, File: WallWindow.gltf, Kind: Wall, Triangles: 212, Materials: [Panel, Trim, Glass]}
  - {Name: Road, File: Road.gltf, Kind: Ground, Span: [2, 2], Triangles: 2, Materials: [Asphalt]}
  - {Name: Lamp, File: Lamp.gltf, Kind: Street, Triangles: 380, Materials: [Metal, Lens], LightAt: [0.0, 5.8, 1.4]}
Materials:
  - {Name: Panel, Textures: Materials/CompositePanel, Tinted: true}
  - {Name: Glass, Textures: Materials/DarkGlass}
Palettes:
  - {Name: White, Panel: [0.90, 0.90, 0.88], Trim: [0.55, 0.57, 0.60]}
```

**Previews are how you see your own work.** Render each piece alone from the front and at an angle. Then stack pieces by the grid's rules into at least one building of each style and render those: a tower, an office, flats and a house, and a short street of them. Look at every render. Gaps, pieces facing inward, flickering faces and textures that jump are visible there and nowhere else until the engine draws a town. Previews are not part of a pack; commit them as PNGs, small, under `Source/<Kit>/Previews/`.

## 12. Committing

- **An asset and its `Assets.yaml` entry in the same commit** (rule 2). Pieces made here are `Origin: Made`, with the script and Blender's version, and `Uses` naming the materials. Library textures are `Origin: Library`, with the asset's own page, its author, and the date.
- **One logical change a commit:** the scripts; a material; a piece or a small group of pieces with their previews.
- **Check `git lfs ls-files`** shows each new `.png` and `.bin` before pushing.
- **A `.gltf` file is text** and stays in Git as text. Only its `.bin` and the textures go through LFS.

## 13. What to send back

After each stage, a short report:

1. What was made, with `Check.py`'s table.
2. The previews' paths, and what you saw in them that you were not happy with.
3. Each library asset taken, with its page.
4. What you could not do, and why: a host refused, a tool missing, a rule here that could not be kept.
5. Anything in this handover that turned out wrong or unclear. It was written before any piece existed.

## 14. What is not yours to settle

- **The contract of [section 4](#4-the-contract-for-a-building-piece) and the names** of pieces and materials. The engine's generator is written to them. If one cannot be kept, say so and stop; do not bend it quietly.
- **The look.** It is the owner's eye that decides, on stage 1's previews.
- **Anything not CC0.** There is no exception to make.

## 15. Whole buildings: the ArcCity kit

Added on 21 December 2026. `CleanCity`, `DesertWestern` and the nature models are on `main` (`7c62b35`); `DesertPalace`, `ArcCity` and Arc Gardens are held on `codex/desert-kits`. Merge `main` into that branch before going on, keeping the branch's `Assets.yaml` and `README.md` where the two differ.

`ArcCity` cannot go through the engine's generator, which builds a box from flat 4 m wall pieces, and it does not need to. The owner has chosen to use it as it is: each assembled building becomes one scene, which a town stands on a lot as it stands a generated building ([the engine's design](https://github.com/EndlessL00p/MMOGED/blob/main/plan/Phase4ProductionRenderer/TownRecipe.md#74-a-whole-building)). The shells, the parts and the assemblies stay as they are. What the engine needs is the kit described the way the others are, and then less weight.

### Part A: `Kits/ArcCity/Kit.yaml`

One file the engine's converter reads, as it reads the other kits': pieces, materials, and now buildings. Have the script that writes `Modules.yaml` and `Assemblies.json` write it from the same data; those two may stay beside it.

```yaml
Kit: ArcCity
Module: 4.0
Storey: 3.0
Pieces:
  - {Name: MewsShell, File: MewsShell.gltf, Kind: Shell, Triangles: 11308, Materials: [Porcelain, Bronze]}
  - {Name: LoungeBay, File: LoungeBay.gltf, Kind: Interior, Triangles: 2496, Materials: [GardenPalette, GardenGlass]}
  - {Name: Wave, File: Wave.gltf, Kind: Volume, Size: [4, 3, 3], Triangles: 2312, Materials: [Porcelain, Bronze, Panorama]}
Materials:
  - {Name: Porcelain, Textures: Materials/Porcelain}
  - {Name: GardenGlass, Textures: Materials/GardenPalette, Alpha: Blend, Opacity: 0.3}
Buildings:
  - Name: Mews
    Bounds: [-18.0, -10.0, 18.0, 10.0]
    Parts:
      - {Piece: MewsShell, Position: [0.0, 0.0, 0.0], Yaw: 0.0, Scale: [1.0, 1.0, 1.0]}
      - {Piece: LoungeBay, Position: [-9.9, 3.0, 5.2], Yaw: 3.141593, Scale: [1.0, 1.0, 1.0]}
      - {Piece: CleanCity/Paving, Position: [-12.0, 0.0, 8.0], Yaw: 0.0, Scale: [1.0, 1.0, 1.0]}
      - {Model: Nature/IslandTree02/IslandTree02.gltf, Position: [14.0, 0.0, 8.5], Yaw: 1.2, Scale: [0.9, 0.9, 0.9]}
```

The values above, the materials' names among them, are made up to show the form. Yours come from your data.

- **`Kind`** keeps your own: `Shell`, `Interior`, `Furniture`, `Garden`, `Street` and `Stair`, and `Volume` for the first eleven modules. The engine puts `Interior`, `Furniture` and `Garden` parts under one entity it can leave out, so choose a part's kind by whether the building still reads without it.
- **`Size`** on a `Volume` is in modules across, storeys up and modules deep. The engine does not use volumes yet; listing them now costs nothing.
- **`Materials`** are the names each piece's file uses, in the order of its primitives, as in the other kits. A material that is seen through says `Alpha: Blend` with its `Opacity`. Three to a piece at most, as before.
- **A building's frame** is yours: Y up, the ground at 0, the street side toward +Z. If an assembly faces another way, turn it in the file, not in a note.
- **`Bounds`** are the least and greatest X and then Z of everything the building needs on the ground, its garden, its paving and its trees' crowns too: `[MinX, MinZ, MaxX, MaxZ]`, in metres. The engine makes the lot from them, so a part outside them stands on a neighbour's lot.
- **A part** is a `Piece` of this kit by name, a piece of another kit as `Kit/Piece`, or a `Model` by its path from the repository's root. `Position`, then `Yaw` about +Y in radians, then `Scale`, as `Assemblies.json` has them now.
- **`Check.py` fails** a building with a part whose bounds, placed, lie outside its `Bounds` or under the ground by more than 1 cm; a part that names a piece or a model that is not there; and a piece that breaks what [section 11](#11-scripts-checks-and-previews) asks of any exported file: one mesh, no node away from the origin, tangents, images outside the file. The wall's envelope and border of [section 4](#4-the-contract-for-a-building-piece) do not apply to these pieces.

Push part A by itself. It changes no mesh, and it is all the engine's side waits for.

### Part B: less weight

Read from your files, the trees and borrowed pieces aside:

| Building | Parts | Triangles | Of which its shell |
| --- | --- | --- | --- |
| `GardenHouse` | 63 | 51,756 | 5,308 |
| `Mews` | 166 | 177,424 | 11,308 |
| `Courtyard` | 196 | 232,864 | 16,300 |
| `ParkResidence` | 241 | 316,024 | 23,788 |
| `Exchange` | 399 | 596,140 | 28,816 |

A `CleanCity` office of 241 pieces is about 45,000. The shells are not the weight, at a tenth of it or less: most of it is three parts used many times over, the two bays (about 2,500 triangles each, up to 155 in a building) and `FlowerCluster` (996, up to 163).

| Part | Now | At most |
| --- | --- | --- |
| `LoungeBay`, `ReadingBay` | 2,496 and 2,544 | 800 |
| `FlowerCluster` | 996 | 250 |
| `LoungeSofa` | 864 | 300 |
| A shell | 5,308 to 28,816 | 30,000, as they are |

- **That brings the Exchange to about 200,000** and the others to about a third of what they are.
- **A room behind glass is seen from the street,** through a pane, usually from below. Spend its triangles on what faces the glass, and let textures carry the rest.
- **Show the owner before and after,** from the street and from across it, for one building, before doing the rest: the look is the owner's to judge, and these numbers are a budget, not a taste.

### Not asked for

- **The V2 studies** as engine pieces.
- **Opaque glazing.** The engine draws glass that is seen through.
- **Collision and levels of detail,** which the engine makes.
- **Buildings generated from the eleven volumes** by rules. The owner and the engine's side will discuss that later; nothing here closes it.
