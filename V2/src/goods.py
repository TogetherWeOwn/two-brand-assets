from art import *


def product(i):
    if i == 0:
        a = box(6, 110, 448, 234, "#0b2340", 18)
        for j in range(8):
            a += line(26, 136 + 25 * j, 436, 136 + 25 * j, "#24476c", 1)
        for j in range(16):
            a += line(40 + 25 * j, 124, 40 + 25 * j, 329, "#24476c", 1)
        for d, c in [
            ("M25 199H104L152 247H271L347 171H424", M),
            ("M48 291H153L220 224V140", A),
            ("M112 140V166L242 296H408", Y),
        ]:
            a += path(d, N, c, 7)
        for x, y, t in [
            (48, 291, "SPAWN"),
            (104, 199, "CAFÉ"),
            (220, 140, "NORTH"),
            (271, 247, "GUILD"),
            (408, 296, "HOME"),
        ]:
            a += dot(x, y, 6, W, K, 3) + tx(x, y - 11, 10, t, W, F)
        a += (
            dot(347, 171, 31, K, W, 3)
            + logo(347, 171, 39, "paper")
            + tx(100, 326, 12, "NIGHT SERVICE", M, F)
        )
    if i == 1:
        a = (
            box(267, 132, 142, 171, N, 56, K, 31)
            + box(67, 87, 269, 280, K, 36)
            + box(67, 87, 269, 115, K, 4)
            + line(74, 94, 329, 94, "#666273", 4)
        )
        a += (
            tx(201, 152, 28, "MANA", M, F)
            + box(114, 179, 174, 55, N, 6, M, 5)
            + box(292, 192, 9, 26, M)
        )
        for j in range(3):
            a += box(121 + j * 34, 186, 29, 41, M, 2)
        a += logo(201, 289, 63) + tx(201, 343, 11, "60%  /  REFILL", W, F)
    if i == 2:
        a = box(88, 46, 282, 360, "#a13e37", 16) + box(107, 46, 5, 360, "#7f2827")
        a += (
            box(126, 65, 221, 320, N, 6, Y, 2)
            + tx(236, 120, 31, "Save file", W, T)
            + tx(236, 143, 12, "VOLUME   01", Y, F)
            + logo(236, 224, 91, "paper")
        )
        for j, t in enumerate(["DATE", "PARTY", "NEXT MOVE"]):
            y = 305 + j * 24
            a += tx(145, y, 10, t, W, F, 1, "start") + line(207, y, 323, y, Y, 1)
        a += box(302, 402, 19, 30, Y)
    if i == 3:
        a = path("M161 175V116A69 69 0 0 1 299 116V175", N, "#cab694", 24) + box(
            75, 144, 310, 264, "#f3e3bf", 7
        )
        a += tx(230, 197, 23, "INVENTORY", B, F)
        for j, s in enumerate(["KEY", "HP", "?", "XP", "", "+1", "99", "MP", "!"]):
            x = 175 + j % 3 * 55
            y = 237 + j // 3 * 55
            a += box(x - 24, y - 24, 48, 48, N, 5, B, 3) + tx(x, y + 6, 18, s, B, F)
        a += logo(230, 292, 35, "ink")
    if i == 4:
        a = box(50, 56, 360, 340, "#193d42", 8)
        for x, y, c in [(124, 158, Y), (317, 139, P), (183, 287, M), (346, 281, A)]:
            for r in [50, 61, 73]:
                a += dot(x, y, r, N, c, 1)
            a += dot(x, y, 39, c) + path(
                f"M{x - 28} {y + 10}l19 -25l10 14 8 -11 17 22Z", K
            )
        a += path("M124 158Q181 81 317 139Q272 231 346 281Q254 260 183 287", N, W, 3)
        a += (
            dot(230, 225, 47, K)
            + logo(230, 225, 61, "paper")
            + tx(228, 384, 12, "THE REST ISLANDS", W, F)
        )
    if i == 5:
        a = box(133, 35, 194, 385, "#36374a", 35, K, 7) + box(146, 48, 90, 90, K, 22)
        for x, y in [(171, 73), (211, 93), (171, 114)]:
            a += dot(x, y, 16, "#3b3d56") + dot(x, y, 11, K)
        a += tx(230, 175, 15, "GOING UP?", W, F)
        for j in range(6):
            x = 196 + j % 2 * 68
            y = 216 + j // 2 * 65
            a += dot(x, y, 28, Y if j == 5 else "#222334", W, 1)
            if j != 5:
                a += tx(x, y + 8, 22, 1 + j, W, F)
        a += logo(264, 346, 35, "ink")
    if i == 6:
        a = box(33, 94, 394, 271, "#ffb853", 5)
        for j in range(66):
            x = 55 + j % 11 * 35
            y = 121 + j // 11 * 43
            a += dot(
                x, y, 15, [W, P, M, "#ef5945"][int(abs(sin(j * 2.7) * 140)) % 4], K, 1
            )
            if j == 38:
                a += logo(x, y, 21, "ink")
            else:
                a += (
                    dot(x - 5, y - 3, 2, K)
                    + dot(x + 5, y - 3, 2, K)
                    + path(f"M{x - 6} {y + 4}q6 {(-1) ** j * 5} 12 0", N, K, 2)
                )
        for j in range(1, 9):
            a += path(
                f"M{33 + j * 44} 94" + ("v11q18 -8 12 6q0 7 -12 5v23" * 6),
                N,
                "#704f39",
                0.8,
            )
        for j in range(1, 6):
            a += path(
                f"M33 {94 + j * 45}" + ("h13q-4 14 5 11q8 0 6 -11h19" * 9),
                N,
                "#704f39",
                0.8,
            )
    if i == 7:
        a = ""
        for j, (c, t) in enumerate([(B, "PING"), ("#bd3e29", "PONG")]):
            a += g(
                f"translate({19 + j * 211} 47)",
                path(
                    "M93 0H204V259Q204 305 152 329L71 363C17 380 -16 313 27 282L93 241Z",
                    c,
                )
                + box(93, 20, 111, 12, W)
                + box(93, 39, 111, 6, W)
                + tx(148, 185, 24, t, W, F)
                + dot(148, 224, 10, Y),
            )
        a += logo(167, 150, 56, "paper") + rays(378, 150, 29, 12, W, 4, 12)
    if i == 8:
        a = (
            box(166, 28, 128, 406, B, 4)
            + dot(230, 52, 10, W)
            + tx(230, 99, 19, "PAUSE", W, F)
        )
        for j in range(10):
            a += box(193, 129 + j * 17, 74, 11, Y if j < 6 else "#193677")
        a += logo(230, 350, 68, "paper") + tx(230, 412, 11, "RESUME", W, F)
    if i == 9:
        a = g(
            "rotate(-10 230 230)",
            box(88, 113, 284, 203, Y, 86, W, 16)
            + box(197, 251, 68, 85, Y, 0)
            + path("M197 309L197 372L275 307", Y, W, 15)
            + tx(230, 173, 29, "MIC CHECK", K, F)
            + logo(230, 235, 77, "ink"),
        )
    return a


if __name__ == "__main__":
    for i in range(10):
        Path("drawings/" + code(20 + i) + ".svg").write_text(svg(product(i), 460, 460))
