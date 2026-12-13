"""Render the production STLs with a simulated filament change at the relief."""

import studio as st
from studio import B, Vector, Path, INK, PAPER, rgb
import trimesh

st.reset()
sc = st.sc
sc.render.film_transparent = False
sc.cycles.samples = 36
sc.cycles.max_bounces = 3
sc.cycles.use_denoising = True
sc.render.resolution_x = 1680
sc.render.resolution_y = 920
sc.render.threads_mode = "FIXED"
sc.render.threads = 14
sc.world.color = (0.32,) * 3


def surface(c, r):
    m = B.data.materials.new(c)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = rgb(c)
    bs.inputs["Roughness"].default_value = r
    m.diffuse_color = rgb(c)
    noise = t.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 590
    noise.location = (-660, -120)
    bump = t.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.21
    bump.inputs["Distance"].default_value = 0.003
    bump.location = (-335, -120)
    t.links.new(noise.outputs[0], bump.inputs["Height"])
    t.links.new(bump.outputs[0], bs.inputs["Normal"])
    return m


dark = surface(INK, 0.39)
white = surface(PAPER, 0.47)
for name, x, y, angle, h, mats in [
    ("DeskPlate", 0.91, 0.12, 0.085, 3.2, [dark, white]),
    ("Medallion", -1.11, 0.26, -0.21, 3, [white, dark]),
    ("KeyTag", -0.54, -0.58, 0.33, 3, [dark, white]),
]:
    geo = trimesh.load("prints/" + name + ".stl")
    data = B.data.meshes.new(name)
    data.from_pydata((geo.vertices / 80).tolist(), [], geo.faces.tolist())
    data.update()
    obj = B.data.objects.new(name, data)
    sc.collection.objects.link(obj)
    for m in mats:
        data.materials.append(m)
    for p in data.polygons:
        p.material_index = int(p.center.z * 80 > h + 0.01)
    obj.location = (x, y, 0)
    obj.rotation_euler.z = angle
    mod = obj.modifiers.new("Filament edge", "BEVEL")
    mod.width = 0.0018
    mod.segments = 3
    mod.limit_method = "ANGLE"
    mod.harden_normals = True
    obj.modifiers.new("Normals", "WEIGHTED_NORMAL")
B.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.0001))
B.context.object.data.materials.append(surface("#949397", 0.8))
cam = st.camera(0, 4.35)
cam.location = (2, -5, 7)
cam.rotation_euler = (
    (Vector((0.12, 0.025, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
)
st.light("Window", (-3, 2, 4), 265, 2.4, 1.8, PAPER)
st.light("Bounce", (2, 1, 1.4), 58, 1.1, 3, PAPER)
sc.render.filepath = str(Path("proof/Prints.png").resolve())
B.ops.render.render(write_still=True)
