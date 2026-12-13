# TWO Gaming LLC collection

[Watch all 13 in order](proof/TWO-13.mp4) · [Compare frames](proof/All-motion.jpg) · [Print guide](proof/TWO-Print-Guide.pdf) · [Gallery](proof/Collection.jpg)

## Motion

Each shot runs for 7.5 seconds at 24 fps. The reel has chapter markers and a name in the lower left. The individual videos have clean frames and stereo sound.

| Start | Video | Motion | Source | Engine |
| --- | --- | --- | --- | --- |
| 00:00 | [01 Relay](motion/Relay.mp4) | A mechanical dial opens. | [Blender](motion/Relay.blend) | [GLB](motion/Relay.glb) |
| 00:07.5 | [02 Fold](motion/Fold.mp4) | Black pieces hinge over paper. | [Blender](motion/Fold.blend) | [GLB](motion/Fold.glb) |
| 00:15 | [03 Perihelion](motion/Perihelion.mp4) | The ring collapses into a star. | [Blender](motion/Perihelion.blend) | [GLB](motion/Perihelion.glb) |
| 00:22.5 | [04 Foundry](motion/Foundry.mp4) | A hot stream fills the icon mold and cools. | [Blender](motion/Foundry.blend) | [GLB](motion/Foundry.glb) |
| 00:30 | [05 Overclock](motion/Overclock.mp4) | Circuit paths energize as the pieces snap into place. | [Blender](motion/Overclock.blend) | [GLB](motion/Overclock.glb) |
| 00:37.5 | [06 Singularity](motion/Singularity.mp4) | The mark spirals through a field of 650 fragments. | [Blender](motion/Singularity.blend) · [Fragments](motion/Singularity-FX.blend) | [GLB](motion/Singularity.glb) |
| 00:45 | [07 Resonance](motion/Resonance.mp4) | The strokes oscillate with the score. | [Blender](motion/Resonance.blend) | [GLB](motion/Resonance.glb) |
| 00:52.5 | [08 Frostbite](motion/Frostbite.mp4) | An ice shell grows and fractures. | [Blender](motion/Frostbite.blend) · [Crystals](motion/Frostbite-FX.blend) | [GLB](motion/Frostbite.glb) |
| 01:00 | [09 Assembly](motion/Assembly.mp4) | Four mechanical arms seat the strokes. | [Blender](motion/Assembly.blend) · [Arms](motion/Assembly-FX.blend) | [GLB](motion/Assembly.glb) |
| 01:07.5 | [10 Afterimage](motion/Afterimage.mp4) | Crossing pieces leave trails of light. | [Blender](motion/Afterimage.blend) | [GLB](motion/Afterimage.glb) |
| 01:15 | [11 Deepwater](motion/Deepwater.mp4) | The parts rise through bubbles and moving light. | [Blender](motion/Deepwater.blend) | [GLB](motion/Deepwater.glb) |
| 01:22.5 | [12 Voxel](motion/Voxel.mp4) | 5,058 cubes settle into the five strokes. | [Blender](motion/Voxel.blend) · [Cubes](motion/Voxel-FX.blend) | [GLB](motion/Voxel.glb) |
| 01:30 | [13 Eclipse](motion/Eclipse.mp4) | The turning symbol catches the edge of a moving sun. | [Blender](motion/Eclipse.blend) | [GLB](motion/Eclipse.glb) |

Start with the main Blender scene to edit the 22 meshes, materials, lights, camera and keys. Move the Turntable to move the whole mark. The cues at frames 70, 87 and 105 light the T, W and O. Frame 141 starts the hold on the original Logo 1.

The four FX scenes use matching cameras. Edit the arm parents or the fragment shape keys. The arrays share one mesh per scene. Separate loose parts on a duplicate at a chosen pose to reuse individual pieces. The GLBs carry one clip each with the core mesh transforms and static materials. Add light, camera, environment, effects and audio in your engine.

For studies 04 to 13, [series.py](src/series.py) sets the poses. [practical.py](src/practical.py) builds the additional 3D scenes. [looks.py](src/looks.py) composites the rendered passes and creates light, particles, surface patterns and stylized liquid effects. [score.py](src/score.py) synthesizes the music and sounds. See [build instructions](BUILD.md) for the full render.

## Print and assembly

Open the [illustrated guide](proof/TWO-Print-Guide.pdf) for measurements and orientation. Each file represents one part in millimeters. Choose either STL or 3MF. Print one of each file unless the list specifies a quantity. Use STEP for solid editing. The [assembled Blender scenes and GLBs](models/Desk) use meters and show suggested finishes. The slicer files contain geometry only.

| Design | Files | Print list |
| --- | --- | --- |
| 01 to 03 | [Original parts](prints) | KeyTag, Medallion, DeskPlate |
| 04 Headphone stand | [Parts](prints/Desk/headphone) | Foot, Spine, Saddle |
| 05 Controller stand | [Parts](prints/Desk/controller) | Plinth, two copies of Cradle |
| 06 Phone dock | [Part](prints/Desk/phone) | Dock |
| 07 Coaster set | [Parts](prints/Desk/coasters) | Caddy, four copies of Coaster |
| 08 Desktop organizer | [Part](prints/Desk/organizer) | Valet |
| 09 Illuminated sign enclosure | [Parts](prints/Desk/lamp) | Housing, LightFace |
| 10 Gaming trophy | [Parts](prints/Desk/trophy) | Podium, Laurel |
| 11 Cable organizer | [Part](prints/Desk/cables) | Comb |
| 12 Storage box | [Parts](prints/Desk/chest) | Case, Cover |
| 13 Orbit sculpture | [Parts](prints/Desk/sculpture) | Pedestal, Orbit |

The longest bed dimension is 201 mm for the headphone spine. Check the bed margin with your brim and machine profile. The socket clearance is 0.35 mm per side. Test fit and load before use. The stands assume generic device shapes. The sign rests face up with a loose insert. Supply your own lighting and retention hardware. Check the dock relief and cover recess in your slicer. Color boundaries may require painting or multiple materials.

[objects.py](src/objects.py) sets the dimensions for designs 04 to 13. Each placement file lists the part, XYZ rotations in degrees and XYZ translation in millimeters. The generator checks the assembled parts for intersections. The gallery moves one coaster and the lid aside for visibility.

## Evidence

- [All animation poses, effects scenes and product sizes](proof/collection.txt)
- [Video decode and chapter checks](proof/all-video.txt)
- [Foreground and final artwork checks](proof/series-frames.txt)
- [Product imports](proof/desk-imports.txt)
- [Slicing for designs 04 to 13](proof/desk-slicing.txt) and [01 to 03](proof/slicing.txt)

These are digital prototypes. Physical samples, load limits, device fit, light transmission and printed finishes remain unverified.
