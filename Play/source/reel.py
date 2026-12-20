"""Build the silent cut and contact sheet from numbered PNG sequences."""

import sys, subprocess
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from functools import lru_cache

folder = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(exist_ok=True, parents=True)
shows = [
    (
        "Room for one?",
        "GROUPS   /   EVENTS",
        "Pull up a chair.",
        "BLENDER",
        "Open lobby",
        "Full table",
        46,
    ),
    (
        "Side B",
        "MUSIC   /   COVER ART",
        "Two listeners. One source.",
        "BLENDER",
        "Plug in",
        "Listen together",
        81,
    ),
    (
        "Friday night stub",
        "EVENTS   /   INVITATIONS",
        "One ticket for game night.",
        "SVG + CSS",
        "Print",
        "Tear",
        83,
    ),
    (
        "Pocket change",
        "DEALS   /   FREE GAMES",
        "A free play lands in the tray.",
        "BLENDER",
        "Release",
        "Collect",
        72,
    ),
    (
        "Worn in",
        "PROFILE   /   LEVELS",
        "Earn a stripe on each grip.",
        "BLENDER",
        "New controller",
        "Three levels",
        88,
    ),
    (
        "Ignition",
        "LOGO 1   /   MOTION",
        "A power switch reveals T, W, O.",
        "SVG + CSS",
        "Power",
        "Logo 1",
        9,
    ),
    (
        "Current",
        "LOGO 1   /   MOTION",
        "Light travels through the mark.",
        "SVG + CSS",
        "Pulse",
        "Logo 1",
        32,
    ),
    (
        "Assembly",
        "LOGO 1   /   MOTION",
        "Five pieces click into place.",
        "SVG + CSS",
        "Separate",
        "Logo 1",
        35,
    ),
]
paper = "#fff6e8"
muted = "#bcb4c9"
orange = "#ff9c36"
ink = "#15111e"


@lru_cache(None)
def font(size, bold=False, mono=False):
    return ImageFont.truetype(
        "DejaVuSans" + ("Mono" if mono else "") + ("-Bold" if bold else "") + ".ttf",
        size,
    )


def write(im, x, y, s, size, col=paper, b=False, m=False):
    ImageDraw.Draw(im).text((x, y), s, font=font(size, b, m), fill=col, anchor="lt")


def pic(i, f):
    if i == 0:
        f = min(80, f)
    if i == 3:
        f = 1 if f < 17 else min(f, 69)
    if i == 4:
        f = min(f, 81)
    with Image.open(folder / f"{chr(65 + i)}{f:03}.png") as p:
        return p.convert("RGB")


def bar(im, x, y, width):
    dr = ImageDraw.Draw(im)
    for k, color in enumerate(["#5701ae", "#ff0e52", orange]):
        dr.rectangle((x + width * k, y, x + width * (k + 1), y + 5), fill=color)


def encode(name, size, seq):
    proc = subprocess.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            size,
            "-r",
            "24",
            "-i",
            "-",
            "-an",
            "-vcodec",
            "libx264",
            "-threads",
            "6",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(out / name),
        ],
        stdin=subprocess.PIPE,
    )
    for im in seq:
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    assert proc.wait() == 0


def reel():
    for i, (name, usage, desc, tool, start, end, poster) in enumerate(shows):
        base = Image.new("RGB", (1280, 720), ink)
        x = 768
        bar(base, x, 59, 20)
        write(base, x, 88, "TOGETHER WE OWN    /    PLAY", 16, muted, True, True)
        write(base, x, 245, usage, 17, orange, True, True)
        write(base, x, 294, name, 48 if len(name) < 15 else 43, paper, True)
        write(base, x, 376, desc, 24, muted)
        write(base, x, 446, tool, 17, paper, True, True)
        write(
            base, x, 620, f"{chr(i + 65)}    /    0{i + 1} OF 08", 17, muted, True, True
        )
        for f in range(1, 97):
            im = base.copy()
            im.paste(pic(i, f))
            dr = ImageDraw.Draw(im)
            dr.rectangle((x, 660, x + 456, 663), fill="#393144")
            dr.rectangle((x, 660, x + 456 * f / 96, 663), fill=orange)
            yield im


def compare():
    for f in range(1, 97):
        im = Image.new("RGB", (1440, 480), ink)
        for i in range(3):
            p = pic(i + 5, f).resize((480, 480), Image.Resampling.LANCZOS)
            im.paste(p, (i * 480, 0))
            write(
                im,
                i * 480 + 35,
                28,
                chr(70 + i) + "   /   " + shows[5 + i][0].upper(),
                18,
                orange,
                True,
                True,
            )
            if i:
                ImageDraw.Draw(im).line((i * 480, 20, i * 480, 460), fill="#443550")
        yield im


grid = Image.new("RGB", (1600, 1120), ink)
bar(grid, 44, 52, 22)
write(grid, 44, 80, "TWO   /   Play", 43, paper, True)
write(grid, 1100, 91, "MOTION STUDIES     01 – 08", 23, muted, True, True)
for i, (name, *_, f) in enumerate(shows):
    x = 44 + (i % 4) * 384
    y = 167 + (i // 4) * 466
    grid.paste(pic(i, f).resize((360, 360), Image.Resampling.LANCZOS), (x, y))
    write(grid, x, y + 383, chr(65 + i), 24, orange, True, True)
    write(grid, x + 38, y + 382, name, 25, paper, True)
grid.save(out / "Play.jpg", quality=95, subsampling=0)
encode("Logos.mp4", "1440x480", compare())
encode("Play.mp4", "1280x720", reel())
