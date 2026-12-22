# MMOGED sample content

The art that [MMOGED](https://github.com/EndlessL00p/MMOGED)'s samples are built of: `samples/Benchmark` now, and `samples/Habitat` at the end of Phase 4. It is kept apart from the engine so that hundreds of megabytes of textures and models stay out of the source's history.

The engine does not clone this repository. Its build fetches a pack made from it, at a pinned version, and checks the pack against its hash, as it fetches Dawn. How packs are made and fetched comes with step 3 of the engine's [groundwork brief](https://github.com/EndlessL00p/MMOGED/blob/main/plan/Phase4ProductionRenderer/Groundwork.md).

## The look

Clean, futuristic cities. Each biome's town may have a flavour of its own, such as a science-fiction western in the desert. The engine's concept is a space habitat drawn realistically, so assets are realistic, not stylised.

## Layout

| Folder | Holds |
| --- | --- |
| `Materials/` | Surfaces: a folder for each, with its colour, normal and mask textures at 2048 × 2048 |
| `Kits/CleanCity/` | Modular building pieces for the clean, futuristic towns |
| `Kits/DesertWestern/` | The sci-fi frontier town |
| `Nature/` | Trees, plants and rocks |
| `Props/` | Street furniture, vehicles and other small things |
| `Source/` | What assets are made from: Blender files, generators' inputs. Not part of a pack |

A kit for another biome's town is a new folder under `Kits/`.

[Where assets come from](Sources.md) says which libraries may be used, and which kits are made here. [Making the kits](AssetsHandover.md) is the brief for whoever makes them: each piece's size and origin, the materials' names, the triangle budgets and the checks.

## Rules

1. **CC0 only, for anything taken from elsewhere.** Nothing with an attribution, share-alike or non-commercial term, and nothing whose licence cannot be read at its source.
2. **Every asset is in `Assets.yaml`,** with where it is from, who made it, its licence, the day it was fetched and what was changed. An asset without an entry does not belong here. Check the licence at the source when you add the asset, not from memory of the library.
3. **Assets made for this repository are CC0 too,** by the owner's decision of 19 December 2026: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), given to the public domain as the library assets are. They are entered as `Origin: Made`, with what they were made in and from. An asset made from others here names them, and all of those must be CC0 as well.
4. **Large and binary files are in Git LFS.** `.gitattributes` lists the kinds; add a kind there before adding its first file. Run `git lfs install` once after cloning.
5. **Names** follow the engine's: PascalCase folders and files, no spaces.
6. **Textures** are sources, not cooked: PNG, or EXR for HDR. The engine's cook compresses them for each target.

## A pack

A pack is a zip of everything but `Source/` and this repository's own documents, with `Assets.yaml` inside it, published as a release of this repository with its SHA-256. GitHub's own source archives leave LFS files out, so a pack is made by `Pack.py`:

```
python3 Pack.py --check          # every asset entered and CC0, and no LFS pointer left by a clone
python3 Pack.py 2                # the check, then Packs/MMOGEDSampleContent-2.zip and its .sha256
gh release create pack-2 Packs/MMOGEDSampleContent-2.zip Packs/MMOGEDSampleContent-2.zip.sha256
```

- **Covered:** a file has an entry of its own or its folder's. A glTF's buffers and images are the glTF's, so its `.bin` needs none.
- **The same bytes** from the same files on any machine, so a pack made again has the hash the engine pins.
- **The engine** names a pack by its version and hash in `cmake/MogDependencies.cmake`; a new pack is a new release, and the engine moves to it in a pull request of its own.
