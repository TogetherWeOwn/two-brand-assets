"""Run from repository root. Coordinates in millimetres. Parts export in bed orientation."""

import sys

sys.path.insert(0, "src")
import objects
from objects import *
from math import sin, cos, pi

objects.DIR = Path("V2/object")


def dial():
    back = block(93, 119, 4, 10, y=9).fuse(disk(4, 8, z=4)).cut(disk(6, 7, 0, 59))
    for x in [-42, 42]:
        back = back.fuse(block(7, 15, 4, x=x, y=34, z=4))
    plate = block(92, 42, 3, 8, y=35).cut(block(27, 24, 7, 4, y=28))
    yield "Back", back, O, O
    yield "Window", stamp(plate, 12, 3, 0, 48), O, (0, 0, 8)
    wheel = disk(43, 3).cut(disk(4.4, 6))
    mic = (
        block(7, 12, 0.6, 3, y=30)
        .fuse(block(2, 7, 0.6, y=22))
        .fuse(block(11, 2, 0.6, y=19))
    )
    moon = disk(9, 0.6, 0, 28).cut(disk(8, 0.8, 4, 31))
    door = (
        block(15, 18, 0.6, y=28)
        .cut(block(11, 15, 1, y=27))
        .fuse(block(2, 6, 0.6, x=5, y=28))
    )
    for i, a in enumerate((mic, moon, door)):
        wheel = wheel.fuse(place(a, (0, 0, i * 120), (0, 0, 3)))
    for i in range(45):
        wheel = wheel.cut(
            disk(1.4, 4, 43 * cos(i * 2 * pi / 45), 43 * sin(i * 2 * pi / 45))
        )
    yield "Selector", wheel, O, (0, 0, 4)
    yield "Cap", disk(7, 2), O, (0, 0, 12)
    yield "Hook", disk(8, 3).fuse(disk(5.5, 7.6, z=3)), O, (0, 59, -3)


def tower():
    # View from the front. Back and clear window sit 34 mm apart.
    wall = block(106, 174, 5, 4, y=87)
    for x in [-51, 51]:
        wall = wall.fuse(block(4, 174, 36, x=x, y=87, z=5))
    for i in range(3):
        a = (-1) ** i
        rot = (0, 0, -a * 20)
        p = (-a * 17, 141 - 47 * i, 0)
        wall = wall.cut(place(block(65.8, 4.8, 9), rot, p))
        yield "Run", block(65, 4, 40), rot, p
    yield "Tower", wall, (90, 0, 0), (0, 38, 5)
    # Ramps above were defined in the wall coordinates, mapped in the iterator below.
    tray = block(120, 146, 5, 8)
    tray = tray.fuse(block(120, 146, 19, 8, z=5).cut(block(112, 138, 20, 5, z=5)))
    tray = tray.fuse(block(110, 4, 10, y=41, z=5))
    yield "Court", stamp(tray, 45, 5, 0, -25, 0.6, True), O, O


def switchback():
    for n, m, r, p in tower():
        if n == "Run":
            r = (90, -r[2], 0)
            p = (p[0], 38, 5 + p[1])
        yield n, m, r, p


def both():
    carrier = (
        disk(78, 5)
        .fuse(block(209, 52, 5, 20))
        .fuse(disk(78, 14, z=5).cut(disk(74, 15, z=5)))
    )
    for x in [-90, 90]:
        carrier = carrier.cut(block(15, 33, 6, 7, x=x))
    yield "Grips", carrier, O, O
    maze = stamp(disk(73.5, 3), 23, 3, 0, 0, 0.8, True)
    for j, r in enumerate([18, 35, 52, 69]):
        wall = (
            disk(r, 10, z=3).cut(disk(r - 2, 11, z=3)).cut(block(17, 12, 13, y=r, z=3))
        )
        maze = maze.fuse(place(wall, (0, 0, [0, 175, 300, 90][j]), O))
    for i, angle in enumerate([78, 215, 340]):
        maze = maze.fuse(place(block(2, 11, 10, y=23 + i * 17, z=3), (0, 0, angle), O))
    yield "Labyrinth", maze, O, (0, 0, 5)


def curtain():
    frame = block(110, 46, 3, 4).cut(block(44, 26, 4, 3))
    # Straight sandwich rails with open ends
    for y in [-16, 16]:
        frame = frame.fuse(block(110, 3, 3, y=y, z=3))
    yield "Mask", frame, O, O
    for a in [-1, 1]:
        blade = block(26, 28, 2.4)
        for j in range(5):
            blade = blade.fuse(disk(2.4, 2.4, (j - 2) * 5, -11))
        blade = blade.fuse(block(3, 14, 4, 1, x=9 * a, z=2.4))
        yield ("Left" if a == -1 else "Right"), blade, O, (a * 13, 0, 3)
    yield "Marquee", stamp(block(110, 17, 2, 2, y=19), 13, 2, 0, 19, 0.8), O, (0, 0, 6)
    yield "Sill", block(110, 7, 2, 2, y=-14), O, (0, 0, 6)


def feet(w, h, r):
    return outline([(-w, 0), (w, 0), (9, h + 10), (-9, h + 10)], 6).cut(disk(r, 8, y=h))


def axle(r, l):
    # Horizontal shaft with small flat
    return place(
        disk(r, l).cut(block(r * 3, r, l + 2, y=1.38 * r, z=-1)),
        (-90, 0, 0),
        (0, 0, 0.88 * r),
    )


def score():
    for x in (-65, 59):
        yield "Easel", feet(38, 77, 4.6), (90, 0, 90), (x, 0, 0)
    yield "Rod", axle(4, 142), (0, 0, -90), (-71, 0, 77 - 3.52)
    for i in range(4):
        tile = block(48, 60, 1.4, 4).cut(block(12, 13, 2, 4, y=20))
        # Thread a split binder ring through each stack and over the rod.
        # Recessed crest on reverse, number on front.
        tile = stamp(tile, 23, 0.44, 0, -9, 0.45, True)
        glyph = (
            cq.Workplane("XY")
            .text(str(i), 32, 0.45, font="DejaVu Sans", kind="bold")
            .val()
            .translate((0, -9, 0.95))
        )
        tile = tile.cut(glyph)
        for x in (-28, 28):
            order = i if x < 0 else [0, 1, 3, 2][i]
            yield "Round" + str(i), tile, (90, 0, 0), (x, 4 - order * 2.15, 42)


def planter():
    shell = disk(55, 110).cut(disk(51, 115, z=4))
    for i in range(28):
        shell = shell.fuse(disk(2.6, 109, 54 * sin(i * pi / 14), 54 * cos(i * pi / 14)))
    shell = shell.cut(block(25, 25, 32, 5, y=-51, z=80))
    shell = shell.fuse(block(33, 7, 38, 2, y=-55, z=11))
    shell = shell.fuse(place(icon(23, 1.2), (90, 0, 0), (0, -58.3, 30)))
    yield "ReservoirSleeve", shell, O, O
    pot = disk(48, 66).fuse(disk(56, 4, z=66)).cut(disk(44, 70, z=4)).cut(disk(4, 8))
    for j in range(8):
        pot = pot.cut(disk(2.4, 7, 26 * sin(j * pi / 4), 26 * cos(j * pi / 4)))
    yield "Basket", pot, O, (0, 0, 44)


def cinema():
    # Radial slots run along X after assembly
    for x in [-43, 37]:
        yield "Cheek", feet(48, 60, 6.1), (90, 0, 90), (x, 0, 0)
    drum = disk(16, 65).cut(block(9, 9, 67))
    for j in range(16):
        drum = drum.cut(place(block(0.85, 7, 67, y=13.2), (0, 0, 22.5 * j), O))
    yield "Drum", drum, (0, 90, 0), (-32.5, 0, 60)
    yield "Spindle", block(100, 8, 8), O, (3, 0, 56)
    crank = block(17, 49, 6, 8, y=16).cut(block(9, 9, 8)).fuse(disk(5, 19, y=32, z=6))
    yield "Handle", crank, (0, 90, 0), (45, 0, 60)
    yield "Footplate", block(98, 130, 6, 5), O, (0, 0, -6)
    # Paper tips reach radius 51. The rail flexes the last 2 mm.
    yield "Release", stamp(block(64, 57, 3, 1), 30, 3), (90, 0, 0), (0, -48, 28.5)


def dog():
    for a in [-1, 1]:
        end = block(87, 99, 4, 5, x=-a * 39).fuse(block(9, 99, 106, 3, z=4))
        end = end.cut(block(12, 21, 21, y=0, z=45))
        yield "End", end, O, (a * 86, 0, 0)
        # Relief profile, in the vertical XZ plane
        animal = block(34, 49, 22, 10, x=a * 21, y=55).fuse(
            block(11, 20, 18, x=-a * 1, y=55, z=2)
        )
        animal = animal.fuse(block(15, 44, 22, 5, x=a * 27, y=23))
        if a == -1:
            animal = (
                animal.fuse(disk(29, 22, -39, 85))
                .fuse(block(53, 21, 22, 10, -61, 78))
                .fuse(disk(7, 24, -84, 82))
            )
            animal = animal.fuse(disk(3, 24, -55, 94)).fuse(
                block(20, 46, 27, 9, -30, 81)
            )
            animal = animal.fuse(block(36, 17, 24, 5, -25, 54))
            animal = stamp(animal, 14, 24, -25, 54, 1)
        else:
            animal = animal.fuse(place(block(10, 48, 22, 4), (0, 0, -37), (46, 81)))
        yield "Pup" if a == -1 else "Tail", animal, (90, 0, 0), (a * 87, 11, 0)


def summit():
    cap = block(18, 18, 10, 2).cut(block(15, 15, 8.4, 1)).fuse(disk(2.95, 9, z=0.6))
    for a, d in [(4.2, 1.4), (1.4, 4.2)]:
        cap = cap.cut(block(a, d, 5.5))
    cap = cap.cut(block(15, 6, 0.8, 1, z=9.4))
    cap = cap.cut(place(icon(6, 0.75), (90, 0, 0), (0, -8.5, 5)))
    yield "Cap", place(cap, (180, 0, 0), (0, 0, 10)), (180, 0, 0), (0, 0, 10)
    peak = outline([(-7, 0), (7, 0), (7, 1), (3, 5), (1, 3), (-2, 7), (-7, 1)], 4).fuse(
        disk(2.2, 2, 2, 4)
    )
    yield "Sunrise", peak, (90, 0, 0), (0, 2, 9.4)


def press():
    bed = block(69, 69, 5, 4)
    for x, y in [(28, 28), (-28, -28)]:
        bed = bed.fuse(disk(3, 9, x, y, 5))
    bed = bed.fuse(block(52, 2, 1, 0, x=0, y=24, z=5)).fuse(
        block(2, 48, 1, x=24, y=0, z=5)
    )
    # Contact surfaces are mirrored across the paper plane.
    lower = stamp(bed, 35, 5, 0, 0, 0.6)
    yield "Positive", lower, O, O
    upper = block(67, 67, 7, 4)
    for x, y in [(28, 28), (-28, -28)]:
        upper = upper.cut(disk(3.35, 9, x, -y))
    upper = upper.cut(block(54, 3, 2, y=-24, z=5.6)).cut(block(3, 50, 2, x=24, z=5.6))
    # Expand by a small paper allowance in the plane.
    tool = icon(35, 1.1)
    for dx, dy in [(0, 0), (0.22, 0), (-0.22, 0), (0, 0.22), (0, -0.22)]:
        upper = upper.cut(place(tool, (180, 0, 0), (dx, dy, 7.2)))
    yield "Negative", upper, (180, 0, 0), (0, 0, 12.25)


groups = [dial, switchback, both, curtain, score, planter, cinema, dog, summit, press]
if __name__ == "__main__":
    for g in groups:
        if (
            len(sys.argv) > 1
            and g.__name__ not in sys.argv
            and "--verify" not in sys.argv
        ):
            continue
        if "--verify" in sys.argv:
            for file in sorted((objects.DIR / g.__name__).glob("*.step")):
                validate(file)
        else:
            produce(g)
