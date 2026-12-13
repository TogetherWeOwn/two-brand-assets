"""Stop motion and opera. Coordinates use Z up, audience at negative Y."""

import bpy as b, sys, random, math, os, time
from mathutils import Vector
from math import *
from pathlib import Path
from functools import lru_cache
import cairosvg

job = int(sys.argv[1])
fps = 12
D = {14: 12, 19: 19, 21: 26}[job]
tmp = Path("../.cache/V2", str(job))
tmp.mkdir(parents=True, exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.world = b.data.worlds.new("Bounce")
s.world.color = (0.23, 0.20, 0.21)
s.render.engine = "CYCLES"
s.cycles.samples = 3
s.cycles.max_bounces = 2
s.cycles.use_denoising = True
s.render.threads_mode = "FIXED"
s.render.threads = 24
s.render.resolution_x = 1280
s.render.resolution_y = 720
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.compression = 12
s.render.fps = fps
s.frame_end = D * fps
s.render.use_persistent_data = True
s.view_settings.look = "AgX - Medium High Contrast"
W = "fff3d4"
K = "20182a"
Y = "ffbb32"
R = "dd352a"
M = "58d8bd"
P = "b388fc"
A = "fc6728"
B = "2769bf"


@lru_cache(None)
def mat(c):
    m = b.data.materials.new(c)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    m.diffuse_color = p.inputs["Base Color"].default_value = tuple(
        (a / 255) ** 2.2 for a in bytes.fromhex(c)
    ) + (1,)
    p.inputs["Roughness"].default_value = 0.65
    return m


def add(n, p, c=None, parent=None):
    o = b.context.object
    o.parent = parent
    o.name = n
    o.location = p
    if c:
        o.data.materials.append(mat(c))
    return o


def group(n, p=(0, 0, 0), parent=None):
    b.ops.object.empty_add(type="PLAIN_AXES")
    return add(n, p, None, parent)


def ball(n, p, d, c, g=None):
    b.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=1)
    o = add(n, p, c, g)
    o.scale = d
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def box(n, p, d, c, g=None, r=0.06):
    b.ops.mesh.primitive_cube_add(size=1)
    o = add(n, p, c, g)
    for v in o.data.vertices:
        for i in range(3):
            v.co[i] *= d[i]
    if r:
        mod = o.modifiers.new("Soft edge", "BEVEL")
        mod.width = r
        mod.segments = 4
        mod.harden_normals = True
    return o


def text(t, p, size, c, g=None):
    b.ops.object.text_add()
    o = add(t, p, c, g)
    o.data.body = t
    o.data.align_x = "CENTER"
    o.data.align_y = "CENTER"
    o.data.size = size
    o.rotation_euler.x = pi / 2
    o.data.extrude = 0.01
    return o


def mark(p, w, g, asset="Icon-paper"):
    import re

    a = Path("brand/" + asset + ".svg").read_text()
    x, y, u, v = map(float, a.split('viewBox="')[1].split('"')[0].split())
    from svgpathtools import parse_path

    cu = b.data.curves.new(asset, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = 0.005
    for d in re.findall(' d="([^"]+)"', a):
        for sub in parse_path(d).continuous_subpaths():
            pts = [seg.point(i / 16) for seg in sub for i in range(16)]
            sp = cu.splines.new("POLY")
            sp.points.add(len(pts) - 1)
            for pt, z in zip(sp.points, pts):
                pt.co = (
                    (z.real - x - u / 2) * w / u,
                    (y + v / 2 - z.imag) * w / u,
                    0,
                    1,
                )
            sp.use_cyclic_u = True
    o = b.data.objects.new(asset, cu)
    s.collection.objects.link(o)
    o.parent = g
    o.location = p
    o.rotation_euler.x = pi / 2
    cu.materials.append(mat("f7f7f7"))


def light(p, w, size, c):
    b.ops.object.light_add(type="AREA", location=p)
    o = b.context.object
    o.data.energy = w
    o.data.shape = "DISK"
    o.data.size = size
    o.data.color = c
    o.rotation_euler = (
        (Vector((0, 0, 1.8)) - o.location).to_track_quat("-Z", "Y").to_euler()
    )


b.ops.object.camera_add()
cam = s.camera = b.context.object
cam.data.lens = 48


def pose(o, t, p=None, r=None, d=None):
    for key, v in zip(("location", "rotation_euler", "scale"), (p, r, d)):
        if v is not None:
            setattr(o, key, v)
            o.keyframe_insert(key, frame=round(t * fps) + 1)


def view(t, p, target):
    pose(cam, t, p, (Vector(target) - Vector(p)).to_track_quat("-Z", "Y").to_euler())


def scoot():
    light((-4, -5, 7), 1150, 5, (1, 0.79, 0.64))
    light((4, -3, 4), 570, 4, (0.65, 0.78, 1))
    light((1, 2, 6), 940, 3, (1, 0.58, 0.21))
    box("Sea glass wall", (0, 3, 4), (27, 0.2, 16), "235456")
    for j in range(32):
        box(
            "Oak",
            ((j - 16) * 0.77, 0, -0.08),
            (0.76, 24, 0.15),
            ["ad613d", "985538", "b16e44"][j % 3],
        )
    ball("Braided rug", (0, -2, 0.01), (4.5, 2, 0.07), "ef914b")
    for x in [-4, 0, 4]:
        box("Walnut", (x, 2.77, 4.4), (2.4, 0.15, 2.65), K)
        box("Screen print", (x, 2.67, 4.4), (2.2, 0.08, 2.45), W)
        for i in range(3):
            ball(
                "Sun",
                (x + 0.44 * (i - 1), 2.6 - i * 0.03, 4.3 + 0.38 * sin(i * 3 + x)),
                (0.48, 0.04, 0.48),
                [R, Y, M][i],
            )
    for x in [-3.6, 3.6]:
        for y in [-0.63, 1]:
            box("Foot", (x, y, 0.24), (0.32, 0.33, 0.6), K)
    box("Sofa", (0, 0.17, 0.65), (8.55, 2.8, 0.85), "a22334", r=0.36)
    for x in [-3.98, 3.98]:
        box("Arm", (x, 0.1, 1.27), (0.86, 2.9, 1.71), "e6463c", r=0.38)
    for x in [-2.32, 0, 2.32]:
        box("Tuft", (x, 1.08, 1.99), (2.37, 1, 2.35), R, r=0.49)
        for a in [-0.5, 0.5]:
            ball("Button", (x + a, 0.54, 2.6), (0.07, 0.05, 0.07), "9f2724")
        seat = box("Seat", (x, -0.27, 1.23), (2.34, 2.18, 0.57), "f04c39", r=0.25)
        if x == 0:
            for t, z in [
                (0, 1.21),
                (5, 1.21),
                (5.5, 1.29),
                (6, 1.235),
                (9.5, 1.235),
                (10.1, 1.05),
                (10.4, 1.17),
                (10.8, 1.1),
            ]:
                pose(seat, t, (0, -0.27, z))
    for j, (c, x0, x1, h) in enumerate(
        [
            (M, -2.62, -2.92, 1.08),
            (Y, -0.87, -1.62, 0.89),
            (P, 0.87, 1.62, 1.2),
            (A, 2.62, 2.91, 0.91),
        ]
    ):
        g = group("Guest " + str(j))
        ball("Belly", (0, 0, h), (0.88, 0.7, h + 0.13), c, g)
        for k in [-1, 1]:
            ear = ball(
                "Ear",
                (0.44 * k, 0, 2 * h),
                (0.21, 0.23, [0.32, 0.19, 0.61, 0.27][j]),
                c,
                g,
            )
            ear.rotation_euler.y = k * 0.34
            eye = ball("Eye", (0.295 * k, -0.583, h + 0.33), (0.21, 0.16, 0.245), W, g)
            pupil = ball("Pupil", (0, -0.145, 0), (0.49, 0.36, 0.52), K, eye)
            ball("Gleam", (-0.32, -0.79, 0.38), (0.26,) * 3, W, pupil)
            for t in (1.45 + j * 0.16, 4.8 + j * 0.14, 8 + j * 0.27):
                for dt, z in [(0, 0.245), (0.09, 0.023), (0.21, 0.245)]:
                    pose(eye, t + dt, d=(0.21, 0.16, z))
            for t, a, z in [
                (0, 0, 0),
                (1.2, 0, 0),
                (1.55, 0, 0.07),
                (2.1, 0, 0),
                (2.6, -x0 * 0.027, -0.04),
                (5, -x0 * 0.027, -0.04),
                (6, 0, -0.045),
                (8.2, 0, 0),
                (10, 0, -0.05),
            ]:
                pose(pupil, t, (a / 0.21, -0.91, z / 0.245))
            ball("Sock", (0.39 * k, -0.71, 0.19), (0.285, 0.39, 0.245), c, g)
            paw = ball("Paw", (0.69 * k, -0.57, 0.69), (0.225, 0.26, 0.38), c, g)
            if j == 1 and k == 1:
                for t, x, z in [
                    (5, 0.69, 0.69),
                    (5.7, 1.12, 0.7),
                    (6.1, 1.23, 0.15),
                    (6.38, 1.18, 0.58),
                    (6.75, 1.23, 0.15),
                    (7.2, 1.17, 0.54),
                    (7.8, 0.68, 0.69),
                ]:
                    pose(paw, t, (x, -0.72, z), (0, 1, 0))
        ball("Smile", (0, -0.695, h - 0.025), (0.145, 0.044, 0.089), K, g)
        ball("Tongue", (0, -0.729, h - 0.062), (0.09, 0.018, 0.036), "ff6881", g)
        for f in range(0, 145, 2):
            t = f / 12
            u = max(0, min(1, (t - 2.9 - j * 0.19) / 1.93))
            a = sin(pi * u)
            hop = abs(sin(3 * pi * u)) * a
            v = max(0, min(1, (t - 9.5) * 2))
            jump = sin(pi * v) * 0.18
            pose(
                g,
                t,
                (
                    x0 + (x1 - x0) * u,
                    -0.18,
                    1.44 + 0.19 * hop + 0.025 * sin(4 * t + j) + jump,
                ),
                (0, 0.1 * sin(6 * pi * u) + 0.03 * sin(t * 3 + j), 0.13 * x1 / 3 * u),
                (1 - 0.31 * u, 1, 1 + 0.07 * hop + 0.015 * sin(t * 4 + j)),
            )
    pad = group("Player five", (0, -1.48, 1.44))
    pad.rotation_euler.x = -0.48
    box("Pad", (0, 0, 0), (1.26, 0.28, 0.59), "273057", pad, 0.14)
    for k in [-1, 1]:
        ball("Grip", (k * 0.49, 0, -0.13), (0.23, 0.18, 0.37), "273057", pad)
    for i in [0, 1]:
        box(
            "D-pad",
            (-0.407, -0.17, 0.02),
            (0.25 if i else 0.075, 0.06, 0.075 if i else 0.25),
            K,
            pad,
        )
    for i, c in enumerate([M, Y, R, P]):
        ball(
            "Key",
            (0.4 + 0.093 * sin(i * pi / 2), -0.17, 0.04 + 0.093 * cos(i * pi / 2)),
            (0.05, 0.037, 0.05),
            c,
            pad,
        )
    mark((0, -0.152, 0), 0.34, pad)
    for t, z in [(0, 1.44), (8, 1.44), (8.65, 1.75), (9.2, 1.08), (9.7, -1)]:
        pose(pad, t, (0, -1.48 - max(0, t - 8) * 2, z))
    for t, p, q in [
        (0, (0, -14, 3.7), (0, 0, 2.25)),
        (2, (0, -14, 3.7), (0, 0, 2.25)),
        (5.5, (0, -12.5, 3.3), (0, 0, 2.15)),
        (8, (0, -8, 2.8), (0, 0, 1.98)),
        (9, (0, -6, 3.5), (0, 0, 1.72)),
        (10.1, (0, -3.85, 1.82), (0, 0, 2.8)),
        (10.55, (0, -4.1, 2.35), (0, 0, 2.96)),
        (11.25, (0, -3.3, 2.12), (1.6, 0, 3)),
    ]:
        view(t, p, q)


def build():
    s.frame_set(1)
    b.ops.file.pack_all()
    b.ops.wm.save_as_mainfile(
        filepath=str(Path(f"film/F{job}.blend").resolve()), compress=True
    )


def render():
    for f in (
        range(1, s.frame_end + 1) if len(sys.argv) == 2 else map(int, sys.argv[2:])
    ):
        start = time.time()
        s.frame_set(f)
        s.render.filepath = str((tmp / f"{f:04}.png").resolve())
        b.ops.render.render(write_still=True)
        print("DONE", f, time.time() - start, flush=True)


if job == 14:
    scoot()
    build()
    render()


def opera():
    s.world.color = (0.08, 0.04, 0.055)
    light((-3, -4, 5), 700, 3, (1, 0.6, 0.35))
    light((3, -4, 4), 530, 2, (0.65, 0.71, 1))
    light((0, 1.2, 4.6), 820, 2, (1, 0.75, 0.32))
    velvet = "830c28"
    gold = "f6b548"
    box("Chiller", (0, 3, 2), (22, 0.3, 13), "243957")
    for side in (-1, 1):
        box("Refrigerator", (side * 4.8, 0, 2), (0.6, 6, 9), "c0dced")
        for i in range(7):
            x = side * (3.25 + 0.21 * i)
            ball("Pleats", (x, 0.6, 2.4), (0.23, 0.48, 3.8), [velvet, "b00a24"][i % 2])
        for i in range(6):
            ball(
                "Drape",
                (side * (0.35 + 0.66 * i), 0.38, 4.95 + 0.25 * cos(i * 1.25)),
                (1.09, 0.63, 0.89),
                velvet,
            )
    for i in range(31):
        x = (i - 15) * 0.27
        ball(
            "Brass fringe", (x, 0.05, 4 + 0.23 * cos(x * 2)), (0.082, 0.081, 0.13), gold
        )
        ball("Bulb", (x, -1.23, 0.57), (0.082,) * 3, W)
    box("Header", (0, 0.5, 5.6), (10, 1, 1.96), velvet)
    ball("Medallion", (0, -0.26, 4.33), (0.62, 0.12, 0.62), gold)
    ball("Inlay", (0, -0.36, 4.33), (0.56, 0.08, 0.56), velvet)
    mark((0, -0.46, 4.33), 0.8, None)
    box("Shelf", (0, 0, 0.32), (10, 2.5, 0.51), "a9d2dc")
    box("Footlights", (0, -1.21, 0.34), (9.5, 0.21, 0.48), velvet)
    for i in range(18):
        x = i * 0.5 - 4.25
        ball(
            "Audience",
            (x, -2.72, 0.05 + 0.08 * sin(i)),
            (0.29, 0.26, 0.45),
            ["477353", "ad3935", "e4ad43"][i % 3],
        )
        ball("Leaf", (x, -2.72, 0.47 + 0.08 * sin(i)), (0.13, 0.05, 0.05), "337941")
    for i in range(33):
        random.seed(i)
        ball(
            "Star",
            (random.uniform(-3.3, 3.3), 2.6, random.uniform(1, 4.7)),
            (0.03,) * 3,
            gold,
        )
    for j, c in enumerate([R, B]):
        sign = j * 2 - 1
        g = group("Tenor" if j == 0 else "Soprano")
        box("Fresh pasta", (0, 0, 0), (1.72, 0.36, 1.82), "ed9e2b", g, 0.16)
        for k in (-1, 1):
            for i in range(10):
                x = i * 0.179 - 0.805
                ball("Crimp", (x, 0, k * 0.91), (0.112, 0.148, 0.105), Y, g)
                ball("Crimp", (k * 0.86, 0, x), (0.105, 0.148, 0.112), Y, g)
            hand = ball("Glove", (k * 1.11, 0, 0), (0.188, 0.175, 0.198), W, g)
            arm = ball("Arm", (k * 0.93, 0, 0), (0.36, 0.09, 0.09), c, g)
            for f in range(0, 229, 4):
                t = f / 12
                ang = (
                    0.85 * sin(t * 3 + j) + 0.48
                    if (j * 4 + 1.5 < t < 6 + j * 4 or t > 10)
                    else -0.95
                )
                pose(
                    arm,
                    t,
                    (k * (0.86 + 0.25 * cos(ang)), 0, 0.25 * sin(ang)),
                    (0, -k * ang, 0),
                )
                pose(hand, t, (k * (0.86 + 0.6 * cos(ang)), 0, 0.6 * sin(ang)))
            ball("Eye", (k * 0.27, -0.531, 0.24), (0.08, 0.069, 0.13), K, g)
            brow = ball("Brow", (k * 0.28, -0.48, 0.46), (0.15, 0.06, 0.044), K, g)
            brow.rotation_euler.y = k * 0.32
            ball("Shoe", (k * 0.41, -0.04, -1.12), (0.25, 0.26, 0.158), K, g)
            ball("Blush", (k * 0.46, -0.49, -0.02), (0.12, 0.06, 0.081), "e5643c", g)
            bow = ball("Bow", (k * 0.15, -0.34, -0.77), (0.17, 0.089, 0.129), c, g)
            bow.rotation_euler.y = -k * 0.19
        ball("Ricotta", (0, -0.18, 0), (0.82, 0.405, 0.86), "ffcb61", g)
        mouth = ball("Aria", (0, -0.58, -0.21), (0.18, 0.06, 0.16), K, g)
        for f in range(229):
            t = f / 12
            v = 1.8 + j * 4 < t < 5.8 + j * 4 or t >= 9.8
            h = (0.19 + 0.065 * sin(t * 9) + 0.015 * sin(t * 32)) if v else 0.038
            pose(mouth, t, d=(0.16 if v else 0.12, 0.07, h))
            pose(
                g,
                t,
                (sign * (1.68 + 0.21 * cos(t * 1.6)), 0, 1.84 + 0.07 * sin(3 * t)),
                (0, 0.103 * sin(3 * t + j), -sign * (0.26 + 0.21 * cos(t))),
                (1, 1, 1 + 0.053 * sin(t * 3)),
            )
    jar = group("Parmesan")
    box("Cheese", (0, 0, 0), (1.08, 0.95, 1.42), W, jar, 0.21)
    box("Label", (0, -0.47, 0), (1.08, 0.06, 0.85), "22634f", jar)
    text("GRATED", (0, -0.51, 0), 0.21, W, jar)
    box("Lid", (0, 0, 0.77), (1.13, 1.03, 0.22), R, jar)
    hand = group("Midnight snack")
    box("Palm", (0, 0, 1.94), (1.87, 0.79, 3.41), "f0a275", hand, 0.38)
    for i in range(4):
        ball(
            "Finger",
            (0.7 - 0.47 * i, -0.41, 0.4 + 0.12 * cos(i)),
            (0.223, 0.3, 1.12),
            "f3ae88",
            hand,
        )
    for t, z in [(0, 1.31), (13.5, 1.31), (14, 1.35), (15.6, 7.5)]:
        pose(jar, t, (0, -0.59, z))
    for t, z in [(11, 8), (13.5, 1.55), (14, 1.59), (15.6, 7.74)]:
        pose(hand, t, (0, -0.99, z))
    door = group("Door hinge", (-5, -3.15, 0))
    box("Fridge door", (5, 0, 2), (10, 0.25, 12), "101223", door)
    m = mat("101223").node_tree
    m.links.new(
        m.nodes.new("ShaderNodeEmission").outputs[0],
        m.nodes["Material Output"].inputs[0],
    )
    next(n for n in m.nodes if n.type == "EMISSION").inputs[1].default_value = 0
    for t, a in [(0, 0), (1.48, -1.85), (16.42, -1.85), (17.16, 0)]:
        pose(door, t, r=(0, 0, a))
    for t, y, x in [
        (0, -14, 0),
        (2, -14, 0),
        (4, -8, -1.44),
        (5, -8, -1.44),
        (7, -8, 1.44),
        (9, -8, 1.44),
        (11, -14, 0),
        (15, -14, 0),
        (17, -12, 0),
    ]:
        view(t, (x, y, 2.78), (x, 0, 2.33))


if job == 19:
    opera()
    build()
    render()


def flight():
    random.seed(41)
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.cycles.samples = 2
    s.cycles.max_bounces = 0
    s.cycles.use_denoising = False
    s.world.color = (0.38, 0.74, 0.98)
    cam.data.lens = 23
    # Direct light and a constant offset on the shadow side.
    b.ops.object.light_add(type="SUN")
    sun = b.context.object
    sun.rotation_euler = (0.32, -0.63, 0.18)
    sun.data.energy = 2.2
    sun.data.angle = 0.002
    box("Canal", (0, 72, -0.15), (180, 210, 0.25), "2298bd", r=0)
    for i in range(24):
        y = i * 5
        for a in [-1, 1]:
            z = random.uniform(7, 14) if i < 20 else random.uniform(4, 8)
            c = random.choice(
                ["ff9a61", "facc84", "ffffcb", "ed6953", "579cbe", "f3acac"]
            )
            box("Row house", (a * 9, y, z / 2), (9.7, 4.92, z), c, r=0)
            box("Coping", (a * 9, y, z), (9.92, 5, 0.31), W, r=0)
            for h in range(2, int(z) - 1, 3):
                box("Shutters", (a * 4.12, y, h), (0.12, 2.1, 1.8), "13435a", r=0)
                box("Slat", (a * 4, y, h), (0.18, 0.12, 1.8), W, r=0)
            if i % 4 == 0:
                box("Balcony", (a * 3.21, y, 8.35), (2.3, 4, 0.25), W, r=0)
                box("Ironwork", (a * 2.15, y, 8.88), (0.08, 4, 0.91), K, r=0)
        if i % 4 == 2 and i < 19:
            box("Line", (0, y, 8.7), (9, 0.04, 0.05), K, r=0)
            for k in range(8):
                cloth = box(
                    "Laundry",
                    (k - 3.5, y, 7.87),
                    (0.89, 0.043, 1.71),
                    random.choice([W, Y, R, M]),
                    r=0,
                )
                cloth.rotation_euler.x = 0.12 * sin(k)
    box("Landing", (0, 124, 5), (21, 15, 10), "ef9d58")
    box("Terrace", (0, 124, 10), (21.4, 15.2, 0.31), "fff1c8")
    for i in range(35):
        x = random.uniform(-65, 65)
        y = random.uniform(135, 180)
        h = random.uniform(5, 25)
        box("City", (x, y, h / 2), (6, 6, h), "54869c", r=0)
        ball("Cloud", (x, y, h + 21), (8, 3, 2), W)
    for i in range(3):
        bird = group("Swift " + str(i), parent=cam)
        ball("Body", (0, 0, 0), (0.18, 0.16, 0.51), K, bird)
        ball("Ruff", (0, 0, 0.1), (0.188, 0.17, 0.12), W, bird)
        for a in [-1, 1]:
            wing = group("Shoulder", parent=bird)
            for k in range(3):
                o = ball(
                    "Flight feather",
                    (a * (0.53 - k * 0.09), 0, 0.085 * k),
                    (0.54 - k * 0.056, 0.046, 0.16),
                    W if k == 0 else K,
                    wing,
                )
                o.rotation_euler.y = -a * 0.25
            for f in range(0, 231, 2):
                pose(wing, f / 12, r=(0, 0, a * 0.6 * sin(f * 1.12 + i)))
        for f in range(0, 245, 2):
            t = f / 12
            off = max(0, t - [16, 13, 17][i])
            pose(
                bird,
                t,
                (
                    (i - 1) * 1.62
                    + 0.51 * sin(0.9 * t + i)
                    + (-1 if i == 1 else 1) * off**2,
                    0.34 * cos(2 * t + i) + off,
                    -4.6 - 0.6 * cos(t + i) - i - off,
                ),
                (0, 0.22 * sin(t), 0.27 * sin(t * 2 + i)),
            )
    # The sealed invite comes forward as the courier slows down
    letter = group("Invite", parent=cam)
    box("Envelope", (0, 0, 0), (1.6, 0.95, 0.03), W, letter, 0.014)
    for a in [-1, 1]:
        seam = box(
            "Seam", (0.4 * a, 0.25, 0.017), (0.94, 0.018, 0.006), "d38353", letter, 0
        )
        seam.rotation_euler.z = a * 0.55
    seal = box("Seal", (0, 0, 0.028), (0.76, 0.49, 0.02), K, letter, 0.01)
    cairosvg.svg2png(
        url="brand/Logo-night.svg",
        write_to=str(tmp / "seal.png"),
        output_width=1024,
        output_height=632,
    )
    b.ops.mesh.primitive_plane_add(size=1)
    label = add("Logo 1", (0, 0, 0.04), None, letter)
    label.scale = (0.7, 0.432, 1)
    m = mat("201829")
    label.data.materials.append(m)
    tree = m.node_tree
    image = tree.nodes.new("ShaderNodeTexImage")
    image.image = b.data.images.load(str((tmp / "seal.png").resolve()))
    p = tree.nodes["Principled BSDF"]
    tree.links.new(image.outputs[0], p.inputs["Base Color"])
    tree.links.new(image.outputs[1], p.inputs["Alpha"])
    for t, y, z in [
        (0, -1.2, -1.7),
        (3, -0.93, -1.7),
        (5, -1.3, -1.7),
        (15, -1.48, -1.7),
        (17.4, -0.23, -1.8),
        (18.3, -0.23, -1.8),
        (19.3, -0.19, -5.7),
        (20.3, -2, -6.5),
    ]:
        pose(letter, t, (0, y, z), (0.11, 0, 0.13 * sin(t)))
    for f in range(205):
        t = f / 12
        y = t * 6.6 - 5
        z = 4.18 + 0.63 * sin(t * 1.06) + max(0, t - 14) ** 2 * 0.67
        x = 1.47 * sin(t * 1.3)
        pose(
            cam,
            t,
            (x, y, z),
            (
                pi / 2 + 0.055 * cos(t) + 0.24 * max(0, min(1, t - 14)),
                0.07 * cos(t),
                -0.19 * cos(t * 1.3),
            ),
        )
    for t, y, z in [
        (18.5, 110, 13.3),
        (19.6, 116.8, 12.4),
        (21, 118.6, 12.35),
        (25.9, 117.5, 12.55),
    ]:
        view(t, (0, y, z), (0, 124, 12.55))
    person = group("Neighbor", (-1, 124, 10.15))
    ball("Coat", (0, 0, 1.14), (0.64, 0.45, 0.95), B, person)
    for a in [-1, 1]:
        ball("Trouser", (a * 0.25, 0, 0.48), (0.18, 0.2, 0.47), K, person)
        ball("Boot", (a * 0.25, -0.11, 0.12), (0.23, 0.36, 0.15), R, person)
    ball("Head", (0, 0, 2.22), (0.63, 0.56, 0.67), "bd5932", person)
    ball("Cap", (0, 0.04, 2.62), (0.72, 0.67, 0.43), Y, person)
    for a in [-1, 1]:
        ball("Eye", (a * 0.215, -0.54, 2.27), (0.056, 0.05, 0.082), K, person)
        ball("Hand", (a * 0.68, -0.31, 1.43), (0.19, 0.18, 0.22), "bd5932", person)
    ball("Nose", (0, -0.56, 2.12), (0.13, 0.12, 0.1), "8d4035", person)
    box("Pole", (-0.25, 123.67, 12.69), (0.075, 0.075, 5), K)
    flag = group("RSVP")
    box("Banner", (1.83, 0, 0), (3.68, 0.04, 2.3), R, flag)
    text("IN.", (1.82, -0.04, 0), 1.85, W, flag)
    for t, z, d in [
        (0, 10.25, 0.01),
        (20.3, 10.25, 0.01),
        (21.8, 14, 1),
        (22.25, 13.7, 1),
        (22.9, 13.87, 1),
        (26, 13.87, 1),
    ]:
        pose(flag, t, (-0.23, 123.66, z), d=(1, 1, d))
    for o in list(b.data.materials):
        if o == m:
            continue
        p = o.node_tree.nodes["Principled BSDF"]
        p.inputs["Emission Color"].default_value = o.diffuse_color
        p.inputs["Emission Strength"].default_value = 0.46


if job == 21:
    flight()
    build()
    render()
