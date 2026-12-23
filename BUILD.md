# Rebuild or verify the library

The shipped files work independently of Python. To regenerate them, use a fresh working copy. Generators overwrite their outputs, including any manual changes to the Blender scenes.

## Environment

The build used Ubuntu 24.04 on x86-64, CPython 3.11, Blender's bpy 4.5.3 package, Cairo, FFmpeg with libx264 and PrusaSlicer 2.7.2. Run commands at the repository root with the system programs on PATH. The render uses CPU Cycles.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
sha256sum -c proof/originals.sha256
```

The optional archive comparison accepts a path to the original ZIP as the argument to src/origins.py. The checksums cover all 24 original AI, EPS and SVG files.

## Generate assets

```bash
python src/merch.py
python src/physical.py
python src/product.py
python src/studio.py
python src/motion.py
python src/game.py
python src/validate.py
```

Edit JOBS in src/physical.py to change print sizes. Keep the relief within the backing and confirm clearance around the bore. The generator uses the original cubic curves for the relief. It removes a tiny retraced edge in the H before creating the solid. The cutting profiles and digital meshes sample each cubic in 24 steps. The bevel modifier rounds the digital edges.

Use src/art.py for path identities and gradient coordinates. Use src/studio.py for the extrusion, material and light setup. Use src/motion.py for poses and camera moves. Keep a copy of the original gradient image if you change the studio materials. The script reuses the existing PNG when present.

## Render a study

```bash
python src/sound.py
python src/render.py Relay
python src/inspect_frames.py Relay
python src/finish.py Relay
```

Repeat the last three commands with Fold and Perihelion. The renderer writes transparent frames to .cache. The compositor holds frame 141 through frame 180. If you animate the hold, adjust the frame cap in render.py and finish.py. The compositor expects 1280 × 720 at 24 fps. To render a single test frame, append its number to both the render and finish commands.

Run the following command after all three cuts exist. It writes TWO-Review.mp4 one directory above the repository and a contact sheet in proof.

```bash
python src/reel.py
```

## Verify a handoff

- Run src/validate.py to open each Blender file and import the static models into cleared Blender scenes. It compares projected triangles with the sampled path outlines and checks the expected materials and UVs.
- Run src/game.py to regenerate the animated GLBs and compare nine poses per clip after import.
- Run the following to check the existing printable files. PrusaSlicer writes temporary test toolpaths and removes them after inspection.

```bash
python src/physical.py --check-only
```

The frame report compares the alpha silhouette of the closing pose with the corresponding transparent merch image. IoU is the overlapping area divided by the combined area. Sampling, antialiasing and edge rounding affect this pixel measure. The separate import report measures geometry before rasterization.

The checks cover the supplied files in Blender and PrusaSlicer. They do not establish native Adobe compatibility, rendering in a particular game engine, printer tolerances or placement on a specific Printify product.

## Build studies 04 to 13 and the full review set

Use the environment above and install the DejaVu Sans fonts in the standard Ubuntu directory. Keep the first three videos and the original print and merch files in place. Start at the repository root. The following commands overwrite the generated files.

```bash
set -e
mkdir -p .cache
python src/objects.py
python src/objects.py --verify > proof/desk-slicing.txt
python src/catalog.py > .cache/products.log
grep '^PRODUCT' .cache/products.log > proof/desk-imports.txt
python src/guide.py
python src/series.py
shots="Foundry Overclock Singularity Resonance Frostbite Assembly Afterimage Deepwater Voxel Eclipse"
for shot in $shots
do
    python src/render.py "$shot"
done
python src/hold.py
python src/inspect_frames.py $shots > proof/series-frames.txt
python src/practical.py
python src/score.py
python src/looks.py --test
python src/looks.py
python src/review.py
python src/verify_collection.py
cp ../TWO-13.mp4 ../TWO-Print-Guide.pdf proof/
```

For one shot, pass its name to series.py, render.py, hold.py and looks.py. Rebuild the matching effects pass with practical.py for Singularity, Frostbite, Assembly or Voxel. The scores go in .cache as stereo WAV files. The compositor uses the first 141 frames, including a 16-sample closing plate. It holds that frame through frame 180. The test sheet is .cache/looks.jpg.

The guide and reel generators write one directory above the repository. The final copy command puts both in proof for distribution. Run verify_collection.py against existing scenes and GLBs without rendering to check the files independently.

## Check the brand rules

These commands need Python 3.10 or later and no packages. None of them changes a file.

```bash
python brand/brand.py check
python -m unittest discover -s brand
```

The check prints one line per test. It exits with an error if the default logo, a locked logo file, a source file or a signature breaks a rule. A `HELD` design breaks a rule that is already recorded in [defaults.json](brand/defaults.json). It cannot pass a production review until corrected artwork replaces it and you remove its hold.

| Task | Command |
| --- | --- |
| Print the default logo file | `python brand/brand.py logo` |
| Print the icon for a light background | `python brand/brand.py logo Icon light` |
| Check that an SVG in another project carries Logo 1 or Icon 1 | `python brand/brand.py match path/to/logo.svg` |
| Start a review sheet with the concept's fixed answers | `python brand/brand.py sheet T06 > T06.md` |
| Check a sheet before Rick sees it | `python brand/brand.py review T06.md show` |
| Check a sheet before production or after launch | `python brand/brand.py review T06.md production` or `launch` |

The lock starts from the logo files at commit `bb99d2e`. That baseline records what the files were. It does not record an approval.

Get Rick's approval before you change the logo, icon or colors. After Rick approves a change, follow these steps:

1. Update the hash in [locked.sha256](brand/locked.sha256) or [originals.sha256](proof/originals.sha256).
2. Run the check. It prints the new lock value.
3. Add an entry with Rick's approval, its date and that value to `approvals` in [defaults.json](brand/defaults.json).

[rules.json](brand/rules.json) keeps each of the 22 rules word for word. `covered_by` names the default, check or review field that carries the rule. The check fails if one of those names no longer exists.
