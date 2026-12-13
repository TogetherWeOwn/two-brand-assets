# Save me a seat

TWO Gaming LLC · Volume 2 · Private review · 13 December 2026

[Watch the chapter reel](proof/Seat.mp4) · [Browse the book](proof/Book.pdf) · [Cut the flipbook deck](proof/Deck.pdf) · [Open the first collection](../COLLECTION.md)

Download the movie to keep sound and chapter navigation. The book has clickable section titles on its cover. Pages 7 through 16 cover print assembly. Merchandise begins on page 17.

## Shorts

The three Blender productions use 12 poses per second. The other seven use 24 frames per second. Every MP4 plays at 24 fps with a stereo mix. Each GLB contains one animation. Use Blender for the original lighting and shader setup. For a drawn film, start with the named function in [ink.py](src/ink.py). Its companion SVG is a single editable pose with an embedded icon.

| Start | Short | Edit or reuse |
| --- | --- | --- |
| 0:00 | [Scoot over](film/F14.mp4) | [Blender](film/F14.blend) · [GLB](film/F14.glb) |
| 0:13.5 | [The last local](film/F15.mp4) | rail · [SVG](film/F15.svg) |
| 0:37 | [Crumbs](film/F16.mp4) | noir · [SVG](film/F16.svg) |
| 0:47.5 | [A technical tie](film/F17.mp4) | sports · [SVG](film/F17.svg) |
| 1:05 | [Lamp hours](film/F18.mp4) | moth · [SVG](film/F18.svg) · 8 second loop |
| 1:14.5 | [Cold open](film/F19.mp4) | [Blender](film/F19.blend) · [GLB](film/F19.glb) |
| 1:35 | [House rules](film/F20.mp4) | chalk · [SVG](film/F20.svg) |
| 1:49.5 | [Air mail](film/F21.mp4) | [Blender](film/F21.blend) · [GLB](film/F21.glb) |
| 2:17 | [Second skin](film/F22.mp4) | dance · [SVG](film/F22.svg) |
| 2:24.5 | [Draft 17](film/F23.mp4) | chat · [SVG](film/F23.svg) · portrait |

The [audio generator](src/mix.py) synthesizes the music, effects and vowel duet. It uses eSpeak NG for the race call. The Blender files are visual masters. To edit sound separately, call mix with the film number to create a stereo WAV.

## Printable prototypes

Each folder has individual STEP solids, STL and 3MF meshes, an assembly map, a Blender scene and an assembled GLB. Print one mesh format per part at 100% in millimeters. The book lists quantities. The color treatments show possible finishes. Check support requirements before printing. No physical tests have run.

[Dial](object/dial) · [Dice tower](object/switchback) · [Maze](object/both) · [Shutter](object/curtain) · [Scoreboard](object/score) · [Planter](object/planter) · [Flipbook](object/cinema) · [Bookends](object/dog) · [Keycap](object/summit) · [Stamp](object/press)

The [route](proof/route.png) traces an 8 mm ball in a horizontal section of the maze. The test checks planar clearance. It cannot predict rolling, flex or two-player coordination. The cover, ring hardware, wick, water cup and other accessories described in the book are separate.

## Merchandise

[Artwork](design) · [Canvas sizes and suggested blank colors](design/sizes.csv) · [Placement previews](proof/mock)

T01 through T10 are shirt fronts. H01 through H10 are hoodie backs. P01 through P10 cover the desk mat, mug, journal, tote, blanket, case, puzzle, socks, bookmark and sticker. The sock repeats both words on each leg. The mug wrap repeats the graphic on both faces.

Use the sRGB PNGs for fixed lettering. The editable SVGs use Liberation Sans, Serif and Mono. Install those fonts before editing. The artwork uses product dimensions chosen for review. The previews are illustrations made from the actual PNGs. Check the [provider template](https://help.printify.com/hc/en-us/articles/11240165642641-How-do-I-use-the-design-templates) and [file requirements](https://help.printify.com/hc/en-us/articles/4483617936657-What-type-of-print-files-does-Printify-require) before ordering. No provider, listing or sample order is attached.

## Rebuild

Use a fresh checkout. Regeneration overwrites outputs. Start at the repository root with Python 3.11 and the [library dependencies](../requirements.txt). Add PyMuPDF 2.2, FFmpeg, eSpeak NG, Cairo, PrusaSlicer 2.7.2, DejaVu and Liberation fonts. Use Blender 4.5.3 through bpy. The optional SPEECH variable points to the directory containing espeak-ng-data.

```bash
set -e
python V2/src/objects2.py
python V2/src/objects2.py --verify > V2/proof/slices.txt
python V2/src/gallery.py
cd V2
python src/path_test.py
python src/press.py
python src/mock.py
python src/stage.py 14
python src/stage.py 19
python src/stage.py 21
python src/portable.py
python src/ink.py 15 16 17 18 20 22 23
python src/poses.py
python src/mix.py
python src/reel.py
python src/book.py
python src/verify.py
```

To render a range from an existing scene, run `python src/render.py 14 1 36` from V2. The arguments select the film and inclusive first and last frames. Create the folder `../.cache/V2/14` first. The numbered frames and WAV files stay in the local cache.

[Film and artwork checks](proof/validation.txt) · [Motion comparisons](proof/poses.txt) · [Print imports](proof/imports.txt) · [Slicer output](proof/slices.txt) · [Route test](proof/route.txt)
