"""Read Illustrator outlines in artboard units. Front is +Z, up is +Y."""

from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
from shapely import Polygon, union_all
from svgpathtools import parse_path, Line
from functools import lru_cache

NAMES = (
    "Left Right Crown Bow Stem T1 O1 G E1-bar E1 T2 H E2 E2-bar R W1 E3 O2 W2 N Rule-L Rule-R"
).split()
S = 63.17
C = np.array([222.38, 101.17])
INK = "#0C0C0C"
PAPER = "#F7F7F7"
STOPS = ["#5701AE", "#FF0E52", "#FF9C36"]
VARIANTS = {
    "night": "[Dd]ark*background",
    "day": "White background",
    "ink": "Black",
    "paper": "White*",
}


def original(mark, style):
    return next(
        f
        for f in Path("originals").glob(f"*_{mark} 1 - {VARIANTS[style]}.svg")
        if style != "paper" or "background" not in f.name
    )


def shapes(mark="Logo", style="night"):
    root = ET.parse(original(mark, style))
    g = []
    for e in root.iter():
        kind = e.tag.split("}")[-1]
        if kind == "linearGradient":
            g.append(e)
            continue
        if kind == "rect":
            x, y, w, h = [float(e.get(i)) for i in ["x", "y", "width", "height"]]
            if w > 100:
                continue
            d = f"M{x},{y}h{w}v{h}h-{w}Z"
        elif kind == "path":
            d = " ".join(e.get("d").split())
        elif kind == "polygon":
            d = "M" + " ".join(e.get("points").split()) + "Z"
        else:
            continue
        color = {"st0": INK, "st1": PAPER}.get(e.get("class"))
        if not color:
            grad = g[-1]
            assert [s.get("style").split(":")[-1] for s in grad] == STOPS
            assert float(grad[1].get("offset")) == 0.5212
            color = tuple(float(grad.get(i)) for i in ["x1", "y1", "x2", "y2"])
        yield d, color


def outline(d, n=24):
    loops = []
    for sub in parse_path(d).continuous_subpaths():
        v = [
            seg.point(i / k)
            for seg in sub
            for k in [1 if isinstance(seg, Line) else n]
            for i in range(k)
        ]
        loops.append([(x.real, x.imag) for x in v])
    p = Polygon(loops[0], loops[1:]).simplify(0.00001)
    if not p.is_valid:
        p = p.buffer(0)  # Illustrator H closes with a retraced 0.01-unit edge.
    assert p.is_valid and p.geom_type == "Polygon"
    return p


@lru_cache(None)
def parts(mark="Logo"):
    return [outline(d) for d, c in shapes(mark)]


def grouped(mark):
    return union_all(parts(mark))


def uv(i, xy, mark="Logo"):
    c = list(shapes(mark))[i][1]
    if type(c) == str:
        return np.full(len(xy), 0.5)
    a = np.array(c[:2])
    b = np.array(c[2:]) - a
    return np.clip((xy - a) @ b / (b @ b), 0, 1)


if __name__ == "__main__":
    for mark in ["Icon", "Logo"]:
        for style in VARIANTS:
            a = list(shapes(mark, style))
            print(mark, style, len(a), a[-1][1])
        print(grouped(mark).bounds)
        for i, p in enumerate(parts(mark)):
            print(NAMES[i], len(p.exterior.coords), np.round(p.bounds, 2))
