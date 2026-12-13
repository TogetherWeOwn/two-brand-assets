"""Reopen all masters and import every portable model into an empty Blender scene."""

from art import *
import bpy as b
from studio import TITLES


def measure(file, expected, center):
    b.ops.wm.read_factory_settings(use_empty=True)
    file = file.resolve()
    match file.suffix:
        case ".blend":
            b.ops.wm.open_mainfile(filepath=str(file))
        case ".fbx":
            b.ops.import_scene.fbx(filepath=str(file))
        case _:
            b.ops.import_scene.gltf(filepath=str(file))
    scene = b.context.scene
    film = file.stem in TITLES
    if film:
        scene.frame_set(1)
        assert scene.timeline_markers["Together"].frame == 70
        assert scene.objects["Crown"].scale.x < 0.001
        assert (
            len([ob for ob in scene.objects if ob.type == "LIGHT"]) == 4
            and scene.camera
        )
        scene.frame_set(141)
    b.context.view_layer.update()
    obs = {ob.name: ob for ob in scene.objects if ob.type == "MESH"}
    assert set(obs) == set(NAMES[i] for i in expected), (file, list(obs))
    worst = 0
    for i in expected:
        obj = obs[NAMES[i]]
        data = obj.data
        assert (
            len(data.polygons) > 0 and len(data.uv_layers) > 0 and obj.active_material
        )
        if (i < 5 or i in [8, 13]) and file.stem != "Fold":
            images = [
                n.image
                for n in obj.active_material.node_tree.nodes
                if n.type == "TEX_IMAGE"
            ]
            assert images and images[0].size[0] == 1024, (file.name, i, images)
        xy = np.array([list(obj.matrix_world @ v.co) for v in data.vertices])[
            :, [0, 1 if file.suffix == ".blend" else 2]
        ]
        if file.stem == "Power":
            continue
        mark = "Icon" if file.stem == "Icon" else "Logo"
        origin = np.array([91.35, 101.17]) if mark == "Icon" else C
        xy = (xy - [0, center]) * [S, -S] + origin
        # Compare the projected boundary in each format, including open counters.
        triangles = []
        data.calc_loop_triangles()
        for tri in data.loop_triangles:
            p = Polygon(xy[list(tri.vertices)])
            if p.area > 1e-8:
                triangles.append(p)
        projected = union_all(triangles, grid_size=0.00001)
        err = projected.symmetric_difference(parts(mark)[i]).area / parts(mark)[i].area
        worst = max(worst, err)
        assert err < 0.006, (file, i, err, projected.bounds, parts(mark)[i].bounds)
    return f"{file.name}    {len(obs)} parts    " + (
        f"largest relative silhouette difference {worst:.6f}"
        if file.stem != "Power"
        else "power pose, no original SVG"
    )


if __name__ == "__main__":
    rows = []
    for name, ids, h in [
        ("Logo", range(22), 0.7176),
        ("Icon", range(5), 0),
        ("Power", [0, 1, 3, 4], 0),
        ("Wordmark", range(5, 22), 1.84),
    ]:
        for ext in [".blend", ".glb", ".gltf", ".fbx"]:
            rows.append(measure(Path("models", name + ext), ids, h))
    for film in TITLES:
        rows.append(measure(Path("motion", film + ".blend"), range(22), 0))
    Path("proof/imports.txt").write_text("\n".join(rows) + "\n")
