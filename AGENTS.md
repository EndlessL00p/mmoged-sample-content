# Agent Guide

This repository holds the sample content of [MMOGED](https://github.com/EndlessL00p/MMOGED). Read [README.md](README.md) first: its rules are the rules here.

- If you are here to make kits or gather assets, [AssetsHandover.md](AssetsHandover.md) is your brief: what to make, its sizes, its triangle budgets and how it is checked.
- Add an asset and its `Assets.yaml` entry in the same commit. Read the asset's licence at its source before adding it, and take nothing that is not CC0. What is made here is CC0 too.
- Large and binary files go through Git LFS. Check `git lfs ls-files` shows a new binary before pushing it.
- One logical change per commit, with a short imperative subject and a body saying what was added and from where.
- This repository has no CI yet. Run `python3 Pack.py --check` before pushing: every asset has an entry, every entry is CC0, and no file is an LFS pointer.
