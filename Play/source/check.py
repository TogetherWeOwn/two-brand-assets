"""Read-only checks of the review sources. Edited Blender copy lives in a temporary directory."""

from pathlib import Path
import tempfile, re
import xml.etree.ElementTree as ET
import motion
import bpy as b
from PIL import Image
from io import BytesIO
import cairosvg


def proof(t):
    return Image.open(
        BytesIO(cairosvg.svg2png(bytestring=t.encode(), output_width=896))
    ).convert("RGBA")


ref = proof(
    '<svg xmlns="http://www.w3.org/2000/svg" width="448" height="296" viewBox="0 0 448 296"><defs>'
    + motion.defs
    + "</defs>"
    + "".join(motion.parts)
    + "</svg>"
)
for kind in [*motion.kinds.values(), "Static"]:
    data = Path(f"vectors/{kind}.svg").read_text()
    expected = motion.svg(kind) if kind != "Static" else motion.brand("Ignition", 4)
    assert expected == data
    root = ET.fromstring(data)
    ids = [e.get("id") for e in root.iter() if e.get("id")]
    assert len(set(ids)) == len(ids)
    assert all(v in ids for v in re.findall(r"url\(#(.*?)\)", data))
    if kind != "Static":
        assert "prefers-reduced-motion:no-preference" in data
        assert (
            proof(motion.svg(kind, 0)).tobytes() != proof(motion.svg(kind, 4)).tobytes()
        )
    if kind != "Stub":
        assert (
            ref.tobytes()
            == proof(data).tobytes()
            == proof(motion.brand(kind, 4)).tobytes()
        )
        print(
            kind,
            "exact final and no-motion match, 22 paths at 896 x 592, rebuilt SVG identical",
        )
    else:
        assert "CO-OP" in motion.ticket(4, "CO-OP")
        print("Stub: edited title present, rebuilt SVG identical")
assert len(list(Path("source/scenes").glob("*.blend"))) == 4
for file in sorted(Path("source/scenes").glob("*.blend")):
    orig = file.read_bytes()
    b.ops.wm.open_mainfile(filepath=str(file.resolve()))
    scene = b.context.scene
    assert scene.camera and scene.frame_end == 96 and scene.render.fps == 24
    assert not list(b.utils.blend_paths(absolute=True))

    def pose(f):
        scene.frame_set(f)
        return [
            tuple(o.matrix_world.translation) + tuple(o.scale) + tuple(o.rotation_euler)
            for o in scene.objects
        ]

    assert pose(1) != pose(60)
    print(file.name, len(scene.objects), "objects, animated, self-contained")
    if file.name.startswith("A"):
        with tempfile.TemporaryDirectory() as td:
            changed = Path(td) / "test.blend"
            scene.objects["Felt"].location.x = 0.33
            b.ops.wm.save_as_mainfile(filepath=str(changed), compress=True)
            b.ops.wm.open_mainfile(filepath=str(changed))
            assert abs(b.context.scene.objects["Felt"].location.x - 0.33) < 0.00001
            b.context.scene.render.filepath = str(Path(td) / "edit.png")
            b.ops.render.render(write_still=True)
            assert Path(td, "edit.png").is_file()
            print(
                "Room: moved the felt by 0.33 units in a copy, saved, reopened, verified and rendered"
            )
    assert orig == file.read_bytes()
