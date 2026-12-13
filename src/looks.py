"""Screen-space light, atmosphere and stereo finishing over the 3D Cycles plates."""

from finish import (
    cv,
    np,
    field as F,
    blur,
    noise,
    grain,
    cloud,
    stars,
    gauss as G,
    line as L,
    ease as E,
    amber,
    pink,
    violet,
    W,
    H,
    X,
    Y,
    R,
    A,
    sin,
    cos,
    pi,
    exp,
    sys,
    subprocess,
    ThreadPoolExecutor,
)
from pathlib import Path
from functools import lru_cache

names = "Foundry Overclock Singularity Resonance Frostbite Assembly Afterimage Deepwater Voxel Eclipse".split()


def c(r, g, b):
    return np.array([b, g, r], "f")


def palette(u, color):
    return F(u) * color


def xy(x, y):
    return round(x) + 640, round(y) + 360


def plate(n, f):
    a = cv.imread(f".cache/{n}/{min(f, 141):04}.png", -1)
    return a[:, :, :3].astype("f"), a[:, :, 3].astype("f") / 255


def poly(im, x, y, col, w=1):
    pts = np.stack([x + 640, y + 360], axis=-1).round().astype(np.int32)
    cv.polylines(im, [pts], False, col.tolist(), w, cv.LINE_AA)


def beam(img, x, y, x1, y1, color, w=1):
    cv.line(img, xy(x, y), xy(x1, y1), color.tolist(), w, cv.LINE_AA)


def bloom(buf, gain=1):
    return buf + gain * (blur(buf, 6) + blur(buf, 26) * 1.6)


def lights(f):
    return max(exp(-(((f - i) / 4) ** 2)) for i in [31, 57, 70, 87, 105])


def fade(f, a, b):
    return E((f - a) / (b - a))


def drifting(f, speed, turn=0):
    return np.roll(cloud, (-int(f * speed), int(f * turn)), (0, 1))


@lru_cache(None)
def mold():
    rgb, a = plate("Foundry", 61)
    return a, cv.dilate(a, np.ones((13, 13), "uint8")) - a


def foundry(f, rgb, a):
    u = drifting(f, 4.7)
    m, edge = mold()
    heat = fade(f, 13, 35) * fade(f, 82, 52)
    y = 278 - 608 * fade(f, 35, 59)
    line = Y - y + u * 5 + 5 * np.sin(X * 0.04 + f * 0.42)
    bg = palette(6 + G(R, 390) * (19 + u * 3) + G(Y - 360, 86) * 45, c(1, 0.39, 0.2))
    pour = fade(f, 19, 30) * fade(f, 58, 50)
    melt = (
        G(X - 6 * np.sin(Y / 83 + f * 0.4), 13 + 7 * np.sin(Y * 0.012 - f * 0.23))
        * np.clip(1 - line * 0.006, 0, 1)
        * pour
    )
    bg += palette(
        m * 0.31 * heat + edge * heat * 0.6 + G(R - 266, 4) * 0.1 * heat, amber
    )
    metal = palette(np.clip(0.72 + u * 0.14, 0, 1), c(255, 73, 4)) + palette(
        np.clip(u * 0.65 + 0.12, 0, 1), c(198, 180, 69)
    )
    liquid = heat * m * np.clip(0.5 + line / 8, 0, 1)
    bg = bg * (1 - F(liquid)) + metal * F(liquid)
    fg = rgb * (1 - 0.89 * heat) + metal * 0.89 * heat
    flow = palette(melt * 2.7 + G(line, 7) * m * heat * 1.6, c(255, 157, 49))
    for x0, y0, z, j, _ in stars[:420]:
        t = (y0 + 0.005 * f * (0.4 + z)) % 1
        x = (x0 - 0.5) * 1400 + 46 * sin(t * 5 + j * 8)
        y1 = 412 - 860 * t
        beam(
            flow,
            x,
            y1,
            x + 1,
            y1 + 12 * z * z,
            amber * (0.12 + heat) * sin(pi * t) * (0.2 + j * 2),
            1 + int(z > 0.9),
        )
    return bg, fg, a, bloom(flow, 0.78)


def board(f, rgb, a):
    green = c(54, 255, 199)
    bg = palette(7 + G(R, 490) * 19 + grain, c(0.25, 0.76, 0.76))
    buf = np.zeros_like(bg)
    for i, (p, q, r, s, v) in enumerate(stars[:48]):
        side = 1 if i % 2 else -1
        y = (i // 2 - 11.5) * 29
        end = side * (232 + 72 * q)
        h = y * 0.55
        bend = side * (333 + p * 144)
        path = np.array(
            [[side * 670, y], [bend + side * abs(h - y), y], [bend, h], [end, h]], "f"
        )
        if abs(y) < 65:
            path[:, 1] *= 1.6
        length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        t = (f * 0.021 + r) % 1.3
        poly(bg, *path.T, green * 0.16, 2)
        cv.circle(bg, xy(*path[-1]), 5, (green * 0.46).tolist(), 1)
        tail = np.clip(np.linspace(t - 0.24, t, 10), 0, 1) * length[-1]
        pos = np.stack([np.interp(tail, length, z) for z in path.T], axis=-1)
        for j in range(9):
            beam(
                buf,
                *pos[j],
                *pos[j + 1],
                (pink if i % 7 == 0 else green) * (0.07 + 0.14 * j),
                2,
            )
        cv.circle(buf, xy(*pos[-1]), 3, (green * 1.5).tolist(), -1)
    for x in (-1, 1):
        for y in (-1, 1):
            for j in range(11):
                beam(
                    bg,
                    x * (118 + j * 12),
                    y * 235,
                    x * (118 + j * 12),
                    y * 256,
                    green * 0.24,
                    4,
                )
            poly(
                bg,
                np.array([0, 202, 234, 234]) * x,
                np.array([234, 234, 202, 0]) * y,
                green * 0.46,
                2,
            )
    bg += palette(
        G(np.remainder(X + 14, 32) - 16, 0.7) + G(np.remainder(Y + 14, 32) - 16, 0.7),
        green * 0.039,
    )
    scan = G(Y - ((f * 14) % 540 - 270), 4)
    return (
        bg + bloom(buf),
        rgb + palette(scan, green * 0.84),
        a,
        palette(scan * G(X, 251), green * 0.19),
    )


def lens(f, rgb, a):
    t = fade(f, 8, 43) * fade(f, 83, 48)
    hole = 46 + 75 * t
    u = A + f * 0.028 - 3 * np.log(R + 12)
    ring = R - hole
    bg = palette(7 + G(R, 352) * (22 + cloud * 4), c(0.76, 0.52, 1.3))
    disk = (G(Y + 0.15 * X, 14 + R * 0.013) + G(Y + 0.15 * X, 57) * 0.34) * (
        1 + 0.27 * np.sin(u * 11 + R * 0.22) + cloud * 0.1
    )
    corona = G(ring, 32) * (0.88 + 0.21 * np.sin(u * 12)) + L(ring - 4, 2) * 2.1
    bg += palette((disk + corona) * (0.46 + 0.44 * t), c(195, 147, 255)) + palette(
        G(ring, 3), c(245, 224, 255)
    )
    bg *= F(np.clip(ring * 0.1, 0, 1))
    for p, q, r, s, j in stars[:950]:
        rad = hole + q * q * 655
        b = p * 6.28 + 0.006 * f + 900 * t / (rad + 1)
        x = rad * cos(b)
        y = rad * sin(b)
        beam(
            bg,
            x,
            y,
            x - y * 0.034 * t,
            y + x * 0.034 * t,
            c(193, 162, 249) * (0.06 + r**4 * 0.65),
        )
    burst = exp(-(((f - 51) / 3.6) ** 2))
    return bg, rgb, a, palette((G(R, 209) + G(Y, 6)) * burst, c(224, 190, 255))


def wave(f, rgb, a):
    x = np.arange(-640, 640, dtype="f")
    t = lights(f)
    buf = np.zeros_like(rgb)
    bg = palette(G(R, 460) * (21 + 2 * cloud) + 6, c(0.66, 0.38, 1.25))
    for i in range(47):
        d = i / 46
        freq = 0.012 + 0.005 * sin(f * 0.024)
        y = (98 + t * 70) * np.sin(x * freq - f * 0.19 + d * 4) * np.cos(
            0.004 * x + 3 * d + f * 0.08
        ) + 90 * (d - 0.5)
        y += 35 * np.sin(x * 0.022 + d * 5 + f * 0.07)
        col = (d * pink + (1 - d) * c(59, 175, 255)) * (
            0.21 + 0.53 * abs(2 * d - 1) ** 5
        )
        poly(buf, x, y, col)
    for i in range(70):
        x = 18 * i - 630
        h = (1 + sin(0.034 * x + f * 0.5)) * 19 + 5
        beam(
            bg,
            x,
            262 - h,
            x,
            262 + h,
            c(75, 68, 124) * (0.3 + 0.23 * cos(i + f * 0.2)),
            3,
        )
    bg += bloom(buf, 0.69)
    for pulse in (17, 31, 48, 70, 87, 105):
        if 0 < f - pulse < 30:
            bg += palette(
                L(R - (f - pulse) * 23, 1.8) * (1 - (f - pulse) / 30), c(168, 108, 253)
            )
    return bg, rgb, a, 0


def frost(f, rgb, a):
    u = drifting(f, 0.4)
    ice = c(120, 214, 254)
    bg = palette(0.044 + G(R, 390) * (0.38 + u * 0.049) + grain * 0.006, ice)
    veil = np.zeros_like(rgb)
    for i, (p, q, r, s, v) in enumerate(stars[:570]):
        x = 1400 * p - 700 + sin(f * 0.017 + v * 6) * 35
        y = (q * 800 + f * (0.67 + s * 3.1)) % 800 - 400
        cv.circle(veil, xy(x, y), 1 + int(r**6 * 4), [s * 155] * 3, -1)
    for i, (p, q, r, s, v) in enumerate(stars[:68]):
        t = p * 2 * pi
        rad = 145 + v * 140
        l = (160 + q * 480) * fade(f, 6, 37)
        for d in range(6):
            t += 0.28 * sin(23 * d + i)
            x = cos(t) * rad
            y = sin(t) * rad
            rad += l / 6
            beam(
                veil,
                x,
                y,
                x + cos(t) * l / 6,
                y + sin(t) * l / 6,
                ice * (0.035 + 0.21 * r),
            )
    freeze = fade(f, 9, 38) * fade(f, 62, 43)
    rgb = rgb * (1 - 0.83 * freeze) + palette((0.82 + cloud * 0.17) * freeze, ice)
    return (
        bg + veil,
        rgb,
        a,
        palette(G(R, 340) * exp(-(((f - 43) / 4) ** 2)), ice * 0.8),
    )


def press(f, rgb, a):
    bg = palette(32 + G(R, 460) * 39 + grain * 3 + cloud * 1.5, c(0.94, 1, 1.12))
    for axis in (X, Y):
        d = np.remainder(axis + 120, 240) - 120
        bg += F(7 * L(d + 3, 1.4) - 28 * L(d, 2) + 2 * np.sin(axis * 1.77))
    for x in range(-600, 680, 240):
        for y in range(-360, 380, 240):
            cv.circle(bg, xy(x, y), 7, (20, 20, 20), -1)
            cv.circle(bg, xy(x, y), 4, (47, 43, 41), 1)
    for r in (268, 277, 328):
        bg += palette(L(R - r, 2), c(-25, -22, -19))
    bg += palette((np.sin(A * 69 + R * 0.4) > 0.1) * G(R - 302, 13), amber * 0.52)
    flare = np.zeros_like(rgb)
    for j in range(5):
        k = [-pi / 2, pi, 0, pi / 2, pi / 2][j]
        t = (f - 41 - j * 3) / 11
        if 0 < t < 1:
            for p, q, r, s, v in stars[j * 80 : j * 80 + 80]:
                x = cos(k) * 239 + (p - 0.5) * t * 536
                y = sin(k) * 239 + (q - 0.5) * t * 536 + t * t * 97
                beam(
                    flare,
                    x,
                    y,
                    x - (p - 0.5) * 42,
                    y - (q - 0.5) * 42,
                    amber * (1 - t) * 2.8,
                    1 + int(s > 0.78),
                )
    return bg * (1 - F(blur(a, 13)) * 0.7), rgb, a, bloom(flare)


def streak(f, rgb, a):
    bg = palette(8 + G(R, 441) * 17, c(1, 0.4, 1.36))
    buf = np.zeros_like(rgb)
    for j in range(1, 13, 2):
        if f <= j * 1.3:
            continue
        old, m = plate("Afterimage", f - j)
        buf += F(m) * old * (0.39 * (1 - j / 14))
    for i, (p, q, r, s, v) in enumerate(stars[:103]):
        phase = (p + f * (0.012 + v * 0.025)) % 1
        x = (phase - 0.5) * 2050
        y = 770 * (q - 0.5) + 0.22 * x * sin(0.088 * f + s)
        dx = -460 * r
        beam(
            buf,
            x,
            y,
            x + dx,
            y + dx * 0.22 * sin(0.088 * f + s),
            (pink if i % 2 else violet * 1.6) * s**4,
            1 + int(r > 0.8),
        )
    for j in range(7):
        x = np.arange(-690, 690, 2, dtype="f")
        y = (
            sin(0.134 * f + j * 0.19) * x * 0.45
            + np.sin(0.006 * x + f * 0.08 + j * 0.05) * 154
        )
        poly(buf, x, y, amber * 0.66 if j == 0 else pink * 0.4, 2 if j == 0 else 1)
    return bg + bloom(buf, 0.63), rgb, a, 0


def ocean(f, rgb, a):
    # Surface caustics in receding perspective.
    depth = Y + 620
    u = X / depth * 9
    v = 3500 / depth
    caustic = np.sin(5 * u + 0.042 * f + np.sin(v * 4 + f * 0.07)) + np.sin(
        v * 6 + np.sin(u * 4 - 0.031 * f)
    )
    surface = G(Y + 372, 115) * (0.3 + 0.59 * G(caustic, 0.19) + 0.14 * np.sin(caustic))
    rays = (
        np.maximum(
            0,
            np.cos(6 * u + 0.03 * f + np.sin(2 * u + 0.03 * f))
            + np.sin(u * 3 + f * 0.02),
        )
        ** 3
    )
    cyan = c(64, 211, 255)
    bg = palette(
        surface
        + (0.61 + 0.056 * rays) * G(Y + 381, 478) * (0.61 + cloud * 0.06)
        + 0.038,
        cyan,
    )
    bg += palette(G(R, 415) * 0.23, c(2, 120, 143))
    for i, (p, q, r, s, vv) in enumerate(stars[:420]):
        y = 400 - ((q * 800 + f * (1 + 5 * s)) % 800)
        x = 1340 * (p - 0.5) + 18 * sin(y * 0.021 + p * 4)
        size = round(1 + r**8 * 14)
        if size < 3:
            cv.circle(bg, xy(x, y), 1, (cyan * (0.28 + vv * 0.4)).tolist(), -1)
        else:
            cv.circle(bg, xy(x, y), size, (cyan * 0.52).tolist(), 1, cv.LINE_AA)
            cv.ellipse(
                bg,
                xy(x, y),
                (size - 2, size - 2),
                0,
                211,
                277,
                (cyan * 1.22).tolist(),
                1,
                cv.LINE_AA,
            )
            cv.ellipse(
                bg,
                xy(x, y),
                (size - 1, size - 1),
                0,
                40,
                120,
                (cyan * 0.88).tolist(),
                1,
                cv.LINE_AA,
            )
    return bg, rgb + palette(rays * G(Y + 200, 258) * 0.031, cyan), a, 0


def pixels(f, rgb, a):
    bg = palette(12 + G(R, 416) * 29, c(0.84, 0.72, 1.1))
    for axis in (X, Y):
        bg += palette(L(np.remainder(axis + 11, 22) - 11, 0.46), c(17, 9, 24))
    for p, q, r, s, v in stars[:232]:
        x = round((p - 0.5) * 60) * 22
        y = round((q - 0.5) * 36) * 22
        cv.rectangle(
            bg,
            xy(x + 2, y + 2),
            xy(x + 20, y + 20),
            (
                (violet if s < 0.5 else pink)
                * (0.07 + 0.35 * max(0, sin(f * 0.062 + v * 8)) ** 8)
            ).tolist(),
            -1,
        )
    return bg, rgb, a, 0


def eclipse(f, rgb, a):
    t = fade(f, 7, 38) * fade(f, 89, 51)
    x = -405 + f * 10.1
    sun = 236
    r = cv.magnitude(X - x * 0.32, Y) - sun
    occult = R - sun
    col = c(255, 195, 121)
    corona = (
        L(r, 3) * 2.6
        + G(r, 51) * 0.65
        + G(r, 180) * 0.31
        + G(r, 76) * (0.16 + 0.075 * cloud) * np.sin(A * 34 + cloud * 4 + f * 0.04)
    )
    bg = palette(0.06 + corona, col)
    bg += palette(G(r, 29) * 0.44, pink)
    bg *= F(0.048 + 0.952 * np.clip(occult * 0.58 + 0.5, 0, 1))
    bg += palette(L(occult, 2) * 0.79, col)
    beamlight = G(X - x, 79)
    sparkle = G(Y + 230, 2.4) * G(X - x * 0.34, 410) + G(
        cv.magnitude(X - x * 0.34, Y + 230), 26
    )
    return (
        bg,
        rgb * F(0.08 + 0.92 * (1 - t) + 0.32 * beamlight),
        a,
        palette(sparkle * t, col),
    )


effects = [foundry, board, lens, wave, frost, press, streak, ocean, pixels, eclipse]
fx = {2: (1, 72), 4: (3, 80), 5: (1, 67), 8: (13, 62)}


def composite(job):
    k, f = job
    name = names[k]
    rgb, a = plate(name, f)
    flat = rgb * F(a) + 12 * (1 - F(a))
    if f >= 141:
        return flat.astype("uint8")
    bg, rgb, a, flare = effects[k](f, rgb, a)
    if k in fx and fx[k][0] <= f <= fx[k][1]:
        layer, b = plate(name + "FX", f)
        bg = bg * (1 - F(b)) + layer * F(b)
        if k == 8:
            a = a * (1 - 0.98 * fade(f, 23, 35) * fade(f, 61, 53))
        if k in (4, 8):
            bg += blur(layer * F(b), 11) * 0.19
    glow = blur(rgb * F(a), 17) * (0.21 + 0.21 * lights(f))
    image = (bg + glow) * (1 - F(a)) + rgb * F(a) + flare + F(grain) * 1.28
    blend = fade(f, 139, 107)
    return np.clip(image * blend + flat * (1 - blend), 0, 255).astype("uint8")


def encode(k):
    name = names[k]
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
        "1280x720",
        "-r",
        "24",
        "-i",
        "-",
        "-i",
        f".cache/{name}.wav",
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "15",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-movflags",
        "+faststart",
        f"motion/{name}.mp4",
    ]
    with (
        ThreadPoolExecutor(4) as pool,
        subprocess.Popen(cmd, stdin=subprocess.PIPE) as ff,
    ):
        for start in range(1, 181, 12):
            for frame in pool.map(
                composite, [(k, f) for f in range(start, start + 12)]
            ):
                ff.stdin.write(frame.tobytes())
    assert ff.returncode == 0
    print("Encoded", name, flush=True)


if __name__ == "__main__":
    if "--test" in sys.argv:
        with ThreadPoolExecutor(6) as pool:
            cols = []
            for k in range(10):
                cols.append(
                    np.hstack(
                        [
                            cv.resize(im, (272, 153), interpolation=cv.INTER_AREA)
                            for im in pool.map(
                                composite, [(k, f) for f in (8, 31, 43, 55, 87)]
                            )
                        ]
                    )
                )
            cv.imwrite(".cache/looks.jpg", np.vstack(cols), [1, 94])
    else:
        for name in sys.argv[1:] or names:
            encode(names.index(name))
