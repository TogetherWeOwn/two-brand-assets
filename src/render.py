"""Render transparent plates from saved Blender scenes."""

import bpy, sys
from pathlib import Path

name = sys.argv[1]
folder = Path(".cache", name).resolve()
folder.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.open_mainfile(filepath=str(Path("motion", name + ".blend").resolve()))
s = bpy.context.scene
s.render.filepath = str(folder) + "/####"
s.render.threads_mode = "FIXED"
s.render.threads = 20
s.render.use_persistent_data = True
if len(sys.argv) > 2:
    for frame in map(int, sys.argv[2:]):
        s.frame_set(frame)
        s.render.filepath = str(folder / f"{frame:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    s.frame_end = 141
    bpy.ops.render.render(animation=True)
