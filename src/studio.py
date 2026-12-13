"""Build the 3D library and motion masters. Run in CPython with Blender's bpy."""

import bpy, bmesh
from math import pi
from mathutils import Vector
import trimesh
from PIL import Image, ImageColor
from art import *

B = bpy
FPS = 24
END = 180
TITLES = ["Relay", "Fold", "Perihelion"]


def rgb(c):
    return tuple(
        ((v / 255 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 3294.6
        for v in ImageColor.getrgb(c)
    ) + (1.0,)


def reset():
    global sc, tex
    B.ops.wm.read_factory_settings(use_empty=True)
    sc = B.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 6
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 1
    sc.cycles.use_adaptive_sampling = False
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.frame_end = END
    sc.view_settings.view_transform = "Standard"
    sc.world = B.data.worlds.new("Studio fill")
    sc.world.color = (0.2, 0.2, 0.2)
    B.context.preferences.filepaths.save_version = 0
    px = np.array([ImageColor.getrgb(c) for c in STOPS])
    strip = np.stack(
        [np.interp(np.linspace(0, 1, 1024), [0, 0.5212, 1], p) for p in px.T], axis=1
    )
    f = Path("models/TWO-gradient.png").resolve()
    if not f.exists():
        Image.fromarray(
            np.repeat(np.rint(strip).astype("uint8")[None, :, :], 8, 0)
        ).save(f)
    tex = B.data.images.load(str(f))
    tex.pack()


def material(i, film):
    mono = film == 1
    colored = (i < 5 or i in [8, 13]) and not mono
    c = INK if mono else PAPER
    m = B.data.materials.new(NAMES[i] + " • " + ("Spectrum" if colored else c))
    m.use_nodes = True
    m.diffuse_color = rgb(STOPS[1] if colored else c)
    t = m.node_tree
    bs = t.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = rgb(c)
    bs.inputs["Metallic"].default_value = 0.22 if mono else 0.38
    bs.inputs["Roughness"].default_value = 0.29 if mono else 0.23
    if colored:
        node = t.nodes.new("ShaderNodeTexImage")
        node.image = tex
        node.extension = "EXTEND"
        node.location = (-520, 250)
        if film is not None and i in [3, 4]:
            # Map the starting pose vertically, then hand off to the final print UVs.
            a = t.nodes.new("ShaderNodeUVMap")
            a.uv_map = "Opening"
            a.location = (-1150, 480)
            b = t.nodes.new("ShaderNodeUVMap")
            b.uv_map = "Print"
            b.location = (-1150, 80)
            mixuv = t.nodes.new("ShaderNodeMixRGB")
            mixuv.location = (-850, 240)
            t.links.new(a.outputs[0], mixuv.inputs[1])
            t.links.new(b.outputs[0], mixuv.inputs[2])
            for f, v in [(30, 0), (55, 1)]:
                key(mixuv.inputs[0], "default_value", v, f)
            t.links.new(mixuv.outputs[0], node.inputs[0])
        t.links.new(node.outputs[0], bs.inputs["Base Color"])
    if film is not None:
        em = t.nodes.new("ShaderNodeEmission")
        em.location = (0, 420)
        em.inputs[0].default_value = rgb(c)
        if colored:
            t.links.new(node.outputs[0], em.inputs[0])
        mix = t.nodes.new("ShaderNodeMixShader")
        mix.location = (380, 280)
        out = t.nodes.get("Material Output")
        out.location = (660, 280)
        for src, dst in [
            (bs.outputs[0], mix.inputs[1]),
            (em.outputs[0], mix.inputs[2]),
            (mix.outputs[0], out.inputs[0]),
        ]:
            t.links.new(src, dst)
        for f, value in [
            (1, 0.04 if mono else 0.36),
            (111, 0.08 if mono else 0.42),
            (141, 1),
        ]:
            key(mix.inputs[0], "default_value", value, f)
        for f in [1, 26, 32, 39, 62, 70, 78, 87, 96, 105, 114, 124, 141]:
            group = (
                (f == 70 and i in [2, 4])
                or (f == 87 and i in [0, 1, 3])
                or (f == 105 and i < 4)
            )
            low = (
                (f == 70 and i in [0, 1, 3])
                or (f == 87 and i in [2, 4])
                or (f == 105 and i == 4)
            )
            if not mono and f in [62, 70, 78, 87, 96, 105, 114]:
                key(
                    mix.inputs[0],
                    "default_value",
                    0.94 if low else 0.58 if group else 0.42,
                    f,
                )
            value = (
                1
                if mono
                else (2.1 if group or (f == 32 and i < 5) else 0.13 if low else 1)
            )
            key(em.inputs[1], "default_value", value, f)
    return m


def key(obj, field, value, f):
    setattr(obj, field, value)
    obj.keyframe_insert(data_path=field, frame=f)


def mesh(i, film, center, mark="Logo"):
    origin = np.array([91.35, 101.17]) if mark == "Icon" else C
    poly = parts(mark)[i]
    depth = 0.245 if i < 5 else 0.088
    mesh = trimesh.creation.extrude_polygon(poly, depth, engine="earcut")
    xy = mesh.vertices[:, :2].copy()
    pts = (xy - origin) * [1 / S, -1 / S]
    pos = (pts.min(0) + pts.max(0)) / 2
    vert = np.c_[pts - pos, mesh.vertices[:, 2] - depth / 2]
    data = B.data.meshes.new(NAMES[i])
    data.from_pydata(vert.tolist(), [], mesh.faces[:, ::-1].tolist())
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.dissolve_limit(
        bm,
        angle_limit=0.00001,
        verts=list(bm.verts),
        edges=list(bm.edges),
        use_dissolve_boundaries=False,
    )
    bm.to_mesh(data)
    bm.free()
    data.update()
    obj = B.data.objects.new(NAMES[i], data)
    sc.collection.objects.link(obj)
    obj.location = (pos[0], pos[1] + center, -0.006 if i == 4 else 0)
    uvmap = data.uv_layers.new(name="Print")
    us = uv(
        i,
        np.array([(v.co.x + pos[0], v.co.y + pos[1]) for v in data.vertices]) * [S, -S]
        + origin,
        mark,
    )
    for loop in data.loops:
        uvmap.data[loop.index].uv = ((us[loop.vertex_index] * 1023 + 0.5) / 1024, 0.5)
    if film is not None and i in [3, 4]:
        start = data.uv_layers.new(name="Opening")
        for loop in data.loops:
            y = data.vertices[loop.vertex_index].co.y
            y = (y + 0.55 if i == 4 else -y - 0.022) + pos[1]
            u = np.clip((184.8722 - C[1] + y * S) / 141.9219, 0, 1)
            start.data[loop.index].uv = ((1023 * u + 0.5) / 1024, 0.5)
    data.materials.append(material(i, film))
    bevel = obj.modifiers.new("Machined edge", "BEVEL")
    bevel.width = 0.023 if i < 5 else 0.005
    bevel.segments = 4 if i < 5 else 2
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = 0.32
    bevel.harden_normals = True
    for p in data.polygons:
        p.use_smooth = True
    for e in data.edges:
        e.use_edge_sharp = True
    # Keep cap normals flat and soften only continuous side walls.
    bm = bmesh.new()
    bm.from_mesh(data)
    for e in bm.edges:
        e.smooth = e.calc_face_angle(0) < 0.32
    bm.to_mesh(data)
    bm.free()
    obj.modifiers.new("Face normals", "WEIGHTED_NORMAL").keep_sharp = True
    return obj


def power(i):
    return [
        (-0.022, 0, 0, 0, pi, 0),
        (0.022, 0, 0, 0, -pi, 0),
        (0, 0, 0, 0, 0, 0),
        (0, -0.022, 0, pi, 0, 0),
        (0, 0.55, 0, 0, 0, 0),
    ][i]


def camera(y, width):
    cd = B.data.cameras.new("Orthographic")
    cd.type = "ORTHO"
    cd.ortho_scale = width
    cam = B.data.objects.new("Camera", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location = (0, y, 10)
    return cam


def light(name, where, power, sx, sy, col):
    l = B.data.lights.new(name, "AREA")
    l.energy = power
    l.shape = "RECTANGLE"
    l.size = sx
    l.size_y = sy
    l.color = rgb(col)[:3]
    o = B.data.objects.new(name, l)
    sc.collection.objects.link(o)
    o.location = where
    o.rotation_euler = (-o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def lights(film):
    soft = film == 1
    light("Softbox", (-3, 4, 5), 430 if soft else 300, 4, 1.4, PAPER)
    light("Rim east", (3, 1, 0.6), 300, 0.32, 4, PAPER if soft else STOPS[2])
    light("Rim south", (-2, -3, 0.5), 175, 3, 0.2, PAPER if soft else STOPS[1])
    if film != None:
        o = light("Moving strip", (-4, -2, 3), 130, 0.25, 5, PAPER)
        for f, x, y in [
            (1, -5, 2),
            (36, 5, 1),
            (57, -6, 2),
            (70, 0, 1.8),
            (87, 0, -2),
            (105, 2, 1),
            (121, 6, 2),
        ]:
            v = Vector((x, y, 3))
            key(o, "location", v, f)
            key(o, "rotation_euler", (-v).to_track_quat("-Z", "Y").to_euler(), f)


def save(file):
    for a in B.context.screen.areas if B.context.screen else []:
        if a.type == "VIEW_3D":
            a.spaces.active.region_3d.view_perspective = "CAMERA"
            a.spaces.active.overlay.show_overlays = False
            a.spaces.active.shading.color_type = "TEXTURE"
    B.ops.wm.save_as_mainfile(filepath=str(Path(file).resolve()), compress=True)


def library(name, indices, center, width):
    reset()
    for i in indices:
        o = mesh(i, None, center, "Icon" if name == "Icon" else "Logo")
        if name == "Power":
            pose = power(i)
            o.location += Vector(pose[:3])
            o.rotation_euler = pose[3:]
            # Register the power gradient in its assembled position.
            for loop in o.data.loops:
                p = (
                    o.rotation_euler.to_matrix() @ o.data.vertices[loop.vertex_index].co
                    + o.location
                )
                u = np.clip((184.8722 - C[1] + p.y * S) / 141.9219, 0, 1)
                o.data.uv_layers[0].data[loop.index].uv = ((1023 * u + 0.5) / 1024, 0.5)
    B.context.view_layer.update()
    B.ops.object.select_all(action="SELECT")
    B.context.view_layer.objects.active = sc.objects[0]
    base = str(Path("models", name).resolve())
    # Rotate into Blender's upright convention for interchange.
    from mathutils import Matrix

    upright = Matrix.Rotation(pi / 2, 4, "X")
    for ob in sc.objects:
        ob.matrix_world = upright @ ob.matrix_world
    B.context.view_layer.update()
    for ext, format in [(".glb", "GLB"), (".gltf", "GLTF_SEPARATE")]:
        B.ops.export_scene.gltf(
            filepath=base + ext,
            export_format=format,
            export_apply=True,
            export_yup=True,
            export_animations=False,
        )
    B.ops.export_scene.fbx(
        filepath=base + ".fbx",
        object_types={"MESH"},
        bake_anim=False,
        path_mode="COPY",
        embed_textures=True,
    )
    for ob in sc.objects:
        ob.matrix_world = upright.inverted() @ ob.matrix_world
    B.context.view_layer.update()
    B.ops.object.select_all(action="DESELECT")
    camera(0, width)
    lights(None)
    save(base + ".blend")


if __name__ == "__main__":
    for job in [
        ("Logo", range(22), 0.7176, 8.35),
        ("Icon", range(5), 0, 5),
        ("Power", [0, 1, 3, 4], 0, 5),
        ("Wordmark", range(5, 22), 1.84, 7.6),
    ]:
        library(*job)
