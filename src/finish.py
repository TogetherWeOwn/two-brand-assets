"""Compositing controls. Rendered alpha comes from the actual animated meshes."""

import cv2 as cv, numpy as np, sys, subprocess
from math import sin, cos, pi, exp
from concurrent.futures import ThreadPoolExecutor

cv.setNumThreads(1)
W, H = 1280, 720
cx, cy = W // 2, H // 2
names = ["Relay", "Fold", "Perihelion"]
violet = np.array([174, 1, 87], np.float32)
pink = np.array([82, 14, 255], np.float32)
amber = np.array([54, 156, 255], np.float32)
rng = np.random.default_rng(42)
Y, X = np.mgrid[-cy:cy, -cx:cx].astype("f")
R = cv.magnitude(X, Y)
A = cv.phase(X, Y)


def noise(n):
    return cv.resize(
        rng.standard_normal((n, round(16 * n / 9))).astype("f"),
        (W, H),
        interpolation=cv.INTER_CUBIC,
    )


grain = noise(H)
cloud = sum(
    noise(i) * (0.66**k) for k, i in enumerate([3, 5, 11, 21, 45, 92, 190, 377, 720])
)
stars = rng.random((1950, 5))


def ease(x):
    t = max(0, min(1, x))
    return t * t * (3 - 2 * t)


def gauss(r, d):
    return np.exp(-np.minimum((r / d) ** 2, 30))


def line(r, d):
    return d * d / (r * r + d * d)


def field(v):
    return v[:, :, None]


def blur(im, r):
    n = max(1, int(r / 4))
    return cv.resize(
        cv.GaussianBlur(
            cv.resize(im, (W // n, H // n), interpolation=cv.INTER_AREA), (0, 0), r / n
        ),
        (W, H),
    )


def relay(f):
    a = A - f * 0.013 - 0.65 * ease((f - 25) / 35)
    t = ease((f - 27) / 23)
    r = R - (74 * t + 13 * sin(f * 0.057))
    spec = (0.5 + 0.5 * np.cos(2 * a + 0.73)) ** 6
    base = 4 + 10 * gauss(r, 440) + grain * 1.4
    for rr in (295, 320, 386, 410, 522):
        v = r - rr
        base += (
            gauss(v, 6) * (2 + 13 * spec)
            + line(v + 1, 1) * (4 + 38 * spec)
            - line(v - 3, 2) * 9
        )
    base += (4 + spec * 6) * gauss(r - 352, 21)
    base += line(r - 279, 1.3) * (5 + 10 * spec)
    base += np.maximum(0, (np.cos(a * 144) - 0.87) * 250) * gauss(r - 350, 7)
    base += np.maximum(0, (np.cos(a * 24) - 0.994) * 8000) * gauss(r - 350, 14)
    base += gauss(r - 470, 36) * np.maximum(0, np.cos(120 * a) - 0.81) * 15
    bg = field(base) * np.array([1.13, 1.04, 1], np.float32)
    for rad, col, speed, offset in [
        (317, pink, 1, 0),
        (392, amber, -0.8, 1.5),
        (524, violet, 0.68, 2),
    ]:
        q = (A + speed * (f * 0.03 + t * 2) + offset) % (2 * pi / 3)
        flare = np.exp(-q * 3) * (1 - np.exp(-q * 62))
        glow = line(r - rad, 1.65) + 0.36 * line(r - rad, 8) + 0.11 * line(r - rad, 30)
        bg += field(glow * (flare * 2.7 + 0.05)) * col
        bg += field(gauss(r - rad, 1.2) * flare**2) * 200
    bg += field(gauss(r - 50 - (f - 29) * 20, 17) * ease((f - 28) / 6)) * 0.47 * pink
    return bg


def fold(f, alpha):
    # The paper surface responds to each impact with a travelling ripple.
    r = R + 6 * np.cos(4 * A + f * 0.02)
    v = 242 - X * 0.013 - Y * 0.022 - R * 0.018 + grain * 1.2
    for i in range(7):
        d = r - (250 + 63 * i + 18 * sin(f * 0.055 - i * 0.62))
        v += gauss(d - 8, 20) * (9 - i) - gauss(d + 8, 12) * (14 - i)
    for hit in [29, 52, 70, 87, 105]:
        t = f - hit
        if t >= 0:
            d = r - (t * 16 + 78)
            v += (gauss(d + 9, 13) - gauss(d - 10, 23)) * 21 * exp(-t / 27)
    height = 1 + 0.8 * exp(-(((f - 42) / 12) ** 2))
    for n, r, strength in [(1, 14, 64), (0.32, 4, 43)]:
        shadow = cv.warpAffine(
            alpha,
            np.float32([[1, 0, n * 14 * height], [0, 1, n * 32 * height]]),
            (W, H),
        )
        v -= blur(shadow, r * height) * strength
    return field(v)


def space(f):
    roll = ease((f - 24) / 22)
    burst = ease((f - 46) / 20)
    turn = roll * 2.1 + burst * 0.55 + f * 0.0018
    warp = cv.getRotationMatrix2D(
        (cx, cy), turn * 20, 1.15 - 0.37 * roll + 0.61 * burst
    )
    dust = cv.warpAffine(cloud, warp, (W, H), borderMode=cv.BORDER_REFLECT)
    q = A + turn + 0.005 * R
    strand = gauss(np.sin(q * 2) * R + 40 * dust, 110)
    haze = gauss(R - 250, 290) * np.maximum(0, dust + 1.15) * (0.32 + strand * 0.68)
    bg = (
        field(5 + grain * 0.75)
        + field(0.12 * haze) * violet
        + field(0.045 * haze * strand) * pink
    )
    layer = np.zeros((H, W, 3), np.float32)
    for i, (u, v, z, l, g) in enumerate(stars):
        b = 1 - 0.97 * roll
        rad = (u**0.61 * 790 + 30) * (b + burst * (0.56 + z * 1.35)) + (
            3 + f * 0.36
        ) * z
        theta = v * 2 * pi + turn * (0.82 + z * 0.48) + 0.12 * sin(f * 0.04 + g * 6)
        x = cx + rad * cos(theta)
        y = cy + 0.88 * rad * sin(theta)
        if x < -80 or x > W + 80 or y < -80 or y > H + 80:
            continue
        intensity = (0.2 + 0.8 * l**3) * (0.72 + 0.28 * sin(z * 56 + f * 0.12))
        speed = exp(-(((f - 38) / 6) ** 2))
        trail = exp(-(((f - 55) / 6) ** 2))
        length = (0.002 + 0.16 * speed + 0.19 * trail) * rad
        dx = -length * cos(theta) - speed * length * sin(theta) * 1.6
        dy = -length * sin(theta) + speed * length * cos(theta) * 1.6
        col = (amber if i % 2 else pink) if i % 4 else np.array([220, 222, 250])
        if i % 13 == 0:
            col = violet
        cv.line(
            layer,
            (int(x), int(y)),
            (int(x + dx), int(y + dy)),
            tuple(map(float, col * intensity * (0.63 + z * z))),
            (2 if z > 0.96 else 1),
        )
    bg += layer + blur(layer, 3) * 2 + blur(layer, 13) * 2
    for j in range(5):
        d = (
            R
            - (303 + 28 * j) * (1 - roll + 0.87 * burst)
            - 12 * np.cos(q * 2 + j * 0.6)
        )
        bg += field(line(d, 1.3) * np.maximum(0, np.cos(q * 3 + j * 0.9)) ** 9) * (
            0.47 * violet + 0.19 * amber
        )
    flash = exp(-(((f - 47) / 3.2) ** 2))
    bg += field(
        flash
        * (
            gauss(R, 103) * 3
            + gauss(Y, 3) * gauss(X, 480) * 2
            + gauss(Y, 29) * gauss(X, 510) * 0.56
        )
    ) * (amber + 88)
    bg += (
        field(gauss(R - (f - 47) * 32, 7) * exp(-(((f - 55) / 10) ** 2))) * amber * 0.52
    )
    return bg


def composite(job):
    k, f = job
    plate = cv.imread(f".cache/{names[k]}/{min(141, f):04d}.png", -1)
    alpha = plate[:, :, 3].astype("f") / 255
    rgb = plate[:, :, :3].copy()
    if f < 135:
        rgb = cv.bilateralFilter(rgb, 7, 48, 3)
    rgb = rgb.astype("f")
    a = field(alpha)
    fade = 1 - ease((f - 104) / 37)
    base = 247 if k == 1 else 12
    if fade == 0:
        return (rgb * a + base * (1 - a)).astype("uint8")
    bg = [lambda: relay(f), lambda: fold(f, alpha), lambda: space(f)][k]()
    im = rgb * a + (1 - a) * (base + (bg - base) * fade)
    if k != 1:
        strength = 0.22 if k == 0 else 0.34
        glow = rgb * a
        im += (
            fade * strength * (blur(glow, 12) * 0.55 + blur(glow, 47)) * (1 - a * 0.88)
        )
    return np.clip(im, 0, 255).astype("uint8")


if __name__ == "__main__":
    k = names.index(sys.argv[1])
    if len(sys.argv) > 2:
        for i in map(int, sys.argv[2:]):
            cv.imwrite(f".cache/{names[k]}-{i}.png", composite((k, i)))
    else:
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
            f".cache/{names[k]}.wav",
            "-c:v",
            "libx264",
            "-threads",
            "6",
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
            f"motion/{names[k]}.mp4",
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
