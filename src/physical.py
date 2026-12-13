"""Parametric reliefs in millimetres. Paths are the original cubic Beziers."""

import cadquery as cq
from art import *
import trimesh, subprocess, tempfile, sys
from svgpathtools import CubicBezier
from OCP.Geom import Geom_BezierCurve
from OCP.TColgp import TColgp_Array1OfPnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge


def bezier(points):
    poles = TColgp_Array1OfPnt(1, 4)
    for i, p in enumerate(points):
        poles.SetValue(i + 1, p.toPnt())
    return cq.Edge(BRepBuilderAPI_MakeEdge(Geom_BezierCurve(poles)).Edge())


from dataclasses import dataclass


@dataclass
class Piece:
    name: str
    mark: str
    width: float  # width of the raised artwork
    border: float  # extra material per side
    base: float
    relief: float
    bore: float = 0
    corner: float = 0


JOBS = [
    Piece("Medallion", "Icon", 80, 9, 3, 1.6),
    Piece("KeyTag", "Icon", 36, 6, 3, 1.2, 4.4),
    Piece("DeskPlate", "Logo", 162, 7, 3.2, 1.4, corner=6),
]


def build(j):
    a, b, c, d = grouped(j.mark).bounds
    scale = j.width / (c - a)
    w = j.width + 2 * j.border
    h = (d - b) * scale + 2 * j.border

    def point(p):
        return cq.Vector(
            (p.real - (a + c) / 2) * scale,
            ((b + d) / 2 - p.imag) * scale,
            j.base - 0.25,
        )

    if j.corner:
        base = (
            cq.Workplane("XY").rect(w, h).extrude(j.base).edges("|Z").fillet(j.corner)
        )
    else:
        base = cq.Workplane("XY").circle(w / 2).extrude(j.base)
    base = base.faces(">Z").edges().chamfer(0.6)
    if j.bore:
        base = base.faces(">Z").workplane().center(0, w / 2 - 5).hole(j.bore)
    raised = []
    for i, (path, _) in enumerate(shapes(j.mark)):
        wires = []
        if NAMES[i] == "H":
            wires = [
                cq.Wire.makePolygon(
                    [point(complex(x, y)) for x, y in parts()[i].exterior.coords[:-1]],
                    close=True,
                )
            ]
        else:
            for loop in parse_path(path).continuous_subpaths():
                edges = []
                for seg in loop:
                    if abs(seg.end - seg.start) < 1e-6:
                        continue
                    if isinstance(seg, CubicBezier):
                        edges.append(bezier([point(v) for v in seg.bpoints()]))
                    else:
                        edges.append(cq.Edge.makeLine(point(seg.start), point(seg.end)))
                wires.append(cq.Wire.assembleEdges(edges))
        raised.append(
            cq.Solid.extrudeLinear(
                wires[0], wires[1:], cq.Vector(0, 0, j.relief + 0.25)
            )
        )
    model = base.val().fuse(*raised).clean()
    assert model.isValid() and len(model.Solids()) == 1
    return model


def check(j):
    stem = "prints/" + j.name
    obj = cq.importers.importStep(stem + ".step").val()
    assert obj.isValid() and len(obj.Solids()) == 1
    for ext in [".stl", ".3mf"]:
        mesh = trimesh.load(stem + ext, force="mesh")
        mesh.merge_vertices()
        assert (
            mesh.is_volume
            and mesh.body_count == 1
            and mesh.euler_number == (0 if j.bore else 2)
        )
        assert abs(mesh.volume / obj.Volume() - 1) < 0.001
        assert (
            abs(mesh.extents[0] - (j.width + 2 * j.border)) < 0.05
            and abs(mesh.extents[2] - j.base - j.relief) < 0.01
        )
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "test.gcode"
            res = subprocess.run(
                [
                    "prusa-slicer",
                    "--export-gcode",
                    "--layer-height",
                    "0.2",
                    "--first-layer-height",
                    "0.2",
                    "--nozzle-diameter",
                    "0.4",
                    "--fill-density",
                    "15%",
                    "--output",
                    str(out),
                    stem + ext,
                ],
                capture_output=True,
                text=True,
            )
            if res.returncode:
                raise ValueError(res.stderr + res.stdout)
            lines = out.read_text()
            layers = lines.count(";LAYER_CHANGE")
            assert (
                layers == round((j.base + j.relief) / 0.2)
                and lines.count(" E") > 100
                and "repair" not in res.stderr.lower()
            )
        print(
            stem + ext,
            "one closed solid",
            mesh.extents.round(2),
            "mm",
            layers,
            "layers",
            round(mesh.volume),
            "mm3",
            flush=True,
        )


if __name__ == "__main__":
    for j in JOBS:
        if "--check-only" not in sys.argv:
            m = build(j)
            stem = "prints/" + j.name
            cq.exporters.export(m, stem + ".step")
            m.exportStl(
                stem + ".stl", tolerance=0.015, angularTolerance=0.09, relative=False
            )
            trimesh.load(stem + ".stl").export(stem + ".3mf")
        check(j)
