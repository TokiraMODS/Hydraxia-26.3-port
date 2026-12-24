# Hydraxia — 26.3 Port

Port of **Hydraxia: A Winterland's Fantasy** (Jaddot) — the winter-themed Terra
overworld generation pack — to **Terra 26.3** (Minecraft 26.x).

The original pack (v0.2.2) targeted Terra 6.2 / Minecraft 1.19.x. This port
updates it to the Terra 26.3 environment.

## What changed in this port

- **`pack.yml`** — updated to the Terra 26.3 addon set (`biome-provider-pipeline`
  3.+, `biome-provider-extrusion` 2.+, plus the 26.3 attribute / number-predicate /
  structure-block-shortcut / terrascript-function-sampler / locator-slant-noise-3d
  addons), added the 26.3 `slant: calculation-method: DotProduct` setting, and
  removed the legacy top-level `blend:` block (26.3 uses provider-level blending).
- **Block IDs** — audited all 204 vanilla block IDs used across the pack against
  current 26.x packs: every ID is still valid, so no block renames were required.
  Block-state syntax in structures (`.tesf`) is unchanged and compatible.
- **Biome distribution** — provider `blend` block brought up to the 26.3 shape
  (`amplitude` / `resolution` added); the pipeline itself (EXTRUSION + PIPELINE
  with REPLACE_LIST / FRACTAL_EXPAND / SMOOTH stages) is unchanged and valid in
  26.3.
- **Bug fixes carried over from the original pack** — fixed the `entites:` typo
  (should be `entities:`) in 9 underground-woodlands cavern biomes, and the
  `postplacement:` feature category in `drafty_streams.yml` (mapped to the
  `postprocessors` stage). Also fixed a duplicate YAML anchor in
  `amethyst_cluster_strips.yml`.
- **Version** bumped to 1.0.0 (port release).

Everything else — 90+ biomes (including 29 cave biomes), features, palettes,
samplers, functions, and 160 terrascript structures — carries over unchanged,
since the pack's config schema and terrascript structure format are compatible
with 26.3.

## Layout

- `pack.yml` — pack manifest (Terra 26.3)
- `biomes/` — biome, equation, and ore definitions
- `biome_distribution/` — biome distribution pipeline (source, stages, cavern extrusions)
- `features/` — feature configs (landforms, trees, flora, ores, deposits, snow, …)
- `palettes/` — terrain palettes
- `samplers/`, `functions/` — shared samplers and terrascript functions
- `structures/` — terrascript structures (`.tesf`)
- `tools/validate_pack.py` — sanity checker (YAML integrity + reference resolution)
- `PACK_README.md` — the original pack's readme

## Install

**Important:** Terra requires `pack.yml` to sit at the **root of the zip**. A
GitHub "Download ZIP" (or zipping the folder itself) wraps everything in a
top-level folder and Terra will fail with `No pack.yml found in ...zip`.

Build a correct zip with:

```
./build-pack.sh        # produces Hydraxia-26.3.zip with pack.yml at its root
```

Then drop `Hydraxia-26.3.zip` into your `plugins/Terra/packs/` directory and
reload Terra (or select **HYDRAXIA** as the active config pack). Alternatively,
extract the zip into the packs directory and select the extracted folder.

## Validation

```
python3 tools/validate_pack.py .
```

Checks that every YAML file parses and that all internal references (biome
`extends`, feature/palette/structure references, `$file.yml:key` refs) resolve.

## Credits

Original pack and all content by **Jaddot** (Jaddotish/Hydraxia, GPL-3.0).
Port to Terra 26.3 based on the original source, cross-checked against
PolyhedralDev/TerraOverworldConfig and PolyhedralDev/Tartarus (26.3-era packs).
