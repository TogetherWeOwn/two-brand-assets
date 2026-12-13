"""Choreography for the second collection. All local axes use the original Logo 1 pivots."""

import sys
from math import sin, cos, pi
import studio as st
from studio import B, Vector as V, key, Path
from motion import pose
from game import game

NAMES = "Foundry Overclock Singularity Resonance Frostbite Assembly Afterimage Deepwater Voxel Eclipse".split()
Z = (0, 0, 0)


def movement(i, o, k):
    h = o.location.copy()
    p = st.power(i)
    a = h + V(p[:3])
    r = V(p[3:])
    d = V([(-1, 0, 0), (1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)][i])

    def step(f, x, rot=Z, s=1):
        pose(o, f, x, rot, s)

    for f in (1, [19, 22, 18, 16, 24, 17, 15, 20, 19, 23][k]):
        step(f, a, r, 0.00002 if i == 2 else 1)
    if k == 0:  # drain the ring into the mould and cast upward
        step(
            33, a + V((0, -0.38, 0)), r, (0.0001,) * 3 if i == 2 else (0.95, 0.28, 0.7)
        )
        step(40, (h.x, -1, -0.3), Z, (0.05, 0.05, 0.4))
        step(47, h + V((0, -0.26, 0)), Z, (1, 0.35, 1))
    elif k == 1:  # snap to the board
        step(28, a + d * 0.32, r, 0.01 if i == 2 else 0.92)
        step(34 + i * 2, h + d * 0.47, (0, 0, 0), (0.88, 0.88, 0.36))
        step(39 + i * 2, h + d * 0.47)
        step(43 + i * 2, h)
    elif k == 2:  # vortex
        for f, radius, angle, size in [
            (31, 1.31, 1.7, 0.58),
            (42, 0.24, 4.7, 0.12),
            (48, 0.08, 6.1, 0.07),
            (55, 0.97, 6.45, 0.82),
        ]:
            t = [pi, 0, pi / 2, -pi / 2, 0.83][i] + angle
            step(
                f,
                (radius * cos(t), radius * sin(t), sin(t) * 0.5),
                (0.7 * sin(t), 0.9 * cos(t), angle - 2 * pi),
                size,
            )
    elif k == 3:  # vibrating ribbons
        for j in range(7):
            v = sin(i * 1.3 + j * 2.35)
            step(
                22 + 5 * j,
                a.lerp(h, j / 6) + V((0.09 * v, 0.17 * v, 0.34 * v)),
                r * (1 - j / 6) + V((v * 0.2, 0, v * 0.08)),
                (
                    1 + 0.14 * v,
                    (0.87 - 0.26 * v) * ((j + 0.1) / 6 if i == 2 else 1),
                    0.85,
                ),
            )
    elif k == 4:  # split on crystalline axes
        step(34, h + d * 0.15, r, 0.001 if i == 2 else 1)
        step(40, h + d * 0.49, (-0.49, 0.62, (-1) ** i * 0.19), 0.76)
        step(47 + i, h + d * 0.34, (0.12, -0.19, 0), 0.9)
    elif k == 5:  # tool slides
        j = [1, 2, 4, 0, 3][i]
        step(28, a + d * 0.61, r, 0.001 if i == 2 else 0.9)
        step(33 + j * 3, h + d * 0.61)
        step(38 + j * 3, h + d * 0.61)
        step(41 + j * 3, h)
    elif k == 6:  # crossing jets
        sign = (-1) ** i
        step(
            26 + i, a + V((sign * 0.58, 0.17 * sign, 0.2)), r, 0.001 if i == 2 else 0.82
        )
        step(
            34 + i,
            (-sign * 1.89, 0.37 * (i - 2), sign * 0.4),
            (0.2, sign * 1.3, -0.25),
            0.52,
        )
        step(44 + i, (sign * 1.72, 0.23 * (2 - i), 0), (0.12, -sign * 0.88, 0.4), 0.6)
        step(53 + i, h * 1.09)
    elif k == 7:  # buoyancy
        step(
            32 + i,
            a + V((0.23, -0.38, 0.2)),
            r + V((0.18, 0.34, 0.25)),
            0.01 if i == 2 else 1,
        )
        step(47 + i, h + V((-0.21, 0.27, 0.12)), (-0.33, 0.43, 0.21), 0.89)
        step(55 + i, h + V((-0.1, 0.08, 0)), (-0.19, 0.1, 0.07))
    elif k == 8:  # voxel handoff
        step(29, a, r, 0.0001 if i == 2 else 0.88)
        step(35, h * 0.22, Z, 0.22)
        step(53, h * 0.42, Z, 0.42)
    else:  # transit
        step(32, a, r, 0.001 if i == 2 else 1)
        step(43, h, (0, 0, 0), 0.88)
        step(52, h)
    step(61, h)
    for f, g in [(70, [2, 4]), (87, [0, 1, 3]), (105, [0, 1, 2, 3])]:
        if i in g:
            step(f, h + V((0, 0, 0.15)), (0.018 * (k - 5), 0.05 * d.x, 0))
        else:
            step(
                f,
                h
                + d
                * (
                    [0.11, 0.23, 0.16, 0.07, 0.09, 0.16, 0.13, 0.06, 0.02, 0.025][k]
                    if f < 100
                    else 0
                )
                + V((0, 0, -0.24)),
                Z,
                0.87 if f < 100 else 0.94,
            )
        step(f + 7, h)


def lettering(i, o, k):
    h = o.location.copy()
    x = h.x
    s = 1 if x > 0 else -1
    lag = [
        (x + 3) * 1.6,
        abs(x) * 3,
        8 - abs(x) * 3,
        4 + 4 * sin(x * 3),
        5 - x * 1.6,
        0,
        4 + x * 1.6,
        5 + 4 * cos(x * 2),
        i % 4 * 2,
        0,
    ][k]
    f = round((119 if i >= 15 else 111) + lag)
    offset = [
        (0, -0.35, 0),
        (0, 0.2, 0.3),
        (-x * 0.8, 0.74, 0),
        (0, 0.3 * sin(6 * x), 0),
        (0.23, -0.25, 0),
        (0, -0.32, 0.42),
        (-0.57, 0, 0),
        (0, -0.41, 0.2),
        (0, 0, -0.25),
        (0, 0, 0.6),
    ][k]
    rot = [
        (1, 0, 0),
        (0, 1.5, 0),
        (0.4, -1, s * 0.45),
        (1.2, 0, 0),
        (0.8, 0.85, 0.39),
        (-1.5, 0, 0),
        (0, -1.2, -0.18),
        (0.77, 0.3, -0.3),
        (0, 0, 1.57),
        (1.57, 0, 0),
    ][k]
    for j in (1, f):
        pose(o, j, h + V(offset), rot, 0.000001)
    pose(o, f + 12, h)


def film(k):
    st.reset()
    sc = st.sc
    sc.name = NAMES[k]
    sc.cycles.samples = 12
    sc.cycles.max_bounces = 0
    sc.render.image_settings.compression = 15
    rig = B.data.objects.new("Turntable", None)
    sc.collection.objects.link(rig)
    for i in range(22):
        o = st.mesh(i, 0, 0)
        o.parent = rig
        (movement if i < 5 else lettering)(i, o, k)
    start = [
        (-0.48, 0.21, 0.03),
        (0.4, -0.23, -0.22),
        (0.08, 0.27, 0),
        (-0.13, 0, 0),
        (0, 0.54, 0.12),
        (0.45, 0.32, -0.24),
        (-0.31, -0.5, -0.34),
        (0.4, -0.24, 0.13),
        (0, 0, 0),
        (0, -0.14, 0),
    ][k]
    middle = [
        (0.17, 0, 0),
        (0, 0, 0),
        (0.69, 0, 0),
        (0, -0.32, 0),
        (-0.36, -0.22, -0.17),
        (0, 0, 0),
        (0, 0, 0.28),
        (-0.25, 0.33, -0.1),
        (0, 0, 0),
        (0, pi / 2, 0),
    ][k]
    for f, rot in [
        (1, start),
        (21, Z),
        (40, middle),
        (61, Z),
        (81, (0.02, 0.08 * sin(k), 0.035 * cos(k))),
        (102, Z),
    ]:
        key(rig, "rotation_euler", rot, f)
    cam = st.camera(0, 5)
    for f, w in [
        (1, [5.8, 7.3, 5.4, 6.1, 5.9, 6.9, 6.2, 6.4, 5.6, 6.6][k]),
        (21, 5.6),
        (39, [6, 7.6, 7.35, 6.45, 7.3, 7.6, 6.65, 7, 5.6, 5.6][k]),
        (54, 6.25 if k != 8 else 5.6),
        (68, 5.32),
        (85, 5.7 if k != 1 else 6),
        (100, 5.34),
        (116, 8.35),
        (141, 8.85),
    ]:
        key(cam.data, "ortho_scale", w, f)
    for f, y in [(1, 0), (99, 0), (116, -0.67), (141, -0.7176)]:
        key(cam, "location", (0, y, 10), f)
    st.lights(0)
    for f, label in [
        (1, "Power"),
        (21, "Release"),
        (40, NAMES[k]),
        (70, "Together"),
        (87, "We"),
        (105, "Own"),
        (141, "Logo 1"),
    ]:
        sc.timeline_markers.new(label, frame=f)
    sc.frame_set(1)
    st.save("motion/" + NAMES[k] + ".blend")


if __name__ == "__main__":
    rows = []
    for name in sys.argv[1:] or NAMES:
        film(NAMES.index(name))
        rows.append(game(0, name))
    if len(rows) == 10:
        Path("proof/series-game.txt").write_text("\n".join(rows) + "\n")
