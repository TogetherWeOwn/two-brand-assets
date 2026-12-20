# Review checks • 20 December 2026

Base artwork revision bb99d2e. CPython 3.11, Blender 4.5.3 Cycles CPU. These are review renders, with no live integration.

* Reopened all four delivered projects. A, B, D and E contained 120, 87, 120 and 56 objects respectively. All had a camera, changed poses between frames 1 and 60, and no external file paths.
* Saved a copy of A with Felt shifted by 0.33 units. Reopened the copy, read its position, rendered a PNG and checked the delivered file was unchanged.
* Regenerated the four Blender projects into another directory. Compared rendered frame 41 with the original 720 × 720 RGB render. Maximum absolute channel differences on the 0 to 255 scale were A 0, B 1, D 0, E 0.
* Rebuilt the five SVG files and compared their contents exactly. Tested a different ticket title. Checked SVG parsing, unique IDs and referenced paint and clip definitions.
* Compared each final sampled logo and each SVG fallback with the original Logo 1 artwork on the same 896 × 592 canvas, including alpha. All pixels matched. Opening frames differed from final frames. Native browser playback was not tested.
* Decoded the MP4s and inspected representative frames. Play contains 768 frames at 1280 × 720. Logos contains 96 frames at 1440 × 480. Both are silent H.264 at 24 fps.

Run source/check.py for the project, edit, SVG rebuild and final artwork checks. For the frame comparison, render frame 41 from the saved and regenerated scenes into separate directories. Render noise can vary by build and hardware.
