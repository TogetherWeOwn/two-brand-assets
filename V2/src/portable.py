"""Generate exchange copies and test them in empty Blender scenes."""

from pathlib import Path
import bpy as b, sys, numpy as np

B = b.ops
for j in map(int, sys.argv[1:] or (14, 19, 21)):
    file = Path("film", f"F{j}").resolve()
    B.wm.open_mainfile(filepath=str(file) + ".blend")
    s = b.context.scene
    assert s.frame_end == {14: 144, 19: 228, 21: 312}[j]
    assert all(
        i.packed_file
        for i in b.data.images
        if i.type == "IMAGE" and i.source == "FILE" and i.filepath
    )
    for obj in list(s.objects):
        if obj.type in ("CURVE", "FONT"):
            b.context.view_layer.objects.active = obj
            obj.select_set(True)
            B.object.convert(target="MESH")
            obj.select_set(False)
    if j == 21:
        cam = s.camera
        rig = b.data.objects.new("Courier", None)
        s.collection.objects.link(rig)
        rig.animation_data_create()
        rig.animation_data.action = cam.animation_data.action
        for obj in list(cam.children):
            obj.parent = rig
    refs = {}
    for frame in range(1, s.frame_end + 1):
        s.frame_set(frame)
        refs[frame] = {
            o.name: np.array(o.matrix_world) for o in s.objects if o.type == "MESH"
        }
    B.export_scene.gltf(
        filepath=str(file) + ".glb",
        export_format="GLB",
        export_animations=True,
        export_animation_mode="SCENE",
        export_anim_scene_split_object=False,
        export_anim_slide_to_zero=True,
        export_force_sampling=True,
        export_apply=True,
        export_cameras=True,
        export_frame_range=True,
    )
    B.wm.read_factory_settings(use_empty=True)
    s = b.context.scene
    s.render.fps = 12
    B.import_scene.gltf(filepath=str(file) + ".glb")
    print(
        "TIMELINE",
        j,
        [(a.name, list(a.frame_range)) for a in b.data.actions[:2]],
        flush=True,
    )
    assert len(b.data.actions) == 1
    for f, ref in refs.items():
        s.frame_set(f - 1 + round(b.data.actions[0].frame_range[0]))
        diffs = [
            (np.abs(np.array(s.objects[name].matrix_world) - m).max(), name)
            for name, m in ref.items()
        ]
        if f == len(refs):
            print("MATCH", j, len(refs), "poses", len(diffs), "meshes", flush=True)
        assert max(diffs)[0] < 0.001
