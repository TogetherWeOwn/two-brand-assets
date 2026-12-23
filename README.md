# TWO Gaming LLC · Logo 1

Private source library and motion studies for review · December 13, 2026

[Volume 2 · Save me a seat](V2/README.md) · [Ten new shorts](V2/proof/Seat.mp4) · [Print and merchandise guide](V2/proof/Book.pdf)

[Watch the 13 chapter reel](proof/TWO-13.mp4) · [Print guide](proof/TWO-Print-Guide.pdf) · [All scenes and print parts](COLLECTION.md)

Download the MP4 for sound and chapters. The first new study starts at 00:22.5. Each row below shows one shot in reel order. All 13 are review copies.

![Power, transformation, three letter cues and Logo 1](proof/All-motion.jpg)

![The 13 print designs](proof/Collection.jpg)

## First three studies

[Relay](motion/Relay.mp4) · [Fold](motion/Fold.mp4) · [Perihelion](motion/Perihelion.mp4) · [Compare six frames](proof/Sequence.jpg)

**Relay** turns three curved pieces of the power ring inward. Light picks out the T, then the W, then the O. **Fold** uses the original black artwork, staggered hinges and shadows. **Perihelion** pulls the ring into a point of light and spins it back out. Each study has its own synthesized stereo track.

## Start with the asset you need

| Use | Open | What you can edit |
| --- | --- | --- |
| Animation | [Relay](motion/Relay.blend), [Fold](motion/Fold.blend) or [Perihelion](motion/Perihelion.blend) | Meshes, materials, lights, camera and keyframes in Blender 4.5 |
| Still or new scene | [Icon](models/Icon.blend), [Logo](models/Logo.blend), [Power](models/Power.blend) or [Wordmark](models/Wordmark.blend) | Select individual parts in the Outliner. Adjust depth along local Z or change the bevel modifier. |
| Game or website | [Static GLB](models/Logo.glb) or [animated GLB](motion/Relay.glb) | Load one file. Play the animation once and hold the final pose. |
| Print on demand | [Artwork](merch) | Choose a transparent SVG, PNG or PDF. The original AI and EPS files live in [originals](originals). |
| 3D printer | [Key tag](prints/KeyTag.3mf), [medallion](prints/Medallion.3mf) or [desk plate](prints/DeskPlate.3mf) | Use the STEP solids in CAD or adjust the dimensions in [physical.py](src/physical.py). |
| Vinyl or laser | [Cutting profiles](cut) | Use the closed DXF polylines or filled SVG outlines. |

## Edit one of the first three shots

Open the scene in Blender and press Numpad 0 for camera view if needed. Use rendered mode for the animated materials. The scene renders the moving foreground with transparency. [finish.py](src/finish.py) adds the backgrounds, shadows, glow and particle effects. [sound.py](src/sound.py) creates the audio. The MP4 combines these layers.

| Frame at 24 fps | Action | Pieces |
| --- | --- | --- |
| 1 | Power | Left, Right, Bow and Stem |
| 70 | Together | Crown and Stem |
| 87 | We | Left, Right and Bow |
| 105 | Own | Crown, Left, Bow and Right |
| 141 through 180 | Hold Logo 1 | Five icon pieces and 17 wordmark parts |

Change the keys on Turntable for the whole mark. Adjust an individual part for local motion. The camera pulls back to include the wordmark. The game clips contain the mesh transforms and static materials. Supply the camera, lighting, sound and effects in the target engine. Frame about 5.6 units of width with extra space on either side. The final mark centers about 0.72 units below the pivot.

The models use the original SVG contours. The standalone icon and full logo have slightly different crown coordinates in the supplied Illustrator exports. Each model keeps its own source. The motion studies resolve to the full logo. The power symbol is an original arrangement of the same parts.

GLB embeds its texture. Keep each separate glTF with its matching BIN and TWO-gradient.png. FBX files include the texture. Use the same PNG if a reader drops the embedded material. The portable models stand upright. Blender source scenes face the camera along positive Z. Real-world print dimensions apply only to the fabrication files.

## Prepare merchandise

Use **night** on dark surfaces and **day** on light surfaces. Both retain the orange, pink and purple gradient, including the two bars on the E letters. **ink** and **paper** use the original near-black and near-white fills. Check white artwork against a dark background.

The transparent sRGB PNGs are 4,800 pixels wide with a small clear margin. At 300 pixels per inch the canvas spans 16 inches. Use a vector for larger output. Select a product and provider in Printify, check its print area and bleed, then preview placement on the actual garment color. These are general artwork files. No product template, embroidery digitization, sample order or storefront listing is included. [Printify file guidance](https://help.printify.com/hc/en-us/articles/4483617936657-What-type-of-print-files-does-Printify-require)

## Make one of the first three samples

![Simulated two-color print of the three STL files](proof/Prints.png)

The image shows a Blender render of the STL geometry. Each model is a single solid. Print flat with the relief facing up. For a second filament color, change after the final base layer. Confirm the transition in the slicer preview.

| Part | Size in mm | Base | First raised layer at 0.2 mm |
| --- | --- | --- | --- |
| Key tag with 4.4 mm hole | 48 × 48 × 4.2 | 3 mm | 16 |
| Medallion | 98 × 98 × 4.6 | 3 mm | 16 |
| Desk plate | 176 × 113.43 × 4.6 | 3.2 mm | 17 |

The 3MF and STL files contain geometry. Select your own machine and filament profiles. Test slicing used a 0.4 mm nozzle, 0.2 mm layers including the first layer, and 15% infill. Check the key ring clearance and the narrow gaps on a physical sample before making a batch.

Cut files are 80 mm wide for the icon and 240 mm for the full logo. The T is a single outline. Use transfer tape to register separate pieces. The counters and detached strokes need a backing for a rigid sign. Set kerf and tooling for your material.

## Brand defaults and review

[Defaults](brand/defaults.json) · [Rules](brand/rules.json) · [Review sheet](brand/REVIEW.md) · [Commands](BUILD.md#check-the-brand-rules)

Logo 1 is the default for all TWO Gaming LLC branding, including TWO web and TWO bot. H05 is held. Its back artwork still carries a logo, and this library has no front artwork for it.

## Source and verification

[Rebuild instructions](BUILD.md) · [Import checks](proof/imports.txt) · [Animation checks](proof/game.txt) · [Slice checks](proof/slicing.txt) · [Artwork checks](proof/artwork.txt) · [Video checks](proof/video.txt)

The original artwork comes from Together_We_Own_Final_Files.zip. The code creates the new animation without Adobe project files or external footage. Rick retains approval over changes to the logo, icon and colors. See [the full collection](COLLECTION.md) for studies 04 to 13.
