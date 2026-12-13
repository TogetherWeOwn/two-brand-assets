"""Final print registration pass at the same sampling rate as the first reel."""

from series import B, NAMES, Path
import sys

for name in sys.argv[1:] or NAMES:
    B.ops.wm.open_mainfile(filepath=str(Path("motion", name + ".blend").resolve()))
    sc = B.context.scene
    sc.cycles.samples = 16
    sc.frame_set(141)
    sc.render.filepath = str(Path(".cache", name, "0141.png").resolve())
    B.ops.render.render(write_still=True)
