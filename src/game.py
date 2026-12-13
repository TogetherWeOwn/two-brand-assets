"""Bake transform-only animation for engines. Keep static UVs and PBR materials."""

from studio import B, Path, TITLES, NAMES, pi, rgb, INK
import studio as st


def game(k, title):
    st.reset()
    B.ops.wm.open_mainfile(filepath=str(Path("motion", title + ".blend").resolve()))
    s = B.context.scene
    s.frame_set(1)
    st.tex = B.data.images.get("TWO-gradient.png")
    root = B.data.objects.new("TWO", None)
    s.collection.objects.link(root)
    root.rotation_euler.x = pi / 2
    s.objects["Turntable"].parent = root
    for i, name in enumerate(NAMES):
        obj = s.objects[name]
        obj.data.uv_layers.active_index = 0
        if len(obj.data.uv_layers) > 1:
            obj.data.uv_layers.remove(obj.data.uv_layers[1])
        mat = st.material(i, None)
        if k == 1:
            t = mat.node_tree
            for n in list(t.nodes):
                if n.type == "TEX_IMAGE":
                    t.nodes.remove(n)
            t.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgb(INK)
            mat.diffuse_color = rgb(INK)
        obj.data.materials[0] = mat
    B.context.view_layer.update()
    dst = str(Path("motion", title + ".glb").resolve())
    frames = [1, 31, 42, 57, 70, 87, 105, 141, 180]
    poses = {}
    for f in frames:
        s.frame_set(f)
        poses[f] = [s.objects[n].matrix_world.copy() for n in NAMES]
    s.frame_set(1)
    B.ops.export_scene.gltf(
        filepath=dst,
        export_format="GLB",
        export_apply=True,
        export_yup=True,
        export_animations=True,
        export_animation_mode="SCENE",
        export_anim_scene_split_object=False,
        export_anim_slide_to_zero=True,
        export_nla_strips_merged_animation_name=title,
        export_frame_range=True,
        export_force_sampling=True,
        export_cameras=False,
        export_lights=False,
    )
    B.ops.wm.read_factory_settings(use_empty=True)
    s = B.context.scene
    s.render.fps = 24
    B.ops.import_scene.gltf(filepath=dst)
    assert len([o for o in s.objects if o.type == "MESH"]) == 22
    first = round(B.data.actions[0].frame_range[0])
    worst = 0
    for f in frames:
        s.frame_set(f - 1 + first)
        for n, M in zip(NAMES, poses[f]):
            diff = s.objects[n].matrix_world - M
            worst = max(worst, max(abs(v) for row in diff for v in row))
    print("CHECK", title, first, worst, flush=True)
    assert worst < 0.002
    return f"{title}   22 meshes   9 checked poses   maximum matrix element error {worst:.7f}"


if __name__ == "__main__":
    rows = [game(i, n) for i, n in enumerate(TITLES)]
    Path("proof/game.txt").write_text("\n".join(rows) + "\n")
