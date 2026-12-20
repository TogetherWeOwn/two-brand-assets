"""Generate independent SVGs and sample the same timelines for video. Units are seconds and SVG user units."""

import re, sys
from pathlib import Path
from xml.sax.saxutils import escape
import cairosvg
from PIL import Image
from io import BytesIO

logo = Path("../merch/Logo-night.svg").read_text()
defs = logo.split("<defs>")[1].split("</defs>")[0]
parts = re.findall("<path [^>]+/>", logo)
names = [re.search('id="(.*?)"', p)[1] for p in parts]
assert len(parts) == 22


def tween(t, a, b):
    v = max(0, min(1, (t - a) / (b - a)))
    return v * v * (3 - 2 * v)


def state(t, x=0, y=0, a=0, s=1, v=1, sy=None):
    return (t, x, y, a, s, s if sy is None else sy, v)


def num(x):
    return str(round(x, 4)).removesuffix(".0")


class Sheet:
    def __init__(self, time, title, size=(448, 296)):
        self.time = time
        self.css = []
        self.title = title
        self.size = size

    def layer(self, name, art, keys, center=(0, 0)):
        def attrs(vals, css):
            x, y, a, s, h, v = map(num, vals)
            cx, cy = center
            if css:
                return f"transform:translate({num(cx + float(x))}px,{num(cy + float(y))}px) rotate({a}deg) scale({s},{h}) translate({-cx}px,{-cy}px);opacity:{v}"
            return f'transform="translate({num(cx + float(x))} {num(cy + float(y))}) rotate({a}) scale({s} {h}) translate({-cx} {-cy})" opacity="{v}"'

        if self.time is None:
            if keys[-1][0] < 4:
                keys.append((4, *keys[-1][1:]))
            frames = "".join(
                num(k[0] * 25) + "%{" + attrs(k[1:], True) + "}" for k in keys
            )
            self.css.append(
                f"#{name}{{transform-origin:0 0;animation:{name} 4s cubic-bezier(.333333,0,.666667,1) both}}\n@keyframes {name}{{{frames}}}"
            )
            attr = attrs(keys[-1][1:], False)
        else:
            t = self.time
            values = keys[0][1:] if t < keys[0][0] else keys[-1][1:]
            for p, q in zip(keys, keys[1:]):
                if p[0] <= t < q[0]:
                    u = tween(t, p[0], q[0])
                    values = [a + (b - a) * u for a, b in zip(p[1:], q[1:])]
                    break
            attr = attrs(values, False)
        return f'<g id="{name}" {attr}>{art}</g>\n'

    def finish(self, d, body):
        w, h = self.size
        style = ""
        if self.css:
            style = (
                "<style>@media (prefers-reduced-motion:no-preference){\n"
                + "\n".join(self.css)
                + "\n}</style>"
            )
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{self.title}</title>\n<defs>{d}</defs>\n{style}\n{body}</svg>'


def brand(kind, t):
    sheet = Sheet(t, "Together We Own • " + kind)
    layers = ""
    d = defs
    for i, (name, part) in enumerate(zip(names, parts)):
        center = (
            [
                (176.46, 101.17),
                (268.3, 101.17),
                (222.38, 55.3),
                (222.38, 147.09),
                (222.38, 97.57),
            ][i]
            if i < 5
            else (222, 215)
        )
        if kind == "Ignition" and i < 5:
            x = [-1.39, 1.39, 0, 0, 0][i]
            y = [0, 0, 0, 1.39, -34.74][i]
            sx = [-1, -1, 0.01, 1, 1][i]
            sy = [1, 1, 0.01, -1, 1][i]
            keys = [
                state(0, x, y, s=sx, sy=sy, v=int(i != 2)),
                state(0.55, x, y + (9 if i == 4 else 0), s=sx, sy=sy, v=int(i != 2)),
                state(0.87, x * 8, y * 1.14, s=sx, sy=sy, v=int(i != 2)),
                state(1.38, x * -2, y * -0.07, s=1.025),
                state(1.56),
            ]
        elif kind == "Assembly" and i < 5:
            x, y = [(-68, 18), (68, -18), (0, -34), (0, 53), (0, 0)][i]
            a = [-150, 150, -95, 95, 360][i]
            k = [0.44, 0.68, 1.06, 1.29, 0.02][i]
            keys = [
                state(0, x, y, a, 0.4, 0),
                state(k, x, y, a, 0.4, 0),
                state(k + 0.22, x * 0.85, y * 0.85, a * 0.77, 0.81),
                state(k + 0.63, -x * 0.045, -y * 0.045, -a * 0.024, 1.04),
                state(k + 0.79),
            ]
        elif kind == "Current":
            k = (0.22, 0.84, 0.42, 0.67, 0.55)[i] if i < 5 else (0.83 + (i - 5) * 0.064)
            keys = [state(0, v=0.12), state(k, v=0.12), state(k + 0.27)]
        else:
            cue = {"T1": 1.51, "W1": 1.81, "O2": 2.11}
            k = (
                cue.get(name, 2.38 + 0.019 * (i - 5))
                if kind == "Ignition"
                else 1.65 + 0.043 * (i - 5)
            )
            keys = [state(0, y=9, v=0), state(k, y=9, v=0), state(k + 0.31)]
        layers += sheet.layer("move" + name, part, keys, center)
    if kind == "Ignition":
        layers = sheet.layer(
            "Start", layers, [state(0, y=51), state(0.66, y=51), state(1.55)]
        )
    if kind == "Current":
        d += (
            '<clipPath id="outline">'
            + re.sub(r' id="[^"]+"', "", "".join(parts))
            + '</clipPath><linearGradient id="shine"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        )
        flash = sheet.layer(
            "pulse",
            '<path fill="url(#shine)" d="M0 0H82L22 296H-60Z"/>',
            [
                state(0, x=-100, v=0),
                state(0.47, x=94, v=0.8),
                state(1.27, x=254),
                state(2.28, x=520, v=0),
            ],
        )
        layers += '<g clip-path="url(#outline)">' + flash + "</g>"
    return sheet.finish(d, layers)


def ticket(t, event="GAME NIGHT", day="FRI", hour="8 PM CT"):
    s = Sheet(t, "Together We Own • " + escape(event), (720, 720))

    def txt(x, y, size, words, c="#21182F", space=0):
        return f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="bold" letter-spacing="{space}" font-size="{size}" fill="{c}">{escape(words)}</text>'

    d = (
        defs
        + '<clipPath id="feed"><rect x="0" y="188" width="720" height="532"/></clipPath>'
    )
    machine = '<rect x="55" y="114" width="610" height="107" rx="31" fill="#171124"/><rect x="55" y="106" width="610" height="104" rx="31" fill="#5f467d"/><rect x="79" y="165" width="562" height="33" rx="16" fill="#140f20"/><circle cx="605" cy="137" r="6" fill="#ff9c36"/>'
    machine += txt(105, 144, 14, "T W O    /    B O X   O F F I C E", "#fff0d9")
    tear = " ".join(f"L{501 + (j % 2) * 6} {216 + j * 8}" for j in range(34))
    main = f'<path fill="#ffeed6" d="M118 180 H479 Q480 206 501 208 {tear} Q478 482 479 508 H118 Q94 508 94 484 V204 Q94 180 118 180Z"/>'
    main += '<g transform="translate(82 210) scale(.43)">' + "".join(parts[:5]) + "</g>"
    main += txt(230, 248, 14, "TOGETHER WE OWN") + txt(
        230, 271, 14, "OPEN LOBBY", "#7a5095"
    )
    main += txt(122, 357, min(50, 545 / max(len(event), 1)), event)
    main += txt(123, 405, 21, day + "    /    " + hour) + txt(
        124, 471, 14, "NO.  0001     •     ADMIT ONE", "#6c4893"
    )
    stub = (
        f'<path fill="#ff9c36" d="M526 180 H602 Q626 180 626 204 V484 Q626 508 602 508 H526 Q526 483 507 480 '
        + " ".join(f"L{502 + (j % 2) * 6} {216 + j * 8}" for j in reversed(range(34)))
        + ' Q525 206 526 180Z"/>'
    )
    stub += txt(534, 263, 29, day) + txt(536, 293, 13, "TWO   /   01")
    for j in range(25):
        stub += f'<rect x="534" y="{321 + j * 5.4}" width="62" height="{[1, 3, 2, 4, 1, 1, 3][j % 7]}" fill="#21182f"/>'
    stamp = (
        '<circle r="48" stroke="#ec174d" stroke-width="4" fill="none"/><circle r="40" stroke="#ec174d" stroke-width="1" fill="none"/>'
        + txt(-30, 7, 20, "PLAY", "#ec174d")
    )
    main += s.layer(
        "ink",
        stamp,
        [
            state(0, 420, 436, -14, 2, 0),
            state(1.48, 420, 436, -14, 2, 0),
            state(1.61, 420, 436, -14, 0.92),
            state(1.72, 420, 436, -14),
        ],
    )
    a = s.layer(
        "event",
        main,
        [state(0), state(2.15), state(2.68, -17, -8, -5), state(3.21, -14, -4, -4)],
        (300, 342),
    )
    a += s.layer(
        "stub",
        stub,
        [
            state(0),
            state(2.15),
            state(2.39, 23, 9, 7),
            state(2.81, 31, 86, 13),
            state(3.12, 28, 75, 11),
        ],
        (563, 344),
    )
    motion = s.layer(
        "paper",
        a,
        [
            state(0, y=-330),
            state(0.13, y=-330),
            state(0.62, y=-182),
            state(0.72, y=-182),
            state(1.27, y=66),
            state(1.42, y=58),
        ],
    )
    return s.finish(d, machine + '<g clip-path="url(#feed)">' + motion + "</g>")


def svg(kind, t=None):
    return ticket(t) if kind == "Stub" else brand(kind, t)


def raster(kind, t):
    src = svg(kind, t)
    w = 720 if kind == "Stub" else 660
    pic = Image.open(BytesIO(cairosvg.svg2png(bytestring=src.encode(), output_width=w)))
    bg = Image.new("RGB", (720, 720), "#302042" if kind == "Stub" else "#15111e")
    bg.paste(pic, ((720 - w) // 2, (720 - pic.height) // 2), pic)
    return bg


kinds = {"C": "Stub", "F": "Ignition", "G": "Current", "H": "Assembly"}
if __name__ == "__main__":
    dest = Path(sys.argv[1])
    dest.mkdir(exist_ok=True, parents=True)
    for code, kind in kinds.items():
        (dest / (kind + ".svg")).write_text(svg(kind))
        if len(sys.argv) > 2:
            for i in range(96):
                raster(kind, i / 24).save(Path(sys.argv[2], f"{code}{i + 1:03}.png"))
    (dest / "Static.svg").write_text(brand("Ignition", 4))
