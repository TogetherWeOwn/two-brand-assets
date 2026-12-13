"""Generate outlined art, leaving all Illustrator sources untouched."""

from art import *
import cairosvg, ezdxf, io
from PIL import Image, ImageCms
from shapely import affinity


def make(mark, style, width=4800):
    stem = Path("merch") / f"{mark}-{style}"
    a = list(shapes(mark, style))
    xmin, ymin, xmax, ymax = grouped(mark).bounds
    w, h = xmax - xmin, ymax - ymin
    pad = w * 0.004
    box = f"{xmin - pad} {ymin - pad} {w + 2 * pad} {h + 2 * pad}"
    height = round(width * (h + 2 * pad) / (w + 2 * pad))
    defs = []
    paths = []
    for i, (d, c) in enumerate(a):
        if not isinstance(c, str):
            x, y, X, Y = c
            stops = "".join(
                f'<stop offset="{k}" stop-color="{s}"/>'
                for k, s in zip([0, 0.5212, 1], STOPS)
            )
            defs.append(
                f'<linearGradient id="g{i}" gradientUnits="userSpaceOnUse" x1="{x}" y1="{y}" x2="{X}" y2="{Y}">{stops}</linearGradient>'
            )
            c = f"url(#g{i})"
        paths.append(f'<path id="{NAMES[i]}" fill="{c}" d="{d}"/>')
    svg = "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="{box}">',
            "<defs>",
            *defs,
            "</defs>",
            *paths,
            "</svg>",
        ]
    )
    stem.with_suffix(".svg").write_text(svg)
    data = svg.encode()
    cairosvg.svg2pdf(bytestring=data, write_to=str(stem) + ".pdf", dpi=300)
    im = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=data)))
    im.save(
        stem.with_suffix(".png"),
        dpi=(300, 300),
        icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes(),
    )
    im = Image.open(stem.with_suffix(".png"))
    assert (
        im.size == (width, height)
        and im.mode == "RGBA"
        and round(im.info["dpi"][0]) == 300
    )
    alpha = im.getchannel("A")
    assert alpha.getextrema() == (0, 255) and all(
        0 < x < m for x, m in zip(alpha.getbbox(), im.size * 2)
    )
    print(stem, im.size, alpha.getbbox(), flush=True)


def cut(mark, mm):
    p = grouped(mark)
    a, b, c, d = p.bounds
    q = affinity.affine_transform(
        p, [mm / (c - a), 0, 0, -mm / (c - a), -a * mm / (c - a), d * mm / (c - a)]
    )
    height = q.bounds[3]
    stem = Path("cut") / f"{mark}-{mm}mm"
    doc = ezdxf.new("R2010", units=ezdxf.units.MM)
    doc.layers.add("CUT")
    paths = []
    for part in q.geoms:
        for loop in [part.exterior, *part.interiors]:
            pts = list(loop.coords)[:-1]
            doc.modelspace().add_lwpolyline(
                pts, close=True, dxfattribs={"layer": "CUT"}
            )
            paths.append(
                "M" + " ".join(f"{x:.5f},{height - y:.5f}" for x, y in pts) + "Z"
            )
    doc.saveas(stem.with_suffix(".dxf"))
    stem.with_suffix(".svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{mm}mm" height="{height}mm" viewBox="0 0 {mm} {height}"><path fill-rule="evenodd" d="{" ".join(paths)}"/></svg>'
    )
    doc = ezdxf.readfile(stem.with_suffix(".dxf"))
    assert (
        len(doc.modelspace()) == len(paths)
        and all(e.closed for e in doc.modelspace())
        and not doc.audit().has_errors
    )
    print(mark, len(paths), "closed profiles")


if __name__ == "__main__":
    for mark, w in [("Logo", 240), ("Icon", 80)]:
        cut(mark, w)
        for style in VARIANTS:
            make(mark, style)
