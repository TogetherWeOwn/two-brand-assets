"""Read back the deliverables, including decoded video and audio, without regenerating them."""

from mix import D as durations, films
from press import *
import json, subprocess as sp, cv2, numpy as np, pymupdf as f
from ink import frame

cv2.setNumThreads(1)


def probe(file):
    return json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_chapters",
                "-of",
                "json",
                file,
            ]
        )
    )


def media(file, w, h, s):
    metadata = probe(file)
    video, audio = metadata["streams"][:2]
    assert (
        video["width"],
        video["height"],
        video["r_frame_rate"],
        int(video["nb_frames"]),
    ) == (w, h, "24/1", s * 24)
    assert audio["channels"] == 2 and abs(float(audio["duration"]) - s) < 0.01
    samples = np.frombuffer(
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-i",
                file,
                "-map",
                "0:a:0",
                "-f",
                "f32le",
                "-",
            ]
        ),
        dtype="float32",
    )
    assert np.isfinite(samples).all() and 0.1 < abs(samples).max() < 1.03, (
        file,
        abs(samples).max(),
    )
    if file.endswith("F23.mp4"):
        assert abs(samples[: 9 * 96000]).max() < 0.0001
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            file,
            "-map",
            "0:v:0",
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    print(
        file,
        w,
        h,
        s,
        "seconds",
        video["nb_frames"],
        "frames stereo decoded",
        flush=True,
    )
    return metadata["chapters"]


ch = media("proof/Seat.mp4", 1280, 720, 157)
assert len(ch) == 10
v = cv2.VideoCapture("proof/Seat.mp4")
at = 0
for j, d in enumerate(durations, 14):
    file = f"film/F{j}.mp4"
    assert float(ch[j - 14]["start_time"]) == at and ch[j - 14]["tags"][
        "title"
    ].endswith(films[j - 14][0])
    media(file, *((720, 1280) if j == 23 else (1280, 720)), d)
    guide = cv2.VideoCapture(file)
    for phase in (0.12, 0.5, 0.89):
        idx = int(24 * d * phase)
        guide.set(1, idx)
        ok, a = guide.read()
        assert ok
        v.set(1, int(at * 24 + 36 + idx))
        ok, b = v.read()
        assert ok
        if j == 23:
            b = b[:, 437:842]
        diff = cv2.absdiff(cv2.resize(a, (180, 120)), cv2.resize(b, (180, 120))).mean()
        assert diff < 6, (j, idx, diff)
    guide.release()
    at += d + 1.5
    if j not in (14, 19, 21):
        ET.parse(f"film/F{j}.svg")
    else:
        with open(f"film/F{j}.glb", "rb") as g:
            g.seek(12)
            size = int.from_bytes(g.read(4), "little")
            g.read(4)
            content = json.loads(g.read(size))
            assert len(content["animations"]) == 1
assert np.array_equal(frame(18, 0), frame(18, 8))
print(
    "Ten chapter times and 30 reel comparisons passed. Moth poses at 0 and 8 seconds match."
)
for i, (w, h, dpi, face, c) in enumerate(spec):
    path = out / code(i)
    tree = ET.parse(path.with_suffix(".svg"))
    originals = [ET.parse(b) for b in Path("brand").glob("Icon*.svg")]
    for key in ["Crown", "Stem", "Left", "Right", "Bow"]:
        tag = './/*[@id="' + key + '"]'
        assert tree.find(tag).get("d") in [o.find(tag).get("d") for o in originals]
    im = Image.open(path.with_suffix(".png"))
    im.load()
    assert (
        im.size == (round(w * dpi), round(h * dpi))
        and all(
            round(value / 0.0254) == round(dpi / 0.0254) for value in im.info["dpi"]
        )
        and im.info.get("icc_profile")
    )
    if c == N:
        alpha = np.asarray(im.getchannel("A"))
        assert not any(
            np.any(a) for a in (alpha[0], alpha[-1], alpha[:, 0], alpha[:, -1])
        )
        if i == 29:
            assert cv2.connectedComponents((alpha > 127).astype(np.uint8))[0] == 2
    im.close()
    with Image.open("proof/mock/" + code(i) + ".jpg") as thumb:
        thumb.load()
        assert thumb.size == (1380, 1380)
print(
    "30 SVG marks match all five source paths. PNGs match size and density. All mockups opened. One sticker silhouette."
)
for n, total in [("Book", 32), ("Deck", 2)]:
    doc = f.open(f"proof/{n}.pdf")
    assert len(doc) == total
    for page in doc:
        page.get_pixmap(matrix=f.Matrix(0.25, 0.25))
        for block in page.get_text("blocks"):
            assert page.rect.contains(f.Rect(block[:4])), (page.number, block)
    if n == "Book":
        assert [l["page"] for l in doc[0].get_links()] == [1, 6, 16, 21, 26]
        body = " ".join(page.get_text() for page in doc)
        for i in range(30):
            assert code(i) in body
    print(n, total, "pages rendered, text in bounds")
parts = list(Path("object").glob("*/*.step"))
slices = Path("proof/slices.txt").read_text().splitlines()
assert len(parts) == 36 and len(slices) == 72
for path in parts:
    for ext in (".stl", ".3mf"):
        assert path.with_suffix(ext).is_file()
        assert any(
            ("V2/" + str(path.with_suffix(ext)) + " one solid") in line
            for line in slices
        )
print("All 36 CAD parts have paired slice reports.")
