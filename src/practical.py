"""Generate editable, transparent 3D effects passes. Coordinates match series cameras."""

import numpy as np
from scipy.spatial.transform import Rotation
from series import st, B, Path, pose, V
from art import C, S, grouped
import shapely, trimesh, sys
from math import pi


def shader(c, shine=0.3):
    m = B.data.materials.new(c)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    m.diffuse_color = st.rgb(c)
    for prop, value in [
        ("Metallic", 0.64),
        ("Roughness", 0.21),
        ("Base Color", st.rgb(c)),
        ("Emission Color", st.rgb(c)),
        ("Emission Strength", shine),
    ]:
        b.inputs[prop].default_value = value
    return m


def cloud(title):
    rng = np.random.default_rng(744)
    if title == "Voxel":
        unit = trimesh.creation.box()
        grid = np.arange(-44, 45) * 0.029
        x, y = np.meshgrid(grid, grid)
        mask = shapely.contains_xy(
            shapely.union_all(st.parts()[:5]), C[0] + S * x, C[1] - S * y
        )
        tiles = np.c_[x[mask], y[mask]]
        xy = np.tile(tiles, (2, 1))
        count = len(xy)
        goal = np.c_[xy, np.repeat([-0.028, 0], len(tiles))]
        colors = [
            "#5701AE",
            "#92208E",
            "#CB176F",
            "#FF0E52",
            "#FF4746",
            "#FF763A",
            "#FF9C36",
        ]
        ids = np.clip(np.floor((goal[:, 1] + 1.14) * 3).astype(int), 0, 6)
        a = rng.uniform(-np.pi, np.pi, count)
        rad = rng.uniform(1.6, 4.7, count)
        start = np.c_[rad * np.cos(a), rad * np.sin(a), rng.uniform(-1, 1, count)]
        bend = np.c_[-np.sin(a), np.cos(a), rng.uniform(-1, 1, count)] * 1.6
        turns = rng.uniform(-4, 4, (count, 3))
        delay = rng.uniform(0, 8, (count, 1)) + 4 * (xy[:, 1:2] + 1)
        frames = [13, 18, 23, 28, 33, 38, 43, 48, 53, 56, 60, 62]

        def at(f):
            t = np.clip((f - 13 - delay) / 26, 0, 1)
            t = t * t * (3 - 2 * t)
            pos = start * (1 - t) + goal * t + bend * np.sin(t * pi)
            size = 0.028 * np.clip((f - 13) / 14, 0, 1) * np.clip((62 - f) / 6, 0, 1)
            return pos, turns * (1 - t), np.full((count, 3), size)
    elif title == "Frostbite":
        unit = trimesh.creation.cone(radius=0.5, height=1, sections=6)
        count = 420
        colors = ["#b5ebff", "#5889b5", "#28537b", "#e6fbff"]
        ids = rng.integers(len(colors), size=count)
        theta = rng.uniform(0, 2 * pi, count)
        dirs = np.c_[np.cos(theta), np.sin(theta), rng.uniform(-0.35, 0.35, count)]
        tip = dirs * rng.uniform(0.92, 1.15, (count, 1))
        base = np.c_[np.zeros(count), rng.uniform(0.8, 1.7, count), theta]
        scale = rng.uniform(0.05, 0.19, (count, 1)) * [1, 1, 3.8]
        drift = rng.uniform(-2, 2, (count, 3))
        speed = rng.uniform(0.6, 2, (count, 1))
        frames = [3, 12, 20, 28, 36, 41, 44, 47, 51, 56, 61, 68, 76, 80]

        def at(f):
            t = np.clip((f - 41) / 25, 0, 2)
            u = np.clip((f - 3 - theta[:, None] * 3) / 16, 0, 1)
            return (
                tip + dirs * speed * t * 1.85 + [0, -0.8 * t * t, 0],
                base + t * drift,
                scale * u * np.clip((80 - f) / 21, 0, 1),
            )
    else:
        unit = trimesh.creation.icosphere(subdivisions=0)
        count = 650
        colors = ["#b277ff", "#e1d3fe", "#6e6489", "#423864", "#2e2342"]
        ids = rng.integers(len(colors), size=count)
        theta = rng.uniform(0, 2 * pi, count)
        dist = rng.uniform(1.2, 4, count)
        spin = rng.uniform(-4, 4, (count, 3))
        scale = rng.uniform(0.018, 0.15, (count, 1)) * [1, 0.49, 1.3]
        frames = list(range(1, 70, 3)) + [72]

        def at(f):
            t = np.clip((f - 7) / 40, 0, 1)
            u = max(0, (f - 47) / 17)
            a = theta + t * t * 8 / dist + u * 1.4
            r = dist * (1 - 0.98 * t**2 + u * 1.8)
            return (
                np.c_[np.cos(a) * r, np.sin(a) * r * 0.66, np.sin(a) * r * 0.55],
                spin * (t + u),
                scale * min(1, (72 - f) / 16),
            )

    print("ELEMENTS", title, count, flush=True)
    nv = len(unit.vertices)
    faces = (unit.faces[None, :, :] + np.arange(count)[:, None, None] * nv).reshape(
        -1, 3
    )

    def vertices(f):
        pos, rot, size = at(f)
        return (
            pos[:, None, :]
            + np.einsum(
                "ijk,ilk->ilj",
                Rotation.from_euler("xyz", rot).as_matrix(),
                unit.vertices[None, :, :] * size[:, None, :],
            )
        ).reshape(-1, 3)

    me = B.data.meshes.new(title + " fragments")
    me.from_pydata(vertices(frames[0]).tolist(), [], faces.tolist())
    ob = B.data.objects.new(title + " array", me)
    st.sc.collection.objects.link(ob)
    for c in colors:
        me.materials.append(shader(c, 0.38))
    me.polygons.foreach_set(
        "material_index", np.repeat(ids, len(unit.faces)).astype(np.int32)
    )
    ob.shape_key_add(name="Basis")
    for j, f in enumerate(frames[1:], 1):
        shape = ob.shape_key_add(name="Frame %d" % f, from_mix=False)
        shape.data.foreach_set("co", vertices(f).astype("f").ravel())
        for i in range(j - 1, min(len(frames), j + 2)):
            st.key(shape, "value", float(i == j), frames[i])
    for fc in me.shape_keys.animation_data.action.fcurves:
        for p in fc.keyframe_points:
            p.interpolation = "LINEAR"
    return frames[0], frames[-1]


def tools():
    materials = [
        shader(c, s)
        for c, s in [
            ("#252739", 0.12),
            ("#b5bdcc", 0.14),
            ("#FF9C36", 1.8),
            ("#11121c", 0.06),
        ]
    ]
    for j in range(4):
        arm = B.data.objects.new(["East", "North", "West", "South"][j], None)
        st.sc.collection.objects.link(arm)
        arm.rotation_euler.z = pi * j / 2
        for x, y, z, l, w, h, m in [
            (1.26, 0, -0.2, 1.85, 0.54, 0.32, 0),
            (0.7, 0, -0.1, 1, 0.29, 0.26, 1),
            (0.12, 0, -0.07, 0.24, 0.63, 0.36, 0),
            (0.06, 0, 0.13, 0.06, 0.47, 0.04, 2),
            (0.35, 0, 0.05, 0.06, 0.37, 0.11, 3),
            (0.95, 0, 0.07, 0.29, 0.48, 0.16, 0),
            (0.92, 0, 0.17, 0.13, 0.28, 0.05, 2),
            *[(1.2 + i * 0.11, 0, 0, 0.055, 0.45, 0.16, 3) for i in range(9)],
            *[(0.96, s * 0.23, 0.01, 1.25, 0.064, 0.1, 1) for s in (-1, 1)],
        ]:
            B.ops.mesh.primitive_cube_add(size=1)
            o = B.context.object
            o.parent = arm
            o.location = x, y, z
            o.scale = l, w, h
            o.data.materials.append(materials[m])
            mod = o.modifiers.new("Chamfer", "BEVEL")
            mod.width = 0.065
            mod.segments = 2
        for f, r in [
            (1, 4.6),
            (14, 2),
            (22, 1.15),
            (28, 1.72),
            (36, 1.72),
            (38 + 3 * [2, 4, 1, 0][j], 1.72),
            (41 + 3 * [2, 4, 1, 0][j], 1.14),
            (55, 1.14),
            (67, 4.6),
        ]:
            st.key(
                arm, "location", (np.cos(j * pi / 2) * r, np.sin(j * pi / 2) * r, 0), f
            )
    return 1, 67


def make(name):
    st.reset()
    B.ops.wm.open_mainfile(filepath=str(Path("motion", name + ".blend").resolve()))
    sc = st.sc = B.context.scene
    B.context.preferences.filepaths.save_version = 0
    for o in list(sc.objects):
        if o.type in ["MESH", "EMPTY"]:
            B.data.objects.remove(o, do_unlink=True)
    sc.name = name + " FX"
    sc.frame_start, sc.frame_end = tools() if name == "Assembly" else cloud(name)
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 10
    sc.render.use_persistent_data = True
    sc.cycles.samples = 8
    sc.frame_set(sc.frame_start)
    sc.render.filepath = "//../.cache/" + name + "FX/####"
    st.save("motion/" + name + "-FX.blend")
    sc.render.filepath = str(Path(".cache", name + "FX").resolve()) + "/####"
    B.ops.render.render(animation=True)


if __name__ == "__main__":
    for name in sys.argv[1:] or ["Voxel", "Frostbite", "Singularity", "Assembly"]:
        make(name)
