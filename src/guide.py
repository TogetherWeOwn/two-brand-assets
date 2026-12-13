"""Printed product sheets and overview. Source renders in proof/Desk."""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from catalog import IDS, LABELS

specs = [
    (
        "48 × 48 × 4.2",
        "1 KeyTag",
        "The hole is 4.4 mm across. Check the ring before printing a batch. For a second color, switch above 3 mm.",
    ),
    (
        "98 × 98 × 4.6",
        "1 Medallion",
        "Print with the raised face up. For a contrasting face, switch filament above 3 mm.",
    ),
    (
        "176 × 113.4 × 4.6",
        "1 DeskPlate",
        "Keep the wordmark facing up. Inspect the fine bars on the E letters in the slicer preview. Change color above 3.2 mm.",
    ),
    (
        "144 × 112 × 208",
        "1 Foot, 1 Spine, 1 Saddle",
        "Print the 201 mm spine flat. Seat the narrow end in the foot with the icon facing forward. Turn the saddle socket down over the top. Test the joints before loading.",
    ),
    (
        "150 × 106 × 82",
        "1 Plinth, 2 Cradle",
        "Set both cradles into the base with the tall tips at the back. The support centers are 92 mm apart. Check the grip and trigger clearances on your controller.",
    ),
    (
        "94 × 90 × 100.2",
        "1 Dock",
        "The back leans 11° away from you. Run the charging cable through the 22 mm center gap. Check the case depth and connector bend before use.",
    ),
    (
        "110 × 110 × 30",
        "1 Caddy, 4 Coaster",
        "Stack the 96 mm coasters with the recess facing up. Each has 2 mm of radial clearance in the holder. One is shown outside the holder.",
    ),
    (
        "182 × 108 × 77",
        "1 Valet",
        "Print with the open side up. Two rear wells hold pens. The front pocket takes small parts. The raised icon sits in the large tray.",
    ),
    (
        "156 × 156 × 35.8",
        "1 Housing, 1 LightFace",
        "Lay the housing flat. Seat the face on the inside rim. The cable notch is 11 mm wide. Try translucent material below the icon. Lighting hardware and fasteners are separate.",
    ),
    (
        "128 × 72 × 186",
        "1 Podium, 1 Laurel",
        "Print the insert flat with the icon up. Seat the straight end in the podium slot with the logo facing forward. Check the fit before bonding.",
    ),
    (
        "158 × 55 × 15.2",
        "1 Comb",
        "The six open slots have 6 mm entrances and 9 mm round pockets. Feed cables from the front. Thin cables can slide out.",
    ),
    (
        "134 × 94 × 62",
        "1 Case, 1 Cover",
        "The cover prints face down with the rim up. Turn it over and lower the rim inside the case. The gap is 0.35 mm per side. The lid lifts off.",
    ),
    (
        "152 × 63 × 169",
        "1 Pedestal, 1 Orbit",
        "Print the halo flat. Insert its tab into the pedestal with the raised strokes facing forward. The rear ring ties the open curves together.",
    ),
]


def font(n, b=False):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans" + ("-Bold" if b else "") + ".ttf",
        n,
    )


ink = "#101016"
paper = "#F7F7F7"
accent = "#FF9C36"
grey = "#BDBDC9"


def put(d, x, y, s, size=30, col=paper, b=False):
    d.text((x, y), s, font=font(size, b), fill=col, anchor="lt")


def lines(d, x, y, s, w, size, col):
    buf = ""
    for word in s.split():
        if d.textlength(buf + " " + word, font=font(size)) > w:
            put(d, x, y, buf, size, col)
            y += round(size * 1.41)
            buf = ""
        buf = (buf + " " + word).strip()
    put(d, x, y, buf, size, col)
    return y + round(size * 1.41)


def design():
    pages = []
    grid = Image.new("RGB", (2220, 2116), ink)
    d = ImageDraw.Draw(grid)
    logo = Image.open("merch/Icon-night.png").convert("RGBA")
    logo = logo.crop(logo.getbbox())
    logo.thumbnail((260, 260), Image.Resampling.LANCZOS)
    grid.paste(logo, (76, 118), logo)
    put(d, 407, 112, "TWO GAMING LLC     /     OBJECTS     01 – 13", 30, accent, True)
    put(d, 398, 183, "The print collection", 96, paper, True)
    put(d, 407, 323, "Rendered prototypes    •    December 2026", 37, grey)
    for i, (ident, title, (dim, parts, how)) in enumerate(zip(IDS, LABELS, specs)):
        image = Image.open("proof/Desk/" + ident + ".png").convert("RGB")
        x, y = 48 + 534 * ((i + 3) % 4), 48 + 509 * ((i + 3) // 4)
        grid.paste(image.resize((522, 418), Image.Resampling.LANCZOS), (x, y))
        put(d, x + 7, y + 440, f"{i + 1:02}", 27, accent, True)
        put(d, x + 73, y + 439, title, 28, paper, True)
        page = Image.new("RGB", (1800, 1200), ink)
        q = ImageDraw.Draw(page)
        put(q, 65, 56, "TWO GAMING LLC     /     PRINT COLLECTION", 26, grey, True)
        put(q, 1570, 56, f"{i + 1:02}   /   13", 27, accent, True)
        page.paste(image.resize((1000, 800), Image.Resampling.LANCZOS), (65, 168))
        left = 1125
        sz = 50
        while q.textlength(title, font=font(sz, True)) > 625:
            sz -= 1
        put(q, left, 179, title, sz, paper, True)
        put(q, left, 295, "ASSEMBLED SIZE   /   MM", 23, accent, True)
        put(q, left, 344, dim, 37)
        put(q, left, 451, "PRINT LIST", 23, accent, True)
        lines(q, left, 502, parts, 610, 31, paper)
        put(q, left, 619, "ASSEMBLY & FIT", 23, accent, True)
        last = lines(q, left, 671, how, 609, 30, paper)
        assert last < 1010, (ident, last)
        q.line((65, 1030, 1734, 1030), fill="#45454D", width=2)
        put(q, 65, 1069, "prints/" + ("" if i < 3 else "Desk/") + ident, 27, grey)
        put(
            q,
            65,
            1122,
            "Rendered from STL. Colors are simulated. Test the fit on your printer before making a batch.",
            25,
            grey,
        )
        pages.append(page)
    grid.save("proof/Collection.jpg", quality=94, subsampling=0)
    grid.save(
        "../TWO-Print-Guide.pdf",
        save_all=True,
        append_images=pages,
        resolution=155,
        quality=93,
    )


if __name__ == "__main__":
    design()
