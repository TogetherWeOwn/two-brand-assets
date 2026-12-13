import bpy as b, sys
from pathlib import Path

j, l, h = map(int, sys.argv[1:4])
b.ops.wm.open_mainfile(filepath=str(Path(f"film/F{j}.blend").resolve()))
s = b.context.scene
for f in range(l, h + 1):
    s.frame_set(f)
    s.render.filepath = str(Path(f"../.cache/V2/{j}/{f:04}.png").resolve())
    b.ops.render.render(write_still=True)
print("COMPLETE", j, l, h)
