"""Private placement previews. Composite the exported PNGs onto illustrated blanks."""

from press import *
import art, cv2, numpy as np
from PIL import ImageFilter, ImageChops, ImageDraw

cv2.setNumThreads(1)
base = Path("proof/mock")
base.mkdir(exist_ok=True)
m = 3
n = 460 * m


def render(a):
    return Image.open(
        io.BytesIO(
            cairosvg.svg2png(
                bytestring=svg(a, 460, 460).encode(), output_width=n, output_height=n
            )
        )
    ).convert("RGBA")


def sample(i):
    name = code(i)
    design = Image.open(out / (name + ".png")).convert("RGBA")
    im = Image.new("RGBA", (n, n))

    def put(a):
        im.alpha_composite(render(a))

    def pic(x, y, w, h, r=0, source=None):
        obj = (source if source != None else design).resize(
            (int(w * m), int(h * m)), Image.Resampling.LANCZOS
        )
        if r:
            mask = Image.new("L", obj.size)
            ImageDraw.Draw(mask).rounded_rectangle(
                (0, 0, obj.width - 1, obj.height - 1), m * r, fill=255
            )
            obj.putalpha(mask)
        im.alpha_composite(obj, (int(x * m), int(y * m)))

    if i < 20:
        save = art.draw
        art.draw = lambda _: ""
        put(garment(i))
        art.draw = save
        stitch = path(
            "M115 175L107 406H352L345 175M23 157L86 202M373 202L437 157"
            if i < 10
            else "M126 102L115 406H345L335 102M16 354L63 367M397 367L444 354",
            N,
            "#ffffff",
            1,
        )
        put('<g opacity=".22" stroke-dasharray="2 2">' + stitch + "</g>")
        pic(139, 118 if i >= 10 else 78, 182, 242)
    elif i == 20:
        pic(12, 120, 436, 218, 10)
        put(
            '<g opacity=".4" stroke-dasharray="1 2">'
            + box(15, 123, 430, 212, N, 8, W, 1)
            + "</g>"
        )
    elif i == 21:
        put(
            box(235, 141, 175, 169, N, 58, K, 32)
            + box(57, 78, 277, 309, K, 27)
            + line(69, 84, 321, 84, "#545162", 4)
        )
        # Orthographic cylindrical projection of one side of the wrap
        yy, xx = np.mgrid[0:800, 0:830].astype("float32")
        x = (xx - 415) / 415
        img = cv2.remap(
            np.array(design),
            design.width * (0.255 + np.arcsin(x) * 0.185),
            yy * design.height / 800,
            cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REPLICATE,
        )
        img[:, :, :3] = np.clip(
            img[:, :, :3] * (1 - 0.36 * x**2)[:, :, None]
            + (27 * np.exp(-(((x + 0.73) / 0.095) ** 2)))[:, :, None],
            0,
            255,
        )
        im.alpha_composite(Image.fromarray(img), (171, 286))
    elif i == 22:
        put(box(90, 49, 288, 380, W, 11, K, 2))
        pic(82, 40, 279, 382, 10)
        put(
            '<g opacity=".25">'
            + line(98, 43, 98, 419, K, 5)
            + line(101, 43, 101, 419, W, 1)
            + "</g>"
        )
    elif i == 23:
        put(
            path("M167 163V104A63 63 0 0 1 293 104V163", N, "#d9bc97", 22)
            + box(72, 144, 316, 280, "#f3e3bf", 7)
            + line(73, 161, 386, 161, "#c7ab8e", 2)
        )
        pic(110, 165, 240, 240)
    elif i == 24:
        pic(21, 51, 418, 348, 8)
        put(box(25, 55, 410, 340, N, 6, "#265b56", 2))
    elif i == 25:
        pic(132, 34, 196, 392, 30)
        put(
            box(146, 49, 90, 90, K, 22)
            + "".join(
                dot(x, y, 16, "#3b3d56")
                + dot(x, y, 11, K)
                + dot(x - 4, y - 4, 2, "#696099")
                for x, y in [(171, 73), (211, 93), (171, 114)]
            )
        )
    elif i == 26:
        pic(20, 80, 420, 300, 4)
        a = ""
        for j in range(1, 10):
            a += path(
                f"M{20 + j * 42} 80" + ("v15q18 -8 12 6q0 7 -12 5v24" * 6), N, K, 0.6
            )
        for j in range(1, 6):
            a += path(
                f"M20 {80 + j * 50}" + ("h15q-4 14 5 11q8 0 6 -11h16" * 10), N, K, 0.6
            )
        put('<g opacity=".38">' + a + "</g>")
    elif i == 27:
        for x in [9, 221]:
            put(
                g(
                    f"translate({x} 39)",
                    path(
                        "M93 0H204V259Q204 305 152 329L71 363C17 380 -16 313 27 282L93 241Z",
                        "#bd3e29",
                    )
                    + path("M55 260Q99 291 81 359L67 365C18 381 -15 315 27 282Z", B),
                )
            )
            pic(x + 93, 39, 111, 250)
    elif i == 28:
        pic(165, 35, 130, 390, 5)
        put(
            dot(230, 52, 9, "#e6dcd0", Y, 2)
            + path("M230 52Q178 0 131 103T51 224", N, Y, 4)
        )
    else:
        pic(48, 48, 364, 364)
        im = im.rotate(-7, resample=Image.Resampling.BICUBIC)
    # Low relief, weave and a soft contact shadow
    rng = np.random.default_rng(i)
    yy, xx = np.mgrid[0:n, 0:n].astype("float32") / m
    cloth = i < 20 or i in (23, 24, 27)
    if cloth:
        u = xx - 230
        wave = np.sin(xx * 0.075 + yy * 0.013) + 0.4 * np.sin(
            xx * 0.19 - yy * 0.045 + np.cos(0.047 * xx)
        )
        fold = np.exp(-(((abs(u) - 108) / 29) ** 2))
        arr = cv2.remap(
            np.array(im),
            m * (xx + wave * 1.35),
            m * (yy + 1.6 * wave + 0.8 * np.sin(xx * 0.11)),
            cv2.INTER_LINEAR,
        )
        light = wave * (0.052 + 0.11 * fold) + 0.09 * np.cos(
            yy * 0.026 + u * 0.013
        ) * np.sin(0.02 * xx)
        weave = rng.normal(size=xx.shape) * 4 + 2.7 * np.sin((xx + yy) * 7)
        arr[:, :, :3] = np.clip(
            arr[:, :, :3] * (1 + light[:, :, None])
            + (weave + np.maximum(0, light) * 21)[:, :, None],
            0,
            255,
        )
        im = Image.fromarray(arr)
    if i < 20:
        small = im.resize((n - 135, n - 135), Image.Resampling.LANCZOS)
        im = Image.new("RGBA", (n, n))
        im.alpha_composite(small, (67, 67))
    im = im.rotate([-4, 3, -2, 4, 0][i % 5], resample=Image.Resampling.BICUBIC)
    bg = Image.new(
        "RGB", (n, n), ["#dfd8cc", "#e8dcca", "#ddd8cf", "#c7c2bd", "#d5d9d4"][i % 5]
    )
    for off, blur, p in [(19, 25, 0.26), (5, 7, 0.36)]:
        mask = (
            ImageChops.offset(im.getchannel("A"), 4, off)
            .filter(ImageFilter.GaussianBlur(blur))
            .point(lambda a: a * p)
        )
        bg.paste("#241d29", (0, 0, n, n), mask)
    bg.paste(im, (0, 0), im)
    bg.save(base / (name + ".jpg"), quality=92, subsampling=0)
    print(name, flush=True)


if __name__ == "__main__":
    for i in range(30):
        if len(sys.argv) == 1 or code(i) in sys.argv:
            sample(i)
