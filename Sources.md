# Where assets come from

A survey of the libraries assets may be taken from, made on 19 December 2026 for step 3 of the engine's [groundwork brief](https://github.com/EndlessL00p/MMOGED/blob/main/plan/Phase4ProductionRenderer/Groundwork.md). It says which libraries pass [rule 1](README.md#rules), what each is good for against [the look](README.md#the-look), and what has to be made here.

A library's licence being read here does not replace reading each asset's own page when it is added (rule 2): libraries change their terms, and some hold assets under several.

## Libraries

| Library | Licence, as read at the source | Holds | Fit |
| --- | --- | --- | --- |
| [Poly Haven](https://polyhaven.com/license) | CC0, every asset | Photoscanned materials at 8K and up, realistic models, HDRIs | **First choice** for materials and nature. Its Namaqualand collection is desert plants, rocks and ground; its Pine Forest and coast collections are trees, shrubs, cliffs and sand |
| [ambientCG](https://docs.ambientcg.com/license) | CC0 1.0, every asset | Over 2,000 PBR materials, HDRIs, some models and terrains | **First choice** for the breadth of built surfaces: metals, concrete, panels, glass, paving |
| [Quaternius](https://quaternius.com/packs/modularscifimegakit.html) | CC0, the free and the paid versions | Modular kits: sci-fi interiors, props, nature, vehicles | Stylised and low in detail. Not for buildings. Its sci-fi props may serve as stand-ins while ours are made |
| [Kenney](https://kenney.nl/assets/space-kit) | CC0, each pack | City, space and nature kits | Stylised and low in detail, without PBR materials. Useful for blocking out a town's plan, not for the picture |
| [cgbookcase](https://www.cgbookcase.com) | Said to be CC0 1.0; not yet read at the source | A few hundred PBR materials | A reserve, for a surface the first two lack. Read its licence page first |
| [ShareTextures](https://www.sharetextures.com/p/license) | **Not plain CC0:** its licence page now calls it a custom CC0 with specific restrictions | Materials, atlases, models | **Not used,** by rule 1 |

Not surveyed: marketplaces. Every realistic modular building kit found on them is sold under a royalty-free licence, which is not CC0 and cannot be redistributed in a public repository.

## What this means

- **Materials and nature are covered** by Poly Haven and ambientCG, at a realism that matches the concept.
- **Buildings are not.** No CC0 library has a realistic kit of clean, futuristic buildings. The CC0 kits there are, Quaternius's and Kenney's, are stylised, and a stylised building beside a photoscanned rock looks wrong.
- **So the building kits are made here,** as CC0 ([rule 3](README.md#rules)): modular pieces on a grid, dressed in materials from the two libraries. Clean architecture is the forgiving case: flat panels, glass and crisp edges need good materials and proportions more than modelled detail.

## The kits to make

Made by scripts that run Blender without its window, kept in `Source/`, so a kit can be made again, changed by changing numbers, and checked by an agent. Each piece is exported as glTF, on a 4 m grid, 3 m to a storey.

| Kit | Pieces to start with | Materials it needs |
| --- | --- | --- |
| `Kits/CleanCity/` | Wall panels, plain and windowed; glazed curtain wall; corners, inside and outside; ground-floor shopfront and door; roof edge and roof deck; balcony; column; stair and ramp | White and grey composite panel, brushed and anodised metal, clear and tinted glass, smooth concrete, stone paving |
| `Kits/CleanCity/` street | Paving and kerb, lamp, bench, planter, railing, a tram stop | The same, with a few accents |
| `Kits/DesertWestern/` | Thick rounded walls as of rammed earth or printed adobe; deep porch with posts and awning; shuttered window and swing door; parapet and flat roof; water tower; wind pump; hitching rail turned charging rail; signboard | Earth plaster, weathered timber, rusted and galvanised steel, canvas, dusty glass |

Other biomes' towns follow the same way: a folder under `Kits/`, a short list of pieces that carry the flavour, and the materials for it.

## To take first, for the benchmark

Step 3 of the engine's groundwork needs a few dozen meshes and a few hundred materials. A first pass:

1. **Thirty materials** from Poly Haven and ambientCG, at 2048 × 2048: the two kits' lists above, and ground for a town (paving, asphalt, soil, gravel, grass).
2. **The CleanCity kit's** first dozen pieces, made here.
3. **A dozen nature models** from Poly Haven: three trees, shrubs, grass clumps and rocks. Scanned models are heavy, so each is recorded with its triangle count; the engine's cook makes their levels of detail.
4. **The DesertWestern kit** second, with Poly Haven's Namaqualand plants and rocks round it.

Each asset is chosen by looking at it, with its own page's licence read, when step 3 begins.
