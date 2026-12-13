"""Desk collection. Dimensions in mm. Each part is modelled in its bed orientation."""

import cadquery as cq
from physical import Piece, build
import trimesh, tempfile, subprocess, sys
from pathlib import Path
from functools import lru_cache

DIR = Path("prints/Desk")
GAP = 0.35  # clearance per side for removable parts
O = (0, 0, 0)


def block(w, d, h, r=0, x=0, y=0, z=0):
    a = cq.Workplane("XY").box(w, d, h, centered=(True, True, False))
    if r:
        a = a.edges("|Z").fillet(r)
    return a.val().translate((x, y, z))


def disk(r, h, x=0, y=0, z=0):
    return cq.Solid.makeCylinder(r, h, (x, y, z))


def outline(pts, h):
    return cq.Workplane("XY").polyline(pts).close().extrude(h).val()


@lru_cache(None)
def icon(width, height):
    # Reuse the master Bezier faces without the circular backing.
    plaque = build(Piece("insert", "Icon", width, 4, 3, height + 0.2))
    return plaque.cut(block(width + 12, width + 12, 4, z=-1)).translate((0, 0, -3))


def stamp(a, w, z, x=0, y=0, depth=1.2, engrave=False):
    shape = icon(w, depth).translate((x, y, z - depth if engrave else z - 0.2))
    return (a.cut(shape) if engrave else a.fuse(shape)).clean()


def socket(w, d, h, x=0, y=0, z=0):
    return block(w + GAP * 2, d + GAP * 2, h, x=x, y=y, z=z)


def place(a, rot, where):
    for axis, ang in zip(((1, 0, 0), (0, 1, 0), (0, 0, 1)), rot):
        if ang:
            a = a.rotate(O, axis, ang)
    return a.translate(where)


def headphone():
    foot = block(144, 112, 14, 24).cut(socket(48, 12, 16, z=3))
    column = outline(
        [
            (-24, 0),
            (24, 0),
            (24, 17),
            (14, 43),
            (14, 130),
            (34, 161),
            (34, 201),
            (-34, 201),
            (-34, 161),
            (-14, 130),
            (-14, 43),
            (-24, 17),
        ],
        12,
    )
    column = stamp(column, 41, 12, y=168)
    saddle = block(100, 58, 14, 12).cut(socket(68, 12, 12, z=4))
    yield "Foot", foot, O, O
    yield "Spine", column, (90, 0, 0), (0, 6, 3)
    yield "Saddle", saddle, (180, 0, 0), (0, 0, 208)


def controller():
    base = block(150, 106, 12, 20)
    for x in (-46, 46):
        base = base.cut(socket(10, 76, 11, x, 0, 3))
    yield "Plinth", stamp(base, 48, 12, y=-9), O, O
    # XY is the side elevation. The cradle rises toward the rear.
    cheek = outline(
        [
            (-38, 0),
            (38, 0),
            (38, 73),
            (32, 79),
            (25, 79),
            (13, 42),
            (-21, 32),
            (-29, 46),
            (-38, 46),
        ],
        10,
    )
    for x in (-51, 41):
        yield "Cradle", cheek, (90, 0, 90), (x, 0, 3)


def phone():
    # Raised deck with an open centre channel for a charging lead.
    base = block(94, 90, 6, 12)
    for x in (-26, 26):
        base = base.fuse(
            block(30, 26, 19, 4, x, -13, 5), block(30, 6, 12, 2, x, -23, 23)
        )
    back = block(82, 12, 98, 4, 0, 6, 5)
    # Lean away from the screen, pivot at the deck.
    back = back.rotate((0, 0, 5), (1, 0, 5), -11).translate((0, 0, -1))
    mark = (
        place(icon(53, 1.2), (90, 0, 0), (0, 0.2, 67))
        .rotate(O, (1, 0, 0), -11)
        .translate((0, 0, 4))
    )
    yield "Dock", base.fuse(back.fuse(mark)).clean(), O, O


def coasters():
    holder = disk(55, 30).cut(disk(50, 31, z=4), block(64, 120, 31, z=4))
    yield "Caddy", holder, O, O
    tile = stamp(disk(48, 5), 73, 5, depth=0.8, engrave=True)
    for j in range(4):
        yield "Coaster", tile, O, (0, 0, 4 + 5 * j)


def organizer():
    tray = block(182, 108, 19, 13)
    tray = tray.cut(block(94, 100, 21, 10, -40, 0, 4), block(72, 46, 22, 6, 51, -27, 4))
    tray = tray.fuse(block(80, 54, 60, 10, 51, 27, 17))
    for x in (32, 70):
        tray = tray.cut(block(34, 46, 80, 7, x, 27, 4))
    yield "Valet", stamp(tray, 61, 4, -40), O, O


def lamp():
    shell = disk(78, 34).cut(
        disk(72, 36, z=3), disk(75 + GAP, 6, z=30), block(11, 18, 40, y=77, z=4)
    )
    yield "Housing", shell, O, O
    yield "LightFace", stamp(disk(75, 4), 126, 4, depth=1.8), O, (0, 0, 30)


def trophy():
    base = (
        block(112, 72, 10, 15)
        .fuse(block(90, 56, 11, 10, z=9), block(72, 38, 10, 8, z=19))
        .cut(socket(46, 10, 20, z=13))
    )
    face = outline(
        [
            (-23, 0),
            (23, 0),
            (23, 19),
            (11, 49),
            (39, 81),
            (64, 121),
            (47, 157),
            (0, 173),
            (-47, 157),
            (-64, 121),
            (-39, 81),
            (-11, 49),
            (-23, 19),
        ],
        10,
    )
    for s in (-1, 1):
        face = face.cut(
            outline([(s * 15, 62), (s * 37, 85), (s * 25, 81)], 13).translate(
                (0, 0, -1)
            )
        )
    yield "Podium", base, O, O
    yield "Laurel", stamp(face, 77, 10, y=120, depth=2), (90, 0, 0), (0, 5, 13)


def cables():
    bar = block(158, 55, 14, 12)
    for x in (-66, -48, -30, 30, 48, 66):
        bar = bar.cut(block(6, 23, 16, x=x, y=-19, z=-1), disk(4.5, 16, x, -9, -1))
    yield "Comb", stamp(bar, 37, 14), O, O


def chest():
    tub = block(134, 94, 58, 14).cut(block(126, 86, 60, 10, z=4))
    # lid prints top down. Recess the artwork for a flat print.
    lid = block(134, 94, 4, 14).fuse(
        block(126 - 2 * GAP, 86 - 2 * GAP, 7, 10 - GAP, z=3).cut(
            block(119, 79, 8, 7, z=3)
        )
    )
    lid = lid.cut(icon(66, 1).translate((0, 0, -0.2)))
    yield "Case", tub, O, O
    yield "Cover", lid, (180, 0, 0), (0, 0, 62)


def sculpture():
    # Open halos tie together the five strokes. A rectangular tenon fits the foot.
    base = block(152, 63, 13, 16).cut(socket(50, 6, 12, z=3))
    halo = disk(76, 6, y=90).cut(disk(60, 8, y=90, z=-1))
    halo = halo.fuse(block(50, 26, 6, y=13), block(14, 79, 6, y=123)).clean()
    halo = halo.fuse(icon(144, 13.8).translate((0, 90, 0))).clean()
    yield "Pedestal", base, O, O
    yield "Orbit", halo, (90, 0, 0), (0, 3, 3)


GROUPS = [
    headphone,
    controller,
    phone,
    coasters,
    organizer,
    lamp,
    trophy,
    cables,
    chest,
    sculpture,
]


def produce(g):
    group = DIR / g.__name__
    group.mkdir(parents=True, exist_ok=True)
    solids = []
    for name, m, rot, pos in g():
        m = m.clean()
        assert m.isValid() and len(m.Solids()) == 1, (name, len(m.Solids()))
        assert abs(m.BoundingBox().zmin) < 0.02, (name, m.BoundingBox().zmin)
        a = place(m, rot, pos)
        for _, b, *_ in solids:
            overlap = a.intersect(b).Volume()
            assert overlap < 0.001, (name, overlap)
        if name not in [s[0] for s in solids]:
            path = group / name
            cq.exporters.export(m, str(path) + ".step")
            m.exportStl(
                str(path) + ".stl",
                tolerance=0.015,
                angularTolerance=0.09,
                relative=False,
            )
            trimesh.load(str(path) + ".stl").export(str(path) + ".3mf")
            print(name, round(m.Volume()), flush=True)
        solids.append((name, a, rot, pos))
    import json

    (group / "placement.json").write_text(
        json.dumps([(n, r, p) for n, a, r, p in solids], indent=2) + "\n"
    )


def validate(path):
    obj = cq.importers.importStep(str(path)).val()
    assert obj.isValid() and len(obj.Solids()) == 1
    for ext in (".stl", ".3mf"):
        file = path.with_suffix(ext)
        mesh = trimesh.load(file, force="mesh")
        mesh.merge_vertices()
        assert (
            mesh.is_volume
            and mesh.body_count == 1
            and abs(mesh.volume / obj.Volume() - 1) < 0.001
        ), (file, mesh.is_volume, mesh.body_count, mesh.volume / obj.Volume())
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "test.gcode"
            res = subprocess.run(
                [
                    "prusa-slicer",
                    "--export-gcode",
                    "--layer-height",
                    "0.2",
                    "--first-layer-height",
                    "0.2",
                    "--nozzle-diameter",
                    "0.4",
                    "--fill-density",
                    "15%",
                    "--output",
                    str(out),
                    str(file),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            lines = out.read_text()
            layers = lines.count(";LAYER_CHANGE")
            assert (
                abs(layers - mesh.extents[2] * 5) < 1.1
                and lines.count(" E") > 100
                and "repair" not in res.stderr.lower()
            ), (file, layers, mesh.extents, res.stderr)
            print(
                file,
                "one solid",
                mesh.extents.round(2),
                "mm",
                layers,
                "layers",
                round(mesh.volume),
                "mm3",
                flush=True,
            )


if __name__ == "__main__":
    if "--verify" in sys.argv:
        for path in sorted(DIR.glob("*/*.step")):
            validate(path)
    else:
        for g in GROUPS:
            if len(sys.argv) == 1 or g.__name__ in sys.argv:
                produce(g)
