"""Small studio in XY. Positive Z faces the lens. One unit = one model unit."""

from math import pi, cos, sin, radians
import bpy as b
from mathutils import Vector
from pathlib import Path
import numpy as np
import sys, os

sys.path.insert(0, str(Path("../src").resolve()))
import art

os.chdir("..")
logo = art.parts("Icon")[:5]
os.chdir("Play")
zero = (0, 0, 0)


def rgb(h):
    return [((int(h[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4)]


def material(n, h, metal=0, rough=0.35, glow=0):
    m = b.data.materials.new(n)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    m.diffuse_color = (*rgb(h), 1)
    for k, v in [
        ("Base Color", m.diffuse_color),
        ("Metallic", metal),
        ("Roughness", rough),
        ("Emission Color", m.diffuse_color),
        ("Emission Strength", glow),
    ]:
        p.inputs[k].default_value = v
    return m


def obj(name, p, mat=None, parent=None, r=zero, bevel=0):
    o = b.context.object
    o.name = name
    o.parent = parent
    o.location = p
    o.rotation_euler = r
    if mat:
        o.data.materials.append(mat)
    if bevel:
        m = o.modifiers.new("Soft edge", "BEVEL")
        m.width = bevel
        m.segments = 5
        m.harden_normals = True
        o.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return o


def group(name, p=zero, parent=None, a=0):
    b.ops.object.empty_add(type="PLAIN_AXES", radius=0.2)
    return obj(name, p, None, parent, (0, 0, a))


def box(name, p, d, mat, bevel=0.04, parent=None, r=zero):
    b.ops.mesh.primitive_cube_add(size=1)
    o = b.context.object
    for v in o.data.vertices:
        for i, k in enumerate(d):
            v.co[i] *= k
    return obj(name, p, mat, parent, r, bevel)


def disk(name, p, rad, h, mat, parent=None, edge=0.025, r=zero):
    b.ops.mesh.primitive_cylinder_add(vertices=64, radius=rad, depth=h)
    return obj(name, p, mat, parent, r, min(edge, h * 0.44, rad * 0.48))


def wire(name, pts, w, mat, parent=None, loop=False, poly=False):
    c = b.data.curves.new(name, "CURVE")
    c.dimensions = "3D"
    c.resolution_u = 12
    c.bevel_depth = w
    c.bevel_resolution = 4
    c.use_fill_caps = True
    s = c.splines.new("POLY" if poly else "BEZIER")
    vs = s.points if poly else s.bezier_points
    vs.add(len(pts) - 1)
    for v, p in zip(vs, pts):
        if poly:
            v.co = (*p, 1)
        else:
            v.co = p
            v.handle_left_type = v.handle_right_type = "AUTO"
    s.use_cyclic_u = loop
    o = b.data.objects.new(name, c)
    b.context.collection.objects.link(o)
    o.parent = parent
    c.materials.append(mat)
    return o


def ring(n, p, rad, w, m, parent=None):
    return wire(
        n,
        [
            (p[0] + rad * cos(a), p[1] + rad * sin(a), p[2])
            for a in np.arange(8) * pi / 4
        ],
        w,
        m,
        parent,
        True,
    )


def slab(n, pts, p, h, m, parent, edge=0.02):
    c = b.data.curves.new(n, "CURVE")
    c.dimensions = "2D"
    c.fill_mode = "BOTH"
    c.extrude = h / 2
    c.bevel_depth = edge
    c.bevel_resolution = 4
    s = c.splines.new("POLY")
    s.points.add(len(pts) - 1)
    for v, xy in zip(s.points, pts):
        v.co = (*xy, 0, 1)
    s.use_cyclic_u = True
    o = b.data.objects.new(n, c)
    b.context.collection.objects.link(o)
    o.parent = parent
    o.location = p
    c.materials.append(m)
    return o


def sign(p, w, m, parent):
    mark = group("TWO • Icon 1", p, parent)
    for name, part in zip(art.NAMES, logo):
        slab(
            name,
            [(x - 91.35, 101.17 - y) for x, y in list(part.exterior.coords)[:-1]],
            zero,
            2,
            m,
            mark,
            0.13,
        )
    mark.scale = (w / 126,) * 3
    return mark


def text(n, p, size, m, parent=None):
    b.ops.object.text_add()
    o = obj(n, p, m, parent)
    c = o.data
    c.body = n
    c.size = size
    c.align_x = "CENTER"
    c.align_y = "CENTER"
    c.extrude = 0.004
    c.bevel_depth = 0.001
    c.space_character = 1.15
    return o


def key(o, f, p=None, r=None, s=None):
    for attr, val in [
        ("location", p),
        ("rotation_euler", r),
        ("scale", (s, s, s) if s != None else None),
    ]:
        if val != None:
            setattr(o, attr, val)
            o.keyframe_insert(data_path=attr, frame=f)


def setup(width, angle, spin, center):
    global cream, night, rubber, steel, pop, orange, berry, plum, gold, led, white, sc
    b.ops.wm.read_factory_settings(use_empty=True)
    sc = b.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 6
    sc.cycles.max_bounces = 3
    sc.cycles.use_denoising = True
    sc.cycles.seed = 117
    sc.render.resolution_x = sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.frame_end = 96
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.world = b.data.worlds.new("Studio")
    sc.world.color = (0.32, 0.28, 0.37)
    cream = material("Porcelain", "ffeccf")
    white = material("Silk", "fff4f1")
    night = material("Midnight ABS", "242138")
    rubber = material("Rubber", "100d20", 0, 0.6)
    steel = material("Anodized titanium", "aaa3bb", 0.84, 0.22)
    pop = material("Magenta", "ff0e52", 0.15, 0.27)
    orange = material("Tangerine", "ff9c36", 0.14, 0.28)
    berry = material("Violet", "5701ae", 0.12, 0.31)
    plum = material("Lilac", "b39beb")
    gold = material("Brass", "ffb543", 0.65, 0.24)
    led = material("Pilot light", "ff234d", 0.1, 0.22, 2.4)
    box(
        "Backdrop",
        (0, 0, -0.26),
        (100, 100, 0.5),
        material("Grape", "302042", 0, 0.81),
        0,
    )
    for name, p, color, power, size in [
        ("Softbox", (-4, -4, 8), (1, 0.87, 0.78), 850, 5),
        ("Edge", (3, 5, 5), (0.7, 0.55, 1), 820, 3.8),
        ("Strip", (6, -1, 3), (1, 0.33, 0.23), 315, 3),
    ]:
        b.ops.object.light_add(type="AREA", location=p)
        o = b.context.object
        o.name = name
        o.data.energy = power
        o.data.shape = "DISK"
        o.data.size = size
        o.data.color = color
        o.rotation_euler = (-Vector(p)).to_track_quat("-Z", "Y").to_euler()
    b.ops.object.camera_add()
    cam = b.context.object
    sc.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = width
    cam.rotation_euler = (radians(angle), 0, radians(spin))
    cam.location = Vector(center) + cam.rotation_euler.to_matrix() @ Vector((0, 0, 14))


def save(name, labels):
    for f, label in labels:
        sc.timeline_markers.new(label, frame=f)
    sc.frame_set(1)
    for a in b.context.screen.areas:
        if a.type == "VIEW_3D":
            a.spaces.active.region_3d.view_perspective = "CAMERA"
            a.spaces.active.overlay.show_overlays = False
            a.spaces.active.shading.color_type = "MATERIAL"
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(
        filepath=str(Path(os.environ["DEST"], name + ".blend").resolve()), compress=True
    )


def table():
    setup(8.15, 31, 24, (0, -0.17, 0.54))
    disk("Pedestal", (0, 0, 0.33), 1.25, 0.65, rubber)
    disk("Light band", (0, 0, 0.72), 1.93, 0.11, led)
    disk("Chamfered rim", (0, 0, 0.88), 2, 0.27, night, edge=0.105)
    disk("Felt", (0, 0, 1.016), 1.88, 0.022, berry)
    ring("Inlay", (0, 0, 1.03), 1.73, 0.014, plum)
    sign((0, 0, 1.054), 0.78, white, None)
    for i, accent in enumerate([pop, orange, plum, cream]):
        pivot = group("Place %d" % (i + 1), a=i * pi / 2)
        chair = group("Chair", (0, -2.16, 0), pivot)
        for f, y, a in [
            (1, -2.13, 0),
            (8 + i * 8, -2.13, 0),
            (23 + i * 8, -3.04 if i == 0 else -2.72, -0.11),
            (37 + i * 8, -2.86 if i == 0 else -2.16, 0.025),
            (62 + i * 2, -2.86 if i == 0 else -2.16, 0),
            (79, -2.16, 0),
        ]:
            key(chair, f, (0, y, 0), (0, 0, a))
        for x in (-0.43, 0.43):
            for y in (-0.36, 0.36):
                disk("Foot", (x, y, 0.23), 0.065, 0.46, steel, chair)
        box("Seat", (0, 0, 0.5), (1.24, 1.04, 0.28), accent, 0.13, chair)
        box(
            "Shell",
            (0, -0.5, 0.87),
            (1.36, 0.24, 1.05),
            accent,
            0.116,
            chair,
            (-0.13, 0, 0),
        )
        box(
            "Back padding",
            (0, -0.39, 0.99),
            (1.2, 0.19, 0.64),
            night,
            0.09,
            chair,
            (-0.13, 0, 0),
        )
        for x in (-0.58, 0.58):
            box("Arm rest", (x, 0, 0.7), (0.16, 0.76, 0.29), accent, 0.075, chair)
        sign((0, -0.64, 1.02), 0.3, night, chair).rotation_euler.x = pi / 2 - 0.13
        pad = group("Player " + str(i + 1), (0, -1.23, 1.105), pivot)
        box("Mini pad", (0, 0, 0), (0.92, 0.44, 0.15), cream, 0.07, pad)
        for x in [-0.33, 0.33]:
            box("Handle", (x, -0.12, 0), (0.25, 0.42, 0.15), cream, 0.07, pad)
        for a in (0, pi / 2):
            box(
                "D pad",
                (-0.26, 0.025, 0.085),
                (0.21, 0.068, 0.035),
                rubber,
                0.01,
                pad,
                (0, 0, a),
            )
        for x in [-1, 1]:
            disk(
                "Button",
                (0.27 + x * 0.069, 0.022 + x * 0.04, 0.087),
                0.05,
                0.043,
                pop if x == 1 else berry,
                pad,
            )
        disk("LED", (0, 0.126, 0.08), 0.024, 0.02, led, pad)
    save("A-Room", [(1, "Lobby"), (36, "Room for one"), (80, "Full")])


def headset(parent, color):
    arc = lambda rad: [
        (rad * cos(a), rad * sin(a), 0.38) for a in np.linspace(-0.18, pi + 0.18, 15)
    ]
    wire("Band", arc(1.05), 0.096, steel, parent)
    wire("Overmold", arc(1.06)[2:-2], 0.174, color, parent)
    wire("Foam", arc(0.93)[3:-3], 0.129, rubber, parent)
    for s in (-1, 1):
        cup = group("Ear cup", (0.92 * s, -0.41, 0.4), parent, s * 0.20)
        box("Hinge", (0.15 * s, 0.22, 0), (0.22, 0.38, 0.42), steel, 0.1, cup)
        for name, x, rx, ry, rz, m in [
            ("Cushion", -0.15, 0.24, 0.55, 0.39, rubber),
            ("Housing", 0.048, 0.214, 0.54, 0.396, color),
            ("Trim", 0.16, 0.143, 0.4, 0.32, night),
        ]:
            b.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24)
            o = obj(name, (x * s, 0, 0), m, cup)
            o.scale = (rx, ry, rz)
            b.ops.object.shade_smooth()
        disk("Pivot", (0.13 * s, 0.17, 0.335), 0.085, 0.06, steel, cup)
        sign((0.015 * s, -0.08, 0.389), 0.16, white, cup)


def duo():
    setup(7.25, 18, 0, (0, -0.1, 0.2))
    for s, m in [(-1, pop), (1, berry)]:
        h = group("Headphones", (1.58 * s, 0.83, 0.03), a=-s * 0.32)
        headset(h, m)
        wire(
            "Braided cable",
            [
                (0.57 * s, 0.36, 0.34),
                (0.51 * s, -0.06, 0.105),
                (1.38 * s, -0.39, 0.053),
                (1.91 * s, -0.86, 0.053),
                (2.15 * s, -1.58, 0.053),
                (1.65 * s, -2.15, 0.053),
                (1.05 * s, -1.92, 0.1),
                (0.98 * s, -1.56, 0.16),
            ],
            0.052,
            m,
        )
        jack = group("Jack", (0.98 * s, -1.56, 0.16))
        for x, r, l, mm in [
            (0, 0.106, 0.47, night),
            (-0.21, 0.112, 0.1, m),
            (-0.435, 0.052, 0.36, gold),
            (-0.55, 0.055, 0.027, rubber),
        ]:
            disk("Connector", (x * s, 0, 0), r, l, mm, jack, r=(0, pi / 2, 0))
        start = 12 if s < 0 else 37
        key(jack, start, (0.98 * s, -1.56, 0.16))
        key(jack, start + 12, (0.62 * s, -1.56, 0.16))
        # Attach the cable end to the moving jack.
        pt = (
            b.data.objects.get("Braided cable" + ("" if s < 0 else ".001"))
            .data.splines[0]
            .bezier_points[-1]
        )
        pt.keyframe_insert(data_path="co", frame=start)
        pt.co.x = 0.64 * s
        pt.keyframe_insert(data_path="co", frame=start + 12)
        for k in range(3):
            ledbar = box(
                "VU",
                ((0.23 + k * 0.16) * s, -0.77, 0.08),
                (0.092, 0.12, 0.08),
                [orange, pop, plum][k],
                0.038,
            )
            for f in range(1, 98, 4):
                ledbar.scale.y = 1 if f < 49 else 1 + 2 * abs(sin(f * 0.21 + k))
                ledbar.keyframe_insert(data_path="scale", frame=f)
    box("Splitter", (0, -1.56, 0.16), (0.61, 0.71, 0.32), cream, 0.135)
    sign((0, -1.56, 0.328), 0.34, night, None)
    wire(
        "Line out",
        [(0, -1.87, 0.15), (0, -2.52, 0.06), (0.44, -3.11, 0.06), (0.44, -5, 0.06)],
        0.064,
        night,
    )
    save("B-Side-B", [(1, "Two channels"), (24, "Left"), (49, "Together")])


def arcade():
    setup(6.7, 21, -12, (0, -0.24, 0.61))
    box("Cabinet", (0, 0.1, 0.4), (4.08, 4.92, 0.76), berry, 0.31)
    box("Enamel face", (0, 0.1, 0.77), (3.86, 4.69, 0.36), pop, 0.176)
    box("Pinstripe", (0, 0.85, 0.98), (3.46, 2.52, 0.16), cream, 0.077)
    box("Recess", (0, 0.85, 1.055), (3.32, 2.38, 0.16), night, 0.078)
    for s in (-1, 1):
        for t in (-1, 1):
            disk("Rivet", (s * 1.49, 0.85 + t * 0.99, 1.15), 0.066, 0.045, steel)
            box(
                "Groove",
                (s * 1.49, 0.85 + t * 0.99, 1.176),
                (0.081, 0.012, 0.008),
                rubber,
                0.002,
                r=(0, 0, s * 0.47),
            )
        for k in range(3):
            y = 1.48 - 0.175 * k
            wire(
                "Chase",
                [
                    (s * 1.24, y + 0.129, 1.155),
                    (s * 1.08, y, 1.155),
                    (s * 0.92, y + 0.129, 1.155),
                ],
                0.045,
                orange if k == 0 else led,
                poly=True,
            )
    text("FREE", (0, 1.36, 1.145), 0.57, cream)
    box("Slot", (0, 0.42, 1.16), (2.64, 0.55, 0.12), steel, 0.058)
    box("Opening", (0, 0.42, 1.226), (2.35, 0.31, 0.05), rubber, 0.023)
    box("Tray", (0, -1.052, 0.96), (3.48, 1.96, 0.14), night, 0.065)
    box("Lip", (0, -2.015, 1.164), (3.54, 0.21, 0.53), orange, 0.099)
    for s in (-1, 1):
        box("Rail", (s * 1.675, -1.113, 1.122), (0.18, 1.77, 0.36), orange, 0.084)
        for k in range(6):
            box(
                "Groove",
                (s * (0.87 + 0.116 * k), -1.11, 1.04),
                (0.042, 1.28, 0.052),
                rubber,
                0.02,
            )
    coin = group("TWO token")
    disk("Milled edge", zero, 0.755, 0.145, gold, coin)
    for i in range(60):
        a = i * pi / 30
        box(
            "Reed",
            (0.754 * cos(a), 0.754 * sin(a), 0),
            (0.012, 0.029, 0.109),
            orange,
            0.005,
            coin,
            (0, 0, a),
        )
    for s in [-1, 1]:
        disk("Enamel", (0, 0, s * 0.075), 0.62, 0.02, night, coin)
        ring("Bead", (0, 0, s * 0.074), 0.668, 0.019, cream, coin)
        sign((0, 0, s * 0.094), 0.85, gold, coin)
    for f, y, z, a, w in [
        (1, 0.46, 0.39, -90, 0),
        (17, 0.46, 0.43, -90, 0),
        (26, 0.41, 1.83, -83, 0),
        (38, -0.16, 2.33, -30, 18),
        (48, -1.04, 1.16, 3, -7),
        (53, -0.94, 1.34, -10, 5),
        (60, -1.13, 1.12, 0, -2),
        (68, -1.15, 1.12, 0, 0),
    ]:
        key(coin, f, (0, y, z), (radians(a), 0, radians(w)))
    save("D-Pocket", [(1, "Free play"), (17, "Release"), (38, "Apex"), (68, "Collect")])


def controller():
    from scipy.interpolate import CubicSpline

    setup(7.43, 27, -16, (0, -0.15, 0.46))
    body = group("Pad")
    contour = [
        (0, 1.21),
        (1.2, 1.24),
        (1.9, 1.1),
        (2.32, 0.68),
        (2.64, -0.34),
        (2.78, -1.38),
        (2.57, -1.79),
        (2.1, -1.76),
        (1.4, -0.92),
        (0.96, -0.63),
        (0, -0.58),
    ]
    contour += [(-x, y) for x, y in contour[-2::-1]]
    pts = CubicSpline(range(len(contour)), contour, bc_type="periodic")(
        np.arange(0, len(contour) - 1, 0.05)
    )
    slab("Lower shell", pts, (0, 0, 0.37), 0.29, night, body, 0.199)
    slab("Seam", pts, (0, 0, 0.551), 0.094, pop, body, 0.144)
    slab("Upper shell", pts, (0, 0, 0.67), 0.245, cream, body, 0.182)
    for s in (-1, 1):
        box(
            "Shoulder",
            (s * 1.63, 1.19, 0.57),
            (1.19, 0.53, 0.58),
            rubber,
            0.16,
            body,
            (0, 0, -s * 0.228),
        )
        disk("Socket", (s * 0.734, -0.329, 1), 0.43, 0.14, night, body)
        ring("Trim", (s * 0.734, -0.329, 1.077), 0.353, 0.028, orange, body)
        disk("Stick", (s * 0.734, -0.329, 1.158), 0.167, 0.21, steel, body)
        disk("Thumb", (s * 0.734, -0.329, 1.32), 0.326, 0.181, rubber, body, 0.079)
        ring("Knurl", (s * 0.734, -0.329, 1.4), 0.25, 0.019, night, body)
        disk(
            "Well",
            (s * 1.717, 0.345, 0.988),
            0.657,
            0.07,
            plum if s > 0 else night,
            body,
        )
        for k, m in enumerate([pop, orange, berry]):
            a = s * 0.5
            patch = group(
                "Inlay %d" % (k + 1),
                (s * (1.97 + 0.123 * k), -0.548 - k * 0.303, 0.979),
                body,
                a,
            )
            wire(
                "Chevrons",
                [(-0.354, 0, 0), (0, -0.125, 0), (0.354, 0, 0)],
                0.081,
                m,
                patch,
                poly=True,
            )
            st = 13 + 23 * k
            key(patch, st, s=0.0001)
            key(patch, st + 8, s=1.14)
            key(patch, st + 12, s=1)
    for i, m in enumerate((pop, orange, berry, night)):
        x = 1.717 + 0.371 * cos(pi * i / 2)
        y = 0.345 + 0.371 * sin(pi * i / 2)
        disk("Action", (x, y, 1.115), 0.19, 0.222, m, body, 0.061)
        disk("Pip", (x, y, 1.23), 0.038, 0.014, white, body)
    for a in [0, pi / 2]:
        box(
            "D pad",
            (-1.717, 0.345, 1.122),
            (1.01, 0.36, 0.225),
            rubber,
            0.066,
            body,
            (0, 0, a),
        )
    disk("Hub", (-1.717, 0.345, 1.17), 0.223, 0.131, rubber, body)
    disk("Guide", (0, 0.59, 1.006), 0.328, 0.116, night, body)
    sign((0, 0.59, 1.08), 0.39, white, body)
    for i in range(3):
        d = disk("Progress", ((i - 1) * 0.144, 0.071, 0.977), 0.046, 0.026, led, body)
        key(d, 13 + 23 * i, s=0.01)
        key(d, 17 + 23 * i, s=1)
    for f, a in [(1, -0.16), (39, 0), (77, 0.24), (96, 0.24)]:
        key(body, f, r=(0, 0, a))
    save("E-Worn", [(1, "New"), (13, "Level 1"), (36, "Level 2"), (59, "Level 3")])


if __name__ == "__main__":
    for fn in sys.argv[1:]:
        globals()[fn]()
