"""Artwork only. Do not send the placement previews to a printer."""

from art import *
from goods import product
from words import merch
from PIL import Image, ImageCms
import cairosvg, io, csv, sys
import xml.etree.ElementTree as ET

out = Path("design")
icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
# Canvas inches and export density. Full fields reach all four edges.
spec = (
    [(12, 16, 300, "Chest", "none")] * 10
    + [(12, 16, 300, "Back", "none")] * 10
    + [
        (32, 16, 150, "Desk mat", "#0b2340"),
        (8.5, 3.5, 300, "11 oz wrap", K),
        (5.75, 8, 300, "Journal front", "#a13e37"),
        (12, 12, 300, "Tote face", N),
        (60, 50, 150, "Throw", "#193d42"),
        (3.5, 7, 300, "Case back", "#36374a"),
        (14, 10, 300, "Puzzle", "#ffb853"),
        (4, 9, 300, "Sock shaft", B),
        (2, 6, 300, "Bookmark", B),
        (4, 4, 300, "Die cut", N),
    ]
)


def pieces(j):
    a = product(j)
    if j == 0:
        a = a[a.find("<path") :].replace('stroke-width="1"', 'stroke-width="1.3"')
        return a, (230, 230, 453, 224)
    if j == 1:
        a = a[a.find("<text") :]
        return a, (204, 237, 226, 250)
    if j == 2:
        a = (
            a[a.find('<rect x="126') :]
            .replace('x="207"', 'x="214"')
            .split('<rect x="302"')[0]
        )
        return a, (236, 225, 249, 354)
    if j == 3:
        return a[a.find("<text") :], (230, 277, 236, 255)
    if j == 4:
        a = a[a.find("<circle") :].replace('stroke-width="1"', 'stroke-width="2.5"')
        return a, (234, 226, 425, 379)
    if j == 5:
        return a[a.find("<text") :], (230, 219, 179, 401)
    if j == 6:
        a = ""
        for k in range(66):
            x = 55 + k % 11 * 35
            y = 121 + k // 11 * 43
            a += dot(
                x, y, 15, [W, P, M, "#ef5945"][int(abs(sin(k * 2.7) * 140)) % 4], K, 1
            )
            if k == 38:
                a += logo(x, y, 21, "ink")
            else:
                for side in [-1, 1]:
                    if k % 7 == 2 and side == 1:
                        a += line(x + 3, y - 3, x + 8, y - 3, K, 2)
                    else:
                        a += dot(x + side * 5, y - 3, 2, K)
                a += (
                    dot(x, y + 5, 3, K)
                    if k % 9 == 0
                    else path(f"M{x - 6} {y + 4}q6 {(-1) ** k * 5} 12 0", N, K, 2)
                )
        return a, (230, 228, 409, 290)
    if j == 7:
        a = box(0, 0, 120, 270, B) + box(0, 135, 120, 135, "#bd3e29")
        for y in [14, 22, 244, 252]:
            a += box(0, y, 120, 4, W)
        return a + logo(60, 66, 50, "paper") + tx(60, 122, 26, "PING", W, F) + tx(
            60, 167, 26, "PONG", W, F
        ) + rays(60, 203, 24, 12, W, 3, 10), (60, 135, 120, 270)
    if j == 8:
        return a[a.find("<text") :], (230, 228, 146, 416)
    if j == 9:
        a = path(
            "M170 112H292Q382 112 382 212Q382 315 286 315H272L193 374V315H170Q78 315 78 212Q78 112 170 112Z",
            Y,
            "#ffffff",
            14,
        )
        return g(
            "rotate(-10 230 230)",
            a + tx(230, 177, 30, "MIC CHECK", K, F) + logo(230, 243, 92, "ink"),
        ), (230, 230, 360, 360)


def artwork(i):
    w, h, d, face, c = spec[i]
    pw, ph = round(w * d), round(h * d)
    if i < 20:
        a = draw(i)
        cx, cy, dx, dy = 150, 160, 320, 344
    else:
        a, (cx, cy, dx, dy) = pieces(i - 20)
    k = min(pw / dx, ph / dy)
    y = ph * 0.46 if i < 10 else ph * 0.549 if i < 20 else ph * 0.5

    def one(x, a):
        return g(f"translate({x} {y}) scale({k}) translate({-cx} {-cy})", a)

    data = box(0, 0, pw, ph, c) if c != N else ""
    if i == 21:
        data += one(pw * 0.255, a) + one(
            pw * 0.745,
            re.sub('id="(.*?)"', r'id="b-\1"', a).replace("url(#", "url(#b-"),
        )
    else:
        data += one(pw / 2, a)
    return svg(data, pw, ph)


def export(i):
    name = code(i)
    a = artwork(i)
    w, h, d, face, c = spec[i]
    path = out / name
    path.with_suffix(".svg").write_text(a)
    root = ET.fromstring(a)
    for key in ["Crown", "Stem", "Left", "Right", "Bow"]:
        assert len(root.findall('.//*[@id="' + key + '"]')) == 1
    data = cairosvg.svg2png(bytestring=a.encode())
    im = Image.open(io.BytesIO(data))
    im.load()
    assert im.size == (round(w * d), round(h * d)), name
    if c == N:
        assert "A" in im.getbands()
        l, t, r, b = im.getbbox()
        assert min(l, t, im.width - r, im.height - b) > 2, (name, im.getbbox())
    print(name, im.size, im.getbbox(), flush=True)
    im.save(path.with_suffix(".png"), dpi=(d, d), icc_profile=icc, compress_level=6)


if __name__ == "__main__":
    with open(out / "sizes.csv", "w") as f:
        t = csv.writer(f, lineterminator="\n")
        t.writerow(
            [
                "Code",
                "Design",
                "Surface",
                "Width in",
                "Height in",
                "PPI",
                "Background",
                "Suggested blank",
            ]
        )
        for i, (w, h, d, face, c) in enumerate(spec):
            t.writerow(
                [
                    code(i),
                    merch[i][0],
                    face,
                    w,
                    h,
                    d,
                    c,
                    colors[i] if i < 20 else "natural" if i == 23 else "",
                ]
            )
            if len(sys.argv) == 1 or code(i) in sys.argv:
                export(i)
