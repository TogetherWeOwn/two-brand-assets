# TWO / Play
Eight silent motion studies for creative review. No change to TWO Web or TWO Bot.

[Watch all eight](review/Play.mp4) · [Compare the logos](review/Logos.mp4) · [Edit the scenes](source/scenes) · [SVG files](vectors)

![Eight sampled frames](review/Play.jpg)

Download the MP4s for playback. Open `vectors/Compare.html` locally alongside its SVGs for native playback on a dark background. Each SVG carries its CSS and artwork, runs once and holds. Reduced motion or an unsupported media query leaves the completed artwork visible. Use separate image files when showing several together, as inline copies share internal identifiers. The [static logo](vectors/Static.svg) is for dark backgrounds.

| Reel | Project | Start here |
|---|---|---|
| 0:00 | [A · Room for one?](source/scenes/A-Room.blend) | Select Chair under Place 1. Its local Y controls the invitation. Compare frames 46 and 80. |
| 0:04 | [B · Side B](source/scenes/B-Side-B.blend) | Edit the two headphone groups, plugs, cable points and meter bars. The bar movement is illustrative. |
| 0:08 | [C · Friday night stub](vectors/Stub.svg) | Edit event, day and hour in ticket() or the SVG text. Game Night, Friday and 8 PM CT are samples. The barcode is decorative. |
| 0:12 | [D · Pocket change](source/scenes/D-Pocket.blend) | Move the TWO token group or edit FREE. Inspect the release at frame 17 and catch at 68. |
| 0:16 | [E · Worn in](source/scenes/E-Worn.blend) | Scale keys on the enamel inlays add progress at frames 13, 36 and 59. Try a thumbnail before committing to this treatment. |
| 0:20 | [F · Ignition](vectors/Ignition.svg) | The power switch opens into Logo 1. T, W and O lead the wordmark. |
| 0:24 | [G · Current](vectors/Current.svg) | Adjust the sweep in the pulse group and the reveal timings in brand(). |
| 0:28 | [H · Assembly](vectors/Assembly.svg) | Adjust the five pivots and stagger in brand(). |

## Edit and rebuild

Open a scene in Blender 4.5.3, select the camera view with Numpad 0 and scrub frames 1 to 96. Each scene includes its camera, geometry, animation, lighting and materials. The three logos use the 22 paths and seven gradients from [Logo 1](../merch/Logo-night.svg). The Blender signatures use the original Icon 1 contours. The ticket is editable SVG with CSS and Python source. After Effects was unavailable.

The saved Blender files are the masters for the reel. Save edits in a copy and point the render command at that copy. The optional [scene generator](source/stage.py) reconstructs the original studies and cannot recover later manual changes. Always target a fresh folder. For the SVGs, [motion.py](source/motion.py) owns the timings and artwork layout. Hand edits to exported SVG files need the equivalent change there to appear in video. The reel samples the same keyframes in Python, so it is independent of browser playback.

The commands below run from Play on Linux with Python 3.11, FFmpeg with libx264, Cairo and DejaVu Sans and Mono installed. Keep the parent folders in the source archive. Python is unnecessary for normal Blender or SVG editing.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python source/check.py
# Rebuild the reel, comparison, contact sheet and vectors into a NEW directory.
bash source/rebuild.sh scratch
# Or rebuild just the original 3D studies in a fresh directory.
mkdir new-scenes && DEST=new-scenes python source/stage.py table duo arcade controller
# Render individual frames from a saved scene.
python source/render.py source/scenes/A-Room.blend stills 1 46 80
```

[Verification notes](review/Checks.md)
