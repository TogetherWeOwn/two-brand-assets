"""Choreography. Frames count from 1. Camera and piece keys stay editable."""

import studio as st
from studio import B, Vector, pi, key, TITLES


def pose(o, f, loc, rot=(0, 0, 0), scale=1):
    key(o, "location", loc, f)
    key(o, "rotation_euler", rot, f)
    key(o, "scale", (scale,) * 3 if isinstance(scale, (float, int)) else scale, f)


def icon(o, i, k):
    home = o.location.copy()
    delta = Vector([(-1, 0, 0), (1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 0)][i])
    p = st.power(i)
    opening = home + Vector(p[:3])
    rot = Vector(p[3:])
    if i == 2:
        opening = Vector((0, 0, -0.8))
    tiny = 0.00002 if i == 2 else 1
    pose(o, 1, opening, rot, tiny)
    pose(o, 25, opening, rot, tiny)
    if k == 0:
        pose(o, 31, opening - Vector((0, 0, 0.24 if i == 4 else 0.06)), rot, tiny)
        if i == 4:
            pose(o, 44, (0, 0.32, 0.5))
        elif i == 2:
            pose(o, 39, (0, 1.58, -0.32), (-pi / 2, 0, 0), 0.001)
            pose(o, 51, (0, 1.42, 0.24), (-0.58, 0, 0))
        else:
            pose(o, 40, opening + 0.54 * delta, rot)
            pose(o, 48, home + 0.6 * delta + Vector((0, 0, 0.27)), rot * 0.51)
            pose(o, 56, home + 0.31 * delta)
        pose(o, 63, home)
    elif k == 1:
        lag = [0, 5, 0, 10, 0][i]
        if i == 2:
            pose(o, 34, (0, 1.6, -0.6), (pi / 2, 0, 0), 0.001)
            pose(o, 45, (0, 1.16, 0.22), (0.7, 0, 0))
        elif i != 4:
            pose(o, 29 + lag, opening, rot)
            pose(o, 40 + lag, home + 0.49 * delta + Vector((0, 0, 0.56)), rot * 0.48)
            pose(o, 49 + lag, home + 0.14 * delta, rot * (-0.06))
        else:
            pose(o, 38, (0, 0.07, 0.27), (0.2, 0, 0))
        pose(o, 54 + lag, home)
    else:
        away = Vector([(-1, 0, 0), (1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 0)][i])
        pose(o, 31, opening + away * 0.32, rot, tiny)
        pose(o, 45, opening * 0.014, rot * 0.63, 0.009 * tiny)
        pose(o, 48, home * 0.015, (0, 0, 0), 0.01)
        pose(o, 57, home * 1.52 + Vector((0, 0, 0.14)), (0, 0, 0), 1.08)
        pose(o, 65, home)
    # Reveal the shared strokes through depth and specular catches.
    for f, group in [(70, [2, 4]), (87, [0, 1, 3]), (105, [0, 1, 2, 3])]:
        if i in group:
            pose(o, f - 5, home)
            pose(
                o,
                f,
                home + Vector((0, 0, 0.135)),
                (0.085 if i in [2, 3, 4] else 0, 0.10 * delta.x, 0),
            )
            pose(o, f + 7, home)
        else:
            pose(
                o,
                f,
                home + delta * (0.14 if f < 100 else 0) + Vector((0, 0, -0.18)),
                (0, 0, 0),
                0.84 if f < 100 else 0.94,
            )
            pose(o, f + 7, home)


def word(o, i, k):
    home = o.location.copy()
    x = home.x
    second = i >= 15
    lag = round([abs(x) * 3, (x + 3) * 1.6, (3 - abs(x)) * 3][k])
    f = (119 if second else 110) + lag
    if i >= 20:
        f = 126
    sign = 1 if x > 0 else -1
    offset = [(0, -0.38, -0.3), (0.06, -0.2, 0), (sign * 0.74, -0.2, 0.2)][k]
    rot = [(-1.36, 0, 0), (0, 1.56, 0), (0.7, -sign * 0.82, sign * 0.15)][k]
    if i >= 20:
        offset, rot = (-sign * 0.45, 0, 0), (0, 0, 0)
    pose(o, 1, home + Vector(offset), rot, 0.000001)
    pose(o, f, home + Vector(offset), rot, 0.000001)
    pose(o, f + 13, home)


def film(k):
    st.reset()
    sc = st.sc
    sc.name = TITLES[k]
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.compression = 15
    sc.cycles.samples = 16
    sc.cycles.max_bounces = 0
    sc.render.use_persistent_data = True
    rig = B.data.objects.new("Turntable", None)
    sc.collection.objects.link(rig)
    for i in range(22):
        o = st.mesh(i, k, 0)
        o.parent = rig
        if i < 5:
            icon(o, i, k)
        else:
            word(o, i, k)
    spins = [
        [
            (1, (-0.27, 0.45, -0.08)),
            (28, (0.04, 0.05, 0)),
            (44, (0.35, -0.49, 0.08)),
            (65, (0, 0, 0)),
        ],
        [
            (1, (0.16, -0.19, 0)),
            (22, (0, 0, 0)),
            (38, (-0.4, 0.51, -0.14)),
            (56, (0.13, -0.25, 0.04)),
            (68, (0, 0, 0)),
        ],
        [
            (1, (0.26, -0.36, 0)),
            (24, (0, 0, 0)),
            (32, (0.1, 0.19, 0.35)),
            (47, (0, 0, 2 * pi)),
            (61, (0, 0, 4 * pi)),
            (68, (0, 0, 4 * pi)),
        ],
    ]
    for f, rot in spins[k]:
        key(rig, "rotation_euler", rot, f)
    cam = st.camera(0, 5)
    for f, w in [
        (1, [5.8, 6.6, 6.5][k]),
        (27, 4.92),
        (45, [7, 6.8, 5.1][k]),
        (58, [5.9, 5.9, 6.9][k]),
        (75, 5.15),
        (93, 5.42),
        (117, 8.39),
        (141, 8.85),
    ]:
        key(cam.data, "ortho_scale", w, f)
    for f, y in [(1, 0), (93, 0), (117, -0.65), (141, -0.7176)]:
        key(cam, "location", (0, y, 10), f)
    st.lights(k)
    for f, label in [
        (1, "Power"),
        (31, "Release"),
        (70, "Together"),
        (87, "We"),
        (105, "Own"),
        (141, "Logo 1"),
    ]:
        sc.timeline_markers.new(label, frame=f)
    sc.frame_set(1)
    st.save("motion/" + TITLES[k] + ".blend")


if __name__ == "__main__":
    for k in range(3):
        film(k)
