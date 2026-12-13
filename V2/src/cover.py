from reel import still, font
from PIL import Image, ImageOps, ImageDraw

out = Image.new("RGB", (1800, 1270), "#f6efe0")
pen = ImageDraw.Draw(out)
pen.text(
    (48, 69), "Save me a seat.", fill="#141821", font=font(70, "serif"), anchor="lm"
)
pen.text(
    (1750, 80),
    "TOGETHER WE OWN    /    VOL. 02",
    fill="#141821",
    font=font(27, "mono"),
    anchor="rm",
)


def put(im, x, y, w, h):
    out.paste(ImageOps.fit(im, (w, h), method=Image.Resampling.LANCZOS), (x, y))


put(still(14), 48, 145, 974, 548)
put(still(19), 1036, 145, 716, 267)
put(still(17), 1036, 426, 716, 267)
for i, path in enumerate(["mock/T02.jpg", "both.png", "mock/H05.jpg", "mock/P02.jpg"]):
    put(Image.open("proof/" + path), 48 + 430 * i, 709, 414, 414)
    pen.text(
        (48 + 430 * i, 1173),
        [
            "T02   Night shift",
            "3D16   Both hands",
            "H05   Still up?",
            "P02   Mana refill",
        ][i],
        fill="#141821",
        font=font(23, "mono"),
        anchor="lm",
    )
out.save("proof/Preview.jpg", quality=93)
