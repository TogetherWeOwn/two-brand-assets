"""Vector camera, actors and cues for the seven drawn films. 1280 by 720 stage."""

import cairocffi as C, cairosvg, io, sys, random, cv2, numpy as np
from pathlib import Path
from math import *
from functools import lru_cache
import subprocess as sp

cv2.setNumThreads(1)
W = "fff6df"
K = "141821"
Y = "ffbd32"
A = "fb583e"
B = "246ef6"
M = "58dcb1"
P = "cfa8fc"
dur = {15: 22, 16: 9, 17: 16, 18: 8, 20: 13, 22: 6, 23: 11}


def u(t, a, b):
    v = max(0, min(1, (t - a) / (b - a)))
    return v * v * (3 - 2 * v)


def ink(h, a=1):
    q.set_source_rgba(*(i / 255 for i in bytes.fromhex(h)), a)


def begin(x=0, y=0, r=0, s=1, v=None):
    q.save()
    q.translate(x, y)
    q.rotate(r)
    q.scale(s, s if v == None else v)


def end():
    q.restore()


def paint(c, l):
    ink(c)
    if l:
        q.set_line_width(l)
        q.stroke()
    else:
        q.fill()


def oval(x, y, w, h, c, l=0):
    begin(x, y, 0, w, h)
    q.arc(0, 0, 1, 0, tau)
    end()
    paint(c, l)


def dot(x, y, r, c, l=0):
    oval(x, y, r, r, c, l)


def rect(x, y, w, h, c, r=0, l=0):
    if r:
        q.new_sub_path()
        for i, (a, b) in enumerate(
            [
                (x + w - r, y + r),
                (x + w - r, y + h - r),
                (x + r, y + h - r),
                (x + r, y + r),
            ]
        ):
            q.arc(a, b, r, (i - 1) * pi / 2, i * pi / 2)
        q.close_path()
    else:
        q.rectangle(x, y, w, h)
    paint(c, l)


def line(pts, c, l=4):
    q.move_to(*pts[0])
    for p in pts[1:]:
        if len(p) == 2:
            q.line_to(*p)
        else:
            q.curve_to(*p)
    if not l:
        q.close_path()
    paint(c, l)


def poly(p, c):
    line(p, c, 0)


def txt(x, y, t, z, c, f="DejaVu Sans", align=0.5, b=1):
    ink(c)
    q.select_font_face(f, 0, b)
    q.set_font_size(z)
    w = q.text_extents(t)[4]
    q.move_to(x - w * align, y)
    q.show_text(t)


@lru_cache(None)
def icon(k):
    return C.ImageSurface.create_from_png(
        io.BytesIO(
            cairosvg.svg2png(
                url=f"brand/Icon-{k}.svg", output_width=420, output_height=420
            )
        )
    )


def stamp(x, y, d, k="paper"):
    begin(x - d / 2, y - d / 2, 0, d / 420)
    q.set_source_surface(icon(k))
    q.paint()
    end()


def bg(c):
    ink(c)
    q.paint()


def rail(t):
    paper = "f2daa2"
    navy = "14293b"
    red = "cc3a24"
    sea = "34737b"
    och = "db9a50"
    bg(paper)
    dot(926 - 13 * t, 171, 103, red)
    for j, c in enumerate([och, sea, navy]):
        for i in range(-1, 7):
            x = 330 * i - (t * (34 + j * 68)) % 330
            h = 225 + j * 114 + 43 * cos(i * 4 + j)
            poly([(x - 277, 628), (x, h), (x + 338, 628)], c)
            for k in range(12):
                line(
                    [(x - 5 * k, h + 9 * k + 5), (x + 35 - k * 4, h + 85 + 10 * k)],
                    paper,
                    1.8,
                )
    for i in range(11):
        y = 480 + i * 13
        line([(0, y), (1280, y)], sea, 6)
    game = u(t, 4, 8) - u(t, 14, 17)
    if game:
        begin(0, 485 * (1 - game))
        for i in range(9):
            x = i * 215 - (205 * t) % 215 - 215
            y = 327 + 67 * sin(i * 3.4)
            rect(x, y, 160, 29, red)
            rect(x, y + 29, 160, 9, paper)
            for j in range(4):
                dot(x + 22 + j * 38, y - 53, 9, paper, 4)
        for i, c in enumerate([red, navy]):
            x = 490 + i * 272
            y = 276 - 116 * abs(sin(t * 3 + i * 1.6))
            poly(
                [
                    (x - 40, y),
                    (x - 28, y - 65),
                    (x, y - 41),
                    (x + 27, y - 65),
                    (x + 40, y),
                ],
                paper,
            )
            line(
                [
                    (x - 40, y),
                    (x - 28, y - 65),
                    (x, y - 41),
                    (x + 27, y - 65),
                    (x + 40, y),
                    (x - 40, y),
                ],
                navy,
                4,
            )
            for a in [-1, 1]:
                dot(x + 14 * a, y - 23, 5, c)
        end()
    arrive = u(t, 15.2, 18.3)
    rect(0, 570, 1280, 160, navy)
    begin(1600 * (1 - arrive), 0)
    rect(970, 155, 17, 465, navy)
    rect(787, 121, 391, 123, navy, 8)
    stamp(853, 182, 82)
    txt(1034, 196, "HOME", 51, paper)
    for j in range(15):
        rect(j * 95, 571, 74, 8, paper)
    end()
    move = -1680 * u(t, 18.1, 20.6)
    begin(move, 0)
    for y in [0, 517]:
        rect(0, y, 1280, 87, navy)
        rect(0, y + 11, 1280, 8, red)
    for i in range(17):
        rect(80 * i, 50, 53, 5, och)
    for x in [80, 1194]:
        rect(x, 72, 16, 480, navy)
    for i in range(2):
        rect(46 + i * 854, 465, 341, 59, red, 9)
    for x in [100, 1110]:
        dot(x, 610, 47, navy)
        dot(x, 610, 27, sea, 8)
    if t < 15:
        txt(640, 57, "NIGHT   •   02", 24, paper)
    end()
    for i, c in enumerate([red, sea]):
        a = 1 - i * 2
        v = u(t, 15, 18.2)
        x = [208, 1072][i] + a * 284 * v
        walk = sin(14 * t) * v if 15 < t < 18.3 else 0
        begin(x, 453 + 102 * v - abs(10 * walk) + 3 * sin(6 * t + i), 0, a, 1)
        for k in [-1, 1]:
            line(
                [
                    (k * 27, -5),
                    (49 + k * 27 + walk * k * 23 - 49 * v, 6),
                    (52 + k * 27 + walk * k * 42 - 52 * v, 63),
                    (79 + k * 27 + walk * k * 42 - 52 * v, 63),
                ],
                paper if i else och,
                24,
            )
        poly([(-66, -6), (-58, -127), (-9, -171), (38, -128), (65, -6)], c)
        for j in range(7):
            line([(-57 + j * 14, -89), (-46 + j * 14, -34)], navy, 2)
        dot(3, -199, 65, navy)
        dot(28, -182, 45, paper)
        oval(-9, -211, 62, 43, navy)
        dot(51, -183, 4, navy)
        begin(97, -75 + 7 * sin(t * 7), -0.14)
        rect(-32, -32, 64, 65, navy, 6)
        dot(4, -4, 9, red)
        end()
        line([(-17, -117), (21, -61), (84, -79 + 7 * sin(7 * t))], navy, 21)
        dot(85, -79 + 7 * sin(t * 7), 14, paper)
        end()


def noir(t):
    ivory = "f4eddd"
    black = "0b0d13"
    gray = "484953"
    gold = "f5ae41"
    bg(black)
    poly([(0, 720), (330, 0), (1280, 0), (1280, 720)], ivory)
    for i in range(6):
        poly(
            [
                (i * 300 - 400, 720),
                (i * 300 + 30, 0),
                (i * 300 + 100, 0),
                (i * 300 - 325, 720),
            ],
            gray,
        )
    rect(0, 502, 1280, 218, black)
    for i in range(17):
        line([(0, 518 + i * 12), (1280, 518 + i * 12)], gray, 1)
    for i in range(8):
        x = 379 + i * 69 - 336 * u(t, 6.3, 8.35) * (i == 7)
        y = 550 + 23 * sin(4 * i)
        poly([(x, y), (x + 11, y - 22), (x + 30, y)], gold if i == 7 or t < 4 else gray)
        for k in range(3):
            dot(x + 5 + k * 8, y + 7 + k * 2, 2, ivory)
    if t < 4.2:
        j = int(t / 1.4)
        x = 405 + 174 * j + 12 * cos(t * 5)
        y = 388 + 18 * sin(t * 6)
        line([(x - 101, y + 119), (x - 315, y + 374)], black, 62)
        dot(x, y, 166, ivory)
        dot(x, y, 166, black, 23)
        poly([(x - 109, y + 68), (x - 51, y - 89), (x + 97, y + 64)], gold)
        for i in range(9):
            dot(x - 57 + i * 11, y + 17 * sin(i * 2) + 11, 5, black)
        line([(x + 45, y - 115), (x + 112, y - 96), (x + 126, y - 38)], W, 9)
        txt(1190, 96, "0" + str(j + 1), 67, black, "Liberation Mono")
    # Silhouette, lapels, hat and badge
    begin(158, 370 + 7 * cos(t * 2), -0.09 + 0.12 * u(t, 6, 8))
    poly([(-193, 180), (-119, -9), (57, -40), (180, 181)], black)
    dot(20, -110, 103, black)
    poly([(3, -136), (145, -78), (82, -71), (64, -30)], ivory)
    line([(12, -109), (78, -95)], black, 10)
    dot(51, -90, 7, black)
    poly([(-112, -152), (-84, -260), (58, -248), (104, -130)], black)
    line([(-158, -179), (168, -120)], black, 32)
    line([(-91, -201), (76, -170)], gray, 17)
    for a in [-1, 1]:
        line([(a * 82, -7), (a * 40, 82), (a * 108, 9)], ivory, 4)
    stamp(96, 114, 52)
    end()
    if t < 4.2:
        return
    begin(1022, 397 + sin(t * 12) * 8)
    line([(22, 84), (369, 159, 236, -56, 370, -7)], black, 13)
    oval(12, 40, 120, 93, gray)
    dot(-11, -60, 111, black)
    for a in [-1, 1]:
        dot(90 * a, -142, 60, black)
        dot(90 * a, -142, 38, gray)
    oval(-56, -36, 105, 73, ivory)
    dot(-151, -36, 17, black)
    dot(-85, -57, 10, black)
    line([(-82, -13), (-53, -7), (-38, -19)], black, 4)
    line([(-122, -91), (-111, -254, 120, -255, 124, -81)], gold, 21)
    rect(33, -117, 74, 127, gray, 33)
    rect(45, -108, 60, 109, gold, 26)
    for a in [-1, 0, 1]:
        line([(-130, -21), (-224, -19 + a * 22)], black, 3)
    line([(-40, 58), (-109, 114), (-141 - 330 * u(t, 6.25, 8.3), 133)], gray, 31)
    dot(-141 - 330 * u(t, 6.25, 8.3), 133, 21, ivory)
    end()
    if t > 8.38:
        rect(0, 520, 530, 115, black)
        begin(357, 625, -0.12)
        txt(0, 0, "CRUNCH.", 59, gold, "Liberation Serif")
        end()


def sports(t):
    grass = "267853"
    navy = "10203f"
    bg("b3e8fa")
    rect(0, 114, 1280, 274, navy)
    for i in range(29):
        for j in range(5):
            dot(
                46 * i,
                144 + j * 43 - abs(14 * sin(9 * t + i)),
                16,
                [W, "728adb", "d84049", Y][(i * j + i + j * 2) % 4],
            )
    rect(0, 354, 1280, 366, grass)
    for i in range(3):
        line([(0, 423 + i * 129), (1280, 423 + i * 129)], W, 4)
    tm = t if t < 8 else 8 - 3.8 * u(t, 8, 9.3) + 3.8 * u(t, 9.3, 13)
    meet = u(tm, 5.4, 7.3)
    zoom = 1 + 0.64 * u(t, 4.7, 5.32) + 0.49 * u(t, 9, 9.8)
    begin(640, 394)
    begin(0, 0, 0, zoom)
    begin(-640, -394)
    for i in range(19):
        for j in range(2):
            rect(616 + j * 24, 313 + i * 24, 24, 24, [W, navy][(i + j) % 2])
    for a, c, d in [(1, Y, "a04428"), (-1, M, "134978")]:
        begin(640 - a * (363 - 119 * u(tm, 2.4, 5.68)), 486, 0, a, 1)
        oval(-22, 22, 182, 18, navy)
        oval(-16, 0, 190, 38, c)
        dot(-34, -90, 111, d)
        line(
            [
                (cos(k * 0.19) * k * 1.8 - 34, sin(k * 0.19) * k * 1.8 - 90)
                for k in range(51)
            ],
            c,
            10,
        )
        begin(133, -69 + sin(tm * 6) * 4 * (1 - meet))
        oval(0, 14, 58, 87, c)
        for k in [-1, 1]:
            x = k * 42 + (69 * meet if k == 1 else 0)
            y = -110 - 22 * meet
            line([(k * 17, -28), (x, y)], c, 14)
            dot(x, y, 15, navy)
        dot(19, -22, 13, W)
        dot(25, -22, 7, navy)
        line([(20, 1), (29, 11), (42, 3)], navy, 4)
        end()
        end()
    end()
    end()
    end()
    if meet > 0.95:
        for i in range(9):
            a = tau * i / 9
            line(
                [
                    (640 + 40 * cos(a), 394 - 109 * zoom + 40 * sin(a)),
                    (640 + 73 * cos(a), 394 - 109 * zoom + 73 * sin(a)),
                ],
                Y,
                6,
            )
    rect(50, 40, 511, 78, navy, 9)
    stamp(94, 79, 51)
    txt(144, 92, "GARDEN  /  FINALS", 32, W, align=0)
    rect(1002, 40, 218, 72, A if t < 8 else B, 6)
    txt(1111, 87, "LIVE" if t < 8 else "REWIND" if t < 9.3 else "REPLAY", 31, W)
    rect(75, 592, 1130, 85, navy, 8)
    txt(640, 648, "S A L    /    01                 02    /    P E P", 38, W)
    if t >= 13:
        rect(270, 270, 740, 198, navy, 19)
        stamp(376, 366, 114)
        txt(739, 361, "DRAW", 80, Y)
        txt(739, 418, "FIRST CONTACT  /  00:07.30", 26, W)


def moth(t):
    sep = "4a3123"
    paper = "f6e5bb"
    green = "285452"
    bg("583228")
    rect(68, 39, 1147, 655, "211915", 21)
    rect(78, 28, 1123, 648, paper, 12)
    for d in [0, 6]:
        rect(105 + d, 55 + d, 1068 - 2 * d, 592 - 2 * d, sep, 0, 1.3)
    line([(696, 61), (696, 642)], sep, 2)
    txt(378, 122, "Noctua   •   No. II", 42, sep, "Liberation Serif")
    txt(380, 593, "F I G .   4    /    A T   R E S T", 18, sep)
    txt(752, 108, "FIELD NOTES", 24, sep, "Liberation Serif", 0)
    for i in range(18):
        y = 141 + 24 * i
        for k in range(3):
            line(
                [(746 + k * 116, y), (832 + k * 116 + 24 * sin(k + 3 * i), y)],
                "b8976a",
                1,
            )
    stamp(1107, 592, 58, "ink")
    dot(924, 330, 147, sep)
    dot(924, 330, 138, "b9792e")
    dot(924, 330, 129, "ffce67")
    dot(924, 330, 103, "fff8bd")
    line([(1023, 231), (1224, 8)], sep, 38)
    line([(1023, 231), (1224, 8)], "d3a158", 22)
    a = u(t, 0.6, 7.4)
    v = sin(pi * a)
    phi = tau * a
    x = 715 - 347 * cos(phi) + 108 * sin(phi) ** 2
    y = 356 - 164 * sin(phi)
    wing = 1 - 0.81 * v * abs(sin(t * pi * 4))
    h = 1 - 0.49 * v
    begin(x + 41 * v, y + 48 * v, phi)
    oval(0, 0, 174 * wing * v, 97 * v, "c7a375") if v > 0.001 else None
    end()
    begin(x, y, phi, h)
    for k in [-1, 1]:
        begin(0, 0, 0, k * wing, 1)
        for off in [0, 1]:
            begin(0, 0, 0.98 * off, 1 - 0.28 * off)
            poly(
                [(0, 0), (55, -92, 184, -124, 236, -78), (214, 12, 126, 79, 0, 16)], sep
            )
            poly(
                [(5, 0), (59, -88, 187, -112, 228, -75), (199, 15, 118, 69, 5, 11)],
                green,
            )
            for i in range(17):
                th = -0.95 + i * 0.074
                r = 186 - 34 * cos(th * 4)
                line([(9, 0), (r * cos(th), r * 0.62 * sin(th))], "b28e52", 1.8)
            for i in range(7):
                dot(213 - 11 * i, -69 + 22 * i - 1.42 * i * i, 5, "ffd584")
            for r, c in [
                (35, sep),
                (29, "d58946"),
                (21, "ffe2a2"),
                (15, green),
                (9, sep),
            ]:
                dot(125, -36, r, c)
            end()
        line([(4, -29), (7, -71, 45, -112, 61, -114)], sep, 3)
        end()
    oval(0, 9, 16, 76, sep)
    dot(0, -54, 18, sep)
    for i in range(6):
        line([(-11, i * 10), (11, i * 10)], paper, 2)
    end()


def chalk(t):
    bg("253c40")
    random.seed(int(t * 7))
    locations = [
        (0, 0),
        (0, -109),
        (-55, -218),
        (55, -218),
        (0, -327),
        (0, -664),
        (0, -773),
    ]
    back = u(t, 8, 11.1)
    a = min(4, t * 1.1)
    v = u(t, 6, 7.12)
    camy = 452 + (a * 82 + v * 337 + u(t, 7.1, 8) * 109) * (1 - back) + 138 * back
    begin(632, camy, 0, 1.4 - 0.76 * back)
    for i in range(7):
        y = i * 320 - 1280
        line([(-1200, y), (1200, y)], "1b282f", 4)

    def stroke(pts, c):
        for j in range(5):
            line(
                [
                    (x + random.uniform(-3, 3), y + random.uniform(-3, 3))
                    for x, y in pts
                ],
                c,
                1.9,
            )

    for j, (x, y) in enumerate(locations):
        stroke(
            [
                (x - 53, y - 54),
                (x + 53, y - 54),
                (x + 53, y + 54),
                (x - 53, y + 54),
                (x - 53, y - 54),
            ],
            W,
        )
        if j:
            txt(x, y + 15, str(j), 43, Y)
        elif t > 8.5:
            stamp(x, y, 65)
    for a in [-1, 1]:
        stroke([(a * 180, -455), (a * 78, -513), (a * 157, -570)], "ea706d")
        if t > 4.1:
            stroke([(a * 51, -382), (a * 51, -382 - 230 * u(t, 4.1, 5.55))], M)
    for i in range(6):
        if t > 4.5 + i * 0.22:
            stroke([(-49, -402 - i * 38), (49, -402 - i * 38)], M)

    def slide(v):
        return (391 * sin(pi * v) ** 0.85, -773 + 773 * v)

    for k in [-1, 1]:
        pts = [
            (x + k * 37, y)
            for x, y in [slide(i / 80) for i in range(1 + int(80 * u(t, 8, 10)))]
        ]
        if len(pts) > 1:
            stroke(pts, P)
    for i, (l, h) in enumerate([(4.1, 5.98), (8, 10.05)]):
        if l < t < h:
            x, y = slide(u(t, l, h)) if i else (51, -382 - 230 * u(t, l, h))
            begin(x, y, 0.4)
            line([(18, 20), (403, -79)], [A, B][i], 65)
            oval(59, 12, 51, 33, ["d2956c", "815343"][i])
            line([(0, 0), (33, 33)], W, 15)
            end()
    for j in range(3):
        b = t - j * 0.19
        i = min(4, int(b * 1.1)) if b >= 0 else 0
        if b < 4:
            x, y = locations[i]
            x1, y1 = locations[min(4, i + 1)]
            z = u(b * 1.1, i, i + 1)
            x += (x1 - x) * z
            y += (y1 - y) * z
        elif b < 10:
            x = 0
            y = -327 - 337 * u(b, 6, 7.1) - 109 * u(b, 7.1, 7.91)
        else:
            x, y = slide(u(b, 10, 12))
        if j and b < 9.5:
            continue
        if t < 0.1:
            continue
        for a in [-1, 1]:
            begin(
                x + a * 22 + j * 90 * u(t, 11, 12.4) - 90 * u(t, 11, 12.4),
                y + 100 * u(t, 11, 12.4),
                0.15 * a,
                1 + 0.12 * abs(sin(3.46 * b)),
            )
            rect(-17, -36, 34, 72, [A, M, Y][j], 15)
            rect(-17, -36, 34, 72, W, 15, 4)
            for k in range(3):
                line([(-10, -10 + k * 8), (10, -10 + k * 8)], W, 3)
            end()
    end()


def dance(t):
    bg("080811")
    blue = "57c4ff"
    split = u(t, 1.9, 3.2)
    bow = sin(pi * u(t, 4.1, 5.5))
    for a in [-1, 1]:
        shoe = 585 + a * 96 - 192 * split
        foot = 591 - 86 * max(0, sin(2 * pi * (2 * t + a * 0.25))) * (1 - split)
        x = shoe + 482 * split
        z = foot - 134 * max(0, sin(t * 16 + a * 1.7)) * split
        knee = (x + a * 44 + 51 * sin(t * 9), z - 308)
        oval(shoe, 624, 129, 12, "282339")
        for y in range(2):
            c = [blue, "dcefff"][y]
            for o in [-1, 1]:
                A1 = (x + o * 12, z - 40)
                B1 = (knee[0] + o * 17, knee[1])
                line([A1, B1], c, 16 - 9 * y)
                dot(*A1, 15 - y * 9, c)
                dot(*B1, 18 - y * 9, c)
            line([knee, (x - 40, -60)], c, 33 - 19 * y)
        for i in range(5):
            line(
                [(x, z - 34), (x + 37 + i * 13, z - 11), (x + 65 + i * 12, z)], blue, 9
            )
            dot(x + 65 + i * 12, z, 7, blue)
        begin(shoe, foot - 2 - 75 * bow, 0.62 * bow + 0.14 * sin(12 * t) * (1 - split))
        poly(
            [
                (-66, 9),
                (-60, -115),
                (6, -115),
                (20, -72),
                (74, -43),
                (149, -41),
                (170, -9),
                (160, 9),
            ],
            W,
        )
        rect(-71, -6, 247, 26, W, 11)
        line([(-59, 1), (162, 1)], K, 4)
        for j in range(4):
            line([(10 + 17 * j, -74 + 10 * j), (33 + 17 * j, -87 + 10 * j)], K, 7)
        line([(-44, -69), (-14, -42), (11, -67)], B, 11)
        if bow > 0.05:
            begin(55, 20, 0, 1, bow)
            rect(-120, -27, 243, 79, "211f40", 35)
            stamp(0, 11, 62)
            end()
        end()


def chat(t):
    bg("11131c")
    rect(0, 0, 720, 206, "1f2230")
    stamp(96, 129, 89)
    txt(171, 126, "FRIDAY LOBBY", 34, W, align=0)
    txt(171, 167, "3 online", 25, M, align=0, b=0)
    txt(42, 53, "21:08", 25, W, align=0)
    rect(606, 33, 65, 21, W, 6, 3)
    rect(611, 38, 44, 11, M, 2)
    txt(360, 360, "T O D A Y", 21, "7c839b")
    drafts = [
        "hey",
        "hi all",
        "good game",
        "I just",
        "so um",
        "sorry",
        "anyone",
        "can I",
        "new here",
        "hey again",
        "first time",
        "you guys",
        "is it ok",
        "maybe",
        "hello?",
        "never mind",
    ]
    sent = t >= 7.32
    reply = t >= 9.51
    if sent:
        y = 978 - 475 * u(t, 7.32, 7.8)
        rect(328, y, 352, 93, "3456ce", 34)
        txt(504, y + 59, "room for one?", 37, "ffffff", b=0)
        for j in range(3):
            if 7.93 + j * 0.33 < t < 9.51:
                dot(75 + j * 190, 764, 24, [M, Y, P][j])
                for i in range(3):
                    dot(125 + j * 190 + i * 21, 764 - 6 * sin(10 * t + i), 6, W)
    if reply:
        begin(5 * sin(93 * t) * max(0, 1 - (t - 9.51) * 4), 0)
        dot(77, 745, 36, M)
        txt(77, 757, "J", 31, K)
        rect(138, 692, 234, 103, "2a3043", 34)
        txt(255, 756, "always.", 44, W, b=0)
        end()
    rect(33, 1068, 654, 117, "282b3c", 50)
    dot(628, 1126, 40, B)
    txt(628, 1138, "↑", 39, W)
    j = int(t / 0.31)
    if j < 16:
        word = drafts[j]
        f = t / 0.31 - j
        word = word[: int(len(word) * min(1, f * 2.7, (1 - f) * 3.2))]
    elif not sent:
        word = "room for one?"[: int(max(0, t - 5.3) * 8)]
    else:
        word = ""
    txt(78, 1138, word, 36, W, align=0, b=0)
    x = 78 + q.text_extents(word)[4]
    if int(t * 3) % 2 == 0:
        rect(x + 4, 1100, 3, 44, M)
    rect(228, 1240, 264, 8, W, 4)


def frame(i, t):
    global q
    w, h = (720, 1280) if i == 23 else (1280, 720)
    surface = C.ImageSurface(C.FORMAT_ARGB32, w, h)
    q = C.Context(surface)
    q.set_line_cap(C.LINE_CAP_ROUND)
    q.set_line_join(C.LINE_JOIN_ROUND)
    {15: rail, 16: noir, 17: sports, 18: moth, 20: chalk, 22: dance, 23: chat}[i](t)
    arr = np.ndarray((h, w, 4), np.uint8, buffer=surface.get_data())
    pic = cv2.cvtColor(arr, cv2.COLOR_BGRA2BGR)
    if i in (15, 16, 18, 20):
        rng = np.random.default_rng(42 + i)
        noise = rng.integers(0, 42 if i == 20 else 22, (h, w), np.uint8)
        cv2.addWeighted(
            pic,
            1,
            cv2.cvtColor(noise, cv2.COLOR_GRAY2BGR),
            1,
            -21 if i == 20 else -11,
            pic,
        )
    return pic


if __name__ == "__main__":
    for i in map(int, sys.argv[1:]):
        out = Path("../.cache/V2") / f"{i}.mp4"
        cmd = [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "-s",
            "720x1280" if i == 23 else "1280x720",
            "-r",
            "24",
            "-i",
            "-",
            "-threads",
            "6",
            "-pix_fmt",
            "yuv420p",
            "-preset",
            "veryfast",
            "-crf",
            "15",
            str(out),
        ]
        p = sp.Popen(cmd, stdin=sp.PIPE)
        for f in range(dur[i] * 24):
            p.stdin.write(frame(i, f / 24))
        p.stdin.close()
        assert p.wait() == 0
        print(out, flush=True)
