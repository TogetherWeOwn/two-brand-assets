from math import *
from pathlib import Path
from html import escape
import re, random

N = "none"
K = "#141521"
W = "#fff5df"
A = "#ff6535"
Y = "#ffcf50"
M = "#a3ecd4"
B = "#2653aa"
R = "#e53147"
P = "#d0b1ff"
D = "#19373d"
S = "Liberation Sans"
T = "Liberation Serif"
F = "Liberation Mono"


def path(d, c=N, s=N, w=1):
    return f'<path d="{d}" fill="{c}" stroke="{s}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'


def box(x, y, a, b, c, r=0, s=N, w=1):
    return f'<rect x="{x}" y="{y}" width="{a}" height="{b}" rx="{r}" fill="{c}" stroke="{s}" stroke-width="{w}"/>'


def dot(x, y, r, c, s=N, w=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{s}" stroke-width="{w}"/>'


def tx(x, y, z, t, c, ft=S, b=1, anchor="middle", it=0):
    return f'<text x="{x}" y="{y}" font-family="{ft}" font-size="{z}" fill="{c}" text-anchor="{anchor}" font-weight="{700 if b else 400}" font-style="{"italic" if it else "normal"}">{escape(str(t))}</text>'


def g(t, a):
    return f'<g transform="{t}">{a}</g>'


def logo(x, y, z, v="night", full=False):
    a = Path("brand/" + ("Logo" if full else "Icon") + "-" + v + ".svg").read_text()
    X, U, L, H = map(float, a.split('viewBox="')[1].split('"')[0].split())
    a = a[a.index(">") + 1 : a.rindex("</svg>")]
    return g(
        f"translate({x} {y}) scale({z / L}) translate({-X - L / 2} {-U - H / 2})", a
    )


def rays(x, y, r, n, c, width=2, l=0):
    return "".join(
        g(f"rotate({360 * i / n} {x} {y})", path(f"M{x} {y - l} V{y - r}", N, c, width))
        for i in range(n)
    )


def star(x, y, r, c):
    return g(
        f"translate({x} {y}) scale({r / 10})",
        path("M0 -12 Q1 0 10 0 Q1 0 0 12 Q-1 0 -10 0 Q-1 0 0 -12Z", c),
    )


def txt(y, z, t, c=W, f=S):
    return tx(150, y, z, t, c, f)


def line(a, b, c, d, s, w=2):
    return path(f"M{a} {b}L{c} {d}", N, s, w)


def svg(a, w=300, h=320):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{a}</svg>'


def draw(i):
    a = ""
    if i == 0:
        a = txt(58, 46, "SAVE ME", Y, T) + txt(102, 46, "A SEAT", Y, T)
        a += box(28, 130, 244, 99, A, 26, K, 4)
        for j in range(3):
            a += box(42 + j * 72, 138, 72, 65, "#ef4e25", 15, K, 3) + box(
                42 + j * 72, 202, 72, 24, A, 8, K, 3
            )
        for x in [18, 243]:
            a += box(x, 179, 39, 62, A, 15, K, 4) + box(x + 9, 240, 20, 10, Y)
        a += box(36, 221, 229, 19, A, 6, K, 3) + logo(150, 170, 41, "paper")
        a += txt(280, 13, "LOCAL CO-OP SOCIAL CLUB", W, F)
    elif i == 1:
        a = box(56, 15, 188, 290, W, 2)
        for x in range(60, 245, 8):
            for y in [15, 305]:
                a += dot(x, y, 3, "#212530")
        a += (
            logo(150, 48, 38, "ink")
            + txt(89, 20, "NIGHT SHIFT", K, F)
            + txt(103, 10, "ORDER 0002    02:13 AM", K, F)
        )
        for j, (t, u) in enumerate(
            [
                ("PIZZA", "1"),
                ("GOOD CALLS", "3"),
                ("BAD CALLS", "37"),
                ("LAST GAMES", "8"),
            ]
        ):
            a += tx(73, 134 + j * 19, 13, t, K, F, 1, "start") + tx(
                225, 134 + j * 19, 13, u, K, F, 1, "end"
            )
        a += (
            line(73, 112, 227, 112, K)
            + line(73, 203, 227, 203, K)
            + txt(224, 15, "TOTAL   NO SLEEP", R, F)
        )
        for j in range(38):
            a += box(75 + j * 4, 239, 1 + (j**3) % 4, 26, K)
        a += txt(288, 11, "KEEP YOUR RECEIPT", K, F)
    elif i == 2:
        a = txt(54, 41, "Night flight", M, T) + txt(
            75, 12, "SPECIMEN     /     002", W, F
        )
        for flip in [1, -1]:
            wing = path(
                "M0 5C25 -50 96 -66 131 -52C100 9 95 21 55 18C87 40 56 85 72 117C18 95 8 37 0 5",
                M,
            )
            wing += path(
                "M0 5Q64 -24 125 -50M0 5L101 -10M0 5L54 18L38 64M0 5L61 99M0 5Q4 -42 29 -52",
                N,
                D,
                2,
            )
            for x, y, r in [(72, -18, 13), (39, 40, 9)]:
                wing += dot(x, y, r, D) + dot(x, y, r * 0.58, Y) + dot(x, y, r * 0.3, K)
            a += g(f"translate(150 145) scale({flip} 1)", wing)
        a += (
            box(142, 127, 16, 79, Y, 9)
            + dot(150, 158, 26, D)
            + logo(150, 158, 33, "paper")
            + txt(292, 13, "AFTER HOURS DIVISION", M, F)
        )
    elif i == 3:
        a = txt(67, 36, "CLIMB CLUB", B)
        for j in range(7):
            x = 19 + j * 31
            y = 233 - 21 * j
            a += (
                path(f"M{x} {y}l34 -18 42 17 -34 18Z", Y, B, 3)
                + path(f"M{x} {y}l42 17v20l-42 -17Z", A, B, 3)
                + path(f"M{x + 42} {y + 17}l34 -18v20l-34 18Z", B, B, 3)
            )
        a += logo(70, 126, 69, "ink") + txt(300, 14, "BRING THE WHOLE PARTY", B, F)
    elif i == 4:
        a = txt(47, 32, "SLOW LEAGUE", K, T) + txt(
            69, 13, "PHOTO FINISH   /   00.02", R, F
        )
        for j in range(5):
            a += line(23, 110 + j * 23, 128, 110 + j * 23, R, 4)
        a += path(
            "M32 211 Q197 200 213 163Q242 122 258 174Q271 232 193 232H40Z", Y, K, 5
        )
        for x in [225, 260]:
            a += line(235, 162, x, 119, K, 4) + dot(x, 119, 8, K)
        a += (
            dot(137, 147, 62, R, K, 5)
            + logo(137, 147, 74, "paper")
            + line(21, 247, 279, 247, K, 5)
            + txt(279, 17, "WE FINISH TOGETHER", K, F)
        )
    elif i == 5:
        a = dot(146, 146, 122, K, W, 3)
        for r in range(59, 118, 6):
            a += dot(146, 146, r, N, "#5b5e76", 1)
        a += (
            dot(146, 146, 54, P)
            + logo(146, 146, 54, "ink")
            + path("M258 39v87l-43 63", N, W, 8)
            + dot(258, 40, 15, Y)
            + g("rotate(35 216 185)", box(208, 170, 16, 32, W))
        )
        a += txt(301, 20, "SIDE B  /  PARTY CHAT", W, F)
    elif i == 6:
        a = txt(53, 38, "RAMEN RUN", R) + dot(150, 148, 82, Y)
        a += path("M76 88L263 65 M76 97 L267 81", N, K, 7)
        for j in range(5):
            a += path(f"M{99 + 12 * j} {87 - 2 * j}q-18 17 0 36t0 42", N, R, 5)
        a += (
            path("M29 157H271Q251 256 150 256T29 157", B)
            + box(24, 151, 252, 11, K, 5)
            + box(103, 243, 94, 15, B)
            + logo(150, 202, 56, "paper")
            + txt(291, 16, "QUEUE FOR TWO", K, F)
        )
    elif i == 7:
        a = txt(50, 16, "CHANNEL  02", W, F)
        for j, c in enumerate([P, M, A]):
            a += g(
                f"rotate({j * 15 - 15} 150 225)",
                box(82, 73, 136, 172, c, 14, K, 4)
                + dot(101, 94, 6, K)
                + dot(200, 225, 6, K),
            )
        a += g("rotate(15 150 225)", logo(150, 157, 72, "ink")) + txt(
            297, 25, "WILD CARD", W, T
        )
    elif i == 8:
        a = box(26, 41, 248, 213, N, 2, M, 3)
        for j in range(6):
            a += box(36 + j * 38, 50, 38, 20, [Y, W, P, A, M, R][j])
        a += (
            txt(138, 53, "AFK", M, F)
            + txt(168, 14, "BACK IN 5 MINUTES", W, F)
            + logo(150, 210, 49)
            + txt(290, 15, "TRANSMISSION PAUSED", M, F)
        )
    elif i == 9:
        a = txt(57, 44, "DUET", B, T)
        for q in [1, -1]:
            a += g(
                f"translate(150 169) scale({q} {q})",
                path(
                    "M15 0 Q65 -73 133 -56 Q94 -25 98 0 Q58 -15 30 9 L68 39 L21 32 L-2 12Z",
                    B,
                )
                + dot(49, -17, 5, W)
                + path("M17 0L34 -15L39 0", Y),
            )
        a += (
            dot(150, 169, 32, W)
            + logo(150, 169, 45)
            + txt(284, 14, "TWO VOICES   /   ONE MIC", B, F)
        )
    elif i == 10:
        for j in range(14):
            a += path(
                "M"
                + " L".join(
                    f"{150 + (126 - j * 7 + 10 * cos(3 * t)) * cos(t):.2f} {155 + (110 - j * 6 + 14 * sin(4 * t)) * sin(t):.2f}"
                    for t in (k * pi / 60 for k in range(121))
                )
                + "Z",
                N,
                M,
                1.8,
            )
        a += (
            dot(150, 155, 40, D)
            + logo(150, 155, 51, "paper")
            + txt(301, 15, "MEET AT THE PIN", M, F)
        )
    elif i == 11:
        a = tx(150, 65, 41, "Spectator", W, T, 1, "middle", 1) + path(
            "M57 245V168A93 93 0 0 1 243 168V245L212 222L181 245L150 222L119 245L88 222Z",
            W,
        )
        a += (
            box(102, 113, 17, 42, K, 9)
            + box(164, 113, 17, 42, K, 9)
            + logo(150, 188, 41, "ink")
            + txt(282, 18, "STILL HERE", P, F)
        )
        for x, y in [(38, 125), (257, 91), (269, 199)]:
            a += star(x, y, 15, P)
    elif i == 12:
        a = (
            box(14, 79, 272, 151, W, 6)
            + box(14, 79, 272, 33, A, 5)
            + txt(102, 16, "BOARDING PASS", K, F)
            + tx(40, 161, 39, "IRL", K, S, 1, "start")
            + tx(180, 161, 39, "LAN", K, S, 1, "start")
            + path("M114 146H159L143 137M159 146L143 155", N, K, 5)
            + logo(49, 196, 40, "ink")
            + tx(88, 200, 13, "GATE 02   ONE WAY", K, F, 1, "start")
        )
        for x in [14, 286]:
            a += dot(x, 177, 7, "#25364a")
    elif i == 13:
        a = (
            txt(77, 37, "RESERVES", W, T)
            + tx(150, 221, 170, "02", Y, T)
            + logo(150, 264, 48, "paper")
        )
        for x in [26, 194]:
            a += box(x, 254, 80, 7, Y) + box(x, 265, 80, 4, W)
    elif i == 14:
        a = txt(50, 28, "STILL UP?", Y)
        for j in range(12):
            x = 39 + (j % 4) * 57
            y = 74 + (j // 4) * 65
            c = Y if j in (2, 4, 11) else "#343652"
            a += (
                box(x, y, 47, 54, c)
                + line(x + 23, y, x + 23, y + 54, K, 4)
                + line(x, y + 21, x + 46, y + 21, K, 4)
            )
        a += (
            box(210, 204, 47, 54, Y)
            + logo(233, 231, 32, "ink")
            + txt(286, 11, "FRIENDS ONLINE    03", W, F)
        )
    elif i == 15:
        for j in range(8):
            a += g(f"rotate({45 * j} 150 147)", box(128, 28, 44, 104, Y, 22, K, 3))
        a += (
            dot(150, 147, 50, K)
            + logo(150, 147, 64, "paper")
            + txt(304, 28, "Late bloomer", W, T)
        )
    elif i == 16:
        a = txt(92, 75, "NO", K) + txt(161, 75, "FAST", K) + txt(230, 70, "TRAVEL", K)
        a += g(
            "rotate(-19 150 150)",
            box(24, 127, 252, 45, A, 23) + txt(155, 15, "WE WALK BACK TOGETHER", K, F),
        ) + logo(150, 272, 55, "ink")
    elif i == 17:
        a = txt(51, 30, "DEEP CUTS", P, T)
        for i0 in range(9):
            a += path(
                f"M18 {175 + 11 * i0}q22 -16 44 0t44 0t44 0t44 0t44 0t44 0", N, M, 4
            )
        a += (
            path(
                "M34 118 Q44 84 125 98 Q226 124 236 85 L220 65L250 72L277 53 Q270 175 126 186Q37 184 34 118Z",
                P,
            )
            + dot(65, 129, 6, K)
            + logo(143, 140, 51, "ink")
            + txt(300, 12, "BASS BELOW SEA LEVEL", W, F)
        )
    elif i == 18:
        a = path(
            "M149 22 L267 74V161Q259 235 149 291Q39 235 31 161V74Z", W, Y, 7
        ) + path("M149 36L253 83V159Q247 224 149 274Q51 224 45 159V83Z", B)
        a += (
            txt(109, 28, "SUPPORT", W)
            + logo(150, 166, 82, "paper")
            + star(150, 238, 11, Y)
        )
    elif i == 19:
        a = (
            txt(76, 45, "GOOD", W, T)
            + txt(125, 45, "NIGHT.", W, T)
            + txt(198, 45, "AGAIN?", Y, T)
        )
        a += (
            dot(150, 254, 42, Y)
            + dot(164, 242, 35, "#382951")
            + logo(163, 244, 36, "paper")
        )
        for x, y in [(35, 105), (265, 38), (217, 259), (86, 243)]:
            a += star(x, y, 12, W)
    return a


colors = [
    K,
    "#212530",
    D,
    "#f8eaca",
    "#e9e4d7",
    "#3a2f50",
    "#f9e7bc",
    "#1b2f48",
    K,
    "#f8f2df",
    D,
    "#362a4d",
    "#25364a",
    "#70304a",
    K,
    "#274f43",
    "#e4c19e",
    "#111a3a",
    "#802a3d",
    "#382951",
]


def garment(i):
    c = colors[i]
    h = i >= 10
    s = "#000000"
    w = "#ffffff"
    shade = 'opacity="0.13"'
    if h:
        outline = "M132 68Q78 69 60 136L13 347 65 361 123 206 112 400 348 400 337 206 395 361 447 347 400 136Q382 69 328 68Q230 45 132 68Z"
        a = path(outline, c) + path(
            "M132 68C131 -6 329 -6 328 68L314 107Q230 142 146 107Z", c
        )
        a += (
            '<g opacity=".17">'
            + path("M132 68C131 -6 329 -6 328 68L314 107Q230 142 146 107Z", w)
            + path("M132 68Q230 42 328 68L314 107Q230 142 146 107Z", s)
            + path("M132 68Q230 65 314 107M328 68Q230 68 146 107", N, s, 2)
            + "</g>"
        )
        a += path(
            "M13 347L9 368 55 382 65 361M447 347L451 368 405 382 395 361M112 400L116 427 344 427 348 400",
            c,
        )
        a += (
            '<g opacity=".16">'
            + path(
                "M13 347L9 368 55 382 65 361M447 347L451 368 405 382 395 361M112 400L116 427 344 427 348 400",
                s,
            )
            + "</g>"
        )
        k = 0.707
        y = 131
    else:
        a = path(
            "M177 31L94 55 13 158 83 209 115 165 107 413 353 413 345 165 377 209 447 158 366 55 283 31Q230 77 177 31Z",
            c,
        )
        a += (
            '<g opacity=".22">'
            + path(
                "M166 35Q230 97 294 35M110 402H350M24 147L91 196M436 147L369 196",
                N,
                s,
                3,
            )
            + path("M115 165L94 55L126 226M345 165L366 55L334 226", s)
            + "</g>"
        )
        k = 0.72
        y = 94
    a += (
        '<g opacity=".10">'
        + path("M117 189L143 385L112 401M343 189L317 385L348 401", s)
        + path("M133 120L162 368L122 314M327 120L298 368L338 314", w)
        + "</g>"
    )
    return g(
        f"translate(0 10)", a + g(f"translate({230 - 150 * k} {y}) scale({k})", draw(i))
    )


def code(i):
    return "THP"[i // 10] + str(i % 10 + 1).zfill(2)


if __name__ == "__main__":
    import cairosvg, pymupdf as f

    d = f.open()
    p = d.new_page(width=1250, height=1000)
    for i in range(20):
        x = i % 5 * 250
        y = i // 5 * 250
        u = svg(garment(i), 460, 460)
        Path("drawings/" + code(i) + ".svg").write_text(svg(draw(i)))
        Path("drawings/" + code(i) + "-on.svg").write_text(u)
        p.draw_rect((x, y, x + 250, y + 250), fill=(0.88, 0.865, 0.83), color=None)
        pdf = f.open(stream=cairosvg.svg2pdf(bytestring=u.encode()), filetype="pdf")
        p.show_pdf_page(f.Rect(x, y, x + 250, y + 250), pdf, 0)
    p.get_pixmap().save("app.jpg")
