"""Reopen the delivered GLBs, compare with the editable scenes and verify sizes."""

import json, struct, math
from pathlib import Path
import numpy as np
from studio import B, NAMES, TITLES
from series import NAMES as series
from mathutils import Matrix
from catalog import IDS
from guide import specs
from looks import fx


def matrices(scene, f):
    scene.frame_set(f)
    return np.array([scene.objects[n].matrix_world for n in NAMES])


def fresh(file):
    B.ops.wm.read_factory_settings(use_empty=True)
    B.context.scene.render.fps = 24
    B.ops.import_scene.gltf(filepath=str(file.resolve()))
    return B.context.scene


def clip(name):
    path = Path("motion", name + ".glb")
    data = path.read_bytes()
    assert data[:4] == b"glTF"
    gltf = json.loads(data[20 : 20 + struct.unpack_from("<I", data, 12)[0]])
    assert len(gltf["animations"]) == 1 and len(gltf["meshes"]) == 22
    B.ops.wm.open_mainfile(filepath=str(path.with_suffix(".blend").resolve()))
    sc = B.context.scene
    assert sc.frame_end == 180 and sc.render.fps == 24
    for tex in B.data.images:
        if tex.source == "FILE" and tex.users:
            assert tex.packed_file
    expected = np.array(Matrix.Rotation(math.pi / 2, 4, "X")) @ np.array(
        [matrices(sc, i) for i in range(1, 181)]
    )
    sc = fresh(path)
    first = round(B.data.actions[0].frame_range[0])
    got = np.array([matrices(sc, i + first) for i in range(180)])
    error = np.max(np.abs(got - expected))
    print("Motion", name, error, flush=True)
    assert error < 0.002, (name, error)
    return f"{name}   1 animation   22 meshes   180 poses   max transform error {error:.7f}"


def product(i):
    key = IDS[i]
    sc = fresh(Path("models/Desk", key + ".glb"))
    verts = (
        np.array(
            [
                o.matrix_world @ v.co
                for o in sc.objects
                if o.type == "MESH"
                for v in o.data.vertices
            ]
        )
        * 1000
    )
    dims = np.ptp(verts, axis=0)
    expected = np.array(list(map(float, specs[i][0].split(" × "))))
    assert np.max(abs(expected - dims)) < 0.06, (key, dims, expected)
    return f"{key}   assembled GLB in mm   " + str(dims.round(2))


if __name__ == "__main__":
    report = [clip(n) for n in TITLES + series]
    for k, (a, b) in fx.items():
        n = series[k]
        B.ops.wm.open_mainfile(filepath=str(Path("motion", n + "-FX.blend").resolve()))
        sc = B.context.scene
        assert (sc.frame_start, sc.frame_end) == (a, b)
        sc.frame_set((a + b) // 2)
        meshes = [o for o in sc.objects if o.type == "MESH"]
        assert meshes and sc.camera
        report.append(f"{n} FX reopened   {len(meshes)} meshes   frames {a} to {b}")
    report.extend(product(i) for i in range(13))
    Path("proof/collection.txt").write_text("\n".join(report) + "\n")
