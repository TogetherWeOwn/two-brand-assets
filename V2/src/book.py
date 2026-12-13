"""Private review book, assembly instructions and actual-size paper animation."""

import pymupdf as f, json, io
from collections import Counter
from press import *
from words import *
from reel import still, D
from PIL import ImageOps
from pathlib import Path
from math import *

ids = "dial switchback both curtain score planter cinema dog summit press".split()
assembly = [
    (
        "Slip the selector onto the post with its symbols up. Bond the cap to the post only. Glue the window across the two raised pads with the icon above the opening. The symbols rotate into the window every third turn.",
        "Use a removable mounting strip behind the peg. Test the hold over a soft surface. The peg has no latch. A thin felt washer can add drag under the dial.",
    ),
    (
        "Stand the tower in front of the tray rib. Slide the ramps into the three angled slots. The high end touches the wall on alternating sides. Bond the ramps after a dry fit.",
        "Add a clear 106 x 174 mm front panel on spacers if dice jump out. Leave 24 mm open at the foot by trimming the panel. Start with one 12 mm die and check the bottom exit.",
    ),
    (
        "Set the insert in the carrier. Start an 8 mm ball in the outer playable lane on the right, 59 mm from center. Fit a separate clear 156 mm disc over the rim. Use removable tape for the trial.",
        "One player calls the forward tilt and the other calls the side tilt. The handles share one rigid tray. The red line shows a path through the STL with 0.35 mm extra radial clearance.",
    ),
    (
        "Place both blades in the channel with pulls out. Bond the valance and sill to the rail tops only. Check both leaves slide freely and meet on the centerline. Add end stops after testing.",
        "The mask is 110 x 46 mm with a 44 x 26 mm opening. Use removable pads on a freestanding camera. Check the actual feed closed and open. Keep the mechanism off laptop lids.",
    ),
    (
        "Thread two stacks of cards on separate split rings. Slide the rod through the supports and rings. Use roughly 30 mm inside diameter rings. Set the feet 124 mm apart on center.",
        "The rendering omits the rings. Recessed numbers face the players. The crest faces the other side. Fill the digits with contrasting paint. Check each card can turn over the rod.",
    ),
    (
        "Slip a separate watertight cup into the sleeve. Start below 98 mm outside diameter and 38 mm high. Thread a wick through the 8 mm center hole, then lower the fluted assembly into place.",
        "The basket rim rests on the outer shell. Lift it out to refill on the icon side. Test drainage over a sink. The printed shell alone does not provide a tested water seal.",
    ),
    (
        "Bond the cheeks to the base 80 mm apart on center. Pass the square spindle through both cheeks and the slotted drum. Fit the handle outside the right cheek. Attach the front release bar 48 mm ahead of the axle center.",
        "Cut out the separate 16-card deck. Seat each tab about 6 mm into a slot with paper shims. Turn slowly toward the front bar. Adjust the tab depth until each card flexes and releases.",
    ),
    (
        "Print two identical ends. Point both long feet inward under the books. Insert the dog and tail from the outsides. The eye and collar face the reader. Dry-fit both rectangular keys before gluing.",
        "The pictured gap is illustrative. Add non-slip pads under each base. Start with a short row of light books and check tipping before trying taller volumes.",
    ),
    (
        "The keycap prints upside down. Check support under the shallow top slot. Turn it over and fit the mountain with the sun facing the reader. Use a removable tack until the clearance test passes.",
        "The 18 mm shell has an experimental 4.2 x 1.4 mm cross socket. Test on a spare switch. Stop at resistance. Check full travel and side clearance before installing on a keyboard.",
    ),
    (
        "Place a sheet on the positive die against both short fences. Turn the negative die face down, matching its grooves to the fences. Slide it onto the two guide pins. The gallery shows both faces open.",
        "Use gentle hand pressure on scrap paper. The nominal face gap is 0.25 mm. Inspect all five edges for cuts or missing detail. This is a hand stamp without a lever.",
    ),
]
notes = [
    "Keep the transfer station clear of the keyboard. Check stitching around the edge.",
    "Two meter panels share one wrap. Center one on each side of the handle.",
    "The art covers the front only. The left margin gives the binding room. Test a pen on the finish.",
    "Center this transparent print below the handle anchors on a natural blank.",
    "Landscape layout. Keep the title inside the hem and test the linework against the pile.",
    "The upper field leaves room for a camera. Fit the exact case before ordering.",
    "The puzzle cuts belong to the manufacturer. The artwork contains no cut lines.",
    "Both words appear on each ankle so the pair can share a single graphic. Check stretch.",
    "The clear blue space above PAUSE is for the hole. The tassel is illustrative.",
    "The white edge and tail form a single silhouette. Check the generated cut line.",
]
inkc = (0.085, 0.09, 0.13)
mut = (0.31, 0.32, 0.35)
accent = (0.7, 0.19, 0.09)
cream = (0.978, 0.965, 0.926)
doc = f.open()
toc = []
fontdir = Path("/usr/share/fonts/truetype/dejavu")
fonts = {"T": "Serif-Bold", "M": "SansMono", "S": "Sans", "B": "Sans-Bold"}
files = {k: str(fontdir / ("DejaVu" + v + ".ttf")) for k, v in fonts.items()}


def text(x, y, t, z=16, font="S", c=inkc):
    p.insert_text((x, y), t, fontsize=z, fontname=font, fontfile=files[font], color=c)


def para(x, y, w, h, t, z=16, c=inkc):
    d = p.insert_textbox(
        (x, y, x + w, y + h),
        t,
        fontsize=z,
        fontname="S",
        fontfile=files["S"],
        color=c,
        lineheight=1.36,
    )
    assert d >= 0, (t, d)


def page(tag, title):
    global p
    p = doc.new_page(width=1120, height=740)
    p.draw_rect(p.rect, fill=cream, color=None)
    toc.append([1, title, len(doc)])
    text(44, 40, "TOGETHER WE OWN    /    VOL. 02", 14, "M")
    text(672, 40, tag.upper(), 14, "M")
    text(1040, 40, f"{len(doc):02}", 14, "M")
    p.draw_line((44, 57), (1076, 57), color=inkc)


def photo(rect, img):
    if not isinstance(img, Image.Image):
        img = Image.open(img)
    img = ImageOps.fit(
        img.convert("RGB"),
        (2 * (rect[2] - rect[0]), 2 * (rect[3] - rect[1])),
        method=Image.Resampling.LANCZOS,
    )
    b = io.BytesIO()
    img.save(b, format="JPEG", quality=92)
    p.insert_image(rect, stream=b.getvalue())


sections = ["Shorts", "Objects", "T-shirts", "Hoodies", "Goods"]
page("PRIVATE REVIEW", "Save me a seat")
photo((44, 81, 1076, 508), still(14))
text(44, 592, "Save me a seat.", 70, "T")
text(
    48,
    638,
    "Ten short films, ten printable prototypes and thirty merchandise designs.",
    21,
)
for n, (t, d) in enumerate(zip(sections, [2, 7, 17, 22, 27])):
    x = 46 + n * 208
    text(x, 704, f"{d:02}   {t.upper()}", 17, "M", accent)
for n in range(0, 10, 2):
    page("Film index     /     Seat.mp4", " + ".join(films[j][0] for j in [n, n + 1]))
    for i in [n, n + 1]:
        x = 44 + i % 2 * 528
        name, kind, syn, design = films[i]
        sec = sum(D[:i]) + 1.5 * i
        if i != 9:
            photo((x, 85, x + 504, 369), still(14 + i))
        else:
            p.draw_rect((x, 85, x + 504, 369), fill=inkc, color=None)
            photo((x + 172, 85, x + 332, 369), still(23))
        text(
            x,
            407,
            f"F{i + 14}    {int(sec // 60):02}:{sec % 60:04.1f}    /    {kind.upper()}",
            13,
            "M",
            accent,
        )
        text(x, 464, name, 36, "T")
        para(x, 492, 486, 127, syn, 18)
        text(
            x,
            655,
            "BLENDER   +   GLB" if i in (0, 5, 7) else "PYTHON   +   SVG POSE",
            14,
            "M",
        )
        text(
            x,
            690,
            "Stereo   /   "
            + ("720 × 1280" if i == 9 else "1280 × 720")
            + "   /   24 fps",
            15,
            "S",
            mut,
        )
for j, id in enumerate(ids):
    name, kind, _, _ = prints[j]
    page("Print lab     /     Prototype", name)
    text(44, 132, name, 47, "T")
    text(673, 122, f"3D{14 + j}    /    {kind.upper()}", 15, "M", accent)
    photo((44, 170, 632, 640), "proof/" + id + ".png")
    layout = json.loads(Path("object", id, "placement.json").read_text())
    count = Counter(k[0] for k in layout)
    text(
        670,
        190,
        "PRINT LIST     /     " + str(len(layout)) + " PIECES",
        14,
        "M",
        accent,
    )
    para(
        670, 208, 402, 87, "    ".join(str(v) + " × " + k for k, v in count.items()), 15
    )
    text(670, 300, "ASSEMBLY", 14, "M", accent)
    para(670, 317, 402, 174, assembly[j][0], 16)
    text(670, 499, "FIRST TEST", 14, "M", accent)
    para(670, 518, 402, 187, assembly[j][1], 16)
    if j == 2:
        photo((44, 527, 157, 640), "proof/route.png")
    text(44, 679, "STL  +  3MF  +  STEP      /      BLENDER  +  GLB", 14, "M")
    text(
        44,
        709,
        "Digitally sliced. Physical fit and function remain untested.",
        14,
        "S",
        mut,
    )
for j in range(0, 30, 2):
    page(
        ["Tees    /    Chest", "Hoodies    /    Back", "Goods    /    Placement"][
            j // 10
        ],
        " + ".join(merch[i][0] for i in [j, j + 1]),
    )
    for i in [j, j + 1]:
        x = 44 + i % 2 * 528
        name = code(i)
        photo((x + 27, 76, x + 477, 526), "proof/mock/" + name + ".jpg")
        w, h, d, face, c = spec[i]
        text(
            x + 27,
            555,
            f"{name}   /   {face.upper()}   /   {w} × {h} IN   /   {d} PPI",
            14,
            "M",
            accent,
        )
        text(x + 27, 605, merch[i][0], 30, "T")
        para(x + 27, 621, 458, 101, merch[i][-1] if i < 20 else notes[i - 20], 14)
page("Production notes", "Before sampling")
for i, (title, copy) in enumerate(
    [
        (
            "Print prototypes",
            "Choose one mesh format per part. The parts ship in bed orientation in millimeters. The GLB and Blender files show assembled placements. The finish colors are suggestions. Review overhangs and supports in your slicer. Keep small loose parts away from children.",
        ),
        (
            "Merchandise",
            "Use the PNG for the intended type and color. The SVG keeps the artwork editable. Install Liberation Sans, Serif and Mono before editing. The mockups are illustrations. Canvas dimensions are design targets. Match the exact provider, size, bleed, hardware and safe area before a sample order.",
        ),
        (
            "Film sources",
            "The three Blender scenes include the cameras, lights and animation. Their GLBs carry moving geometry. The seven drawn films use editable Python scripts and include a still SVG pose. The music, synthesized voices and effects come from mix.py. The individual shorts have no chapter cards.",
        ),
    ]
):
    y = 140 + i * 174
    text(44, y, title, 30, "T")
    para(428, y - 25, 620, 163, copy, 17)
text(44, 692, "PRIVATE     /     NO STORE LISTINGS OR ORDERS", 14, "M", accent)
for i in range(5):
    doc[0].insert_link(
        {
            "kind": f.LINK_GOTO,
            "from": f.Rect(42 + i * 208, 674, 239 + i * 208, 722),
            "page": [1, 6, 16, 21, 26][i],
        }
    )
doc.set_toc(toc)
doc.subset_fonts()
doc.save("proof/Book.pdf", garbage=4, deflate=True)
deck = f.open()
mm = 72 / 25.4
for side in range(2):
    p = deck.new_page(width=210 * mm, height=297 * mm)
    text(35, 46, "THUMB CINEMA    /    " + str(side + 1) + " OF 2", 14, "M")
    text(
        35,
        72,
        "Print at 100%. Cut around each card. Insert the numbered edge first.",
        12,
    )
    for i in range(8):
        j = i + 8 * side
        x = (31 + 77 * (i % 2)) * mm
        y = (38 + 54 * (i // 2)) * mm
        p.draw_rect((x, y, x + 62 * mm, y + 41 * mm), color=inkc, width=0.55)
        p.draw_line(
            (x, y + 6 * mm),
            (x + 62 * mm, y + 6 * mm),
            color=mut,
            width=0.65,
            dashes="[3 3] 0",
        )
        text(x + 5, y + 12, str(j + 1).zfill(2), 9, "M")
        if j == 15:
            p.insert_image(
                (x + 19 * mm, y + 11 * mm, x + 43 * mm, y + 35 * mm),
                stream=cairosvg.svg2png(
                    url="brand/Icon-ink.svg", output_width=500, output_height=500
                ),
            )
        else:
            a = 2 * pi * j / 15
            cx = x + (9 + 44 * j / 14) * mm
            cy = y + (32 - 18 * abs(sin(a))) * mm
            p.draw_circle((cx, cy), 4.6 * mm, fill=accent, color=None)
            for k in [-1, 1]:
                p.draw_circle((cx + k * 4, cy - 2), 1.6, fill=inkc, color=None)
            p.draw_line(
                (x + 3 * mm, y + 37 * mm), (x + 59 * mm, y + 37 * mm), color=inkc
            )
    p.draw_line((35, 767), (35 + 50 * mm, 767), color=inkc)
    text(35, 790, "Check this line measures 50 mm.", 11)
deck.subset_fonts()
deck.save("proof/Deck.pdf", garbage=4, deflate=True)
