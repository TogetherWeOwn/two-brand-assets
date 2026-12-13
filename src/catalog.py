"""One real-size scene and GLB per product, built directly from the print triangles."""

import studio as st
from studio import B, Vector, Path, rgb, np, trimesh
import json, sys, math

IDS = "KeyTag Medallion DeskPlate headphone controller phone coasters organizer lamp trophy cables chest sculpture".split()
LABELS = [
    "Key tag",
    "Medallion",
    "Desk plate",
    "Headphone stand",
    "Controller stand",
    "Phone dock",
    "Coaster set",
    "Desktop organizer",
    "Light enclosure",
    "Gaming trophy",
    "Cable organizer",
    "Storage box",
    "Orbit sculpture",
]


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
    sc.cycles.samples = 24
    sc.cycles.max_bounces = 3
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.world.color = (0.5,) * 3
    folder = Path("prints/Desk", id) if j >= 3 else Path("prints")
    layout = (
        json.loads((folder / "placement.json").read_text())
        if j >= 3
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
            white
            if name
            in [
                "Medallion",
                "LightFace",
                "Cradle",
                "Dock",
                "Coaster",
                "Spine",
                "Orbit",
                "Valet",
                "Cover",
            ]
            else black
        )
        ink = black if body == white else white
        if name in ["Saddle", "Pedestal", "Podium", "Caddy", "Plinth"]:
            body = slate
        data.materials.append(body)
        data.materials.append(ink)
        heights = {
            "KeyTag": 3,
            "Medallion": 3,
            "DeskPlate": 3.2,
            "Spine": 12,
            "Orbit": 13.95,
            "LightFace": 4,
            "Laurel": 10,
            "Comb": 14,
            "Plinth": 12,
        }
        for poly in data.polygons:
            x, y, z = poly.center * 1000
            if name in heights and z > heights[name] + 0.01:
                poly.material_index = 1
            if name == "Valet" and 4.1 < z < 5.3 and x < 0 and abs(y) < 33:
                poly.material_index = 1
            if (
                name == "Dock"
                and y * math.cos(math.radians(11))
                - (z - 4) * math.sin(math.radians(11))
                < -0.04
                and z > 38
            ):
                poly.material_index = 1
            if name == "Coaster" and 4.15 < z < 4.96 and math.hypot(x, y) < 40:
                poly.material_index = 1
            if name == "Cover" and 0.01 < z < 1.1 and math.hypot(x, y) < 35:
                poly.material_index = 1
        objects.append(obj)
    B.context.view_layer.update()
    out = Path("models/Desk", id).resolve()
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
    B.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -0.00001))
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
        elev = [8, 8, 7, 2.1, 4.7, 2.7, 7, 6, 8, 2.2, 7, 5, 1.9][j]
        v = Vector(
            (
                (-1 if j in [1, 4, 7] else 1)
                * [1.2, 1.7, 1, 2.3, 2.6, 2.9, 1, 2, 1.4, 1.8, 1, 2.4, 2.5][j],
                -5,
                elev,
            )
        ).normalized()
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
    sc.render.filepath = "//../../proof/Desk/" + id + ".png"
    st.save(str(out) + ".blend")
    # Spread a coaster and lift the lid only in the display render.
    if id == "coasters":
        objects[-1].location = (0.094, -0.054, 0)
    if id == "chest":
        objects[-1].location = (0.093, -0.064, 0.068)
    frame()
    sc.render.filepath = str(Path("proof/Desk", id + ".png").resolve())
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
    Path("proof/Desk").mkdir(exist_ok=True)
    for id in sys.argv[1:] or IDS:
        product(IDS.index(id))
