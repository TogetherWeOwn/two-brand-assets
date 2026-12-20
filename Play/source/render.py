"""Render a .blend without changing it. Usage: render.py project output_folder 1 36 80"""

import bpy as b, sys
from pathlib import Path

src, out, *frames = sys.argv[1:]
b.ops.wm.open_mainfile(filepath=str(Path(src).resolve()))
sc = b.context.scene
for f in frames:
    sc.frame_set(int(f))
    sc.render.filepath = str(Path(out, f"{Path(src).stem[0]}{int(f):03}.png").resolve())
    b.ops.render.render(write_still=True)
