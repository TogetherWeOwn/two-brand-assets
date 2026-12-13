"""One real-size scene and GLB per product, built directly from the print triangles."""

import sys

sys.path.insert(0, "src")
import studio as st
from studio import B, Vector, Path, rgb, np, trimesh
import json, sys, math

IDS = "dial switchback both curtain score planter cinema dog summit press".split()
LABELS = IDS


def mat(hex):
    m = B.data.materials.new(hex)
    m.use_nodes = True
    m.diffuse_color = rgb(hex)
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb(hex)
    b.inputs["Roughness"].default_value = 0.43
    return m


def product(j):
    id = IDS[j]
    st.reset()
    sc = st.sc
    sc.name = LABELS[j]
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.length_unit = "MILLIMETERS"
    sc.render.film_transparent = False
    sc.render.resolution_x = 1200
    sc.render.resolution_y = 960
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 10
    sc.cycles.use_denoising = True
    sc.cycles.samples = 8
    sc.cycles.max_bounces = 3
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.world.color = (0.5,) * 3
    folder = Path("V2/object", id)
    layout = (
        json.loads((folder / "placement.json").read_text())
        if j >= 0
        else [(id, [0, 0, 0], [0, 0, 0])]
    )
    black, white, slate = [mat(h) for h in ("#0C0C0C", "#F7F7F7", "#393942")]
    objects = []
    for i, (name, angles, xyz) in enumerate(layout):
        m = trimesh.load(folder / (name + ".stl"))
        data = B.data.meshes.new(name)
        data.from_pydata((m.vertices / 1000).tolist(), [], m.faces.tolist())
        data.update()
        obj = B.data.objects.new(name, data)
        sc.collection.objects.link(obj)
        obj.location = Vector(xyz) / 1000
        obj.rotation_euler = [math.radians(a) for a in angles]
        body = (
            mat(
                [
                    "#245766",
                    "#ca4832",
                    "#243052",
                    "#4d2746",
                    "#2c4168",
                    "#317779",
                    "#982f38",
                    "#aa4927",
                    "#232342",
                    "#123552",
                ][j]
            )
            if i % 2 == 0
            else mat("#ffb54d")
        )
        if name in [
            "End",
            "Easel",
            "Tower",
            "Court",
            "Cheek",
            "Mask",
            "Grips",
            "Footplate",
            "Basket",
            "Window",
            "Negative",
        ]:
            body = mat("#ffdfac")
        data.materials.append(body)
        data.materials.append(
            white if name not in ("Window", "Basket", "Negative") else black
        )
        for poly in data.polygons:
            x, y, z = poly.center * 1000
            if (
                (name == "Labyrinth" and z > 12.95)
                or (name in ["Window", "Selector", "Release"] and z > 3.01)
                or (name == "Marquee" and z > 2.01)
                or (name == "Positive" and z > 5.01 and math.hypot(x, y) < 22)
                or (name == "Pup" and z > 24.02)
                or (name.startswith("Round") and 0.1 < z < 1.3)
                or (name == "ReservoirSleeve" and y < -58.6)
            ):
                poly.material_index = 1
        objects.append(obj)
    B.context.view_layer.update()
    out = (folder / id).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    B.ops.export_scene.gltf(
        filepath=str(out) + ".glb", export_format="GLB", export_animations=False
    )
    for o in objects:
        mod = o.modifiers.new("Studio edge", "BEVEL")
        mod.width = 0.000085
        mod.segments = 3
        mod.limit_method = "ANGLE"
        mod.harden_normals = True
        o.modifiers.new("Normals", "WEIGHTED_NORMAL")
    B.ops.mesh.primitive_plane_add(
        size=8,
        location=(
            0,
            0,
            -0.0061 if id == "cinema" else -0.0031 if id == "dial" else -0.00001,
        ),
    )
    B.context.object.data.materials.append(mat("#aaaab3"))
    target = Vector((0, 0, 0))
    cam = st.camera(0, 0.3)
    cam.data.clip_start = 0.001
    for name, loc, watts, w, h, tint in [
        ("Key", (-0.24, -0.26, 0.42), 4.2, 0.26, 0.29, "#fff5eb"),
        ("Edge", (0.21, 0.32, 0.28), 4.5, 0.32, 0.09, "#f1f3ff"),
        ("Fill", (0.3, -0.17, 0.23), 1.2, 0.3, 0.28, "#ffffff"),
    ]:
        st.light(name, loc, watts, w, h, tint)

    def frame():
        elev = [12, 3, 11, 11, 1.8, 4, 3.8, 2, 3, 8][j]
        v = Vector(([1, 2.4, 1, 1, -1, 2, 3, 1, 2, 1.5][j], -5, elev)).normalized()
        q = (-v).to_track_quat("-Z", "Y")
        B.context.view_layer.update()
        pts = np.array(
            [
                q.inverted() @ (o.matrix_world @ Vector(p.co))
                for o in objects
                for p in o.data.vertices
            ]
        )
        c = (pts.max(0) + pts.min(0)) / 2
        cam.location = q @ Vector(c) + v
        cam.rotation_euler = q.to_euler()
        cam.data.ortho_scale = max(np.ptp(pts, axis=0) * [1, 1.25, 0]) * 1.21

    frame()
    sc.render.filepath = "//../../proof/" + id + ".png"
    st.save(str(out) + ".blend")
    if id == "press":
        objects[1].location = (0.076, 0, 0)
        objects[1].rotation_euler = (0, 0, 0)
    if id == "curtain":
        objects[1].location.x -= 0.012
        objects[2].location.x += 0.012
    frame()
    sc.render.filepath = str(Path("V2/proof", id + ".png").resolve())
    B.ops.render.render(write_still=True)
    B.ops.wm.open_mainfile(filepath=str(out) + ".blend")
    assert all(n in B.context.scene.objects for n, _, _ in layout)
    B.ops.wm.read_factory_settings(use_empty=True)
    B.ops.import_scene.gltf(filepath=str(out) + ".glb")
    obs = [o for o in B.context.scene.objects if o.type == "MESH"]
    assert len(obs) == len(layout)
    for o, (n, angles, xyz) in zip(
        sorted(obs, key=lambda o: o.name), sorted(layout, key=lambda x: x[0])
    ):
        assert o.name.split(".")[0] == n
        assert (o.location * 1000 - Vector(xyz)).length < 0.001
        ref = trimesh.load(folder / (n + ".stl"))
        assert (
            np.max(
                np.abs(
                    np.ptp(np.array([p.co for p in o.data.vertices]), axis=0) * 1000
                    - ref.extents
                )
            )
            < 0.002
        )
    print(
        "PRODUCT",
        id,
        len(obs),
        "parts, Blender opened and GLB positions and dimensions checked",
        flush=True,
    )


if __name__ == "__main__":
    Path("V2/proof").mkdir(exist_ok=True)
    for id in sys.argv[1:] or IDS:
        product(IDS.index(id))
